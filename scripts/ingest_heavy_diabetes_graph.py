# -*- coding: utf-8 -*-
"""
Script: ingest_heavy_diabetes_graph.py
Mục đích: Nạp Đồ Thị Tri Thức Y Tế Quy Mô Lớn (Heavy Medical Knowledge Graph):
- Nguồn dữ liệu: datasets/diabetes_130_us_hospitals.csv (101.766 hồ sơ bệnh án lâm sàng)
- Nạp đồng thời lên CẢ 2 INSTANCE NEO4J AURA CLOUD:
  1. c8f9f820 (AuraDB Professional)
  2. 08029be7 (AuraDB Free - Instance01)
- Quy mô nạp: Hàng nghìn Nút (Bệnh nhân, Chẩn đoán ICD-9, Thuốc, Xét nghiệm, Khoa điều trị)
  và hàng chục nghìn Mối quan hệ lâm sàng thực tế!
"""

import os
import sys
import time
import pandas as pd
from neo4j import GraphDatabase

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, 'datasets', 'diabetes_130_us_hospitals.csv')

INSTANCES = [
    {
        "name": "Instance 1 (c8f9f820 - AuraDB Professional)",
        "uri": "neo4j+s://c8f9f820.databases.neo4j.io",
        "auth": ("neo4j", "J4wukyJ-HAXoTvja8x6hpSm9RmgkvX1dz7lFWwyApR0"),
        "db": "neo4j"
    },
    {
        "name": "Instance 2 (08029be7 - Instance01 AuraDB Free)",
        "uri": "neo4j+s://08029be7.databases.neo4j.io",
        "auth": ("08029be7", "9kqx_kso4fhOQjEgjXRXFMMqI6SzfdW6if3_6NPstwE"),
        "db": "08029be7"
    }
]

# Từ điển ánh xạ ICD-9 sang tên bệnh học tiếng Việt chuẩn
ICD9_DESCRIPTIONS = {
    "250": "Đái tháo đường không biến chứng",
    "250.0": "Đái tháo đường Type 2 ổn định",
    "250.01": "Đái tháo đường Type 1 phụ thuộc Insulin",
    "250.02": "Đái tháo đường Type 2 không kiểm soát",
    "250.1": "Nhiễm toan ceton do đái tháo đường (DKA)",
    "250.2": "Hội chứng tăng áp lực thẩm thấu do tăng đường huyết (HHS)",
    "250.4": "Bệnh thận do đái tháo đường (Diabetic Nephropathy)",
    "250.5": "Bệnh võng mạc đái tháo đường (Diabetic Retinopathy)",
    "250.6": "Bệnh thần kinh ngoại biên do đái tháo đường",
    "250.7": "Biến chứng mạch máu ngoại vi / Bàn chân đái tháo đường",
    "401": "Tăng huyết áp vô căn (Essential Hypertension)",
    "414": "Bệnh động mạch vành xơ vữa (CAD)",
    "428": "Suy tim sung huyết (Congestive Heart Failure)",
    "585": "Bệnh thận mạn tính (Chronic Kidney Disease)",
    "272": "Rối loạn chuyển hóa lipid / Tăng mỡ máu",
    "410": "Nhồi máu cơ tim cấp (Acute Myocardial Infarction)",
    "434": "Tai biến mạch máu não / Đột quỵ thiếu máu cục bộ",
    "496": "Bệnh phổi tắc nghẽn mạn tính (COPD)",
    "682": "Viêm mô tế bào nhiễm trùng da (Cellulitis)"
}

def get_diag_name(code_str: str) -> str:
    if not isinstance(code_str, str) or code_str == '?':
        return "Chưa xác định"
    code = code_str.strip()
    prefix = code.split('.')[0]
    desc = ICD9_DESCRIPTIONS.get(code, ICD9_DESCRIPTIONS.get(prefix, f"Mã bệnh ICD-9 {code}"))
    return f"{code}: {desc}"

