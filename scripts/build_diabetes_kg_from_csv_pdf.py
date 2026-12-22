# -*- coding: utf-8 -*-
"""
Script: build_diabetes_kg_from_csv_pdf.py
Mục đích:
1. Khai phá tri thức thực nghiệm (Data-Driven Knowledge Extraction) từ 7 bộ CSV y tế tiểu đường (~711k bản ghi).
2. Trích xuất văn bản & ngữ cảnh y khoa trực tiếp từ 5 tài liệu PDF CDC chính thống bằng PyMuPDF (fitz).
3. Hợp nhất với Bản thể học Lâm sàng (ADA 2024 & Bộ Y tế QĐ 5481/BYT).
4. Xuất file Cypher chuẩn hóa:
   - D:\\PHAT-TRIEN-HE-THONG-THONG-MINH\\db_diabet.cypher
   - D:\\PHAT-TRIEN-HE-THONG-THONG-MINH\\baitaptieuluan\\db_diabet.cypher
   - D:\\PHAT-TRIEN-HE-THONG-THONG-MINH\\baitaptieuluan\\db_diabet_v2.cypher
   - C:\\db_diabet\\db_diabet.cypher (nếu có quyền ghi)
5. Xuất kho RAG v2 (`datasets/knowledge_graph/diabetes_corpus_v2.json`) và `kg_v2_payload.json` để đẩy lên Neo4j tốc độ cao.
"""

import os
import re
import sys
import json
import math
import shutil
import fitz  # PyMuPDF
import numpy as np
import pandas as pd

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_DIR = os.path.dirname(BASE_DIR)
DATASETS_DIR = os.path.join(BASE_DIR, 'datasets')
EXP_CSV_DIR = os.path.join(DATASETS_DIR, 'diabetes_expanded')
PDF_DIR = os.path.join(DATASETS_DIR, 'pdfs')
KG_DIR = os.path.join(DATASETS_DIR, 'knowledge_graph')
os.makedirs(KG_DIR, exist_ok=True)


def cypher_escape(val: str) -> str:
    if val is None:
        return ""
    s = str(val).replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ").replace("\r", " ")
    return re.sub(r"\s+", " ", s).strip()


def slugify_id(name: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_]+", "_", str(name).strip())
    return re.sub(r"_+", "_", s).strip("_")


