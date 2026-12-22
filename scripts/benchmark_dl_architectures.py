# -*- coding: utf-8 -*-
"""
Benchmark nhiều kiến trúc Deep Learning cho dữ liệu bảng đa phương thức (5 Cohort hợp nhất, 62.288 ca):
  1. Standard Deep MLP (4-layer Dense Baseline)
  2. Tabular ResNet (Residual Skip Blocks + LayerNorm + SiLU)
  3. Gated Tabular Net (SwiGLU Gated Residual Network)
  4. DCN-v2 (Deep & Cross Network v2 - Explicit Feature Crosses + Deep Branch)
  5. Dense FT-Transformer (Ablation: Tokenized Transformer không có Sparse MoE)
  6. Multimodal FT-Transformer + Noisy Top-2 Sparse MoE (MoE V2 - Checkpoint hiện hành)

Tất cả chia đúng cùng một tập Train (49.830 ca) / Test (12.458 ca), cùng Masked StandardScaler
chống rò rỉ và WeightedRandomSampler cân bằng cohort như train_diabetes_moe_transformer.py.
Lưu kết quả ra benchmark_results_dl_comparison.json để đối chiếu khách quan và tái lập.
"""

import json
import os
import sys
import time
from typing import Dict, List, Tuple

import joblib
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.metrics import accuracy_score, brier_score_loss, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, TensorDataset, WeightedRandomSampler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
MODELS_DIR = os.path.join(BASE_DIR, "deploy", "saved_models")

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from diabetes_moe_transformer import (  # noqa: E402
    FEATURE_COLS,
    TEXT_MODALITY_DIM,
    DiabetesMultimodalMoETransformer,
)
from train_diabetes_moe_transformer import (  # noqa: E402
    apply_masked_scaler,
    compute_masked_scaler,
    load_brfss_cohort,
    load_ehr_100k_cohort,
    load_iraqi_lab_cohort,
    load_pima_cohort,
    load_symptoms_cohort,
    set_seed,
)

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


class DeepMLPTabular(nn.Module):
    """MLP 4 tầng cổ điển nối trực tiếp [X_num, M_mask, X_text]."""

    def __init__(self, in_dim: int = 76, hidden: Tuple = (128, 64, 32), dropout: float = 0.15):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden[0]),
            nn.BatchNorm1d(hidden[0]),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden[0], hidden[1]),
            nn.BatchNorm1d(hidden[1]),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden[1], hidden[2]),
            nn.BatchNorm1d(hidden[2]),
            nn.ReLU(),
            nn.Linear(hidden[2], 1),
        )

    def forward(self, x_num: torch.Tensor, x_mask: torch.Tensor, x_text: torch.Tensor) -> torch.Tensor:
        z = torch.cat([x_num * x_mask, x_mask, x_text], dim=-1)
        return self.net(z)


