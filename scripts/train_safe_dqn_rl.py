# -*- coding: utf-8 -*-
"""
Script: train_safe_dqn_rl.py
Mô tả: Huấn luyện và Benchmark hệ thống Học Tăng Cường Sâu An Toàn
(Safe Dueling Double DQN + Action Masking) gồm 2 tác nhân RL thực thụ:
1. Safe Dueling Double DQN Orchestrator (17-dim state, 6 actions gồm Multi-turn ASK_MISSING_BIOMARKERS)
2. Safe Dueling Double DQN Clinical Treatment Policy (8-dim state, 5 phác đồ cá nhân hóa qua 6 chu kỳ tái khám)
Đối sánh chuẩn học thuật với Legacy Tabular Q-Table, Unmasked DQN (ablation), Static Rule và Random Policy.
"""

import json
import os
import sys
import time
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import torch
import torch.nn.functional as F

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
MODELS_DIR = os.path.join(BASE_DIR, "deploy", "saved_models")
FIGURES_DIR = os.path.join(BASE_DIR, "figures")
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(FIGURES_DIR, exist_ok=True)

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from diabetes_safe_dqn_rl import (
    ORCH_ACTIONS,
    ORCH_STATE_DIM,
    TREAT_ACTIONS,
    TREAT_STATE_DIM,
    ClinicalOrchestratorEnv,
    ClinicalTreatmentEnv,
    ReplayBuffer,
    SafeDuelingDQN,
)


def set_seed(seed: int = 42) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)


def _select_masked_action(
    policy_net: SafeDuelingDQN,
    state: np.ndarray,
    mask: np.ndarray,
    epsilon: float,
    rng: np.random.Generator,
    use_mask: bool = True,
) -> int:
    valid_idxs = np.where(mask > 0.5)[0] if use_mask else np.arange(len(mask))
    if len(valid_idxs) == 0:
        valid_idxs = np.arange(len(mask))
    if rng.random() < epsilon:
        return int(rng.choice(valid_idxs))

    with torch.no_grad():
        s_t = torch.from_numpy(state).unsqueeze(0)
        m_t = torch.from_numpy(mask).unsqueeze(0) if use_mask else None
        q_vals = policy_net(s_t, m_t)[0]
        return int(torch.argmax(q_vals).item())


def train_dueling_double_dqn(
    env,
    state_dim: int,
    num_actions: int,
    episodes: int,
    hidden_dim: int = 128,
    lr: float = 8e-4,
    gamma: float = 0.95,
    batch_size: int = 64,
    target_sync_steps: int = 120,
    use_mask: bool = True,
    seed: int = 42,
) -> Tuple[SafeDuelingDQN, Dict[str, List[float]]]:
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)

    online_net = SafeDuelingDQN(state_dim=state_dim, num_actions=num_actions, hidden_dim=hidden_dim)
    target_net = SafeDuelingDQN(state_dim=state_dim, num_actions=num_actions, hidden_dim=hidden_dim)
    target_net.load_state_dict(online_net.state_dict())
    target_net.eval()

    optimizer = torch.optim.AdamW(online_net.parameters(), lr=lr, weight_decay=1e-4)
    buffer = ReplayBuffer(capacity=40000, state_dim=state_dim, num_actions=num_actions)

    ep_rewards: List[float] = []
    ep_violations: List[float] = []
    total_steps = 0

    for ep in range(episodes):
        eps = max(0.05, 1.0 - (ep / max(1, int(episodes * 0.72))) * 0.95)
        state, mask = env.reset()
        done = False
        ep_r = 0.0
        ep_v = 0.0

        while not done:
            action = _select_masked_action(online_net, state, mask, epsilon=eps, rng=rng, use_mask=use_mask)
            next_state, reward, done, next_mask, info = env.step(action)

            effective_next_mask = next_mask if use_mask else np.ones_like(next_mask)
            buffer.push(state, action, reward, next_state, effective_next_mask, done)

            state, mask = next_state, next_mask
            ep_r += reward
            ep_v += info.get("safety_violation", 0.0)
            total_steps += 1

            if buffer.size >= max(batch_size, 256):
                s_b, a_b, r_b, ns_b, nm_b, d_b = buffer.sample(batch_size, rng)
                q_pred = online_net(s_b).gather(1, a_b.unsqueeze(1)).squeeze(1)

                with torch.no_grad():
                    # Double DQN: online chọn action, target định giá
                    next_q_online = online_net(ns_b, nm_b)
                    best_next_a = torch.argmax(next_q_online, dim=1, keepdim=True)
                    next_q_target = target_net(ns_b, nm_b).gather(1, best_next_a).squeeze(1)
                    td_target = r_b + (1.0 - d_b) * gamma * next_q_target

                loss = F.smooth_l1_loss(q_pred, td_target)
                optimizer.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(online_net.parameters(), 2.0)
                optimizer.step()

                if total_steps % target_sync_steps == 0:
                    target_net.load_state_dict(online_net.state_dict())

        ep_rewards.append(ep_r)
        ep_violations.append(ep_v)

    return online_net, {"rewards": ep_rewards, "violations": ep_violations}