# ==============================================================================
# 1. KHAI PHÁ TRI THỨC TỪ 7 BỘ CSV Y TẾ
# ==============================================================================
def mine_csv_knowledge():
    nodes = {}   # id -> dict(labels, props)
    rels = []    # list of dict(src_id, rel_type, dst_id, props)

    def add_node(nid, labels, props):
        if nid not in nodes:
            nodes[nid] = {"id": nid, "labels": list(labels), "props": dict(props)}
        else:
            for lb in labels:
                if lb not in nodes[nid]["labels"]:
                    nodes[nid]["labels"].append(lb)
            nodes[nid]["props"].update(props)

    def add_rel(src, rtype, dst, props):
        rels.append({"src": src, "type": rtype, "dst": dst, "props": dict(props)})

    # Nút bệnh chính trung tâm
    add_node("Diabetes_Mellitus", ["MedicalEntity", "Disease"], {
        "name": "Đái tháo đường (Diabetes Mellitus)",
        "icd10": "E10-E14",
        "domain": "Diabetes",
        "type": "Disease"
    })
    add_node("Dai_thao_duong_Type_1", ["MedicalEntity", "Disease"], {
        "name": "Đái tháo đường Type 1",
        "icd10": "E10",
        "domain": "Diabetes",
        "type": "Disease"
    })
    add_node("Dai_thao_duong_Type_2", ["MedicalEntity", "Disease"], {
        "name": "Đái tháo đường Type 2",
        "icd10": "E11",
        "domain": "Diabetes",
        "type": "Disease"
    })
    add_node("Prediabetes", ["MedicalEntity", "Disease"], {
        "name": "Tiền đái tháo đường (Prediabetes)",
        "icd10": "R73.0",
        "domain": "Diabetes",
        "type": "Disease"
    })
    add_rel("Dai_thao_duong_Type_1", "IS_SUBTYPE_OF", "Diabetes_Mellitus", {"source": "ADA 2024 / WHO"})
    add_rel("Dai_thao_duong_Type_2", "IS_SUBTYPE_OF", "Diabetes_Mellitus", {"source": "ADA 2024 / WHO"})
    add_rel("Prediabetes", "PROGRESSES_TO_RISK", "Dai_thao_duong_Type_2", {"source": "ADA 2024 / CDC"})

    # Đăng ký DatasetSource nodes từ manifest
    manifest_path = os.path.join(EXP_CSV_DIR, "data_manifest.json")
    if os.path.exists(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
        for c in manifest.get("csvs", []):
            ds_id = "DS_" + slugify_id(c["filename"])
            add_node(ds_id, ["DatasetSource"], {
                "name": c["filename"],
                "rows": int(c["rows"]),
                "cols": int(c["cols"]),
                "description": c["desc"],
                "url": c.get("url", "local_dataset"),
                "domain": "Diabetes"
            })

    # --- CSV 1: Early Stage Diabetes Symptoms (520 ca Sylhet) ---
    p_sym = os.path.join(EXP_CSV_DIR, "diabetes_early_stage_symptoms.csv")
    if os.path.exists(p_sym):
        df = pd.read_csv(p_sym)
        pos_mask = df["class"].astype(str).str.strip().str.lower() == "positive"
        neg_mask = ~pos_mask
        symptom_vn = {
            "Polyuria": "Tiểu nhiều (Polyuria)",
            "Polydipsia": "Khát nhiều / Uống nhiều (Polydipsia)",
            "sudden weight loss": "Sút cân đột ngột (Sudden weight loss)",
            "weakness": "Mệt mỏi suy nhược (Weakness)",
            "Polyphagia": "Ăn nhiều nhanh đói (Polyphagia)",
            "Genital thrush": "Nhiễm nấm sinh dục tái phát (Genital thrush)",
            "visual blurring": "Nhìn mờ (Visual blurring)",
            "Itching": "Ngứa da kéo dài (Itching)",
            "Irritability": "Cáu gắt kích thích (Irritability)",
            "delayed healing": "Vết thương lâu lành (Delayed healing)",
            "partial paresis": "Yếu liệt chi khu trú (Partial paresis)",
            "muscle stiffness": "Cứng cơ (Muscle stiffness)",
            "Alopecia": "Rụng tóc (Alopecia)",
            "Obesity": "Béo phì (Obesity)"
        }
        symptom_cols = [c for c in df.columns if c not in ("Age", "Gender", "class")]
        for col in symptom_cols:
            is_yes = df[col].astype(str).str.strip().str.lower() == "yes"
            p_pos = float(is_yes[pos_mask].mean() * 100.0)
            p_neg = float(is_yes[neg_mask].mean() * 100.0)
            a = int((is_yes & pos_mask).sum()) + 0.5
            b = int((~is_yes & pos_mask).sum()) + 0.5
            c = int((is_yes & neg_mask).sum()) + 0.5
            d = int((~is_yes & neg_mask).sum()) + 0.5
            odds_ratio = round((a * d) / (b * c), 2)

            sid = "SYM_" + slugify_id(col)
            add_node(sid, ["MedicalEntity", "Symptom"], {
                "name": symptom_vn.get(col, col),
                "english_name": col,
                "domain": "Diabetes",
                "type": "Symptom"
            })
            add_rel("Diabetes_Mellitus", "CO_TRIEU_CHUNG", sid, {
                "pos_prevalence_pct": round(p_pos, 1),
                "neg_prevalence_pct": round(p_neg, 1),
                "odds_ratio": odds_ratio,
                "cohort_n": int(len(df)),
                "source": "diabetes_early_stage_symptoms.csv",
                "description": f"Xuất hiện ở {p_pos:.1f}% ca dương tính so với {p_neg:.1f}% ca âm tính (Odds Ratio = {odds_ratio})"
            })
            add_rel(sid, "MINED_FROM_CSV", "DS_diabetes_early_stage_symptoms_csv", {"cohort_n": int(len(df))})

    # --- CSV 2: Iraqi Hospital Lab Dataset (HbA1c, Urea, Cr, Lipids) ---
    p_lab = os.path.join(EXP_CSV_DIR, "diabetes_iraqi_lab_hba1c_renal.csv")
    if os.path.exists(p_lab):
        df = pd.read_csv(p_lab)
        df["CLASS_CLEAN"] = df["CLASS"].astype(str).str.strip().str.upper()
        lab_cols = {
            "HbA1c": ("Chỉ số HbA1c (%)", "%", "Đánh giá đường huyết trung bình 2-3 tháng"),
            "Urea": ("Urê máu (Urea)", "mmol/L", "Chỉ số đánh giá chức năng lọc cầu thận và chuyển hóa đạm"),
            "Cr": ("Creatinine huyết thanh (Cr)", "umol/L", "Chỉ dấu quan trọng phát hiện sớm bệnh thận mạn do đái tháo đường"),
            "Chol": ("Cholesterol toàn phần", "mmol/L", "Rối loạn lipid máu đi kèm nguy cơ xơ vữa mạch"),
            "TG": ("Triglycerides (Mỡ máu)", "mmol/L", "Tăng cao ở bệnh nhân kháng insulin / tiểu đường typ 2"),
            "HDL": ("HDL-Cholesterol (Mỡ tốt)", "mmol/L", "Yếu tố bảo vệ tim mạch"),
            "LDL": ("LDL-Cholesterol (Mỡ xấu)", "mmol/L", "Nguy cơ xơ vữa động mạch vành"),
            "BMI": ("Chỉ số khối cơ thể (BMI)", "kg/m2", "Đánh giá thừa cân béo phì")
        }
        g_y = df[df["CLASS_CLEAN"] == "Y"]
        g_p = df[df["CLASS_CLEAN"] == "P"]
        g_n = df[df["CLASS_CLEAN"] == "N"]
        for col, (vname, unit, desc) in lab_cols.items():
            bid = "BIO_" + slugify_id(col)
            m_y = round(float(g_y[col].mean()), 2)
            m_p = round(float(g_p[col].mean()), 2)
            m_n = round(float(g_n[col].mean()), 2)
            add_node(bid, ["MedicalEntity", "Biomarker"], {
                "name": vname,
                "english_name": col,
                "unit": unit,
                "domain": "Diabetes",
                "type": "Biomarker"
            })
            add_rel("Diabetes_Mellitus", "CO_CHI_SO_XET_NGHIEM", bid, {
                "mean_diabetic": m_y,
                "mean_prediabetic": m_p,
                "mean_normal": m_n,
                "unit": unit,
                "cohort_n": int(len(df)),
                "source": "diabetes_iraqi_lab_hba1c_renal.csv",
                "description": f"{desc}. Trung bình nhóm bệnh={m_y} {unit}, tiền ĐTĐ={m_p} {unit}, bình thường={m_n} {unit}"
            })
            add_rel(bid, "MINED_FROM_CSV", "DS_diabetes_iraqi_lab_hba1c_renal_csv", {"cohort_n": int(len(df))})

    # --- CSV 3: 100k EHR Diabetes Prediction ---
    p_100k = os.path.join(EXP_CSV_DIR, "diabetes_prediction_100k.csv")
    if os.path.exists(p_100k):
        df = pd.read_csv(p_100k)
        base_rate = float(df["diabetes"].mean() * 100.0)
        for col, nid, vname in [
            ("hypertension", "COM_Hypertension", "Tăng huyết áp (Hypertension)"),
            ("heart_disease", "COM_Heart_Disease", "Bệnh tim mạch (Heart Disease)")
        ]:
            r_with = float(df[df[col] == 1]["diabetes"].mean() * 100.0)
            r_without = float(df[df[col] == 0]["diabetes"].mean() * 100.0)
            rr = round(r_with / max(r_without, 1e-6), 2)
            add_node(nid, ["MedicalEntity", "Comorbidity"], {
                "name": vname,
                "english_name": col,
                "domain": "Diabetes",
                "type": "Comorbidity"
            })
            add_rel(nid, "DONG_MAC_VA_TANG_NGUY_CO", "Diabetes_Mellitus", {
                "diabetes_rate_with_pct": round(r_with, 2),
                "diabetes_rate_without_pct": round(r_without, 2),
                "risk_ratio": rr,
                "cohort_n": int(len(df)),
                "source": "diabetes_prediction_100k.csv",
                "description": f"Tỷ lệ mắc ĐTĐ khi có {vname}: {r_with:.2f}% so với {r_without:.2f}% (Risk Ratio = {rr}x trên 100,000 hồ sơ)"
            })
            add_rel(nid, "MINED_FROM_CSV", "DS_diabetes_prediction_100k_csv", {"cohort_n": int(len(df))})

        # Ngưỡng HbA1c & Glucose trên 100k ca
        hba1c_hi = float(df[df["HbA1c_level"] >= 6.5]["diabetes"].mean() * 100.0)
        hba1c_lo = float(df[df["HbA1c_level"] < 5.7]["diabetes"].mean() * 100.0)
        add_rel("BIO_HbA1c", "MINED_FROM_CSV", "DS_diabetes_prediction_100k_csv", {
            "rate_hba1c_ge_6_5_pct": round(hba1c_hi, 2),
            "rate_hba1c_lt_5_7_pct": round(hba1c_lo, 2),
            "baseline_rate_pct": round(base_rate, 2)
        })

    # --- CSV 4: CDC BRFSS 253k Health Indicators ---
    p_brfss = os.path.join(EXP_CSV_DIR, "diabetes_brfss_binary_253k.csv")
    if os.path.exists(p_brfss):
        df = pd.read_csv(p_brfss)
        risk_cols = [
            ("HighBP", "COM_Hypertension", "Comorbidity", "Tăng huyết áp (HighBP)", "DONG_MAC_VA_TANG_NGUY_CO"),
            ("HighChol", "COM_High_Cholesterol", "Comorbidity", "Rối loạn mỡ máu (High Cholesterol)", "DONG_MAC_VA_TANG_NGUY_CO"),
            ("Stroke", "COM_Stroke", "Complication", "Đột quỵ não (Stroke)", "LA_BIEN_CHUNG_HOAC_DONG_MAC"),
            ("HeartDiseaseorAttack", "COM_Heart_Disease", "Comorbidity", "Bệnh tim mạch / Nhồi máu cơ tim", "DONG_MAC_VA_TANG_NGUY_CO"),
            ("DiffWalk", "SYM_Difficulty_Walking", "Symptom", "Khó khăn khi đi lại / Đau cách hồi", "CO_TRIEU_CHUNG_BIEN_CHUNG"),
            ("Smoker", "LIFE_Smoking", "LifestyleFactor", "Hút thuốc lá (Smoking)", "LA_YEU_TO_NGUY_CO"),
            ("PhysActivity", "LIFE_Physical_Activity", "LifestyleFactor", "Vận động thể lực thường xuyên", "GIAM_NGUY_CO_BENH"),
            ("Fruits", "LIFE_Fruits_Intake", "LifestyleFactor", "Ăn trái cây hằng ngày", "GIAM_NGUY_CO_BENH"),
            ("Veggies", "LIFE_Veggies_Intake", "LifestyleFactor", "Ăn rau xanh hằng ngày", "GIAM_NGUY_CO_BENH"),
        ]
        for col, nid, lbl, vname, rtype in risk_cols:
            r_1 = float(df[df[col] == 1]["Diabetes_binary"].mean() * 100.0)
            r_0 = float(df[df[col] == 0]["Diabetes_binary"].mean() * 100.0)
            rr = round(r_1 / max(r_0, 1e-6), 2)
            add_node(nid, ["MedicalEntity", lbl], {
                "name": vname,
                "english_name": col,
                "domain": "Diabetes",
                "type": lbl
            })
            add_rel(nid, rtype, "Diabetes_Mellitus", {
                "diabetes_rate_when_present_pct": round(r_1, 2),
                "diabetes_rate_when_absent_pct": round(r_0, 2),
                "risk_ratio": rr,
                "cohort_n": int(len(df)),
                "source": "diabetes_brfss_binary_253k.csv",
                "description": f"CDC BRFSS (253,680 người): tỷ lệ ĐTĐ khi có={r_1:.2f}% vs không={r_0:.2f}% (RR={rr}x)"
            })
            add_rel(nid, "MINED_FROM_CSV", "DS_diabetes_brfss_binary_253k_csv", {"cohort_n": int(len(df))})

    # --- CSV 5: 130 US Hospitals (101k Encounters: Thuốc & Tái nhập viện) ---
    p_hosp = os.path.join(DATASETS_DIR, "diabetes_130_us_hospitals.csv")
    if os.path.exists(p_hosp):
        df = pd.read_csv(p_hosp)
        df["readmit_30d"] = (df["readmitted"].astype(str).str.strip() == "<30").astype(int)
        med_cols = [
            ("metformin", "Metformin", "Biguanide (Thuốc đầu tay giảm đề kháng insulin)"),
            ("insulin", "Insulin", "Insulin ngoại sinh kiểm soát đường huyết trực tiếp"),
            ("glipizide", "Glipizide", "Sulfonylurea kích thích tụy tiết insulin"),
            ("glyburide", "Glyburide", "Sulfonylurea thế hệ 2"),
            ("glimepiride", "Glimepiride", "Sulfonylurea thế hệ mới giảm nguy cơ hạ đường huyết hơn Glyburide"),
            ("pioglitazone", "Pioglitazone", "Thiazolidinedione (TZD) tăng nhạy cảm insulin"),
            ("rosiglitazone", "Rosiglitazone", "Thiazolidinedione (TZD)"),
            ("repaglinide", "Repaglinide", "Meglitinide kích thích tiết insulin nhanh theo bữa ăn"),
            ("acarbose", "Acarbose", "Ức chế alpha-glucosidase làm chậm hấp thu tinh bột ở ruột"),
        ]
        for col, mname, desc in med_cols:
            if col not in df.columns:
                continue
            used = df[df[col].astype(str) != "No"]
            n_used = int(len(used))
            if n_used == 0:
                continue
            readmit_rate = float(used["readmit_30d"].mean() * 100.0)
            mid = slugify_id(mname)
            add_node(mid, ["MedicalEntity", "Medication"], {
                "name": mname,
                "english_name": col,
                "drug_class": desc,
                "domain": "Diabetes",
                "type": "Medication"
            })
            add_rel(mid, "DIEU_TRI_TAI_BENH_VIEN", "Diabetes_Mellitus", {
                "encounters_count": n_used,
                "readmit_30d_pct": round(readmit_rate, 2),
                "cohort_n": int(len(df)),
                "source": "diabetes_130_us_hospitals.csv",
                "description": f"{desc}. Ghi nhận {n_used:,} lượt kê đơn trong 101,766 ca nội trú; tỷ lệ tái nhập viện <30 ngày = {readmit_rate:.2f}%"
            })
            add_rel(mid, "MINED_FROM_CSV", "DS_diabetes_130_us_hospitals_csv", {"encounters_count": n_used})

    # --- CSV 6: Pima Indians Diabetes (768 ca) ---
    p_pima = os.path.join(DATASETS_DIR, "diabetes_pima.csv")
    if os.path.exists(p_pima):
        df = pd.read_csv(p_pima)
        glu_pos = float(df[df["Outcome"] == 1]["Glucose"].replace(0, np.nan).mean())
        glu_neg = float(df[df["Outcome"] == 0]["Glucose"].replace(0, np.nan).mean())
        add_node("BIO_Glucose", ["MedicalEntity", "Biomarker"], {
            "name": "Glucose huyết tương",
            "english_name": "Glucose",
            "unit": "mg/dL",
            "domain": "Diabetes",
            "type": "Biomarker"
        })
        add_rel("Diabetes_Mellitus", "CO_CHI_SO_XET_NGHIEM", "BIO_Glucose", {
            "mean_diabetic_pima": round(glu_pos, 1),
            "mean_normal_pima": round(glu_neg, 1),
            "unit": "mg/dL",
            "cohort_n": int(len(df)),
            "source": "diabetes_pima.csv",
            "description": f"Pima (768 ca): Glucose TB nhóm ĐTĐ = {glu_pos:.1f} mg/dL vs khỏe = {glu_neg:.1f} mg/dL"
        })
        add_rel("BIO_Glucose", "MINED_FROM_CSV", "DS_diabetes_pima_csv", {"cohort_n": int(len(df))})

    # --- Bổ sung Bản thể học & Luật an toàn y khoa ADA 2024 / QĐ 5481 BYT ---
    add_node("Suy_than_man_eGFR_duoi_30", ["MedicalEntity", "Complication"], {
        "name": "Suy thận mạn nặng (eGFR < 30 mL/phút/1.73m²)",
        "domain": "Diabetes",
        "type": "Complication"
    })
    add_node("Suy_tim_NYHA_III_IV", ["MedicalEntity", "Complication"], {
        "name": "Suy tim sung huyết nặng (NYHA III-IV)",
        "domain": "Diabetes",
        "type": "Complication"
    })
    add_node("Ha_duong_huyet_cap", ["MedicalEntity", "Complication"], {
        "name": "Hạ đường huyết cấp (< 70 mg/dL) - Quy tắc 15-15",
        "domain": "Diabetes",
        "type": "Complication"
    })
    add_node("Vong_mac_dai_thao_duong", ["MedicalEntity", "Complication"], {
        "name": "Bệnh võng mạc đái tháo đường (Nguy cơ mù lòa)",
        "domain": "Diabetes",
        "type": "Complication"
    })
    add_node("Ban_chan_dai_thao_duong", ["MedicalEntity", "Complication"], {
        "name": "Biến chứng bàn chân đái tháo đường & Thần kinh ngoại biên",
        "domain": "Diabetes",
        "type": "Complication"
    })

    add_rel("Metformin", "CHONG_CHI_DINH_VOI", "Suy_than_man_eGFR_duoi_30", {
        "severity": "CRITICAL",
        "source": "ADA 2024 & QĐ 5481/BYT",
        "description": "Chống chỉ định tuyệt đối Metformin khi eGFR < 30 mL/phút/1.73m² do nguy cơ nhiễm toan acid lactic tử vong"
    })
    add_rel("Pioglitazone", "CHONG_CHI_DINH_VOI", "Suy_tim_NYHA_III_IV", {
        "severity": "CRITICAL",
        "source": "ADA 2024",
        "description": "Chống chỉ định nhóm TZD (Pioglitazone) ở bệnh nhân suy tim NYHA III-IV do gây giữ nước làm nặng suy tim"
    })
    add_rel("Insulin", "CO_THE_GAY_BIEN_CHUNG", "Ha_duong_huyet_cap", {
        "severity": "HIGH",
        "source": "ADA 2024",
        "description": "Quá liều Insulin hoặc bỏ bữa gây hạ đường huyết (<70 mg/dL); xử trí ngay bằng Quy tắc 15-15"
    })
    add_rel("Diabetes_Mellitus", "NGUY_CO_BIEN_CHUNG_MAN", "Suy_than_man_eGFR_duoi_30", {
        "source": "ADA 2024 / WHO",
        "description": "Biến chứng vi mạch cầu thận do tăng đường huyết kéo dài"
    })
    add_rel("Diabetes_Mellitus", "NGUY_CO_BIEN_CHUNG_MAN", "Vong_mac_dai_thao_duong", {
        "source": "ADA 2024 / WHO",
        "description": "Tổn thương vi mạch võng mạc gây giảm thị lực và mù lòa"
    })
    add_rel("Diabetes_Mellitus", "NGUY_CO_BIEN_CHUNG_MAN", "Ban_chan_dai_thao_duong", {
        "source": "ADA 2024 / WHO",
        "description": "Biến chứng thần kinh ngoại biên kết hợp thiếu máu chi dẫn đến loét bàn chân lâu lành"
    })

    return nodes, rels


# ==============================================================================
# 2. TRÍCH XUẤT VĂN BẢN TỪ CÁC FILE PDF THẬT -> CORPUS V2 + DOCUMENT CHUNKS
# ==============================================================================
# Đọc tập từ điển liên kết PDF -> Thực thể Neo4j từ Single Source of Truth
try:
    from scripts.medical_lexicon import get_pdf_entity_keywords as _get_pdf_entity_keywords
except ImportError:
    from medical_lexicon import get_pdf_entity_keywords as _get_pdf_entity_keywords

ENTITY_KEYWORDS = _get_pdf_entity_keywords()


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) < 120:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        if end < len(text):
            last_dot = text.rfind(".", start + chunk_size // 2, end)
            if last_dot != -1:
                end = last_dot + 1
        seg = text[start:end].strip()
        if len(seg) >= 120:
            chunks.append(seg)
        if end >= len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks


def extract_pdf_knowledge(nodes, rels):
    pdf_chunks = []
    pdf_files = sorted([f for f in os.listdir(PDF_DIR) if f.lower().endswith(".pdf")])

    for fname in pdf_files:
        fpath = os.path.join(PDF_DIR, fname)
        doc = fitz.open(fpath)
        total_pages = len(doc)
        total_chars = 0
        file_chunks = 0

        pdf_id = "PDF_" + slugify_id(fname)
        nodes[pdf_id] = {
            "id": pdf_id,
            "labels": ["PDFDocument"],
            "props": {
                "name": fname,
                "pages": total_pages,
                "path": fpath,
                "domain": "Diabetes",
                "source_type": "Official_Medical_PDF"
            }
        }

        for pno in range(total_pages):
            raw_txt = doc[pno].get_text("text").strip()
            total_chars += len(raw_txt)
            if len(raw_txt) < 120:
                continue
            for idx, seg in enumerate(chunk_text(raw_txt)):
                cid = f"CHUNK_{slugify_id(fname)}_p{pno+1}_{idx+1}"
                low = seg.lower()
                matched_entities = [eid for eid, kws in ENTITY_KEYWORDS.items() if any(kw in low for kw in kws) and eid in nodes]

                # Giới hạn tạo node chunk trên đồ thị cho các đoạn chứa thực thể y khoa thực sự (tránh rác mục lục)
                if not matched_entities:
                    continue

                nodes[cid] = {
                    "id": cid,
                    "labels": ["DocumentChunk"],
                    "props": {
                        "name": f"{fname} (Trang {pno+1})",
                        "pdf_file": fname,
                        "page": pno + 1,
                        "content": seg,
                        "domain": "Diabetes"
                    }
                }
                rels.append({
                    "src": pdf_id,
                    "type": "HAS_CHUNK",
                    "dst": cid,
                    "props": {"page": pno + 1}
                })
                for eid in matched_entities:
                    rels.append({
                        "src": cid,
                        "type": "MENTIONS",
                        "dst": eid,
                        "props": {"pdf_file": fname, "page": pno + 1}
                    })

                pdf_chunks.append({
                    "id": cid,
                    "title": f"{fname} - Trang {pno+1}",
                    "category": "CDC_PDF_Guideline",
                    "domain": "Diabetes",
                    "source": fname,
                    "page": pno + 1,
                    "entities": matched_entities,
                    "content": seg
                })
                file_chunks += 1
        doc.close()
        print(f"[PDF EXTRACT] {fname}: {total_pages} trang, {total_chars:,} ký tự -> {file_chunks} chunks liên kết thực thể")

    # Hợp nhất với diabetes_corpus.json tiếng Việt sẵn có thành diabetes_corpus_v2.json
    base_corpus_path = os.path.join(KG_DIR, "diabetes_corpus.json")
    combined = []
    if os.path.exists(base_corpus_path):
        with open(base_corpus_path, "r", encoding="utf-8") as f:
            combined.extend(json.load(f))
    combined.extend(pdf_chunks)

    corpus_v2_path = os.path.join(KG_DIR, "diabetes_corpus_v2.json")
    with open(corpus_v2_path, "w", encoding="utf-8") as f:
        json.dump(combined, f, ensure_ascii=False, indent=2)
    print(f"-> Đã lưu RAG Corpus v2: {corpus_v2_path} ({len(combined)} tài liệu/chunks)")
    return pdf_chunks


# ==============================================================================
# 3. XUẤT FILE CYPHER ĐỘC LẬP & PAYLOAD ĐẨY NEO4J
# ==============================================================================
def write_cypher_and_payload(nodes, rels):
    lines = [
        "// ==============================================================================",
        "// BÀI TẬP LỚN PHÁT TRIỂN HỆ THỐNG THÔNG MINH - ĐỒ THỊ TRI THỨC ĐÁI THÁO ĐƯỜNG V2",
        "// TỔNG HỢP TỪ: 7 BỘ CSV LÂM SÀNG (>711K BẢN GHI) + 5 FILE PDF Y KHOA CDC + ADA/BYT",
        "// ==============================================================================",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (e:MedicalEntity) REQUIRE e.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (d:DatasetSource) REQUIRE d.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (p:PDFDocument) REQUIRE p.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (c:DocumentChunk) REQUIRE c.id IS UNIQUE;",
        "CREATE INDEX IF NOT EXISTS FOR (e:MedicalEntity) ON (e.name);",
        ""
    ]

    for nid, n in nodes.items():
        primary_label = n["labels"][0]
        extra_labels = n["labels"][1:]
        set_items = []
        if extra_labels:
            set_items.append("n:" + ":".join(extra_labels))
        for k, v in n["props"].items():
            if k == "id":
                continue
            if isinstance(v, (int, float)):
                set_items.append(f"n.{k} = {v}")
            else:
                set_items.append(f"n.{k} = '{cypher_escape(v)}'")
        set_clause = f" ON CREATE SET {', '.join(set_items)}" if set_items else ""
        lines.append(f"MERGE (n:{primary_label} {{id: '{cypher_escape(nid)}'}}) {set_clause.strip()};")

    lines.append("")
    lines.append("// --- QUAN HỆ NGỮ NGHĨA VÀ THỐNG KÊ THỰC NGHIỆM ---")
    for r in rels:
        src = cypher_escape(r["src"])
        dst = cypher_escape(r["dst"])
        rtype = r["type"]
        merge_key = ""
        if "source" in r["props"]:
            merge_key = f" {{source: '{cypher_escape(r['props']['source'])}'}}"
        set_parts = []
        for k, v in r["props"].items():
            if k == "source" and merge_key:
                continue
            if isinstance(v, (int, float)):
                set_parts.append(f"r.{k} = {v}")
            else:
                set_parts.append(f"r.{k} = '{cypher_escape(v)}'")
        set_clause = f" ON CREATE SET {', '.join(set_parts)}" if set_parts else ""
        lines.append(f"MATCH (a {{id: '{src}'}}), (b {{id: '{dst}'}}) MERGE (a)-[r:{rtype}{merge_key}]->(b){set_clause};")

    cypher_text = "\n".join(lines)

    out_paths = [
        os.path.join(BASE_DIR, "db_diabet_v2.cypher"),
        os.path.join(BASE_DIR, "db_diabet.cypher"),
        os.path.join(ROOT_DIR, "db_diabet.cypher"),
    ]
    try:
        os.makedirs(r"C:\db_diabet", exist_ok=True)
        out_paths.append(r"C:\db_diabet\db_diabet.cypher")
    except Exception:
        pass
    try:
        with open(r"C:\db_diabet.cypher", "a", encoding="utf-8"):
            pass
        out_paths.append(r"C:\db_diabet.cypher")
    except Exception:
        pass

    for p in out_paths:
        try:
            with open(p, "w", encoding="utf-8") as f:
                f.write(cypher_text)
            print(f"-> Đã xuất Cypher ({len(lines):,} dòng, {os.path.getsize(p)/1024:.1f} KB): {p}")
        except Exception as exc:
            print(f"[Cảnh báo] Không thể ghi {p}: {exc}")

    # Lưu payload JSON phục vụ nạp UNWIND cực nhanh qua Python driver
    payload = {
        "nodes": list(nodes.values()),
        "rels": rels
    }
    payload_path = os.path.join(KG_DIR, "kg_v2_payload.json")
    with open(payload_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"-> Đã lưu Neo4j UNWIND payload: {payload_path} ({len(nodes)} nodes, {len(rels)} relationships)")


def merge_ada_core_kb(nodes, rels):
    """Hợp nhất 27 thực thể quy tắc ADA 2024/BYT & dinh dưỡng GI và bắc cầu liên kết sang đồ thị CSV/PDF."""
    snap_path = os.path.join(KG_DIR, "ada_core_kb_snapshot.json")
    if not os.path.exists(snap_path):
        return 0, 0
    with open(snap_path, "r", encoding="utf-8") as f:
        snap = json.load(f)

    added_n, added_r = 0, 0
    for n in snap.get("nodes", []):
        nid = n["id"]
        if nid not in nodes:
            props = dict(n.get("props", {}))
            props.pop("id", None)
            props.setdefault("domain", "Diabetes")
            nodes[nid] = {
                "id": nid,
                "labels": n.get("labels", ["MedicalEntity", "MedicalKnowledgeEntity"]),
                "props": props,
            }
            added_n += 1

    for r in snap.get("rels", []):
        if r["src"] in nodes and r["dst"] in nodes:
            rels.append({
                "src": r["src"],
                "type": r["type"],
                "dst": r["dst"],
                "props": dict(r.get("props", {})),
            })
            added_r += 1

    bridges = [
        ("Dai_thao_duong_Type_1", "KB_DIAB_TYPE1", "Liên kết thực thể chuẩn ADA/BYT với phân lớp bệnh Type 1"),
        ("Dai_thao_duong_Type_2", "KB_DIAB_TYPE2", "Liên kết thực thể chuẩn ADA/BYT với phân lớp bệnh Type 2"),
        ("Prediabetes", "KB_PREDIABETES", "Liên kết thực thể chuẩn ADA/BYT với Tiền đái tháo đường"),
        ("Metformin", "KB_DRUG_METFORMIN", "Liên kết dữ liệu kê đơn Metformin (101k ca bệnh viện) với phác đồ ADA 2024"),
        ("Insulin", "KB_DRUG_INSULIN", "Liên kết dữ liệu kê đơn Insulin (101k ca bệnh viện) với phác đồ ADA 2024"),
        ("Suy_than_man_eGFR_duoi_30", "KB_NEPHROPATHY", "Liên kết biến chứng thận CSV/PDF với quy tắc eGFR < 30"),
        ("Vong_mac_dai_thao_duong", "KB_RETINOPATHY", "Liên kết biến chứng võng mạc với quy tắc lâm sàng ADA"),
        ("Ban_chan_dai_thao_duong", "KB_FOOT_ULCER", "Liên kết biến chứng bàn chân đái tháo đường với hướng dẫn ADA"),
        ("Ha_duong_huyet_cap", "KB_HYPO_EMERGENCY", "Liên kết hạ đường huyết cấp với quy tắc xử trí 15-15"),
    ]
    for src, dst, desc in bridges:
        if src in nodes and dst in nodes:
            rels.append({
                "src": src,
                "type": "EQUIVALENT_TO",
                "dst": dst,
                "props": {"description": desc, "source": "Ontology_Bridge_V2"},
            })
            added_r += 1
    return added_n, added_r


def main():
    print("=" * 72)
    print("XÂY DỰNG KNOWLEDGE GRAPH & CYPHER V2 TỪ 7 CSV + 5 PDF Y KHOA")
    print("=" * 72)
    nodes, rels = mine_csv_knowledge()
    print(f"[CSV MINING] Thu được {len(nodes)} nodes, {len(rels)} relationships từ 7 file CSV + Ontology")
    extract_pdf_knowledge(nodes, rels)
    an, ar = merge_ada_core_kb(nodes, rels)
    print(f"[ADA/BYT CORE KB] Hợp nhất {an} nodes + {ar} relationships quy tắc lâm sàng & cầu nối")
    print(f"[TOTAL KG V2] Tổng cộng {len(nodes)} nodes, {len(rels)} relationships")
    write_cypher_and_payload(nodes, rels)


if __name__ == "__main__":
    main()
