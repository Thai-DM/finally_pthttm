# -*- coding: utf-8 -*-
"""
Script: download_expanded_diabetes_data.py
Mục đích: Tải về nhiều bộ dữ liệu CSV lâm sàng/dịch tễ liên quan đến Đái tháo đường
và các tài liệu PDF y khoa chính thống (CDC/WHO/NIH) để xây dựng Knowledge Graph & RAG v2.
"""

import os
import sys
import json
import requests
import fitz  # PyMuPDF
import pandas as pd

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASETS_DIR = os.path.join(BASE_DIR, 'datasets')
EXP_CSV_DIR = os.path.join(DATASETS_DIR, 'diabetes_expanded')
PDF_DIR = os.path.join(DATASETS_DIR, 'pdfs')
os.makedirs(EXP_CSV_DIR, exist_ok=True)
os.makedirs(PDF_DIR, exist_ok=True)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

CSV_SOURCES = [
    {
        "filename": "diabetes_early_stage_symptoms.csv",
        "url": "https://raw.githubusercontent.com/sandibaeva52/Early-stage-diabetes-risk-prediction-analysis/main/diabetes_data_upload.csv",
        "desc": "UCI/Sylhet Early Stage Diabetes Risk Prediction (17 triệu chứng lâm sàng)"
    },
    {
        "filename": "diabetes_iraqi_lab_hba1c_renal.csv",
        "url": "https://raw.githubusercontent.com/Atharvkale/Diabetes_Prediction/main/Dataset_of_Diabetes.csv",
        "desc": "Iraqi Medical City Lab Dataset (HbA1c, Urea, Cr thận, Cholesterol, TG, HDL, LDL, VLDL, BMI)"
    },
    {
        "filename": "diabetes_prediction_100k.csv",
        "url": "https://raw.githubusercontent.com/NANITH777/Diabetes-Prediction-ID3_Alg-ML-Models/main/diabetes_prediction_dataset.csv",
        "desc": "100k EHR Diabetes Prediction (Age, Hypertension, Heart Disease, Smoking, BMI, HbA1c, Glucose)"
    },
    {
        "filename": "diabetes_brfss_binary_253k.csv",
        "url": "https://raw.githubusercontent.com/Helmy2/Diabetes-Health-Indicators/main/diabetes_binary_health_indicators_BRFSS2015.csv",
        "desc": "CDC BRFSS 2015 Binary Diabetes Health Indicators (253k mẫu lối sống & bệnh nền)"
    },
    {
        "filename": "diabetes_brfss_012_253k.csv",
        "url": "https://raw.githubusercontent.com/hnayani26/Diabetes-Dataset-Analysis-R/main/diabetes_012_health_indicators_BRFSS2015.csv",
        "desc": "CDC BRFSS 2015 3-Class (Khỏe mạnh / Tiền đái tháo đường / Đái tháo đường)"
    },
]

PDF_SOURCES = [
    {
        "filename": "CDC_Preventing_Type2_Diabetes.pdf",
        "url": "https://stacks.cdc.gov/view/cdc/251735/cdc_251735_DS1.pdf",
        "desc": "CDC: On Your Way to Preventing Type 2 Diabetes"
    },
    {
        "filename": "CDC_Diabetes_Kickstart_Healthy_Eating.pdf",
        "url": "https://stacks.cdc.gov/view/cdc/251704/cdc_251704_DS1.pdf",
        "desc": "CDC: Diabetes Kickstart - Healthy Eating & Carb Management"
    },
    {
        "filename": "CDC_4_Steps_Manage_Diabetes_For_Life.pdf",
        "url": "https://stacks.cdc.gov/view/cdc/55506/cdc_55506_DS1.pdf",
        "desc": "CDC/NIH: 4 Steps to Manage Your Diabetes for Life"
    },
    {
        "filename": "CDC_National_Diabetes_Statistics_2020.pdf",
        "url": "https://stacks.cdc.gov/view/cdc/85309/cdc_85309_DS1.pdf",
        "desc": "CDC: National Diabetes Statistics Report (Epidemiology & Complications)"
    },
    {
        "filename": "CDC_National_Diabetes_Statistics_2024.pdf",
        "url": "https://stacks.cdc.gov/view/cdc/148231/cdc_148231_DS1.pdf",
        "desc": "CDC: National Diabetes Statistics Report (Latest)"
    },
]