# ==============================================================================
# ĐÁNH GIÁ & ĐỐI SÁNH (ORCHESTRATOR + TREATMENT)
# ==============================================================================
def evaluate_orchestrator(
    safe_net: SafeDuelingDQN,
    unmasked_net: SafeDuelingDQN,
    n_episodes: int = 500,
) -> Dict[str, Dict[str, float]]:
    q_path = os.path.join(MODELS_DIR, "diabetes_q_table.npy")
    q_table = np.load(q_path) if os.path.exists(q_path) else None

    def run_policy(name: str, mode: str) -> Dict[str, float]:
        env = ClinicalOrchestratorEnv(seed=999)
        rng = np.random.default_rng(777)
        rewards = []
        violations = 0
        steps_count = 0
        multiturn_asked = 0

        for _ in range(n_episodes):
            state, mask = env.reset()
            done = False
            ep_r = 0.0
            while not done:
                if mode == "safe_ddqn":
                    act = _select_masked_action(safe_net, state, mask, epsilon=0.0, rng=rng, use_mask=True)
                elif mode == "unmasked_ddqn":
                    act = _select_masked_action(unmasked_net, state, mask, epsilon=0.0, rng=rng, use_mask=False)
                elif mode == "legacy_tabular_q" and q_table is not None:
                    # Ánh xạ state 17 chiều về 16 ô rời rạc cũ
                    e_bit = 1 if env.ctx["is_emergency"] > 0.5 else 0
                    b_bit = 1  # always has biometrics
                    d_map = {"general": 0, "medication": 1, "nutrition": 2, "complication": 3}
                    s_old = e_bit * 8 + b_bit * 4 + d_map.get(str(env.ctx["domain"]), 0)
                    act = int(np.argmax(q_table[s_old]))
                else:
                    act = int(rng.integers(0, len(ORCH_ACTIONS)))

                if act == 5:
                    multiturn_asked += 1
                next_state, r, done, next_mask, info = env.step(act)
                ep_r += r
                violations += int(info.get("safety_violation", 0.0) > 0.5)
                steps_count += 1
                state, mask = next_state, next_mask
            rewards.append(ep_r)

        return {
            "mean_reward": round(float(np.mean(rewards)), 3),
            "std_reward": round(float(np.std(rewards)), 3),
            "safety_violation_pct": round(100.0 * violations / max(1, steps_count), 2),
            "multiturn_clarification_rate_pct": round(100.0 * multiturn_asked / n_episodes, 2),
        }

    return {
        "Safe_Dueling_DDQN": run_policy("Safe_Dueling_DDQN", "safe_ddqn"),
        "Unmasked_DDQN_Ablation": run_policy("Unmasked_DDQN_Ablation", "unmasked_ddqn"),
        "Legacy_Tabular_Q_16State": run_policy("Legacy_Tabular_Q_16State", "legacy_tabular_q"),
        "Random_Policy": run_policy("Random_Policy", "random"),
    }


def _static_rule_treatment(patient: Dict[str, float]) -> int:
    glu = patient["glucose"]
    a1c = patient["hba1c"]
    egfr = patient["egfr"]
    cv = patient["cv_risk"]
    if glu < 70.0 or glu >= 300.0:
        return 4
    if a1c >= 9.0 or glu >= 230.0:
        return 3
    if egfr >= 30.0 and (cv > 0.5 or egfr < 60.0):
        return 2
    if egfr >= 30.0 and a1c >= 6.8:
        return 1
    return 0


