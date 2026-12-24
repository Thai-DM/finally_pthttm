# -*- coding: utf-8 -*-
"""
Module: diabetes_rl_agent.py
Mục đích: Khối Cơ chế Điều khiển Học Tăng Cường Sâu An Toàn (Safe Deep RL Agent)
Hỗ trợ 2 chế độ:
1. Safe Dueling Double DQN (PyTorch) + Safety Action Masking (mặc định khi có checkpoint):
   - Orchestrator Policy (17-dim continuous clinical state + MoE Router Gates -> 6 actions gồm Multi-turn ASK_MISSING_BIOMARKERS)
   - Clinical Treatment Policy (8-dim state -> 5 chiến lược phác đồ cá nhân hóa, tự động chặn chống chỉ định eGFR < 30)
   - Hỗ trợ Online Feedback Update (cập nhật trọng số mạng từ phản hồi người dùng).
2. Legacy Tabular Q-Learning (16 states x 5 actions, `diabetes_q_table.npy`): giữ tương thích ngược.
"""

import json
import os
import sys
from typing import Any, Dict, List, Optional

import numpy as np
import torch
import torch.nn.functional as F

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
MODELS_DIR = os.path.join(BASE_DIR, "deploy", "saved_models")
os.makedirs(MODELS_DIR, exist_ok=True)
Q_TABLE_PATH = os.path.join(MODELS_DIR, "diabetes_q_table.npy")
ORCH_CKPT_PATH = os.path.join(MODELS_DIR, "safe_dqn_orchestrator.pt")
TREAT_CKPT_PATH = os.path.join(MODELS_DIR, "safe_dqn_treatment.pt")

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

try:
    from diabetes_safe_dqn_rl import (
        ORCH_ACTIONS,
        ORCH_STATE_DIM,
        TREAT_ACTION_VI_DESC,
        TREAT_ACTIONS,
        TREAT_STATE_DIM,
        SafeDuelingDQN,
        build_orchestrator_state,
        build_treatment_state,
        compute_orchestrator_action_mask,
        compute_treatment_action_mask,
    )
    HAS_DEEP_RL = True
except ImportError:
    HAS_DEEP_RL = False
    ORCH_ACTIONS = [
        "TRIGGER_EMERGENCY_GUARDRAIL",
        "CALL_DEEP_LEARNING_DIAGNOSIS",
        "QUERY_NEO4J_GRAPHRAG",
        "GENERATE_LIFESTYLE_PLAN",
        "ORCHESTRATE_HYBRID_RESPONSE",
    ]
    TREAT_ACTIONS = []
    TREAT_ACTION_VI_DESC = {}

# Danh mục Hành động tương thích ngược
ACTIONS = [
    "TRIGGER_EMERGENCY_GUARDRAIL",
    "CALL_DEEP_LEARNING_DIAGNOSIS",
    "QUERY_NEO4J_GRAPHRAG",
    "GENERATE_LIFESTYLE_PLAN",
    "ORCHESTRATE_HYBRID_RESPONSE",
]