def prepare_graph_data(limit_rows: int = 3500):
    print(f"\n1. Đọc và tiền xử lý {limit_rows} hồ sơ bệnh án từ {CSV_PATH}...")
    df = pd.read_csv(CSV_PATH, nrows=limit_rows)

    # 1. Patients
    patients = []
    # 2. Diagnoses
    diagnoses = {}
    # 3. Medications
    med_cols = ['metformin', 'repaglinide', 'glimepiride', 'glipizide', 'glyburide', 'pioglitazone', 'rosiglitazone', 'insulin']
    medications = {m: m.capitalize() for m in med_cols}
    # 4. Specialties
    specialties = set()
    # 5. Lab results
    lab_results = set()

    patient_diag_edges = []
    patient_med_edges = []
    patient_spec_edges = []
    patient_lab_edges = []

    for _, row in df.iterrows():
        p_id = f"P_{row['patient_nbr']}"
        age = row['age']
        gender = row['gender']
        race = row['race'] if row['race'] != '?' else 'Unknown'
        time_hosp = int(row['time_in_hospital'])
        num_meds = int(row['num_medications'])
        readmitted = row['readmitted']

        patients.append({
            "id": p_id,
            "name": f"Bệnh nhân {row['patient_nbr']}",
            "age": age,
            "gender": gender,
            "race": race,
            "time_in_hospital": time_hosp,
            "num_medications": num_meds,
            "readmitted": readmitted
        })

        # Diagnoses (diag_1, diag_2, diag_3)
        for d_col in ['diag_1', 'diag_2', 'diag_3']:
            d_val = str(row[d_col])
            if d_val and d_val != '?':
                code_clean = d_val.replace('.', '_')
                d_id = f"DIAG_{code_clean}"
                if d_id not in diagnoses:
                    diagnoses[d_id] = {
                        "id": d_id,
                        "code": d_val,
                        "name": get_diag_name(d_val)
                    }
                patient_diag_edges.append({
                    "patient_id": p_id,
                    "diag_id": d_id,
                    "type": "CHẨN_ĐOÁN_CHÍNH" if d_col == 'diag_1' else "BỆNH_KÈM_THEO"
                })

        # Medications
        for m in med_cols:
            status = row[m]
            if status in ['Up', 'Down', 'Steady']:
                patient_med_edges.append({
                    "patient_id": p_id,
                    "med_id": m.capitalize(),
                    "dosage_status": status
                })

        # Specialty
        spec = str(row['medical_specialty']) if pd.notna(row['medical_specialty']) else ''
        if spec and spec not in ['?', 'nan', 'None']:
            spec_clean = spec.replace(' ', '_').replace('/', '_')
            spec_id = f"SPEC_{spec_clean}"
            specialties.add((spec_id, spec))
            patient_spec_edges.append({
                "patient_id": p_id,
                "spec_id": spec_id
            })

        # Lab results
        a1c = str(row['A1Cresult']) if pd.notna(row['A1Cresult']) else ''
        if a1c and a1c not in ['None', 'nan', '?']:
            lab_id = f"LAB_A1C_{a1c.replace('>', 'GT_')}"
            lab_name = f"Xét nghiệm HbA1c: {a1c}"
            lab_results.add((lab_id, lab_name, "HbA1c", a1c))
            patient_lab_edges.append({
                "patient_id": p_id,
                "lab_id": lab_id
            })

        glu = str(row['max_glu_serum']) if pd.notna(row['max_glu_serum']) else ''
        if glu and glu not in ['None', 'nan', '?']:
            lab_id = f"LAB_GLU_{glu.replace('>', 'GT_')}"
            lab_name = f"Đường huyết Mao mạch: {glu}"
            lab_results.add((lab_id, lab_name, "GlucoseSerum", glu))
            patient_lab_edges.append({
                "patient_id": p_id,
                "lab_id": lab_id
            })

    print(f"-> Tổng hợp thành công:")
    print(f"   - Bệnh nhân (Patients)     : {len(patients)} nodes")
    print(f"   - Chẩn đoán bệnh (Diagnoses): {len(diagnoses)} nodes")
    print(f"   - Thuốc điều trị (Meds)    : {len(medications)} nodes")
    print(f"   - Khoa điều trị (Specs)    : {len(specialties)} nodes")
    print(f"   - Kết quả XN (Lab Results) : {len(lab_results)} nodes")
    print(f"   - Quan hệ Bệnh nhân -> Bệnh: {len(patient_diag_edges)} edges")
    print(f"   - Quan hệ Bệnh nhân -> Thuốc: {len(patient_med_edges)} edges")
    print(f"   - Quan hệ Bệnh nhân -> Khoa: {len(patient_spec_edges)} edges")
    print(f"   - Quan hệ Bệnh nhân -> XN  : {len(patient_lab_edges)} edges")
    total_edges = len(patient_diag_edges) + len(patient_med_edges) + len(patient_spec_edges) + len(patient_lab_edges)
    total_nodes = len(patients) + len(diagnoses) + len(medications) + len(specialties) + len(lab_results)
    print(f"   => TỔNG CỘNG ĐỒ THỊ: ~{total_nodes:,} NODES VÀ ~{total_edges:,} RELATIONSHIPS!")

    return {
        "patients": patients,
        "diagnoses": list(diagnoses.values()),
        "medications": [{"id": m.capitalize(), "name": m.capitalize()} for m in med_cols],
        "specialties": [{"id": s[0], "name": s[1]} for s in specialties],
        "lab_results": [{"id": l[0], "name": l[1], "test_type": l[2], "val": l[3]} for l in lab_results],
        "patient_diag_edges": patient_diag_edges,
        "patient_med_edges": patient_med_edges,
        "patient_spec_edges": patient_spec_edges,
        "patient_lab_edges": patient_lab_edges
    }