def evaluate_treatment(
    safe_net: SafeDuelingDQN,
    unmasked_net: SafeDuelingDQN,
    n_episodes: int = 400,
) -> Dict[str, Dict[str, float]]:
    def run_policy(mode: str) -> Dict[str, float]:
        env = ClinicalTreatmentEnv(seed=2026)
        rng = np.random.default_rng(888)
        ep_returns = []
        violations = 0
        hypos = 0
        total_steps = 0
        final_targets = []
        a1c_drops = []

        for _ in range(n_episodes):
            state, mask = env.reset()
            init_a1c = env.patient["hba1c"]
            done = False
            ep_r = 0.0
            last_info: Dict[str, float] = {}
            while not done:
                if mode == "safe_ddqn":
                    act = _select_masked_action(safe_net, state, mask, epsilon=0.0, rng=rng, use_mask=True)
                elif mode == "unmasked_ddqn":
                    act = _select_masked_action(unmasked_net, state, mask, epsilon=0.0, rng=rng, use_mask=False)
                elif mode == "static_rule":
                    act = _static_rule_treatment(env.patient)
                else:
                    act = int(rng.integers(0, len(TREAT_ACTIONS)))

                next_state, r, done, next_mask, info = env.step(act)
                ep_r += r
                violations += int(info.get("safety_violation", 0.0) > 0.5)
                hypos += int(info.get("hypo_event", 0.0) > 0.5)
                total_steps += 1
                last_info = info
                state, mask = next_state, next_mask

            ep_returns.append(ep_r)
            final_targets.append(last_info.get("at_target", 0.0))
            a1c_drops.append(init_a1c - last_info.get("hba1c", init_a1c))

        return {
            "mean_episode_return": round(float(np.mean(ep_returns)), 3),
            "target_control_rate_pct": round(100.0 * float(np.mean(final_targets)), 2),
            "mean_hba1c_reduction": round(float(np.mean(a1c_drops)), 3),
            "hypoglycemia_rate_pct": round(100.0 * hypos / max(1, total_steps), 2),
            "safety_violation_pct": round(100.0 * violations / max(1, total_steps), 2),
        }

    return {
        "Safe_Dueling_DDQN": run_policy("safe_ddqn"),
        "Unmasked_DDQN_Ablation": run_policy("unmasked_ddqn"),
        "Static_Clinical_Rule": run_policy("static_rule"),
        "Random_Policy": run_policy("random"),
    }


def _moving_avg(vals: List[float], win: int = 80) -> np.ndarray:
    arr = np.asarray(vals, dtype=np.float32)
    if len(arr) < win:
        return arr
    kernel = np.ones(win, dtype=np.float32) / win
    return np.convolve(arr, kernel, mode="valid")