class DiabetesRLAgent:
    # Chức năng: Khởi tạo Safe Deep RL Agent, nạp checkpoint Orchestrator/Treatment DDQN và Q-table dự phòng
    def __init__(self, alpha: float = 0.15, gamma: float = 0.90, epsilon: float = 0.10):
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.actions = ACTIONS
        self.num_actions = len(ACTIONS)
        self.num_states = 16

        # 1. Nạp Legacy Tabular Q-Table (tương thích ngược)
        if os.path.exists(Q_TABLE_PATH):
            try:
                self.q_table = np.load(Q_TABLE_PATH)
            except Exception:
                self.q_table = np.zeros((self.num_states, self.num_actions))
        else:
            self.q_table = np.zeros((self.num_states, self.num_actions))
            self._warm_up_training()

        # 2. Nạp Safe Dueling Double DQN (PyTorch) Orchestrator & Treatment Policy
        self.use_deep_rl = False
        self.orch_net: Optional[Any] = None
        self.treat_net: Optional[Any] = None
        self.online_optimizer: Optional[torch.optim.Optimizer] = None
        self._last_transition: Optional[Dict[str, Any]] = None

        if HAS_DEEP_RL and os.path.exists(ORCH_CKPT_PATH):
            try:
                ckpt = torch.load(ORCH_CKPT_PATH, map_location=torch.device("cpu"), weights_only=True)
                self.orch_net = SafeDuelingDQN(
                    state_dim=int(ckpt.get("state_dim", ORCH_STATE_DIM)),
                    num_actions=int(ckpt.get("num_actions", len(ORCH_ACTIONS))),
                    hidden_dim=int(ckpt.get("hidden_dim", 128)),
                )
                self.orch_net.load_state_dict(ckpt["state_dict"])
                self.orch_net.eval()
                self.online_optimizer = torch.optim.AdamW(self.orch_net.parameters(), lr=3e-4)
                self.use_deep_rl = True
            except Exception as exc:
                print(f"[DiabetesRLAgent] Warning: không thể nạp Orchestrator DDQN ({exc})")
                self.use_deep_rl = False

        if HAS_DEEP_RL and os.path.exists(TREAT_CKPT_PATH):
            try:
                tckpt = torch.load(TREAT_CKPT_PATH, map_location=torch.device("cpu"), weights_only=True)
                self.treat_net = SafeDuelingDQN(
                    state_dim=int(tckpt.get("state_dim", TREAT_STATE_DIM)),
                    num_actions=int(tckpt.get("num_actions", len(TREAT_ACTIONS))),
                    hidden_dim=int(tckpt.get("hidden_dim", 128)),
                )
                self.treat_net.load_state_dict(tckpt["state_dict"])
                self.treat_net.eval()
            except Exception as exc:
                print(f"[DiabetesRLAgent] Warning: không thể nạp Treatment DDQN ({exc})")

    # --------------------------------------------------------------------------
    # API MỚI: SAFE DUELING DOUBLE DQN (PYTORCH) + MULTI-TURN + TREATMENT POLICY
    # --------------------------------------------------------------------------
    # Chức năng: Điều phối hành động đa tác tử bằng Safe Dueling Double DQN (kèm Safety Action Masking)
    def select_orchestrator_action(
        self,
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
    ) -> Dict[str, Any]:
        """Điều phối đa tác tử bằng Safe Dueling Double DQN (có Safety Action Masking)."""
        if not (HAS_DEEP_RL and self.use_deep_rl and self.orch_net is not None):
            s_idx = self.encode_state(is_emergency=is_emergency, has_biometrics=True, domain=domain)
            act = self.select_action(s_idx)
            expl = self.explain_decision(s_idx, act)
            expl["policy_engine"] = "Legacy Tabular Q-Learning (16 States)"
            expl["safety_masked_actions"] = []
            return expl

        state_np = build_orchestrator_state(
            is_emergency=is_emergency,
            moe_prob=moe_prob,
            complication_score=complication_score,
            router_gates=router_gates,
            glucose=glucose,
            hba1c=hba1c,
            bmi=bmi,
            egfr=egfr,
            has_medication=has_medication,
            missing_labs_ratio=missing_labs_ratio,
            domain=domain,
        )
        mask_np = compute_orchestrator_action_mask(
            is_emergency=is_emergency,
            missing_labs_ratio=missing_labs_ratio,
        )

        s_t = torch.from_numpy(state_np).unsqueeze(0)
        m_t = torch.from_numpy(mask_np).unsqueeze(0)

        with torch.no_grad():
            raw_q = self.orch_net(s_t, action_mask=None)[0].numpy()
            masked_q = self.orch_net(s_t, action_mask=m_t)[0]
            chosen_idx = int(torch.argmax(masked_q).item())

            valid_idx = np.where(mask_np > 0.5)[0]
            valid_q = raw_q[valid_idx]
            exp_q = np.exp(valid_q - np.max(valid_q))
            probs = exp_q / np.sum(exp_q)
            chosen_pos = int(np.where(valid_idx == chosen_idx)[0][0])
            confidence = float(probs[chosen_pos])

        self._last_transition = {
            "state": state_np,
            "mask": mask_np,
            "action": chosen_idx,
        }

        masked_out = [ORCH_ACTIONS[i] for i in range(len(ORCH_ACTIONS)) if mask_np[i] < 0.5]
        return {
            "policy_engine": "Safe Dueling Double DQN (PyTorch, 17-Dim State)",
            "chosen_action_index": chosen_idx,
            "chosen_action_name": ORCH_ACTIONS[chosen_idx],
            "q_values_for_actions": {
                ORCH_ACTIONS[i]: (round(float(raw_q[i]), 3) if mask_np[i] > 0.5 else None)
                for i in range(len(ORCH_ACTIONS))
            },
            "safety_masked_actions": masked_out,
            "policy_confidence": round(confidence, 3),
            "should_ask_missing_labs": chosen_idx == 5,
        }

    # Chức năng: Đề xuất chiến lược phác đồ điều trị cá nhân hóa từ Treatment Safe Dueling DDQN
    def recommend_treatment_policy(
        self,
        glucose: float,
        hba1c: float,
        bmi: float,
        egfr: float,
        age: float,
        cv_risk: float = 0.0,
        hypo_history: float = 0.0,
        has_dka_history: bool = False,
    ) -> Optional[Dict[str, Any]]:
        """Đề xuất chiến lược điều trị cá nhân hóa từ Treatment Safe Dueling DDQN."""
        if not (HAS_DEEP_RL and self.treat_net is not None):
            return None

        eff_a1c = hba1c if hba1c > 0 else float(np.clip((glucose + 46.7) / 28.7, 5.0, 12.0))
        state_np = build_treatment_state(
            glucose=glucose,
            hba1c=eff_a1c,
            bmi=bmi,
            egfr=egfr,
            age=age,
            cv_risk=cv_risk,
            hypo_history=hypo_history,
            step_idx=0,
            max_steps=6,
        )
        mask_np = compute_treatment_action_mask(
            glucose=glucose,
            hba1c=eff_a1c,
            egfr=egfr,
            has_dka_history=has_dka_history,
        )
        s_t = torch.from_numpy(state_np).unsqueeze(0)
        m_t = torch.from_numpy(mask_np).unsqueeze(0)

        with torch.no_grad():
            raw_q = self.treat_net(s_t, action_mask=None)[0].numpy()
            masked_q = self.treat_net(s_t, action_mask=m_t)[0]
            chosen_idx = int(torch.argmax(masked_q).item())

        act_name = TREAT_ACTIONS[chosen_idx]
        blocked = [TREAT_ACTIONS[i] for i in range(len(TREAT_ACTIONS)) if mask_np[i] < 0.5]
        return {
            "policy_engine": "Clinical Treatment Safe Dueling DDQN",
            "recommended_action": act_name,
            "recommended_description_vi": TREAT_ACTION_VI_DESC.get(act_name, act_name),
            "blocked_unsafe_actions": blocked,
            "q_values": {
                TREAT_ACTIONS[i]: (round(float(raw_q[i]), 3) if mask_np[i] > 0.5 else "MASKED_UNSAFE")
                for i in range(len(TREAT_ACTIONS))
            },
        }

    # Chức năng: Cập nhật Online TD Learning trên mạng PyTorch khi người dùng đánh giá phản hồi
    def record_online_feedback(self, reward_feedback: float) -> Optional[float]:
        """Cập nhật Online TD Learning trên PyTorch network khi người dùng đánh giá (👍/👎)."""
        if not (self.use_deep_rl and self.orch_net is not None and self.online_optimizer is not None and self._last_transition):
            return None

        t = self._last_transition
        s_t = torch.from_numpy(t["state"]).unsqueeze(0)
        a_t = torch.tensor([t["action"]], dtype=torch.long)
        target = torch.tensor([float(reward_feedback)], dtype=torch.float32)

        self.orch_net.train()
        q_pred = self.orch_net(s_t).gather(1, a_t.unsqueeze(1)).squeeze(1)
        loss = F.smooth_l1_loss(q_pred, target)
        self.online_optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.orch_net.parameters(), 1.0)
        self.online_optimizer.step()
        self.orch_net.eval()
        return round(float(loss.item()), 5)

    # --------------------------------------------------------------------------
    # API TƯƠNG THÍCH NGƯỢC (LEGACY TABULAR Q-LEARNING)
    # --------------------------------------------------------------------------
    # Chức năng: Mã hóa trạng thái rời rạc 16 chiều cho mô hình Tabular Q-Learning tương thích ngược
    def encode_state(self, is_emergency: bool, has_biometrics: bool, domain: str) -> int:
        e_bit = 1 if is_emergency else 0
        b_bit = 1 if has_biometrics else 0
        domain_map = {"general": 0, "medication": 1, "nutrition": 2, "complication": 3}
        d_code = domain_map.get(domain.lower(), 0)
        state_idx = (e_bit * 8) + (b_bit * 4) + d_code
        return min(max(0, state_idx), self.num_states - 1)

    # Chức năng: Chọn hành động theo chiến lược epsilon-greedy trên Q-table tương thích ngược
    def select_action(self, state_idx: int, force_greedy: bool = True) -> int:
        if not force_greedy and np.random.uniform(0, 1) < self.epsilon:
            return int(np.random.randint(0, self.num_actions))
        return int(np.argmax(self.q_table[state_idx]))

    # Chức năng: Tính phần thưởng lâm sàng cho cặp (state, action) trong Tabular Q-Learning
    def calculate_reward(self, state_idx: int, action_idx: int, user_feedback_score: float = 1.0) -> float:
        is_emergency = state_idx >= 8
        has_biometrics = (state_idx % 8) >= 4
        d_code = state_idx % 4
        reward = 0.0
        if is_emergency:
            reward += 20.0 if action_idx == 0 else -35.0
        if has_biometrics:
            if action_idx == 1:
                reward += 10.0
            elif action_idx == 4:
                reward += 8.0
        if d_code in [1, 3]:
            if action_idx == 2:
                reward += 10.0
            elif action_idx == 4:
                reward += 7.0
        elif d_code == 2:
            if action_idx == 3:
                reward += 10.0
            elif action_idx == 4:
                reward += 7.0
        reward += (user_feedback_score - 0.5) * 6.0
        return float(reward)

    # Chức năng: Cập nhật giá trị Q(s, a) theo phương trình Bellman cho Tabular Q-Learning
    def update_policy(self, state_idx: int, action_idx: int, reward: float, next_state_idx: int):
        best_next_q = np.max(self.q_table[next_state_idx])
        old_val = self.q_table[state_idx, action_idx]
        self.q_table[state_idx, action_idx] = old_val + self.alpha * (reward + self.gamma * best_next_q - old_val)

    # Chức năng: Lưu ma trận Q-table ra tệp .npy trên đĩa
    def save_q_table(self):
        np.save(Q_TABLE_PATH, self.q_table)

    # Chức năng: Huấn luyện khởi động (warm-up) bảng Q-table trên kịch bản lâm sàng tổng hợp
    def _warm_up_training(self, episodes: int = 2500):
        for _ in range(episodes):
            s = np.random.randint(0, self.num_states)
            a = self.select_action(s, force_greedy=False)
            r = self.calculate_reward(s, a, user_feedback_score=1.0)
            next_s = np.random.randint(0, self.num_states)
            self.update_policy(s, a, r, next_s)
        self.save_q_table()

    # Chức năng: Trả về thông tin giải thích quyết định chọn hành động từ bảng Q-table
    def explain_decision(self, state_idx: int, chosen_action: int) -> dict:
        q_vals = self.q_table[state_idx].tolist()
        exp_q = np.exp(q_vals - np.max(q_vals))
        return {
            "state_index": state_idx,
            "chosen_action_index": chosen_action,
            "chosen_action_name": self.actions[chosen_action],
            "q_values_for_actions": {
                self.actions[i]: round(q_vals[i], 3) for i in range(self.num_actions)
            },
            "policy_confidence": round(float(exp_q[chosen_action] / np.sum(exp_q)), 3),
        }


if __name__ == "__main__":
    agent = DiabetesRLAgent()
    expl = agent.select_orchestrator_action(
        is_emergency=False,
        moe_prob=0.88,
        complication_score=74.0,
        router_gates=[0.35, 0.15, 0.40, 0.10],
        glucose=185.0,
        hba1c=8.1,
        bmi=29.0,
        egfr=25.0,
        has_medication=True,
        missing_labs_ratio=0.0,
        domain="medication",
    )
    print("Orchestrator Deep RL Decision:")
    print(json.dumps(expl, ensure_ascii=False, indent=2))
    treat = agent.recommend_treatment_policy(glucose=185.0, hba1c=8.1, bmi=29.0, egfr=25.0, age=64, cv_risk=1.0)
    print("Clinical Treatment Policy (eGFR=25 < 30 -> Metformin masked!):")
    print(json.dumps(treat, ensure_ascii=False, indent=2))
