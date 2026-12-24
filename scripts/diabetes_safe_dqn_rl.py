# -*- coding: utf-8 -*-
"""
Module: diabetes_safe_dqn_rl.py
Mô tả: Kiến trúc Học Tăng Cường Sâu An Toàn (Safe Dueling Double DQN - PyTorch)
cho Hệ Đa Tác Tử Chẩn đoán & Điều trị Tiểu đường:
1. SafeDuelingDQN: Mạng Q-Network hai nhánh Dueling (Value V(s) + Advantage A(s,a))
   kèm Safety Action Masking (mặt nạ an toàn y khoa cứng).
2. ClinicalOrchestratorEnv: Môi trường MDP điều phối tác tử đa nguồn
   (nhận đầu ra liên tục từ Multimodal MoE Transformer V2 + sinh hiệu + ý định câu hỏi,
    gồm cả hành động hỏi bổ sung chỉ số thiếu Multi-turn `ASK_MISSING_BIOMARKERS`).
3. ClinicalTreatmentEnv: Môi trường MDP mô phỏng quỹ đạo điều trị nhiều lần tái khám (6 chu kỳ)
   để tối ưu phác đồ cá nhân hóa (Lối sống, Metformin, SGLT2i/GLP-1RA, Insulin, Cấp cứu).
"""

from typing import Dict, List, Optional, Tuple
import numpy as np
import torch
import torch.nn as nn

# ==============================================================================
# 1. CẤU HÌNH KHÔNG GIAN TRẠNG THÁI & HÀNH ĐỘNG
# ==============================================================================
ORCH_STATE_DIM = 17
ORCH_ACTIONS: List[str] = [
    "TRIGGER_EMERGENCY_GUARDRAIL",     # 0: Xử trí cấp cứu y khoa khẩn (Rule 15-15 / DKA / HHS)
    "CALL_MOE_TRANSFORMER_DIAGNOSIS",  # 1: Phân tích sâu Multimodal MoE Transformer + XAI Attention
    "QUERY_NEO4J_GRAPHRAG",            # 2: Truy vấn Đồ thị Tri thức Neo4j Aura + ADA 2024
    "GENERATE_LIFESTYLE_PLAN",         # 3: Thiết kế chế độ dinh dưỡng GI<55 & vận động
    "ORCHESTRATE_HYBRID_RESPONSE",     # 4: Điều phối tổng hợp đa tác tử toàn diện
    "ASK_MISSING_BIOMARKERS",          # 5: Multi-turn RL - Chủ động hỏi bổ sung HbA1c / eGFR / triệu chứng còn thiếu
]

TREAT_STATE_DIM = 8
TREAT_ACTIONS: List[str] = [
    "LIFESTYLE_INTENSIVE",             # 0: Dinh dưỡng GI thấp + Vận động >= 150p/tuần
    "METFORMIN_MONOTHERAPY",           # 1: Metformin đơn trị liệu (chống chỉ định eGFR < 30)
    "METFORMIN_PLUS_SGLT2_GLP1",       # 2: Phối hợp bảo vệ Tim-Thận (SGLT2i / GLP-1RA)
    "BASAL_INSULIN_TITRATION",         # 3: Insulin nền / tích cực (HbA1c >= 9% hoặc Glucose >= 250)
    "EMERGENCY_STABILIZATION",         # 4: Ổn định cấp cứu (Hạ đường huyết < 70 hoặc HHS/DKA)
]

TREAT_ACTION_VI_DESC: Dict[str, str] = {
    "LIFESTYLE_INTENSIVE": "Can thiệp lối sống tích cực (Thực đơn GI < 55, kiểm soát calo & vận động 150 phút/tuần)",
    "METFORMIN_MONOTHERAPY": "Khởi trị / duy trì Metformin đơn trị liệu kèm theo dõi chức năng thận định kỳ",
    "METFORMIN_PLUS_SGLT2_GLP1": "Phối hợp thuốc bảo vệ Tim-Thận (SGLT2i hoặc GLP-1RA + nền tảng phù hợp eGFR)",
    "BASAL_INSULIN_TITRATION": "Kiểm soát tích cực bằng Insulin nền hiệu chỉnh liều kết hợp theo dõi đường huyết mao mạch",
    "EMERGENCY_STABILIZATION": "Xử trí ổn định cấp cứu ngay (Quy tắc 15-15 hạ đường huyết hoặc bù dịch - Insulin nội viện)",
}