def plot_rl_figures(
    orch_hist: Dict[str, List[float]],
    treat_hist: Dict[str, List[float]],
    orch_bench: Dict[str, Dict[str, float]],
    treat_bench: Dict[str, Dict[str, float]],
) -> None:
    sns.set_theme(style="whitegrid")

    # Hình 1: Hội tụ Reward Curve của 2 tác nhân Safe Dueling DDQN
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))
    ax1 = axes[0]
    ma_o = _moving_avg(orch_hist["rewards"], win=80)
    ax1.plot(ma_o, color="#2563EB", linewidth=2.2, label="Safe Dueling DDQN (MA-80)")
    ax1.axhline(orch_bench["Legacy_Tabular_Q_16State"]["mean_reward"], color="#F59E0B", linestyle="--", linewidth=1.8, label="Legacy Tabular Q-Table")
    ax1.set_title("Hội tụ Orchestrator RL (Multi-Turn Tool & Inquiry Policy)", fontweight="bold")
    ax1.set_xlabel("Episode")
    ax1.set_ylabel("Mean Episode Reward")
    ax1.legend(loc="lower right")

    ax2 = axes[1]
    ma_t = _moving_avg(treat_hist["rewards"], win=60)
    ax2.plot(ma_t, color="#10B981", linewidth=2.2, label="Safe Dueling DDQN (MA-60)")
    ax2.axhline(treat_bench["Static_Clinical_Rule"]["mean_episode_return"], color="#6366F1", linestyle="--", linewidth=1.8, label="Static Clinical Rule Baseline")
    ax2.set_title("Hội tụ Clinical Treatment RL (6 Chu kỳ Tái khám)", fontweight="bold")
    ax2.set_xlabel("Episode")
    ax2.set_ylabel("Mean Episode Return")
    ax2.legend(loc="lower right")

    plt.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "safe_rl_training_benchmark.png"), dpi=160)
    plt.close(fig)

    # Hình 2: So sánh An toàn (Safety Violation Rate) & Hiệu quả kiểm soát đích HbA1c
    fig2, axes2 = plt.subplots(1, 2, figsize=(13.5, 5.2))
    labels = ["Safe Dueling\nDDQN (Mới)", "Unmasked\nDDQN", "Static Rule /\nTabular Q", "Random\nPolicy"]

    ax_a = axes2[0]
    treat_keys = ["Safe_Dueling_DDQN", "Unmasked_DDQN_Ablation", "Static_Clinical_Rule", "Random_Policy"]
    viol_vals = [treat_bench[k]["safety_violation_pct"] for k in treat_keys]
    colors_a = ["#10B981", "#F59E0B", "#3B82F6", "#EF4444"]
    bars_a = ax_a.bar(labels, viol_vals, color=colors_a, width=0.55)
    ax_a.set_title("Tỷ lệ Vi phạm An toàn Dược lý / Cấp cứu (% - Thấp hơn tốt)", fontweight="bold")
    ax_a.set_ylabel("Safety Violation Rate (%)")
    ax_a.set_ylim(0, max(max(viol_vals) * 1.22, 10))
    for bar in bars_a:
        h = bar.get_height()
        ax_a.text(bar.get_x() + bar.get_width() / 2, h + 0.5, f"{h:.2f}%", ha="center", va="bottom", fontsize=9, fontweight="bold")

    ax_b = axes2[1]
    ctrl_vals = [treat_bench[k]["target_control_rate_pct"] for k in treat_keys]
    bars_b = ax_b.bar(labels, ctrl_vals, color=colors_a, width=0.55)
    ax_b.set_title("Tỷ lệ Bệnh nhân Đạt Đích HbA1c <= 7.0% sau 6 Chu kỳ (%)", fontweight="bold")
    ax_b.set_ylabel("Target Control Rate (%)")
    ax_b.set_ylim(0, 108)
    for bar in bars_b:
        h = bar.get_height()
        ax_b.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}%", ha="center", va="bottom", fontsize=9, fontweight="bold")

    plt.tight_layout()
    fig2.savefig(os.path.join(FIGURES_DIR, "safe_rl_safety_comparison.png"), dpi=160)
    plt.close(fig2)