def ingest_to_instance(inst_config, graph_data):
    name = inst_config["name"]
    uri = inst_config["uri"]
    auth = inst_config["auth"]
    db = inst_config["db"]

    print("\n" + "="*70)
    print(f"BẮT ĐẦU NẠP ĐỒ THỊ LÊN: {name}")
    print(f"URI: {uri} (Database: {db})")
    print("="*70)

    try:
        driver = GraphDatabase.driver(uri, auth=auth)
        with driver.session(database=db) as session:
            # 1. Xóa sạch dữ liệu cũ
            print("1. Dọn dẹp dữ liệu cũ...")
            session.run("MATCH (n) DETACH DELETE n")

            # 2. Tạo Indexes tăng tốc UNWIND
            print("2. Khởi tạo Index & Constraints...")
            indexes = [
                "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Patient) REQUIRE p.id IS UNIQUE",
                "CREATE CONSTRAINT IF NOT EXISTS FOR (d:Diagnosis) REQUIRE d.id IS UNIQUE",
                "CREATE CONSTRAINT IF NOT EXISTS FOR (m:Medication) REQUIRE m.id IS UNIQUE",
                "CREATE CONSTRAINT IF NOT EXISTS FOR (s:MedicalSpecialty) REQUIRE s.id IS UNIQUE",
                "CREATE CONSTRAINT IF NOT EXISTS FOR (l:LabResult) REQUIRE l.id IS UNIQUE"
            ]
            for idx_query in indexes:
                try:
                    session.run(idx_query)
                except Exception:
                    pass

            # 3. Nạp Diagnoses
            print(f"3. Nạp {len(graph_data['diagnoses'])} nút Chẩn đoán (ICD-9)...")
            session.run("""
            UNWIND $batch AS row
            MERGE (d:Diagnosis:MedicalEntity {id: row.id})
            ON CREATE SET d.code = row.code, d.name = row.name
            """, batch=graph_data['diagnoses'])

            # 4. Nạp Medications
            print(f"4. Nạp {len(graph_data['medications'])} nút Thuốc Đái tháo đường...")
            session.run("""
            UNWIND $batch AS row
            MERGE (m:Medication:MedicalEntity {id: row.id})
            ON CREATE SET m.name = row.name
            """, batch=graph_data['medications'])

            # 5. Nạp Specialties
            print(f"5. Nạp {len(graph_data['specialties'])} nút Chuyên khoa y tế...")
            session.run("""
            UNWIND $batch AS row
            MERGE (s:MedicalSpecialty:MedicalEntity {id: row.id})
            ON CREATE SET s.name = row.name
            """, batch=graph_data['specialties'])

            # 6. Nạp Lab Results
            print(f"6. Nạp {len(graph_data['lab_results'])} nút Kết quả Xét nghiệm...")
            session.run("""
            UNWIND $batch AS row
            MERGE (l:LabResult:MedicalEntity {id: row.id})
            ON CREATE SET l.name = row.name, l.test_type = row.test_type, l.val = row.val
            """, batch=graph_data['lab_results'])

            # 7. Nạp Patients (Batch 1000)
            print(f"7. Nạp {len(graph_data['patients'])} nút Bệnh nhân thực tế...")
            chunk_size = 1000
            for i in range(0, len(graph_data['patients']), chunk_size):
                chunk = graph_data['patients'][i:i+chunk_size]
                session.run("""
                UNWIND $batch AS row
                MERGE (p:Patient:MedicalEntity {id: row.id})
                ON CREATE SET p.name = row.name, p.age = row.age, p.gender = row.gender,
                              p.race = row.race, p.time_in_hospital = row.time_in_hospital,
                              p.num_medications = row.num_medications, p.readmitted = row.readmitted
                """, batch=chunk)

            # 8. Nạp Quan hệ Patient -> Diagnosed_With
            print(f"8. Nạp {len(graph_data['patient_diag_edges'])} quan hệ [DIAGNOSED_WITH]...")
            for i in range(0, len(graph_data['patient_diag_edges']), chunk_size):
                chunk = graph_data['patient_diag_edges'][i:i+chunk_size]
                session.run("""
                UNWIND $batch AS row
                MATCH (p:Patient {id: row.patient_id})
                MATCH (d:Diagnosis {id: row.diag_id})
                MERGE (p)-[r:MAC_BENH]->(d)
                ON CREATE SET r.type = row.type
                """, batch=chunk)

            # 9. Nạp Quan hệ Patient -> Prescribed
            print(f"9. Nạp {len(graph_data['patient_med_edges'])} quan hệ [PRESCRIBED]...")
            for i in range(0, len(graph_data['patient_med_edges']), chunk_size):
                chunk = graph_data['patient_med_edges'][i:i+chunk_size]
                session.run("""
                UNWIND $batch AS row
                MATCH (p:Patient {id: row.patient_id})
                MATCH (m:Medication {id: row.med_id})
                MERGE (p)-[r:DUNG_THUOC]->(m)
                ON CREATE SET r.dosage_status = row.dosage_status
                """, batch=chunk)

            # 10. Nạp Quan hệ Patient -> Treated_In
            print(f"10. Nạp {len(graph_data['patient_spec_edges'])} quan hệ [TREATED_IN]...")
            for i in range(0, len(graph_data['patient_spec_edges']), chunk_size):
                chunk = graph_data['patient_spec_edges'][i:i+chunk_size]
                session.run("""
                UNWIND $batch AS row
                MATCH (p:Patient {id: row.patient_id})
                MATCH (s:MedicalSpecialty {id: row.spec_id})
                MERGE (p)-[:DIEU_TRI_TAI]->(s)
                """, batch=chunk)

            # 11. Nạp Quan hệ Patient -> Tested
            print(f"11. Nạp {len(graph_data['patient_lab_edges'])} quan hệ [TESTED]...")
            for i in range(0, len(graph_data['patient_lab_edges']), chunk_size):
                chunk = graph_data['patient_lab_edges'][i:i+chunk_size]
                session.run("""
                UNWIND $batch AS row
                MATCH (p:Patient {id: row.patient_id})
                MATCH (l:LabResult {id: row.lab_id})
                MERGE (p)-[:CO_KET_QUA_XN]->(l)
                """, batch=chunk)

            # 12. Kiểm tra số lượng sau nạp
            node_cnt = session.run("MATCH (n) RETURN count(n) AS c").single()["c"]
            rel_cnt = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
            print("\n" + "-"*70)
            print(f"✅ HOÀN TẤT NẠP THÀNH CÔNG CHO: {name}!")
            print(f"   -> TỔNG SỐ NÚT (NODES):         {node_cnt:,}")
            print(f"   -> TỔNG SỐ QUAN HỆ (RELATIONS): {rel_cnt:,}")
            print("-"*70)

        driver.close()
    except Exception as e:
        print(f"❌ LỖI KHI NẠP LÊN {name}: {e}")

def main():
    graph_data = prepare_graph_data(limit_rows=3500)
    for inst in INSTANCES:
        ingest_to_instance(inst, graph_data)

if __name__ == '__main__':
    main()