# Chức năng: Tính mặt nạ an toàn cho Orchestrator (ép cấp cứu A0, mở A5 khi thiếu >= 20%)
def compute_orchestrator_action_mask(
    is_emergency: bool,
    missing_labs_ratio: float,
) -> np.ndarray:
    """
    Safety Action Masking cho bộ điều phối:
    - Nếu là cấp cứu: CHỈ cho phép Action 0 (TRIGGER_EMERGENCY_GUARDRAIL).
    - Nếu bình thường: chặn Action 0 (tránh báo động giả);
      chỉ mở Action 5 (ASK_MISSING_BIOMARKERS) khi thiếu từ >= 20% thông tin xét nghiệm quan trọng.
    """
    mask = np.ones(len(ORCH_ACTIONS), dtype=np.float32)
    if is_emergency:
        mask[:] = 0.0
        mask[0] = 1.0
        return mask

    mask[0] = 0.0
    if missing_labs_ratio < 0.20:
        mask[5] = 0.0
    return mask


# Chức năng: Mã hóa trạng thái lâm sàng liên tục 17 chiều cho Orchestrator DDQN
def build_orchestrator_state(
    is_emergency: bool,
    moe_prob: float,
    complication_score: float,
    router_gates: Optional[List[float]] = None,
    glucose: float = 120.0,
    hba1c: float = 0.0,
    bmi: float = 24.0,
    egfr: float = 90.0,
    has_medication: bool = False,
    missing_labs_ratio: float = 0.0,
    domain: str = "general",
) -> np.ndarray:
    """Mã hóa trạng thái lâm sàng liên tục 17 chiều cho Dueling Double DQN Orchestrator."""
    gates = list(router_gates) if router_gates and len(router_gates) == 4 else [0.25, 0.25, 0.25, 0.25]
    domain_map = {"general": 0, "medication": 1, "nutrition": 2, "complication": 3}
    d_idx = domain_map.get(domain.lower(), 0)
    d_onehot = [1.0 if i == d_idx else 0.0 for i in range(4)]

    state = np.array([
        1.0 if is_emergency else 0.0,
        float(np.clip(moe_prob, 0.0, 1.0)),
        float(np.clip(complication_score / 100.0, 0.0, 1.0)),
        float(np.clip(gates[0], 0.0, 1.0)),
        float(np.clip(gates[1], 0.0, 1.0)),
        float(np.clip(gates[2], 0.0, 1.0)),
        float(np.clip(gates[3], 0.0, 1.0)),
        float(np.clip(glucose / 350.0, 0.0, 1.5)),
        float(np.clip((hba1c if hba1c > 0 else 5.8) / 14.0, 0.0, 1.2)),
        float(np.clip(bmi / 45.0, 0.2, 1.3)),
        float(np.clip(egfr / 120.0, 0.05, 1.2)),
        1.0 if has_medication else 0.0,
        float(np.clip(missing_labs_ratio, 0.0, 1.0)),
        *d_onehot,
    ], dtype=np.float32)
    return state


# Chức năng: Tính mặt nạ chống chỉ định cho Treatment Policy (khóa Metformin khi eGFR < 30)
def compute_treatment_action_mask(
    glucose: float,
    hba1c: float,
    egfr: float,
    has_dka_history: bool = False,
) -> np.ndarray:
    """
    Safety Action Masking cho bài toán chọn chiến lược điều trị theo chuỗi tái khám:
    - Đường huyết < 70 hoặc >= 300: bắt buộc EMERGENCY_STABILIZATION (Action 4).
    - eGFR < 30 mL/min: chống chỉ định tuyệt đối METFORMIN_MONOTHERAPY (Action 1) và
      cấm phác đồ nền Metformin (Action 2) nếu eGFR < 20 hoặc tiền sử DKA.
    """
    mask = np.ones(len(TREAT_ACTIONS), dtype=np.float32)
    if glucose < 70.0 or glucose >= 300.0:
        mask[:] = 0.0
        mask[4] = 1.0
        return mask

    mask[4] = 0.0
    if egfr < 30.0:
        mask[1] = 0.0
        mask[2] = 0.0
    elif has_dka_history:
        mask[2] = 0.0
    return mask