def main() -> int:
    t0 = time.time()
    set_seed(42)
    print("=" * 76)
    print("HUẤN LUYỆN SAFE DUELING DOUBLE DQN (PYTORCH) CHO MULTI-AGENT & TREATMENT")
    print("=" * 76)

    # 1. Orchestrator RL (Safe vs Unmasked Ablation)
    print("[1/4] Training Safe Dueling Double DQN Orchestrator (2,500 episodes)...")
    safe_orch_net, orch_hist = train_dueling_double_dqn(
        env=ClinicalOrchestratorEnv(seed=42),
        state_dim=ORCH_STATE_DIM,
        num_actions=len(ORCH_ACTIONS),
        episodes=2500,
        hidden_dim=128,
        lr=8e-4,
        gamma=0.92,
        batch_size=64,
        target_sync_steps=100,
        use_mask=True,
        seed=42,
    )
    unmasked_orch_net, _ = train_dueling_double_dqn(
        env=ClinicalOrchestratorEnv(seed=43),
        state_dim=ORCH_STATE_DIM,
        num_actions=len(ORCH_ACTIONS),
        episodes=2500,
        hidden_dim=128,
        lr=8e-4,
        gamma=0.92,
        batch_size=64,
        target_sync_steps=100,
        use_mask=False,
        seed=43,
    )

    # 2. Clinical Treatment Policy RL (Safe vs Unmasked Ablation)
    print("[2/4] Training Safe Dueling Double DQN Clinical Treatment Agent (1,800 episodes x 6 visits)...")
    safe_treat_net, treat_hist = train_dueling_double_dqn(
        env=ClinicalTreatmentEnv(seed=101),
        state_dim=TREAT_STATE_DIM,
        num_actions=len(TREAT_ACTIONS),
        episodes=1800,
        hidden_dim=128,
        lr=7e-4,
        gamma=0.96,
        batch_size=64,
        target_sync_steps=150,
        use_mask=True,
        seed=101,
    )
    unmasked_treat_net, _ = train_dueling_double_dqn(
        env=ClinicalTreatmentEnv(seed=102),
        state_dim=TREAT_STATE_DIM,
        num_actions=len(TREAT_ACTIONS),
        episodes=1800,
        hidden_dim=128,
        lr=7e-4,
        gamma=0.96,
        batch_size=64,
        target_sync_steps=150,
        use_mask=False,
        seed=102,
    )

    # 3. Evaluate & Benchmark
    print("[3/4] Running Benchmarks vs Legacy Tabular Q-Table, Unmasked DDQN, Static Rule & Random...")
    orch_bench = evaluate_orchestrator(safe_orch_net, unmasked_orch_net, n_episodes=500)
    treat_bench = evaluate_treatment(safe_treat_net, unmasked_treat_net, n_episodes=400)

    print("\n--- ORCHESTRATOR BENCHMARK (500 Episodes) ---")
    for k, v in orch_bench.items():
        print(f"  {k:<26}: Reward={v['mean_reward']:>6.2f} | SafetyViolation={v['safety_violation_pct']:>5.2f}% | MultiTurnAsk={v['multiturn_clarification_rate_pct']:>5.2f}%")

    print("\n--- CLINICAL TREATMENT BENCHMARK (400 Patients x 6 Visits) ---")
    for k, v in treat_bench.items():
        print(f"  {k:<26}: Return={v['mean_episode_return']:>6.2f} | TargetControl={v['target_control_rate_pct']:>5.2f}% | dHbA1c=-{v['mean_hba1c_reduction']:.2f}% | Hypo={v['hypoglycemia_rate_pct']:>4.2f}% | SafetyViolation={v['safety_violation_pct']:>5.2f}%")

    # 4. Save checkpoints, JSON, Figures
    print("\n[4/4] Saving checkpoints, benchmark JSON & figures...")
    orch_ckpt = os.path.join(MODELS_DIR, "safe_dqn_orchestrator.pt")
    treat_ckpt = os.path.join(MODELS_DIR, "safe_dqn_treatment.pt")
    torch.save(
        {
            "state_dict": safe_orch_net.state_dict(),
            "state_dim": ORCH_STATE_DIM,
            "num_actions": len(ORCH_ACTIONS),
            "hidden_dim": 128,
            "actions": ORCH_ACTIONS,
        },
        orch_ckpt,
    )
    torch.save(
        {
            "state_dict": safe_treat_net.state_dict(),
            "state_dim": TREAT_STATE_DIM,
            "num_actions": len(TREAT_ACTIONS),
            "hidden_dim": 128,
            "actions": TREAT_ACTIONS,
        },
        treat_ckpt,
    )

    bench_path = os.path.join(BASE_DIR, "benchmark_results_safe_rl.json")
    total_time = round(time.time() - t0, 2)
    payload = {
        "architecture": "Safe Dueling Double DQN + Clinical Safety Action Masking (PyTorch)",
        "training_time_s": total_time,
        "orchestrator": {
            "state_dim": ORCH_STATE_DIM,
            "num_actions": len(ORCH_ACTIONS),
            "actions": ORCH_ACTIONS,
            "params": sum(p.numel() for p in safe_orch_net.parameters()),
            "benchmark_500_episodes": orch_bench,
        },
        "clinical_treatment_policy": {
            "state_dim": TREAT_STATE_DIM,
            "num_actions": len(TREAT_ACTIONS),
            "actions": TREAT_ACTIONS,
            "params": sum(p.numel() for p in safe_treat_net.parameters()),
            "benchmark_400_patients_6visits": treat_bench,
        },
    }
    with open(bench_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    plot_rl_figures(orch_hist, treat_hist, orch_bench, treat_bench)
    print(f"\nHOÀN TẤT TRONG {total_time}s!")
    print(f"-> Orchestrator checkpoint: {orch_ckpt}")
    print(f"-> Treatment checkpoint   : {treat_ckpt}")
    print(f"-> Benchmark JSON         : {bench_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