def download_file(url: str, dest_path: str, expect_pdf: bool = False) -> bool:
    try:
        with requests.get(url, stream=True, allow_redirects=True, timeout=60, headers=HEADERS) as r:
            if r.status_code != 200:
                print(f"  [SKIP] HTTP {r.status_code} for {url}")
                return False
            tmp_path = dest_path + ".part"
            with open(tmp_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=65536):
                    if chunk:
                        f.write(chunk)
        if expect_pdf:
            with open(tmp_path, 'rb') as f:
                sig = f.read(8)
            if not sig.startswith(b'%PDF-'):
                print(f"  [SKIP] Không phải file PDF hợp lệ (header={sig!r}): {url}")
                os.remove(tmp_path)
                return False
        if os.path.exists(dest_path):
            os.remove(dest_path)
        os.rename(tmp_path, dest_path)
        return True
    except Exception as e:
        print(f"  [ERR] {url}: {e}")
        return False


def main():
    manifest = {"csvs": [], "pdfs": []}

    print("=" * 72)
    print("1. TẢI CÁC BỘ DỮ LIỆU CSV LIÊN QUAN ĐẾN ĐÁI THÁO ĐƯỜNG")
    print("=" * 72)

    # Thêm các CSV sẵn có vào manifest
    existing_csvs = [
        ("diabetes_pima.csv", os.path.join(DATASETS_DIR, "diabetes_pima.csv"), "Pima Indians Diabetes (768 mẫu, 8 đặc trưng sinh học)"),
        ("diabetes_130_us_hospitals.csv", os.path.join(DATASETS_DIR, "diabetes_130_us_hospitals.csv"), "130-US Hospitals Diabetes Encounters (101k ca, ICD-9, 24 thuốc, tái nhập viện)")
    ]
    for fname, path, desc in existing_csvs:
        if os.path.exists(path):
            df = pd.read_csv(path, nrows=5)
            row_count = sum(1 for _ in open(path, 'r', encoding='utf-8', errors='ignore')) - 1
            manifest["csvs"].append({
                "filename": fname,
                "path": path,
                "rows": row_count,
                "cols": len(df.columns),
                "columns": list(df.columns),
                "desc": desc,
                "origin": "existing"
            })
            print(f"[SẴN CÓ] {fname}: {row_count:,} dòng, {len(df.columns)} cột")

    for item in CSV_SOURCES:
        dest = os.path.join(EXP_CSV_DIR, item["filename"])
        if os.path.exists(dest) and os.path.getsize(dest) > 500:
            ok = True
            print(f"[ĐÃ TẢI] {item['filename']}")
        else:
            print(f"[ĐANG TẢI] {item['filename']} ...")
            ok = download_file(item["url"], dest, expect_pdf=False)
        if ok:
            df_head = pd.read_csv(dest, nrows=5)
            row_count = sum(1 for _ in open(dest, 'r', encoding='utf-8', errors='ignore')) - 1
            size_mb = os.path.getsize(dest) / (1024 * 1024)
            manifest["csvs"].append({
                "filename": item["filename"],
                "path": dest,
                "rows": row_count,
                "cols": len(df_head.columns),
                "columns": list(df_head.columns),
                "desc": item["desc"],
                "url": item["url"],
                "origin": "downloaded"
            })
            print(f"  -> OK: {row_count:,} dòng, {len(df_head.columns)} cột ({size_mb:.2f} MB)")

    print("\n" + "=" * 72)
    print("2. TẢI CÁC TÀI LIỆU PDF Y KHOA CHÍNH THỐNG")
    print("=" * 72)

    for item in PDF_SOURCES:
        dest = os.path.join(PDF_DIR, item["filename"])
        if os.path.exists(dest) and os.path.getsize(dest) > 10000:
            ok = True
            print(f"[ĐÃ TẢI] {item['filename']}")
        else:
            print(f"[ĐANG TẢI] {item['filename']} ...")
            ok = download_file(item["url"], dest, expect_pdf=True)
        if ok:
            try:
                doc = fitz.open(dest)
                pages = len(doc)
                sample_txt = doc[0].get_text("text").strip()[:120].replace("\n", " ")
                doc.close()
                size_mb = os.path.getsize(dest) / (1024 * 1024)
                manifest["pdfs"].append({
                    "filename": item["filename"],
                    "path": dest,
                    "pages": pages,
                    "size_mb": round(size_mb, 2),
                    "desc": item["desc"],
                    "url": item["url"]
                })
                print(f"  -> OK: {pages} trang ({size_mb:.2f} MB) | Trích: {sample_txt[:80]}...")
            except Exception as e:
                print(f"  [ERR] Lỗi đọc PDF {item['filename']}: {e}")

    manifest_path = os.path.join(EXP_CSV_DIR, "data_manifest.json")
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("\n-> Đã lưu danh mục dữ liệu tại:", manifest_path)


if __name__ == "__main__":
    main()