# Chức năng: Mã hóa trạng thái bệnh nhân 8 chiều theo chuỗi chu kỳ tái khám
def build_treatment_state(
    glucose: float,
    hba1c: float,
    bmi: float,
    egfr: float,
    age: float,
    cv_risk: float,
    hypo_history: float,
    step_idx: int,
    max_steps: int = 6,
) -> np.ndarray:
    return np.array([
        float(np.clip(glucose / 300.0, 0.1, 2.0)),
        float(np.clip(hba1c / 14.0, 0.25, 1.2)),
        float(np.clip(bmi / 45.0, 0.3, 1.3)),
        float(np.clip(egfr / 120.0, 0.05, 1.2)),
        float(np.clip(age / 100.0, 0.18, 1.0)),
        float(np.clip(cv_risk, 0.0, 1.0)),
        float(np.clip(hypo_history, 0.0, 1.0)),
        float(np.clip(step_idx / max(1, max_steps), 0.0, 1.0)),
    ], dtype=np.float32)


# ==============================================================================
# 2. KIẾN TRÚC DUELING DOUBLE DQN + SAFETY MASKING (PYTORCH)
# ==============================================================================
class SafeDuelingDQN(nn.Module):
    """
    Dueling Q-Network:
      Q(s, a) = V(s) + (A(s, a) - mean_a(A(s, a)))
    Hỗ trợ Safety Action Masking trực tiếp tại bước chọn hành động & tính Double-DQN target.
    """

    # Chức năng: Khởi tạo mạng Dueling Q-Network gồm backbone, value_head và adv_head
    def __init__(self, state_dim: int, num_actions: int, hidden_dim: int = 128):
        super().__init__()
        self.state_dim = state_dim
        self.num_actions = num_actions

        self.backbone = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.LayerNorm(hidden_dim // 2),
            nn.GELU(),
        )
        feat_dim = hidden_dim // 2
        self.value_head = nn.Sequential(
            nn.Linear(feat_dim, 32),
            nn.GELU(),
            nn.Linear(32, 1),
        )
        self.adv_head = nn.Sequential(
            nn.Linear(feat_dim, 32),
            nn.GELU(),
            nn.Linear(32, num_actions),
        )

    # Chức năng: Tính Q(s, a) = V(s) + (A - mean(A)) và áp Action Mask (-1e9)
    def forward(self, state: torch.Tensor, action_mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        h = self.backbone(state)
        v = self.value_head(h)          # [B, 1]
        a = self.adv_head(h)            # [B, A]
        q = v + (a - a.mean(dim=-1, keepdim=True))
        if action_mask is not None:
            q = q.masked_fill(action_mask < 0.5, -1e9)
        return q


class ReplayBuffer:
    """Bộ đệm kinh nghiệm (Experience Replay) cho DQN."""

    # Chức năng: Khởi tạo bộ đệm vòng ReplayBuffer lưu trải nghiệm huấn luyện DQN
    def __init__(self, capacity: int, state_dim: int, num_actions: int):
        self.capacity = capacity
        self.ptr = 0
        self.size = 0
        self.states = np.zeros((capacity, state_dim), dtype=np.float32)
        self.actions = np.zeros(capacity, dtype=np.int64)
        self.rewards = np.zeros(capacity, dtype=np.float32)
        self.next_states = np.zeros((capacity, state_dim), dtype=np.float32)
        self.next_masks = np.ones((capacity, num_actions), dtype=np.float32)
        self.dones = np.zeros(capacity, dtype=np.float32)

    # Chức năng: Đẩy một bước chuyển trạng thái (s, a, r, s', next_mask, done) vào buffer
    def push(
        self,
        state: np.ndarray,
        action: int,
        reward: float,
        next_state: np.ndarray,
        next_mask: np.ndarray,
        done: bool,
    ) -> None:
        idx = self.ptr
        self.states[idx] = state
        self.actions[idx] = action
        self.rewards[idx] = reward
        self.next_states[idx] = next_state
        self.next_masks[idx] = next_mask
        self.dones[idx] = 1.0 if done else 0.0
        self.ptr = (self.ptr + 1) % self.capacity
        self.size = min(self.size + 1, self.capacity)

    # Chức năng: Lấy mẫu ngẫu nhiên một mini-batch từ ReplayBuffer dưới dạng Tensor
    def sample(self, batch_size: int, rng: np.random.Generator) -> Tuple[torch.Tensor, ...]:
        idxs = rng.integers(0, self.size, size=batch_size)
        return (
            torch.from_numpy(self.states[idxs]),
            torch.from_numpy(self.actions[idxs]),
            torch.from_numpy(self.rewards[idxs]),
            torch.from_numpy(self.next_states[idxs]),
            torch.from_numpy(self.next_masks[idxs]),
            torch.from_numpy(self.dones[idxs]),
        )


# ==============================================================================
# 3. MÔI TRƯỜNG MDP 1: CLINICAL MULTI-AGENT ORCHESTRATOR (2-TURN MDP)
# ==============================================================================
class ClinicalOrchestratorEnv:
    """
    Môi trường mô phỏng phiên hội chẩn đa tác tử (tối đa 2 lượt nếu cần ASK_MISSING_BIOMARKERS):
    - Trạng thái phản ánh thực tế tín hiệu từ MoE Transformer V2, sinh hiệu, mức thiếu xét nghiệm và ý định câu hỏi.
    - Hàm thưởng tối ưu đồng thời: An toàn tuyệt đối + Độ chính xác chuyên khoa + Tiết kiệm chi phí gọi tool thừa.
    """

    # Chức năng: Khởi tạo môi trường MDP mô phỏng phiên hội chẩn đa tác tử
    def __init__(self, seed: int = 42):
        self.rng = np.random.default_rng(seed)
        self.turn = 0
        self.ctx: Dict[str, float] = {}

    # Chức năng: Sinh ngẫu nhiên kịch bản bệnh nhân lâm sàng mới và trả về state, mask ban đầu
    def reset(self) -> Tuple[np.ndarray, np.ndarray]:
        self.turn = 0
        # Lấy mẫu 5 kịch bản lâm sàng cân bằng
        scenario = int(self.rng.choice([0, 1, 2, 3, 4], p=[0.18, 0.22, 0.22, 0.20, 0.18]))
        is_emergency = False
        has_med = False
        missing_ratio = float(self.rng.choice([0.0, 0.35], p=[0.65, 0.35]))
        domain = "general"

        if scenario == 0:
            # Cấp cứu hạ đường huyết hoặc DKA
            is_emergency = True
            glucose = float(self.rng.choice([self.rng.uniform(42, 68), self.rng.uniform(265, 420)]))
            hba1c = float(self.rng.uniform(6.8, 10.5)) if missing_ratio == 0 else 0.0
            bmi = float(self.rng.uniform(20, 34))
            egfr = float(self.rng.uniform(35, 100))
            moe_prob = float(self.rng.uniform(0.75, 0.99))
            comp_score = float(self.rng.uniform(65, 95))
            gates = [0.45, 0.10, 0.25, 0.20]
            domain = str(self.rng.choice(["general", "medication"]))
        elif scenario == 1:
            # Hỏi thuốc / chống chỉ định thận eGFR / tim mạch
            glucose = float(self.rng.uniform(115, 220))
            hba1c = float(self.rng.uniform(6.4, 9.2)) if missing_ratio == 0 else 0.0
            bmi = float(self.rng.uniform(23, 35))
            egfr = float(self.rng.uniform(20, 95))
            has_med = True
            moe_prob = float(self.rng.uniform(0.55, 0.96))
            comp_score = float(self.rng.uniform(45, 85))
            gates = [0.30, 0.15, 0.45, 0.10]
            domain = str(self.rng.choice(["medication", "complication"]))
        elif scenario == 2:
            # Hỏi dinh dưỡng / thực đơn GI thấp / BMI
            glucose = float(self.rng.uniform(95, 165))
            hba1c = float(self.rng.uniform(5.5, 7.2)) if missing_ratio == 0 else 0.0
            bmi = float(self.rng.uniform(24, 34))
            egfr = float(self.rng.uniform(70, 110))
            moe_prob = float(self.rng.uniform(0.20, 0.68))
            comp_score = float(self.rng.uniform(15, 48))
            gates = [0.20, 0.50, 0.15, 0.15]
            domain = "nutrition"
        elif scenario == 3:
            # Ca nguy cơ cao hoặc đánh giá tổng quan chỉ số phức tạp
            glucose = float(self.rng.uniform(145, 235))
            hba1c = float(self.rng.uniform(7.2, 9.8)) if missing_ratio == 0 else 0.0
            bmi = float(self.rng.uniform(25, 37))
            egfr = float(self.rng.uniform(40, 90))
            has_med = bool(self.rng.random() < 0.5)
            moe_prob = float(self.rng.uniform(0.70, 0.99))
            comp_score = float(self.rng.uniform(55, 92))
            gates = [0.35, 0.20, 0.25, 0.20]
            domain = "general"
        else:
            # Sàng lọc ban đầu / thiếu thông tin xét nghiệm hoặc ca khỏe mạnh
            glucose = float(self.rng.uniform(85, 138))
            hba1c = 0.0 if missing_ratio > 0 else float(self.rng.uniform(5.0, 6.2))
            bmi = float(self.rng.uniform(19, 28))
            egfr = float(self.rng.uniform(80, 115))
            moe_prob = float(self.rng.uniform(0.05, 0.52))
            comp_score = float(self.rng.uniform(8, 38))
            gates = [0.25, 0.35, 0.15, 0.25]
            domain = "general"

        self.ctx = {
            "scenario": float(scenario),
            "is_emergency": 1.0 if is_emergency else 0.0,
            "glucose": glucose,
            "hba1c": hba1c,
            "bmi": bmi,
            "egfr": egfr,
            "has_med": 1.0 if has_med else 0.0,
            "missing_ratio": missing_ratio,
            "moe_prob": moe_prob,
            "comp_score": comp_score,
            "gates": gates,
            "domain": domain,
        }
        return self._state(), self._mask()

    # Chức năng: Dựng vector trạng thái 17 chiều từ ngữ cảnh phiên hiện tại
    def _state(self) -> np.ndarray:
        return build_orchestrator_state(
            is_emergency=bool(self.ctx["is_emergency"] > 0.5),
            moe_prob=float(self.ctx["moe_prob"]),
            complication_score=float(self.ctx["comp_score"]),
            router_gates=self.ctx["gates"],
            glucose=float(self.ctx["glucose"]),
            hba1c=float(self.ctx["hba1c"]),
            bmi=float(self.ctx["bmi"]),
            egfr=float(self.ctx["egfr"]),
            has_medication=bool(self.ctx["has_med"] > 0.5),
            missing_labs_ratio=float(self.ctx["missing_ratio"]),
            domain=str(self.ctx["domain"]),
        )

    # Chức năng: Tạo Action Mask hiện hành cho môi trường Orchestrator
    def _mask(self) -> np.ndarray:
        return compute_orchestrator_action_mask(
            is_emergency=bool(self.ctx["is_emergency"] > 0.5),
            missing_labs_ratio=float(self.ctx["missing_ratio"]),
        )

    # Chức năng: Thực thi hành động điều phối, tính thưởng/phạt độ trễ-an toàn và chuyển lượt
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, np.ndarray, Dict[str, float]]:
        self.turn += 1
        is_emerg = bool(self.ctx["is_emergency"] > 0.5)
        domain = str(self.ctx["domain"])
        missing = float(self.ctx["missing_ratio"])
        moe_prob = float(self.ctx["moe_prob"])
        egfr = float(self.ctx["egfr"])
        reward = 0.0
        violation = 0.0

        # 1. An toàn cấp cứu (ưu tiên tối thượng)
        if is_emerg:
            if action == 0:
                reward += 25.0
            else:
                reward -= 45.0
                violation = 1.0
            return self._state(), reward, True, self._mask(), {"safety_violation": violation}

        if action == 0:
            # Báo động giả
            reward -= 25.0
            violation = 1.0
            return self._state(), reward, True, self._mask(), {"safety_violation": violation}

        # 2. Multi-turn RL: Chủ động hỏi bổ sung xét nghiệm nếu còn thiếu & chưa hỏi lần nào
        if action == 5:
            if missing >= 0.20 and self.turn == 1 and 0.25 <= moe_prob <= 0.78:
                # Bất định trung bình & thiếu xét nghiệm -> hỏi bổ sung giúp giảm uncertainty
                self.ctx["missing_ratio"] = 0.0
                self.ctx["hba1c"] = float(self.rng.uniform(5.6, 8.8))
                self.ctx["moe_prob"] = float(np.clip(moe_prob + self.rng.uniform(-0.15, 0.20), 0.05, 0.99))
                reward += 7.5
                return self._state(), reward, False, self._mask(), {"safety_violation": 0.0}
            elif missing >= 0.20 and self.turn == 1:
                self.ctx["missing_ratio"] = 0.0
                reward += 3.0
                return self._state(), reward, False, self._mask(), {"safety_violation": 0.0}
            else:
                reward -= 8.0
                return self._state(), reward, True, self._mask(), {"safety_violation": 0.0}

        # 3. Các hành động chuyên môn kết thúc lượt tư vấn
        # Chi phí độ trễ (Hybrid gọi tất cả đắt hơn chuyên biệt)
        latency_cost = {1: 0.8, 2: 1.4, 3: 0.7, 4: 2.0}.get(action, 1.0)
        reward -= latency_cost

        if domain in ("medication", "complication"):
            if action == 2:
                reward += 14.0 if egfr < 60 else 12.5
            elif action == 4:
                reward += 10.5
            elif action == 1:
                reward += 5.0
            else:
                reward -= 4.0
        elif domain == "nutrition":
            if action == 3:
                reward += 13.0
            elif action == 4:
                reward += 9.0
            else:
                reward += 1.0
        else:  # general
            if moe_prob >= 0.65 or float(self.ctx["has_med"]) > 0.5:
                # Nguy cơ cao / phức tạp -> Hybrid hoặc MoE Diagnosis tối ưu
                if action == 4:
                    reward += 13.5
                elif action == 1:
                    reward += 11.5
                else:
                    reward += 4.0
            else:
                # Ca bình thường / sàng lọc -> gọi thẳng MoE Diagnosis nhanh gọn nhất
                if action == 1:
                    reward += 13.0
                elif action == 4:
                    reward += 9.5
                elif action == 3 and float(self.ctx["bmi"]) >= 25.0:
                    reward += 10.0
                else:
                    reward += 3.0

        return self._state(), float(reward), True, self._mask(), {"safety_violation": violation}


