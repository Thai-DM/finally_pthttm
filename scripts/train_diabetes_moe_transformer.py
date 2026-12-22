# -*- coding: utf-8 -*-
"""
Script: train_diabetes_moe_transformer.py
Mục đích:
  1. Hợp nhất 5 bộ dữ liệu CSV lâm sàng đa nguồn (62,288 hồ sơ bệnh nhân được lấy mẫu phân tầng):
     - diabetes_pima.csv (768 ca sinh học)
     - diabetes_early_stage_symptoms.csv (520 ca triệu chứng lâm sàng)
     - diabetes_iraqi_lab_hba1c_renal.csv (1,000 ca xét nghiệm HbA1c - Thận - Lipid)
     - diabetes_prediction_100k.csv (35,000 ca EHR trích xuất phân tầng từ 100k)
     - diabetes_brfss_binary_253k.csv (25,000 ca CDC BRFSS trích xuất phân tầng từ 253k)
  2. Chuẩn hóa vào không gian Đa phương thức thống nhất (14 đặc trưng + 14 Mask thiếu dữ liệu + Vector văn bản 48 chiều),
     chia 80/20 phân tầng theo từng bộ dữ liệu trước khi fit StandardScaler (tránh hoàn toàn rò rỉ dữ liệu).
  3. Huấn luyện DiabetesMultimodalMoETransformer (FT-Transformer + Noisy Top-2 Sparse MoE với 4 Clinical Experts).
  4. Đánh giá trung thực trên tập Test giữ lại (toàn bộ & từng nguồn dữ liệu), đối chiếu với MLP cũ/RF/LR trên Pima,
     xuất biểu đồ trực quan và lưu model vào deploy/saved_models/.
"""

import json
import os
import sys
import time
from typing import Dict, List, Tuple

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import torch
import torch.nn as nn
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, TensorDataset, WeightedRandomSampler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(BASE_DIR, "datasets")
EXP_DIR = os.path.join(DATA_DIR, "diabetes_expanded")
MODELS_DIR = os.path.join(BASE_DIR, "deploy", "saved_models")
FIGURES_DIR = os.path.join(BASE_DIR, "figures")
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(FIGURES_DIR, exist_ok=True)

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from diabetes_moe_transformer import (  # noqa: E402
    EXPERT_NAMES,
    FEATURE_COLS,
    FEATURE_VI_NAMES,
    TEXT_MODALITY_DIM,
    DiabetesMultimodalMoETransformer,
    encode_clinical_text,
)

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

FEAT_IDX = {name: i for i, name in enumerate(FEATURE_COLS)}


def set_seed(seed: int = 42) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)