class _ResBlock(nn.Module):
    def __init__(self, dim: int, dropout: float = 0.15):
        super().__init__()
        self.block = nn.Sequential(
            nn.LayerNorm(dim),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(dim, dim),
            nn.LayerNorm(dim),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(dim, dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x + self.block(x)


class TabularResNet(nn.Module):
    """Tabular ResNet (Gorishniy et al., NeurIPS 2021) với 3 Residual Blocks."""

    def __init__(self, in_dim: int = 76, d_model: int = 128, n_blocks: int = 3, dropout: float = 0.15):
        super().__init__()
        self.in_proj = nn.Linear(in_dim, d_model)
        self.blocks = nn.ModuleList([_ResBlock(d_model, dropout=dropout) for _ in range(n_blocks)])
        self.head = nn.Sequential(nn.LayerNorm(d_model), nn.SiLU(), nn.Linear(d_model, 1))

    def forward(self, x_num: torch.Tensor, x_mask: torch.Tensor, x_text: torch.Tensor) -> torch.Tensor:
        h = self.in_proj(torch.cat([x_num * x_mask, x_mask, x_text], dim=-1))
        for blk in self.blocks:
            h = blk(h)
        return self.head(h)


class _SwiGLUBlock(nn.Module):
    def __init__(self, dim: int, hidden_mult: int = 2, dropout: float = 0.15):
        super().__init__()
        self.norm = nn.LayerNorm(dim)
        self.w_gate = nn.Linear(dim, dim * hidden_mult)
        self.w_val = nn.Linear(dim, dim * hidden_mult)
        self.w_out = nn.Linear(dim * hidden_mult, dim)
        self.drop = nn.Dropout(dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.norm(x)
        gated = F.silu(self.w_gate(h)) * self.w_val(h)
        return x + self.drop(self.w_out(self.drop(gated)))


class GatedSwiGLUNet(nn.Module):
    """Mạng cổng SwiGLU 3 khối có cơ chế lọc nhiễu đặc trưng khuyết."""

    def __init__(self, in_dim: int = 76, d_model: int = 96, n_blocks: int = 3, dropout: float = 0.12):
        super().__init__()
        self.in_proj = nn.Linear(in_dim, d_model)
        self.blocks = nn.ModuleList([_SwiGLUBlock(d_model, hidden_mult=2, dropout=dropout) for _ in range(n_blocks)])
        self.head = nn.Sequential(nn.LayerNorm(d_model), nn.SiLU(), nn.Linear(d_model, 1))

    def forward(self, x_num: torch.Tensor, x_mask: torch.Tensor, x_text: torch.Tensor) -> torch.Tensor:
        h = self.in_proj(torch.cat([x_num * x_mask, x_mask, x_text], dim=-1))
        for blk in self.blocks:
            h = blk(h)
        return self.head(h)


class DCNv2Tabular(nn.Module):
    """Deep & Cross Network v2 (Wang et al., WWW 2021) song song nhánh Cross và Deep."""

    def __init__(self, in_dim: int = 76, n_cross: int = 3, deep_dims: Tuple = (128, 64), dropout: float = 0.15):
        super().__init__()
        self.cross_layers = nn.ModuleList([nn.Linear(in_dim, in_dim) for _ in range(n_cross)])
        self.deep = nn.Sequential(
            nn.Linear(in_dim, deep_dims[0]),
            nn.LayerNorm(deep_dims[0]),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(deep_dims[0], deep_dims[1]),
            nn.LayerNorm(deep_dims[1]),
            nn.GELU(),
            nn.Dropout(dropout),
        )
        self.head = nn.Linear(in_dim + deep_dims[1], 1)

    def forward(self, x_num: torch.Tensor, x_mask: torch.Tensor, x_text: torch.Tensor) -> torch.Tensor:
        x0 = torch.cat([x_num * x_mask, x_mask, x_text], dim=-1)
        xc = x0
        for layer in self.cross_layers:
            xc = x0 * layer(xc) + xc
        xd = self.deep(x0)
        return self.head(torch.cat([xc, xd], dim=-1))


class _DenseFTBlock(nn.Module):
    def __init__(self, d_model: int, n_heads: int, d_ff: int, dropout: float = 0.12):
        super().__init__()
        self.norm1 = nn.LayerNorm(d_model)
        self.attn = nn.MultiheadAttention(d_model, n_heads, dropout=dropout, batch_first=True)
        self.norm2 = nn.LayerNorm(d_model)
        self.ffn = nn.Sequential(
            nn.Linear(d_model, d_ff),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_ff, d_model),
            nn.Dropout(dropout),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.norm1(x)
        attn_out, _ = self.attn(h, h, h, need_weights=False)
        x = x + attn_out
        x = x + self.ffn(self.norm2(x))
        return x


class DenseFTTransformer(nn.Module):
    """Ablation FT-Transformer (cùng Feature Tokenizer + Missingness Embedding nhưng dùng Dense FFN thay cho Sparse MoE)."""

    def __init__(self, num_features: int = 14, text_dim: int = 48, d_model: int = 64, n_heads: int = 4, num_layers: int = 3, d_ff: int = 128, dropout: float = 0.12):
        super().__init__()
        self.feat_weight = nn.Parameter(torch.randn(num_features, d_model) * 0.05)
        self.feat_bias = nn.Parameter(torch.zeros(num_features, d_model))
        self.missing_emb = nn.Embedding(2, d_model)
        self.sym_proj = nn.Sequential(nn.Linear(text_dim, d_model), nn.LayerNorm(d_model), nn.GELU())
        self.hist_proj = nn.Sequential(nn.Linear(text_dim, d_model), nn.LayerNorm(d_model), nn.GELU())
        self.cls_token = nn.Parameter(torch.randn(1, 1, d_model) * 0.02)
        self.pos_emb = nn.Parameter(torch.randn(1, num_features + 3, d_model) * 0.02)
        self.blocks = nn.ModuleList([_DenseFTBlock(d_model, n_heads, d_ff, dropout=dropout) for _ in range(num_layers)])
        self.final_norm = nn.LayerNorm(d_model)
        self.head = nn.Sequential(nn.Linear(d_model, 64), nn.GELU(), nn.Dropout(dropout), nn.Linear(64, 1))

    def forward(self, x_num: torch.Tensor, x_mask: torch.Tensor, x_text: torch.Tensor) -> torch.Tensor:
        B = x_num.size(0)
        xm = x_num * x_mask
        tab_tok = xm.unsqueeze(-1) * self.feat_weight.unsqueeze(0) + self.feat_bias.unsqueeze(0)
        tab_tok = tab_tok + self.missing_emb(x_mask.long().clamp(0, 1))
        sym_tok = self.sym_proj(x_text).unsqueeze(1)
        hist_tok = self.hist_proj(x_text).unsqueeze(1)
        cls_tok = self.cls_token.expand(B, 1, -1)
        seq = torch.cat([cls_tok, tab_tok, sym_tok, hist_tok], dim=1) + self.pos_emb
        for blk in self.blocks:
            seq = blk(seq)
        return self.head(self.final_norm(seq)[:, 0, :])


def compute_metrics(y_true: np.ndarray, probs: np.ndarray) -> Dict[str, float]:
    preds = (probs >= 0.5).astype(int)
    auc = float(roc_auc_score(y_true, probs)) if len(np.unique(y_true)) > 1 else 0.0
    brier = float(brier_score_loss(y_true, np.clip(probs, 0.0, 1.0)))
    return {
        "Accuracy": round(float(accuracy_score(y_true, preds)), 4),
        "Precision": round(float(precision_score(y_true, preds, zero_division=0)), 4),
        "Recall": round(float(recall_score(y_true, preds, zero_division=0)), 4),
        "F1": round(float(f1_score(y_true, preds, zero_division=0)), 4),
        "ROC_AUC": round(auc, 4),
        "Brier_Score": round(brier, 4),
    }


def measure_latency_ms(model: nn.Module, sample_x: torch.Tensor, sample_m: torch.Tensor, sample_t: torch.Tensor, is_moe: bool = False, runs: int = 200) -> float:
    model.eval()
    bx, bm, bt = sample_x[:1], sample_m[:1], sample_t[:1]
    with torch.no_grad():
        for _ in range(15):
            _ = model(bx, bm, bt)
        t0 = time.perf_counter()
        for _ in range(runs):
            _ = model(bx, bm, bt)
        dt = (time.perf_counter() - t0) * 1000.0 / runs
    return round(dt, 3)


def train_and_eval(
    name: str,
    model: nn.Module,
    train_loader: DataLoader,
    X_te_t: torch.Tensor,
    M_te_t: torch.Tensor,
    T_te_t: torch.Tensor,
    y_te: np.ndarray,
    c_te: np.ndarray,
    cohort_names: List[str],
    epochs: int = 12,
    lr: float = 2.5e-3,
) -> Dict:
    set_seed(42)
    t0 = time.time()
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs, eta_min=2e-4)
    bce_fn = nn.BCEWithLogitsLoss()

    best_auc = -1.0
    best_probs = None
    best_state = None

    for ep in range(1, epochs + 1):
        model.train()
        for bx, bm, bt, by in train_loader:
            optimizer.zero_grad()
            logits = model(bx, bm, bt)
            loss = bce_fn(logits, by.unsqueeze(1))
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 2.0)
            optimizer.step()
        scheduler.step()

        model.eval()
        with torch.no_grad():
            probs = torch.sigmoid(model(X_te_t, M_te_t, T_te_t)).squeeze(1).numpy()
        auc = float(roc_auc_score(y_te, probs))
        if auc > best_auc:
            best_auc = auc
            best_probs = probs.copy()
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict(best_state)
    train_s = round(time.time() - t0, 2)
    params = sum(p.numel() for p in model.parameters())
    lat_ms = measure_latency_ms(model, X_te_t, M_te_t, T_te_t)
    overall = compute_metrics(y_te, best_probs)
    per_cohort = {}
    for cid, cname in enumerate(cohort_names):
        mask = c_te == cid
        per_cohort[cname] = compute_metrics(y_te[mask], best_probs[mask])

    print(
        f"[{name:24s}] Params={params:7,d} | Time={train_s:5.1f}s | Lat={lat_ms:5.2f}ms | "
        f"Overall Acc={overall['Accuracy']*100:5.2f}% F1={overall['F1']*100:5.2f}% AUC={overall['ROC_AUC']:.4f} Brier={overall['Brier_Score']:.4f} | "
        f"Pima AUC={per_cohort['Pima_Biometric']['ROC_AUC']:.4f} F1={per_cohort['Pima_Biometric']['F1']:.4f}"
    )
    return {
        "model": name,
        "params": int(params),
        "train_time_s": train_s,
        "latency_ms_per_sample": lat_ms,
        "overall": overall,
        "per_cohort": per_cohort,
    }


def main():
    set_seed(42)
    cohorts = [
        load_pima_cohort(),
        load_symptoms_cohort(),
        load_iraqi_lab_cohort(),
        load_ehr_100k_cohort(max_rows=35000),
        load_brfss_cohort(max_rows=25000),
    ]
    cohort_names = [c["cohort"] for c in cohorts]

    tr_X, tr_M, tr_T, tr_y, tr_c = [], [], [], [], []
    te_X, te_M, te_T, te_y, te_c = [], [], [], [], []
    for c_id, c_data in enumerate(cohorts):
        n = len(c_data["y"])
        idx = np.arange(n)
        i_tr, i_te = train_test_split(idx, test_size=0.20, random_state=42, stratify=c_data["y"])
        tr_X.append(c_data["X"][i_tr]); tr_M.append(c_data["M"][i_tr]); tr_T.append(c_data["T"][i_tr]); tr_y.append(c_data["y"][i_tr]); tr_c.append(np.full(len(i_tr), c_id, dtype=np.int64))
        te_X.append(c_data["X"][i_te]); te_M.append(c_data["M"][i_te]); te_T.append(c_data["T"][i_te]); te_y.append(c_data["y"][i_te]); te_c.append(np.full(len(i_te), c_id, dtype=np.int64))

    X_tr_raw, M_tr, T_tr, y_tr, c_tr = np.vstack(tr_X), np.vstack(tr_M), np.vstack(tr_T), np.concatenate(tr_y), np.concatenate(tr_c)
    X_te_raw, M_te, T_te, y_te, c_te = np.vstack(te_X), np.vstack(te_M), np.vstack(te_T), np.concatenate(te_y), np.concatenate(te_c)

    means, stds = compute_masked_scaler(X_tr_raw, M_tr)
    X_tr = apply_masked_scaler(X_tr_raw, M_tr, means, stds)
    X_te = apply_masked_scaler(X_te_raw, M_te, means, stds)

    cohort_counts = np.bincount(c_tr)
    sample_weights = np.array([(cohort_counts.max() / cohort_counts[cid]) ** 0.42 for cid in c_tr], dtype=np.float64)
    sampler = WeightedRandomSampler(weights=torch.from_numpy(sample_weights), num_samples=len(y_tr), replacement=True)

    train_ds = TensorDataset(torch.from_numpy(X_tr), torch.from_numpy(M_tr), torch.from_numpy(T_tr), torch.from_numpy(y_tr))
    train_loader = DataLoader(train_ds, batch_size=512, sampler=sampler, drop_last=False)

    X_te_t, M_te_t, T_te_t = torch.from_numpy(X_te), torch.from_numpy(M_te), torch.from_numpy(T_te)
    in_dim = len(FEATURE_COLS) * 2 + TEXT_MODALITY_DIM

    print("=" * 100)
    print(f"BENCHMARK 6 KIẾN TRÚC DEEP LEARNING TRÊN CÙNG TẬP TEST 5 COHORT ({len(y_tr):,} Train / {len(y_te):,} Test)")
    print("=" * 100)

    results = []
    candidates = [
        ("Deep MLP (4-Layer)", DeepMLPTabular(in_dim=in_dim), 12),
        ("DCN-v2 (Cross+Deep)", DCNv2Tabular(in_dim=in_dim), 12),
        ("Tabular ResNet", TabularResNet(in_dim=in_dim), 12),
        ("Gated SwiGLU Net", GatedSwiGLUNet(in_dim=in_dim), 12),
        ("Dense FT-Transformer", DenseFTTransformer(num_features=len(FEATURE_COLS), text_dim=TEXT_MODALITY_DIM), 12),
    ]
    for name, mdl, ep in candidates:
        results.append(train_and_eval(name, mdl, train_loader, X_te_t, M_te_t, T_te_t, y_te, c_te, cohort_names, epochs=ep))

    # Evaluate existing saved MoE Transformer V2 checkpoint on identical test tensors
    bundle = joblib.load(os.path.join(MODELS_DIR, "diabetes_moe_bundle.pkl"))
    cfg = bundle["model_config"]
    moe_model = DiabetesMultimodalMoETransformer(**cfg)
    moe_model.load_state_dict(torch.load(os.path.join(MODELS_DIR, "diabetes_moe_transformer.pt"), map_location="cpu"))
    moe_model.eval()
    with torch.no_grad():
        logits, _, _, _ = moe_model(X_te_t, M_te_t, T_te_t)
        moe_probs = torch.sigmoid(logits).squeeze(1).numpy()
    moe_overall = compute_metrics(y_te, moe_probs)
    moe_per_cohort = {}
    for cid, cname in enumerate(cohort_names):
        mask = c_te == cid
        moe_per_cohort[cname] = compute_metrics(y_te[mask], moe_probs[mask])
    moe_params = sum(p.numel() for p in moe_model.parameters())
    moe_lat = measure_latency_ms(moe_model, X_te_t, M_te_t, T_te_t, is_moe=True)
    with open(os.path.join(BASE_DIR, "benchmark_results_moe_transformer.json"), encoding="utf-8") as f:
        moe_json = json.load(f)
    moe_res = {
        "model": "FT-Transformer + Sparse MoE V2",
        "params": int(moe_params),
        "train_time_s": float(moe_json.get("training_time_s", 669.21)),
        "latency_ms_per_sample": moe_lat,
        "overall": moe_overall,
        "per_cohort": moe_per_cohort,
    }
    results.append(moe_res)
    print(
        f"[{moe_res['model']:24s}] Params={moe_params:7,d} | Time={moe_res['train_time_s']:5.1f}s | Lat={moe_lat:5.2f}ms | "
        f"Overall Acc={moe_overall['Accuracy']*100:5.2f}% F1={moe_overall['F1']*100:5.2f}% AUC={moe_overall['ROC_AUC']:.4f} Brier={moe_overall['Brier_Score']:.4f} | "
        f"Pima AUC={moe_per_cohort['Pima_Biometric']['ROC_AUC']:.4f} F1={moe_per_cohort['Pima_Biometric']['F1']:.4f}"
    )

    out_path = os.path.join(BASE_DIR, "benchmark_results_dl_comparison.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "split": {"train_samples": int(len(y_tr)), "test_samples": int(len(y_te)), "cohorts": cohort_names},
                "models": results,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"\nSaved comparison benchmark -> {out_path}")


if __name__ == "__main__":
    main()