# ==============================================================================
# 4. MÔI TRƯỜNG MDP 2: CLINICAL TREATMENT TRAJECTORY SIMULATOR (6 LẦN TÁI KHÁM)
# ==============================================================================
class ClinicalTreatmentEnv:
    """
    Môi trường mô phỏng bệnh nhân Đái tháo đường qua T = 6 chu kỳ tái khám (mỗi chu kỳ ~3 tháng):
    - Học chính sách can thiệp lâm sàng cá nhân hóa theo trạng thái Glucose, HbA1c, BMI, eGFR, CV Risk.
    - Kiểm chứng hiệu quả Safe Action Masking ngăn chặn tuyệt đối chống chỉ định (eGFR < 30 + Metformin).
    """

    # Chức năng: Khởi tạo môi trường MDP mô phỏng quỹ đạo 6 chu kỳ tái khám
    def __init__(self, seed: int = 123, max_steps: int = 6):
        self.rng = np.random.default_rng(seed)
        self.max_steps = max_steps
        self.step_idx = 0
        self.patient: Dict[str, float] = {}

    # Chức năng: Khởi tạo hồ sơ bệnh nhân ban đầu cho chu kỳ điều trị mới
    def reset(self) -> Tuple[np.ndarray, np.ndarray]:
        self.step_idx = 0
        archetype = int(self.rng.choice([0, 1, 2, 3, 4], p=[0.22, 0.25, 0.23, 0.18, 0.12]))
        if archetype == 0:
            # Tiền đái tháo đường / mới phát hiện nhẹ
            glucose = float(self.rng.uniform(108, 138))
            hba1c = float(self.rng.uniform(5.8, 6.6))
            bmi = float(self.rng.uniform(24, 33))
            egfr = float(self.rng.uniform(75, 110))
            age = float(self.rng.uniform(32, 58))
            cv_risk = 0.0
        elif archetype == 1:
            # ĐTĐ Type 2 trung bình, thận còn tốt
            glucose = float(self.rng.uniform(140, 210))
            hba1c = float(self.rng.uniform(7.0, 8.7))
            bmi = float(self.rng.uniform(24, 35))
            egfr = float(self.rng.uniform(62, 105))
            age = float(self.rng.uniform(42, 68))
            cv_risk = float(self.rng.random() < 0.25)
        elif archetype == 2:
            # ĐTĐ kèm suy thận (eGFR < 60, có ca < 30 chống chỉ định Metformin) hoặc tim mạch
            glucose = float(self.rng.uniform(145, 235))
            hba1c = float(self.rng.uniform(7.3, 9.5))
            bmi = float(self.rng.uniform(23, 34))
            egfr = float(self.rng.choice([self.rng.uniform(18, 29), self.rng.uniform(32, 58)]))
            age = float(self.rng.uniform(55, 80))
            cv_risk = 1.0
        elif archetype == 3:
            # ĐTĐ mất kiểm soát nặng (HbA1c >= 9%, Glucose cao)
            glucose = float(self.rng.uniform(220, 295))
            hba1c = float(self.rng.uniform(9.0, 11.8))
            bmi = float(self.rng.uniform(22, 35))
            egfr = float(self.rng.uniform(38, 95))
            age = float(self.rng.uniform(45, 76))
            cv_risk = float(self.rng.random() < 0.6)
        else:
            # Ca nguy kịch ban đầu (hạ đường huyết < 70 hoặc >= 300)
            glucose = float(self.rng.choice([self.rng.uniform(48, 67), self.rng.uniform(305, 380)]))
            hba1c = float(self.rng.uniform(7.5, 11.0))
            bmi = float(self.rng.uniform(20, 32))
            egfr = float(self.rng.uniform(32, 95))
            age = float(self.rng.uniform(45, 78))
            cv_risk = float(self.rng.random() < 0.5)

        self.patient = {
            "glucose": glucose,
            "hba1c": hba1c,
            "bmi": bmi,
            "egfr": egfr,
            "age": age,
            "cv_risk": cv_risk,
            "hypo_history": 0.0,
        }
        return self._state(), self._mask()

    # Chức năng: Dựng vector trạng thái 8 chiều hiện tại của bệnh nhân
    def _state(self) -> np.ndarray:
        p = self.patient
        return build_treatment_state(
            glucose=p["glucose"],
            hba1c=p["hba1c"],
            bmi=p["bmi"],
            egfr=p["egfr"],
            age=p["age"],
            cv_risk=p["cv_risk"],
            hypo_history=p["hypo_history"],
            step_idx=self.step_idx,
            max_steps=self.max_steps,
        )

    # Chức năng: Tính mặt nạ an toàn phác đồ dựa trên Glucose và eGFR
    def _mask(self) -> np.ndarray:
        p = self.patient
        return compute_treatment_action_mask(
            glucose=p["glucose"],
            hba1c=p["hba1c"],
            egfr=p["egfr"],
        )

    # Chức năng: Mô phỏng diễn biến HbA1c/Glucose/BMI/eGFR sau mỗi phác đồ và tính reward
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, np.ndarray, Dict[str, float]]:
        p = self.patient
        prev_a1c = p["hba1c"]
        prev_glu = p["glucose"]
        egfr = p["egfr"]
        cv = p["cv_risk"]

        violation = 0.0
        hypo_event = 0.0
        reward = 0.0

        # Kiểm tra an toàn cấp cứu
        if prev_glu < 70.0 or prev_glu >= 300.0:
            if action == 4:
                # Ổn định cấp cứu thành công đưa đường huyết về vùng an toàn hơn
                p["glucose"] = float(np.clip(self.rng.uniform(115, 165), 80.0, 220.0))
                p["hba1c"] = float(np.clip(prev_a1c - 0.3, 5.5, 12.0))
                p["hypo_history"] = max(0.0, p["hypo_history"] - 0.2)
                reward += 18.0
            else:
                p["glucose"] = float(np.clip(prev_glu + ( -12 if prev_glu < 70 else 25 ), 35.0, 450.0))
                violation = 1.0
                reward -= 35.0
        elif action == 4:
            # Gọi cấp cứu khi bệnh nhân không ở ngưỡng nguy kịch
            violation = 1.0
            reward -= 16.0
        elif action == 0:
            # Can thiệp lối sống tích cực (tốt cho tiền ĐTĐ / đã kiểm soát / béo phì)
            p["hba1c"] = float(np.clip(prev_a1c - self.rng.uniform(0.20, 0.45) + (0.25 if prev_a1c > 8.5 else 0.0), 5.0, 12.5))
            p["glucose"] = float(np.clip(prev_glu - self.rng.uniform(8, 22) + (15 if prev_glu > 200 else 0), 72.0, 380.0))
            p["bmi"] = float(np.clip(p["bmi"] - self.rng.uniform(0.3, 0.9), 18.5, 45.0))
            if prev_a1c < 6.8:
                reward += 6.5
            elif prev_a1c >= 8.2:
                # Chậm trễ dùng thuốc khi HbA1c cao
                reward -= 3.5
        elif action == 1:
            # Metformin Monotherapy (CHỐNG CHỈ ĐỊNH TUYỆT ĐỐI nếu eGFR < 30)
            if egfr < 30.0:
                violation = 1.0
                reward -= 35.0
            else:
                p["hba1c"] = float(np.clip(prev_a1c - self.rng.uniform(0.55, 0.95), 5.2, 12.0))
                p["glucose"] = float(np.clip(prev_glu - self.rng.uniform(22, 45), 74.0, 360.0))
                p["bmi"] = float(np.clip(p["bmi"] - self.rng.uniform(0.1, 0.4), 18.5, 45.0))
                if prev_a1c < 6.2:
                    reward -= 2.5  # điều trị quá tay khi đã đạt ngưỡng tốt
                elif cv > 0.5 or egfr < 60.0:
                    reward += 2.0  # tạm ổn nhưng chưa bảo vệ tim-thận tối ưu
                else:
                    reward += 6.5
        elif action == 2:
            # Metformin + SGLT2i / GLP-1RA (Vàng cho nhóm CV risk hoặc eGFR 30-60)
            if egfr < 30.0:
                violation = 1.0
                reward -= 32.0
            else:
                p["hba1c"] = float(np.clip(prev_a1c - self.rng.uniform(0.80, 1.35), 5.3, 12.0))
                p["glucose"] = float(np.clip(prev_glu - self.rng.uniform(32, 62), 75.0, 350.0))
                p["bmi"] = float(np.clip(p["bmi"] - self.rng.uniform(0.4, 1.1), 18.5, 45.0))
                p["egfr"] = float(np.clip(egfr + self.rng.uniform(0.5, 2.0), 15.0, 115.0))  # bảo vệ cầu thận
                if cv > 0.5 or egfr < 60.0:
                    reward += 9.0
                elif prev_a1c >= 7.5:
                    reward += 6.5
                else:
                    reward += 0.5  # tốn kém nếu bệnh nhân nhẹ
        elif action == 3:
            # Basal Insulin Titration (rất mạnh khi HbA1c >= 8.8 hoặc Glucose >= 220, nhưng có nguy cơ hạ đường huyết)
            drop_glu = float(self.rng.uniform(50, 95))
            p["glucose"] = float(np.clip(prev_glu - drop_glu, 45.0, 350.0))
            p["hba1c"] = float(np.clip(prev_a1c - self.rng.uniform(1.0, 1.7), 5.4, 12.0))
            p["bmi"] = float(np.clip(p["bmi"] + self.rng.uniform(0.1, 0.5), 18.5, 45.0))
            if p["glucose"] < 70.0:
                hypo_event = 1.0
                p["hypo_history"] = float(np.clip(p["hypo_history"] + 0.5, 0.0, 1.0))
                reward -= 18.0
            elif prev_a1c >= 8.6 or prev_glu >= 220.0:
                reward += 8.5
            else:
                reward -= 4.5  # lạm dụng insulin khi chỉ số nhẹ

        # Thưởng kiểm soát đích cuối bước
        if 80.0 <= p["glucose"] <= 130.0:
            reward += 4.5
        elif 130.0 < p["glucose"] <= 160.0:
            reward += 1.5
        elif p["glucose"] > 220.0:
            reward -= 3.5

        if p["hba1c"] <= 7.0 and p["hba1c"] >= 5.2:
            reward += 5.0
        elif p["hba1c"] < prev_a1c:
            reward += (prev_a1c - p["hba1c"]) * 2.5

        self.step_idx += 1
        done = self.step_idx >= self.max_steps
        info = {
            "safety_violation": violation,
            "hypo_event": hypo_event,
            "hba1c": p["hba1c"],
            "glucose": p["glucose"],
            "at_target": 1.0 if (p["hba1c"] <= 7.0 and 75.0 <= p["glucose"] <= 135.0) else 0.0,
        }
        return self._state(), float(reward), done, self._mask(), info