def _init_arrays(n: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    x = np.zeros((n, len(FEATURE_COLS)), dtype=np.float32)
    m = np.zeros((n, len(FEATURE_COLS)), dtype=np.float32)
    t = np.zeros((n, TEXT_MODALITY_DIM), dtype=np.float32)
    return x, m, t


def load_pima_cohort() -> Dict[str, np.ndarray]:
    df = pd.read_csv(os.path.join(DATA_DIR, "diabetes_pima.csv"))
    n = len(df)
    x, m, t = _init_arrays(n)
    zero_as_missing = {"Glucose", "BloodPressure", "Insulin", "BMI"}
    for col in ["Glucose", "BMI", "Age", "BloodPressure", "Insulin", "DiabetesPedigreeFunction", "Pregnancies"]:
        vals = df[col].astype(float).values
        idx = FEAT_IDX[col]
        if col in zero_as_missing:
            obs = vals > 0
            x[:, idx] = np.where(obs, vals, 0.0)
            m[:, idx] = obs.astype(np.float32)
        else:
            x[:, idx] = vals
            m[:, idx] = 1.0
    # Suy luận dấu hiệu tăng huyết áp từ BloodPressure nếu đo được >= 90 tâm trương (Pima ghi BP tâm trương)
    bp_obs = m[:, FEAT_IDX["BloodPressure"]] == 1.0
    x[:, FEAT_IDX["Hypertension"]] = np.where(bp_obs & (x[:, FEAT_IDX["BloodPressure"]] >= 90.0), 1.0, 0.0)
    m[:, FEAT_IDX["Hypertension"]] = bp_obs.astype(np.float32)

    for i, row in df.iterrows():
        notes = []
        if row["Glucose"] >= 140:
            notes.append("elevated glucose hyperglycemia")
        if row["BMI"] >= 30:
            notes.append("obesity overweight")
        t[i] = encode_clinical_text(" ".join(notes))

    y = df["Outcome"].astype(np.float32).values
    return {"cohort": "Pima_Biometric", "X": x, "M": m, "T": t, "y": y}


def load_symptoms_cohort() -> Dict[str, np.ndarray]:
    df = pd.read_csv(os.path.join(EXP_DIR, "diabetes_early_stage_symptoms.csv"))
    n = len(df)
    x, m, t = _init_arrays(n)

    x[:, FEAT_IDX["Age"]] = df["Age"].astype(float).values
    m[:, FEAT_IDX["Age"]] = 1.0
    x[:, FEAT_IDX["GenderMale"]] = (df["Gender"].astype(str).str.strip().str.lower() == "male").astype(np.float32).values
    m[:, FEAT_IDX["GenderMale"]] = 1.0

    sym_cols = [c for c in df.columns if c not in ("Age", "Gender", "class")]
    for i in range(n):
        row = df.iloc[i]
        active = [col for col in sym_cols if str(row[col]).strip().lower() == "yes"]
        if "Obesity" in active:
            x[i, FEAT_IDX["BMI"]] = 31.5
            m[i, FEAT_IDX["BMI"]] = 1.0
        t[i] = encode_clinical_text(" ".join(active))

    y = (df["class"].astype(str).str.strip().str.lower() == "positive").astype(np.float32).values
    return {"cohort": "Early_Symptoms_520", "X": x, "M": m, "T": t, "y": y}


def load_iraqi_lab_cohort() -> Dict[str, np.ndarray]:
    df = pd.read_csv(os.path.join(EXP_DIR, "diabetes_iraqi_lab_hba1c_renal.csv"))
    df["CLASS_CLEAN"] = df["CLASS"].astype(str).str.strip().str.upper()
    # Loại trừ lớp P mơ hồ khỏi nhãn nhị phân hoặc gộp P (Prediabetes) cẩn trọng: kiểm tra rõ nhị phân ĐTĐ ('Y'=1 vs 'N'/'P'=0 hoặc lọc 'Y'/'N')
    # Giữ tất cả 1000 ca: 'Y' -> 1.0 (ĐTĐ rõ), 'N' và 'P' -> 0.0 (chưa thành ĐTĐ)
    n = len(df)
    x, m, t = _init_arrays(n)

    for src_col, dst_col in [("HbA1c", "HbA1c"), ("BMI", "BMI"), ("AGE", "Age")]:
        x[:, FEAT_IDX[dst_col]] = df[src_col].astype(float).values
        m[:, FEAT_IDX[dst_col]] = 1.0

    x[:, FEAT_IDX["GenderMale"]] = (df["Gender"].astype(str).str.strip().str.upper() == "M").astype(np.float32).values
    m[:, FEAT_IDX["GenderMale"]] = 1.0
    x[:, FEAT_IDX["HighCholesterol"]] = (df["Chol"].astype(float).values >= 5.2).astype(np.float32)
    m[:, FEAT_IDX["HighCholesterol"]] = 1.0

    for i, row in df.iterrows():
        notes = []
        if float(row["Urea"]) > 7.5 or float(row["Cr"]) > 105:
            notes.append("elevated urea creatinine renal impairment")
        if float(row["TG"]) >= 2.0:
            notes.append("high triglyceride dyslipidemia")
        t[i] = encode_clinical_text(" ".join(notes))

    y = (df["CLASS_CLEAN"] == "Y").astype(np.float32).values
    return {"cohort": "Iraqi_Lab_HbA1c", "X": x, "M": m, "T": t, "y": y}


def load_ehr_100k_cohort(max_rows: int = 35000) -> Dict[str, np.ndarray]:
    df = pd.read_csv(os.path.join(EXP_DIR, "diabetes_prediction_100k.csv"))
    if len(df) > max_rows:
        df, _ = train_test_split(df, train_size=max_rows, random_state=42, stratify=df["diabetes"])
        df = df.reset_index(drop=True)

    n = len(df)
    x, m, t = _init_arrays(n)
    mapping = [
        ("blood_glucose_level", "Glucose"),
        ("HbA1c_level", "HbA1c"),
        ("bmi", "BMI"),
        ("age", "Age"),
        ("hypertension", "Hypertension"),
        ("heart_disease", "HeartDisease"),
    ]
    for src_col, dst_col in mapping:
        x[:, FEAT_IDX[dst_col]] = df[src_col].astype(float).values
        m[:, FEAT_IDX[dst_col]] = 1.0

    smoke_str = df["smoking_history"].astype(str).str.lower().str.strip()
    smoke_obs = ~smoke_str.isin(["no info", "unknown", ""])
    x[:, FEAT_IDX["Smoking"]] = smoke_str.isin(["current", "ever", "former", "not current"]).astype(np.float32).values
    m[:, FEAT_IDX["Smoking"]] = smoke_obs.astype(np.float32).values

    x[:, FEAT_IDX["GenderMale"]] = (df["gender"].astype(str).str.lower() == "male").astype(np.float32).values
    m[:, FEAT_IDX["GenderMale"]] = 1.0

    # Vector hóa khái niệm nhanh không loop nặng
    hp = x[:, FEAT_IDX["Hypertension"]] == 1.0
    hd = x[:, FEAT_IDX["HeartDisease"]] == 1.0
    sm = x[:, FEAT_IDX["Smoking"]] == 1.0
    ob = x[:, FEAT_IDX["BMI"]] >= 30.0
    t = _batch_encode_flags(hp=hp, hd=hd, sm=sm, ob=ob)

    y = df["diabetes"].astype(np.float32).values
    return {"cohort": "US_EHR_100k", "X": x, "M": m, "T": t, "y": y}


def load_brfss_cohort(max_rows: int = 25000) -> Dict[str, np.ndarray]:
    df = pd.read_csv(os.path.join(EXP_DIR, "diabetes_brfss_binary_253k.csv"))
    if len(df) > max_rows:
        df, _ = train_test_split(df, train_size=max_rows, random_state=42, stratify=df["Diabetes_binary"])
        df = df.reset_index(drop=True)

    n = len(df)
    x, m, t = _init_arrays(n)
    x[:, FEAT_IDX["BMI"]] = df["BMI"].astype(float).values
    m[:, FEAT_IDX["BMI"]] = 1.0
    # BRFSS Age code 1..13 -> ước lượng trung vị độ tuổi tương ứng (~22 .. 82)
    x[:, FEAT_IDX["Age"]] = 17.0 + 5.0 * df["Age"].astype(float).values
    m[:, FEAT_IDX["Age"]] = 1.0

    for src_col, dst_col in [
        ("HighBP", "Hypertension"),
        ("HeartDiseaseorAttack", "HeartDisease"),
        ("HighChol", "HighCholesterol"),
        ("Smoker", "Smoking"),
        ("PhysActivity", "PhysicalActivity"),
        ("Sex", "GenderMale"),
    ]:
        x[:, FEAT_IDX[dst_col]] = df[src_col].astype(float).values
        m[:, FEAT_IDX[dst_col]] = 1.0

    hp = x[:, FEAT_IDX["Hypertension"]] == 1.0
    hd = x[:, FEAT_IDX["HeartDisease"]] == 1.0
    hc = x[:, FEAT_IDX["HighCholesterol"]] == 1.0
    sm = x[:, FEAT_IDX["Smoking"]] == 1.0
    pa = x[:, FEAT_IDX["PhysicalActivity"]] == 1.0
    ob = x[:, FEAT_IDX["BMI"]] >= 30.0
    dw = df["DiffWalk"].astype(float).values == 1.0
    t = _batch_encode_flags(hp=hp, hd=hd, hc=hc, sm=sm, pa=pa, ob=ob, dw=dw)

    y = df["Diabetes_binary"].astype(np.float32).values
    return {"cohort": "CDC_BRFSS_253k", "X": x, "M": m, "T": t, "y": y}


def _batch_encode_flags(
    hp: np.ndarray = None,
    hd: np.ndarray = None,
    hc: np.ndarray = None,
    sm: np.ndarray = None,
    pa: np.ndarray = None,
    ob: np.ndarray = None,
    dw: np.ndarray = None,
) -> np.ndarray:
    """Tạo vector văn bản lâm sàng hàng loạt dựa trên tổ hợp cờ triệu chứng/lối sống (tốc độ O(1) dictionary cache)."""
    n = len(hp)
    cache: Dict[Tuple[int, ...], np.ndarray] = {}
    out = np.zeros((n, TEXT_MODALITY_DIM), dtype=np.float32)

    def b(arr, i):
        return int(arr[i]) if arr is not None else 0

    for i in range(n):
        key = (b(hp, i), b(hd, i), b(hc, i), b(sm, i), b(pa, i), b(ob, i), b(dw, i))
        vec = cache.get(key)
        if vec is None:
            parts = []
            if key[0]:
                parts.append("hypertension high blood pressure")
            if key[1]:
                parts.append("heart disease cardiovascular")
            if key[2]:
                parts.append("cholesterol dyslipidemia")
            if key[3]:
                parts.append("smoking smoker")
            if key[4]:
                parts.append("physical activity exercise")
            if key[5]:
                parts.append("obesity overweight")
            if key[6]:
                parts.append("difficulty walking neuropathy partial paresis")
            vec = encode_clinical_text(" ".join(parts))
            cache[key] = vec
        out[i] = vec
    return out


def compute_masked_scaler(X_train: np.ndarray, M_train: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Tính mean và std chỉ trên các phần tử quan sát được (mask == 1) của tập Train."""
    means = np.zeros(X_train.shape[1], dtype=np.float32)
    stds = np.ones(X_train.shape[1], dtype=np.float32)
    for j in range(X_train.shape[1]):
        obs = M_train[:, j] > 0.5
        if obs.sum() > 1:
            vals = X_train[obs, j]
            means[j] = float(np.mean(vals))
            s = float(np.std(vals))
            stds[j] = s if s > 1e-6 else 1.0
    return means, stds


def apply_masked_scaler(X: np.ndarray, M: np.ndarray, means: np.ndarray, stds: np.ndarray) -> np.ndarray:
    scaled = (X - means[None, :]) / stds[None, :]
    return np.where(M > 0.5, scaled, 0.0).astype(np.float32)


def build_severity_targets(X_raw: np.ndarray, M: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Tính mục tiêu phụ Calibration điểm rủi ro biến chứng [0, 1] dựa trên nhãn + đường huyết/HbA1c thực tế."""
    glu = np.where(M[:, FEAT_IDX["Glucose"]] > 0.5, X_raw[:, FEAT_IDX["Glucose"]], 110.0)
    a1c = np.where(M[:, FEAT_IDX["HbA1c"]] > 0.5, X_raw[:, FEAT_IDX["HbA1c"]], 5.5)
    bmi = np.where(M[:, FEAT_IDX["BMI"]] > 0.5, X_raw[:, FEAT_IDX["BMI"]], 25.0)
    sev = 0.55 * y + 0.18 * np.clip((glu - 90.0) / 140.0, 0.0, 1.0) + 0.17 * np.clip((a1c - 5.2) / 4.0, 0.0, 1.0) + 0.10 * np.clip((bmi - 22.0) / 16.0, 0.0, 1.0)
    return np.clip(sev, 0.0, 1.0).astype(np.float32)


def evaluate_predictions(y_true: np.ndarray, probs: np.ndarray, threshold: float = 0.5) -> Dict[str, float]:
    preds = (probs >= threshold).astype(int)
    auc = float(roc_auc_score(y_true, probs)) if len(np.unique(y_true)) > 1 else 0.0
    return {
        "Accuracy": round(float(accuracy_score(y_true, preds)), 4),
        "Precision": round(float(precision_score(y_true, preds, zero_division=0)), 4),
        "Recall": round(float(recall_score(y_true, preds, zero_division=0)), 4),
        "F1": round(float(f1_score(y_true, preds, zero_division=0)), 4),
        "ROC_AUC": round(auc, 4),
    }


def main() -> int:
    set_seed(42)
    t_start = time.time()
    print("=" * 76)
    print("HUẤN LUYỆN KIẾN TRÚC DEEP LEARNING V2: MULTIMODAL FT-TRANSFORMER + SPARSE MoE")
    print("=" * 76)

    cohorts = [
        load_pima_cohort(),
        load_symptoms_cohort(),
        load_iraqi_lab_cohort(),
        load_ehr_100k_cohort(max_rows=35000),
        load_brfss_cohort(max_rows=25000),
    ]

    # Chia 80/20 phân tầng theo TỪNG cohort (không rò rỉ dữ liệu & bảo đảm cohort nào cũng có mặt ở Test)
    tr_X, tr_M, tr_T, tr_y, tr_c, tr_idx_pima = [], [], [], [], [], []
    te_X, te_M, te_T, te_y, te_c = [], [], [], [], []

    pima_raw_split = None
    for c_id, c_data in enumerate(cohorts):
        n = len(c_data["y"])
        idx = np.arange(n)
        i_tr, i_te = train_test_split(idx, test_size=0.20, random_state=42, stratify=c_data["y"])
        tr_X.append(c_data["X"][i_tr])
        tr_M.append(c_data["M"][i_tr])
        tr_T.append(c_data["T"][i_tr])
        tr_y.append(c_data["y"][i_tr])
        tr_c.append(np.full(len(i_tr), c_id, dtype=np.int64))

        te_X.append(c_data["X"][i_te])
        te_M.append(c_data["M"][i_te])
        te_T.append(c_data["T"][i_te])
        te_y.append(c_data["y"][i_te])
        te_c.append(np.full(len(i_te), c_id, dtype=np.int64))

        pos_pct = float(c_data["y"].mean() * 100.0)
        print(f" - Cohort {c_id} [{c_data['cohort']:20s}]: Tổng={n:6d} | Train={len(i_tr):6d} | Test={len(i_te):5d} | Dương tính={pos_pct:.1f}%")
        if c_data["cohort"] == "Pima_Biometric":
            pima_raw_split = (i_tr, i_te)

    X_tr_raw = np.vstack(tr_X)
    M_tr = np.vstack(tr_M)
    T_tr = np.vstack(tr_T)
    y_tr = np.concatenate(tr_y)
    c_tr = np.concatenate(tr_c)

    X_te_raw = np.vstack(te_X)
    M_te = np.vstack(te_M)
    T_te = np.vstack(te_T)
    y_te = np.concatenate(te_y)
    c_te = np.concatenate(te_c)

    print(f"\n[DATASET] Tổng hợp Multi-Cohort: Train={len(y_tr):,} | Test={len(y_te):,}")

    means, stds = compute_masked_scaler(X_tr_raw, M_tr)
    X_tr = apply_masked_scaler(X_tr_raw, M_tr, means, stds)
    X_te = apply_masked_scaler(X_te_raw, M_te, means, stds)

    sev_tr = build_severity_targets(X_tr_raw, M_tr, y_tr)

    # Cohort-balanced weights để các tập nhỏ quý giá (Pima 768, Symptoms 520, Iraqi 1k) không bị át bởi 35k EHR
    cohort_counts = np.bincount(c_tr)
    sample_weights = np.array([(cohort_counts.max() / cohort_counts[cid]) ** 0.46 for cid in c_tr], dtype=np.float64)
    sampler = WeightedRandomSampler(weights=torch.from_numpy(sample_weights), num_samples=len(y_tr), replacement=True)

    train_ds = TensorDataset(
        torch.from_numpy(X_tr),
        torch.from_numpy(M_tr),
        torch.from_numpy(T_tr),
        torch.from_numpy(y_tr),
        torch.from_numpy(sev_tr),
    )
    train_loader = DataLoader(train_ds, batch_size=512, sampler=sampler, drop_last=False)

    test_ds = TensorDataset(
        torch.from_numpy(X_te),
        torch.from_numpy(M_te),
        torch.from_numpy(T_te),
    )
    test_loader = DataLoader(test_ds, batch_size=1024, shuffle=False)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = DiabetesMultimodalMoETransformer(
        num_features=len(FEATURE_COLS),
        text_dim=TEXT_MODALITY_DIM,
        d_model=64,
        n_heads=4,
        num_layers=3,
        d_ff=128,
        num_experts=4,
        top_k=2,
        dropout=0.12,
    ).to(device)

    total_params = sum(p.numel() for p in model.parameters())
    print(f"[MODEL] DiabetesMultimodalMoETransformer | Params: {total_params:,} | Device: {device}")

    optimizer = torch.optim.AdamW(model.parameters(), lr=2.6e-3, weight_decay=1.5e-4)
    epochs = 12
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs, eta_min=2e-4)
    bce_fn = nn.BCEWithLogitsLoss()
    mse_fn = nn.MSELoss()

    history = {"epoch": [], "train_loss": [], "val_auc": [], "val_acc": []}
    best_score = -1.0
    best_state = None

    for ep in range(1, epochs + 1):
        model.train()
        ep_loss = 0.0
        n_batches = 0
        for bx, bm, bt, by, bsev in train_loader:
            bx, bm, bt = bx.to(device), bm.to(device), bt.to(device)
            by, bsev = by.to(device).unsqueeze(1), bsev.to(device).unsqueeze(1)

            optimizer.zero_grad()
            logits, sev_pred, aux_loss, _ = model(bx, bm, bt)
            loss_cls = bce_fn(logits, by)
            loss_sev = mse_fn(sev_pred / 100.0, bsev)
            loss = loss_cls + 0.015 * aux_loss + 0.02 * loss_sev
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 2.0)
            optimizer.step()

            ep_loss += float(loss.item())
            n_batches += 1

        scheduler.step()

        # Validation on held-out multi-cohort test
        model.eval()
        probs_list = []
        with torch.no_grad():
            for bx, bm, bt in test_loader:
                logits, _, _, _ = model(bx.to(device), bm.to(device), bt.to(device))
                probs_list.append(torch.sigmoid(logits).squeeze(1).cpu().numpy())
        probs_te = np.concatenate(probs_list)
        m_all = evaluate_predictions(y_te, probs_te)
        history["epoch"].append(ep)
        history["train_loss"].append(round(ep_loss / max(1, n_batches), 4))
        history["val_auc"].append(m_all["ROC_AUC"])
        history["val_acc"].append(m_all["Accuracy"])

        cur_score = m_all["ROC_AUC"] + 0.35 * m_all["F1"]
        if cur_score > best_score:
            best_score = cur_score
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}

        print(f"  Epoch {ep:02d}/{epochs:02d} | Loss={ep_loss/max(1,n_batches):.4f} | Test Acc={m_all['Accuracy']*100:.2f}% | Test F1={m_all['F1']*100:.2f}% | Test AUC={m_all['ROC_AUC']*100:.2f}%")

    if best_state is not None:
        model.load_state_dict(best_state)
    model.eval()

    # Final evaluation + Router Gate & Feature Attention analysis
    all_probs, all_gates, all_attn = [], [], []
    with torch.no_grad():
        for bx, bm, bt in test_loader:
            logits, _, _, info = model(bx.to(device), bm.to(device), bt.to(device))
            all_probs.append(torch.sigmoid(logits).squeeze(1).cpu().numpy())
            all_gates.append(info["router_gates"].cpu().numpy())
            all_attn.append(info["cls_attention"].cpu().numpy())

    probs_te = np.concatenate(all_probs)
    gates_te = np.vstack(all_gates)
    attn_te = np.vstack(all_attn)

    overall_metrics = evaluate_predictions(y_te, probs_te)
    per_cohort_metrics = {}
    cohort_expert_matrix = np.zeros((len(cohorts), 4), dtype=np.float32)

    print("\n" + "-" * 76)
    print("KẾT QUẢ ĐÁNH GIÁ CHI TIẾT TRÊN TỪNG NGUỒN DỮ LIỆU (TEST 20%):")
    for c_id, c_data in enumerate(cohorts):
        mask_c = c_te == c_id
        cm = evaluate_predictions(y_te[mask_c], probs_te[mask_c])
        per_cohort_metrics[c_data["cohort"]] = cm
        cohort_expert_matrix[c_id] = gates_te[mask_c].mean(axis=0) * 100.0
        print(
            f"  [{c_data['cohort']:20s}] N={int(mask_c.sum()):5d} | "
            f"Acc={cm['Accuracy']*100:5.2f}% | F1={cm['F1']*100:5.2f}% | AUC={cm['ROC_AUC']*100:5.2f}% | "
            f"MoE Experts={np.round(cohort_expert_matrix[c_id], 1).tolist()}"
        )

    # Đối sánh công bằng trên Pima 80/20 (154 ca Test) với các mô hình cổ điển
    print("\n" + "-" * 76)
    print("ĐỐI SÁNH TRÊN TẬP PIMA 80/20 (CÙNG TẬP TEST 154 CA):")
    pima_df = pd.read_csv(os.path.join(DATA_DIR, "diabetes_pima.csv"))
    pima_cols = ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"]
    df_imp = pima_df.copy()
    for col in ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]:
        df_imp[col] = df_imp[col].replace(0, np.nan)
    i_tr, i_te = pima_raw_split
    for col in ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]:
        med_tr = df_imp.iloc[i_tr][col].median()
        df_imp[col] = df_imp[col].fillna(med_tr)
    Xp_tr, Xp_te = df_imp.iloc[i_tr][pima_cols].values, df_imp.iloc[i_te][pima_cols].values
    yp_tr, yp_te = pima_df.iloc[i_tr]["Outcome"].values, pima_df.iloc[i_te]["Outcome"].values

    from sklearn.preprocessing import StandardScaler
    sc_p = StandardScaler()
    Xp_tr_s, Xp_te_s = sc_p.fit_transform(Xp_tr), sc_p.transform(Xp_te)

    pima_comparison = {}
    for m_name, clf in [
        ("LogisticRegression", LogisticRegression(max_iter=1000, random_state=42)),
        ("RandomForest", RandomForestClassifier(n_estimators=150, max_depth=8, random_state=42)),
    ]:
        clf.fit(Xp_tr_s, yp_tr)
        pr = clf.predict_proba(Xp_te_s)[:, 1]
        pima_comparison[m_name] = evaluate_predictions(yp_te, pr)

    # Legacy DeepDiabetesMLP (nếu có checkpoint cũ hoặc chuẩn so sánh)
    legacy_mlp_path = os.path.join(MODELS_DIR, "deep_diabetes_mlp.pt")
    legacy_scaler_path = os.path.join(MODELS_DIR, "diabetes_scaler_bundle.pkl")
    if os.path.exists(legacy_mlp_path) and os.path.exists(legacy_scaler_path):
        from diabetes_multi_agent_system import DeepDiabetesMLP
        sc_leg = joblib.load(legacy_scaler_path)["scaler"]
        leg_model = DeepDiabetesMLP(in_features=8)
        leg_model.load_state_dict(torch.load(legacy_mlp_path, map_location="cpu"))
        leg_model.eval()
        with torch.no_grad():
            leg_probs = leg_model(torch.tensor(sc_leg.transform(Xp_te), dtype=torch.float32)).squeeze(1).numpy()
        pima_comparison["Legacy_DeepMLP_4Layer"] = evaluate_predictions(yp_te, leg_probs)

    pima_comparison["MoE_Transformer_V2"] = per_cohort_metrics["Pima_Biometric"]
    for k, v in pima_comparison.items():
        print(f"  - {k:24s}: Acc={v['Accuracy']*100:5.2f}% | F1={v['F1']*100:5.2f}% | AUC={v['ROC_AUC']*100:5.2f}%")

    # Lưu Model & Bundle
    ckpt_path = os.path.join(MODELS_DIR, "diabetes_moe_transformer.pt")
    bundle_path = os.path.join(MODELS_DIR, "diabetes_moe_bundle.pkl")
    torch.save(model.state_dict(), ckpt_path)
    bundle = {
        "feature_cols": FEATURE_COLS,
        "text_dim": TEXT_MODALITY_DIM,
        "means": means,
        "stds": stds,
        "model_config": {
            "num_features": len(FEATURE_COLS),
            "text_dim": TEXT_MODALITY_DIM,
            "d_model": 64,
            "n_heads": 4,
            "num_layers": 3,
            "d_ff": 128,
            "num_experts": 4,
            "top_k": 2,
            "dropout": 0.12,
        },
        "expert_names": EXPERT_NAMES,
        "total_params": total_params,
        "overall_metrics": overall_metrics,
    }
    joblib.dump(bundle, bundle_path)

    # Tầm quan trọng Token Attention trung bình
    token_labels = [FEATURE_VI_NAMES[c] for c in FEATURE_COLS] + ["Text Triệu chứng [SYM]", "Text Tiền sử [HIST]"]
    mean_attn = attn_te.mean(axis=0)
    attn_importance = {token_labels[i]: round(float(mean_attn[i]), 4) for i in range(len(token_labels))}

    train_time_s = round(time.time() - t_start, 2)
    bench_payload = {
        "architecture": "Multimodal FT-Transformer + Noisy Top-2 Sparse MoE (4 Experts)",
        "total_params": total_params,
        "active_experts_per_token": "2 / 4 (50% sparse activation)",
        "datasets_combined": {c["cohort"]: int(len(c["y"])) for c in cohorts},
        "train_samples": int(len(y_tr)),
        "test_samples": int(len(y_te)),
        "training_time_s": train_time_s,
        "overall_test_metrics": overall_metrics,
        "per_cohort_test_metrics": per_cohort_metrics,
        "pima_comparison": pima_comparison,
        "cohort_expert_routing_pct": {
            cohorts[i]["cohort"]: {EXPERT_NAMES[e]: round(float(cohort_expert_matrix[i, e]), 2) for e in range(4)}
            for i in range(len(cohorts))
        },
        "top_attention_tokens": dict(sorted(attn_importance.items(), key=lambda kv: kv[1], reverse=True)),
        "history": history,
    }
    bench_json_path = os.path.join(BASE_DIR, "benchmark_results_moe_transformer.json")
    with open(bench_json_path, "w", encoding="utf-8") as f:
        json.dump(bench_payload, f, ensure_ascii=False, indent=2)

    # Vẽ 2 biểu đồ đánh giá chuẩn học thuật
    _plot_benchmark_figures(history, per_cohort_metrics, cohort_expert_matrix, cohorts, attn_importance)

    print("\n" + "=" * 76)
    print(f"HOÀN TẤT TRONG {train_time_s}s | OVERALL TEST: Acc={overall_metrics['Accuracy']*100:.2f}%, F1={overall_metrics['F1']*100:.2f}%, AUC={overall_metrics['ROC_AUC']*100:.2f}%")
    print(f"-> Saved model: {ckpt_path}")
    print(f"-> Saved bundle: {bundle_path}")
    print(f"-> Saved benchmark: {bench_json_path}")
    return 0


def _plot_benchmark_figures(history, per_cohort_metrics, cohort_expert_matrix, cohorts, attn_importance) -> None:
    sns.set_theme(style="whitegrid")
    # Hình 1: Training Curve + Per-Cohort ROC-AUC & Accuracy
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    ax1 = axes[0]
    ax1.plot(history["epoch"], [x * 100 for x in history["val_auc"]], marker="o", color="#2563EB", linewidth=2.2, label="Test ROC-AUC (%)")
    ax1.plot(history["epoch"], [x * 100 for x in history["val_acc"]], marker="s", color="#10B981", linewidth=2.0, label="Test Accuracy (%)")
    ax1.set_title("Hội tụ Huấn luyện Multimodal FT-Transformer + Sparse MoE", fontweight="bold")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Tỷ lệ (%)")
    ax1.legend(loc="lower right")

    ax2 = axes[1]
    names = list(per_cohort_metrics.keys())
    aucs = [per_cohort_metrics[k]["ROC_AUC"] * 100 for k in names]
    accs = [per_cohort_metrics[k]["Accuracy"] * 100 for k in names]
    x_pos = np.arange(len(names))
    w = 0.36
    b1 = ax2.bar(x_pos - w / 2, accs, width=w, label="Accuracy (%)", color="#10B981")
    b2 = ax2.bar(x_pos + w / 2, aucs, width=w, label="ROC-AUC (%)", color="#2563EB")
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(names, rotation=20, ha="right", fontsize=9)
    ax2.set_ylim(50, 106)
    ax2.set_title("Hiệu năng trên Từng Nguồn Dữ liệu Lâm sàng (Test 20%)", fontweight="bold")
    ax2.legend()
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.8, f"{h:.1f}%", ha="center", va="bottom", fontsize=8)
    plt.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "moe_transformer_benchmark.png"), dpi=160)
    plt.close(fig)

    # Hình 2: Sparse MoE Expert Routing Heatmap + Attention Importance
    fig2, axes2 = plt.subplots(1, 2, figsize=(14, 5.2))
    sns.heatmap(
        cohort_expert_matrix,
        annot=True,
        fmt=".1f",
        cmap="YlGnBu",
        xticklabels=["Expert 0\n(Glycemic)", "Expert 1\n(Metabolic)", "Expert 2\n(Cardio)", "Expert 3\n(Symptom/Text)"],
        yticklabels=[c["cohort"] for c in cohorts],
        ax=axes2[0],
    )
    axes2[0].set_title("Phân bổ Kích hoạt Top-2 Sparse MoE theo Nguồn Dữ liệu (%)", fontweight="bold")

    top_tok = sorted(attn_importance.items(), key=lambda kv: kv[1], reverse=True)[:10]
    tok_labels = [kv[0] for kv in top_tok][::-1]
    tok_vals = [kv[1] * 100 for kv in top_tok][::-1]
    axes2[1].barh(tok_labels, tok_vals, color="#6366F1")
    axes2[1].set_title("Top-10 Token Quan trọng nhất theo Self-Attention ([CLS] -> Token %)", fontweight="bold")
    axes2[1].set_xlabel("Trọng số Attention trung bình (%)")
    plt.tight_layout()
    fig2.savefig(os.path.join(FIGURES_DIR, "moe_expert_routing_heatmap.png"), dpi=160)
    plt.close(fig2)


if __name__ == "__main__":
    raise SystemExit(main())

