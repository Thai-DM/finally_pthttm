# -*- coding: utf-8 -*-
"""
Script: generate_cypher_dump.py
Mục đích: Xuất toàn bộ cấu trúc Schema, Tri thức Y khoa (ADA 2024 & BYT) và Dữ liệu Lâm sàng
ra file kịch bản Cypher chuẩn (.cypher) để nộp cho Giảng viên.
Tương đương với file .sql trong các hệ quản trị CSDL quan hệ.
"""

import os
import sys
import json
import pandas as pd

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_CYPHER = os.path.join(BASE_DIR, 'diabetes_knowledge_graph.cypher')
CSV_PATH = os.path.join(BASE_DIR, 'datasets', 'diabetes_130_us_hospitals.csv')

# Nạp triplets từ expand_and_ingest_diabetes_neo4j.py
sys.path.insert(0, os.path.join(BASE_DIR, 'scripts'))
from expand_and_ingest_diabetes_neo4j import COMPREHENSIVE_TRIPLETS
from ingest_heavy_diabetes_graph import ICD9_DESCRIPTIONS, get_diag_name

def escape_str(s):
    if not isinstance(s, str):
        s = str(s)
    return s.replace('\\', '\\\\').replace("'", "\\'").replace('"', '\\"').replace('\n', ' ')

def main():
    print(f"Đang tạo file Cypher: {OUTPUT_CYPHER} ...")
    lines = []

    # Header
    lines.append("// ==============================================================================")
    lines.append("// BÀI TẬP TIỂU LUẬN: HỆ THỐNG THÔNG MINH - ĐỒ THỊ TRI THỨC Y KHOA ĐÁI THÁO ĐƯỜNG")
    lines.append("// CƠ SỞ DỮ LIỆU ĐỒ THỊ: NEO4J GRAPH DATABASE (CYPHER SCRIPT DUMP)")
    lines.append("// Tiêu chuẩn: Hướng dẫn ADA Standards of Care 2024 & Quyết định 5481/QĐ-BYT")
    lines.append("// Dữ liệu lâm sàng: 130 Bệnh viện Hoa Kỳ (UCI Machine Learning Repository)")
    lines.append("// Định dạng: Tương đương file .sql - Chứa toàn bộ Schema, Nodes & Relationships")
    lines.append("// ==============================================================================\n")

    # 1. Ràng buộc & Chỉ mục
    lines.append("// ------------------------------------------------------------------------------")
    lines.append("// PHẦN 1: THIẾT LẬP RÀNG BUỘC DUY NHẤT VÀ CHỈ MỤC TỐC ĐỘ CAO (INDEXES & CONSTRAINTS)")
    lines.append("// ------------------------------------------------------------------------------")
    constraints = [
        "CREATE CONSTRAINT IF NOT EXISTS FOR (e:MedicalEntity) REQUIRE e.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (d:Diagnosis) REQUIRE d.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (m:Medication) REQUIRE m.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (s:MedicalSpecialty) REQUIRE s.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (l:LabResult) REQUIRE l.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Patient) REQUIRE p.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (k:MedicalKnowledgeEntity) REQUIRE k.id IS UNIQUE;"
    ]
    lines.extend(constraints)
    lines.append("\n")

    # 2. Tri thức Y khoa Chuẩn hóa (Ontology Triplets ADA 2024 & BYT)
    lines.append("// ------------------------------------------------------------------------------")
    lines.append("// PHẦN 2: BẢN THỂ HỌC TRI THỨC Y KHOA CHUYÊN SÂU (MEDICAL KNOWLEDGE ONTOLOGY)")
    lines.append("// Nguồn: Hiệp hội Đái tháo đường Hoa Kỳ (ADA 2024) & Bộ Y tế Việt Nam (QĐ 5481/BYT)")
    lines.append("// ------------------------------------------------------------------------------\n")

    for t in COMPREHENSIVE_TRIPLETS:
        h_id = escape_str(t["head"])
        h_type = escape_str(t["head_type"])
        rel = escape_str(t["relation"])
        t_id = escape_str(t["tail"])
        t_type = escape_str(t["tail_type"])
        desc = escape_str(t["description"])
        src = escape_str(t["source"])
        h_name = escape_str(t["head"].replace('_', ' '))
        t_name = escape_str(t["tail"].replace('_', ' '))

        cypher = (
            f"MERGE (h:MedicalEntity:{h_type} {{id: '{h_id}'}}) "
            f"ON CREATE SET h.name = '{h_name}', h.type = '{h_type}';\n"
            f"MERGE (t:MedicalEntity:{t_type} {{id: '{t_id}'}}) "
            f"ON CREATE SET t.name = '{t_name}', t.type = '{t_type}';\n"
            f"MATCH (h:MedicalEntity {{id: '{h_id}'}}), (t:MedicalEntity {{id: '{t_id}'}}) "
            f"MERGE (h)-[r:{rel}]->(t) "
            f"ON CREATE SET r.description = '{desc}', r.source = '{src}';\n"
        )
        lines.append(cypher)

    # 3. Danh mục thuốc điều trị tiểu đường
    lines.append("// ------------------------------------------------------------------------------")
    lines.append("// PHẦN 3: DANH MỤC THUỐC HẠ ĐƯỜNG HUYẾT VÀ PHÁC ĐỒ ĐIỀU TRỊ CHUẨN (MEDICATIONS)")
    lines.append("// ------------------------------------------------------------------------------\n")
    med_list = [
        ("Metformin", "Thuốc đầu tay (First-line) nhóm Biguanide, giảm tiết glucose ở gan, bảo vệ tim mạch"),
        ("Insulin", "Liệu pháp hormon sống còn cho Type 1 và Type 2 giai đoạn muộn"),
        ("Glimepiride", "Nhóm Sulfonylurea thế hệ 2 kích thích tiết insulin từ tế bào beta tụy"),
        ("Glipizide", "Nhóm Sulfonylurea tác dụng nhanh, kiểm soát đường huyết sau ăn"),
        ("Glyburide", "Nhóm Sulfonylurea tác dụng kéo dài"),
        ("Pioglitazone", "Nhóm Thiazolidinedione (TZD) tăng độ nhạy cảm insulin ngoại biên"),
        ("Rosiglitazone", "Nhóm Thiazolidinedione cải thiện đáp ứng insulin tại mô cơ"),
        ("Repaglinide", "Nhóm Meglitinide kích thích tiết insulin nhanh trong bữa ăn"),
        ("Empagliflozin", "Nhóm ức chế SGLT2 bảo vệ tim mạch và làm chậm suy thận mạn"),
        ("Semaglutide", "Nhóm đồng vận GLP-1 giảm cân mạnh và bảo vệ tim mạch")
    ]
    for med_id, med_desc in med_list:
        lines.append(
            f"MERGE (m:Medication:MedicalEntity {{id: '{med_id}'}}) "
            f"ON CREATE SET m.name = '{med_id}', m.description = '{escape_str(med_desc)}';\n"
        )

    # 4. Danh mục Chẩn đoán mã ICD-9
    lines.append("// ------------------------------------------------------------------------------")
    lines.append("// PHẦN 4: DANH MỤC CHẨN ĐOÁN BỆNH HỌC QUỐC TẾ ICD-9 (DIAGNOSIS CODES)")
    lines.append("// ------------------------------------------------------------------------------\n")
    for code, desc in ICD9_DESCRIPTIONS.items():
        name = f"{code}: {desc}"
        lines.append(
            f"MERGE (d:Diagnosis:MedicalEntity {{id: 'DIAG_{code}'}}) "
            f"ON CREATE SET d.code = '{code}', d.name = '{escape_str(name)}';\n"
        )

    # 5. Danh mục Chuyên khoa y tế & Xét nghiệm
    lines.append("// ------------------------------------------------------------------------------")
    lines.append("// PHẦN 5: CHUYÊN KHOA ĐIỀU TRỊ VÀ KẾT QUẢ XÉT NGHIỆM LÂM SÀNG (SPECIALTIES & LABS)")
    lines.append("// ------------------------------------------------------------------------------\n")
    specs = [
        ("SPEC_InternalMedicine", "Khoa Nội tổng quát (Internal Medicine)"),
        ("SPEC_Cardiology", "Khoa Tim mạch (Cardiology)"),
        ("SPEC_Endocrinology", "Khoa Nội tiết & Đái tháo đường (Endocrinology)"),
        ("SPEC_Emergency_Trauma", "Khoa Cấp cứu & Hồi sức (Emergency/Trauma)"),
        ("SPEC_Family_GeneralPractice", "Khoa Bác sĩ gia đình (Family/General Practice)"),
        ("SPEC_Nephrology", "Khoa Thận học & Lọc máu (Nephrology)")
    ]
    for s_id, s_name in specs:
        lines.append(
            f"MERGE (s:MedicalSpecialty:MedicalEntity {{id: '{s_id}'}}) "
            f"ON CREATE SET s.name = '{escape_str(s_name)}';\n"
        )

    labs = [
        ("LAB_A1C_Norm", "Xét nghiệm HbA1c Bình thường (< 7.0%)", "HbA1c", "Norm"),
        ("LAB_A1C_GT_7", "Xét nghiệm HbA1c Nguy cơ (> 7.0%)", "HbA1c", ">7"),
        ("LAB_A1C_GT_8", "Xét nghiệm HbA1c Kém kiểm soát (> 8.0%)", "HbA1c", ">8"),
        ("LAB_GLU_Norm", "Đường huyết mao mạch bình thường (< 140 mg/dL)", "GlucoseSerum", "Norm"),
        ("LAB_GLU_GT_200", "Đường huyết ngẫu nhiên cao (> 200 mg/dL)", "GlucoseSerum", ">200"),
        ("LAB_GLU_GT_300", "Đường huyết cấp cứu cực cao (> 300 mg/dL)", "GlucoseSerum", ">300")
    ]
    for l_id, l_name, l_type, l_val in labs:
        lines.append(
            f"MERGE (l:LabResult:MedicalEntity {{id: '{l_id}'}}) "
            f"ON CREATE SET l.name = '{escape_str(l_name)}', l.test_type = '{l_type}', l.val = '{l_val}';\n"
        )

    # 6. Dữ liệu Lâm sàng Mẫu của Bệnh nhân (Patients & Relationships)
    lines.append("// ------------------------------------------------------------------------------")
    lines.append("// PHẦN 6: DỮ LIỆU HỒ SƠ BỆNH ÁN THỰC TẾ (PATIENT CLINICAL RECORDS)")
    lines.append("// Trích xuất mẫu chuẩn hóa từ 130 Bệnh viện Hoa Kỳ")
    lines.append("// ------------------------------------------------------------------------------\n")

    if os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH, nrows=150)
        for _, row in df.iterrows():
            p_id = f"P_{row['patient_nbr']}"
            age = escape_str(row['age'])
            gender = escape_str(row['gender'])
            race = escape_str(row['race']) if row['race'] != '?' else 'Unknown'
            time_hosp = row['time_in_hospital']
            num_meds = row['num_medications']
            readm = escape_str(row['readmitted'])

            # Node Patient
            lines.append(
                f"MERGE (p:Patient:MedicalEntity {{id: '{p_id}'}}) "
                f"ON CREATE SET p.name = 'Bệnh nhân {p_id}', p.age = '{age}', p.gender = '{gender}', "
                f"p.race = '{race}', p.time_in_hospital = {time_hosp}, p.num_medications = {num_meds}, "
                f"p.readmitted = '{readm}';\n"
            )

            # Diagnosis edge
            diag_code = str(row['diag_1']).strip()
            if diag_code in ICD9_DESCRIPTIONS:
                d_id = f"DIAG_{diag_code}"
                lines.append(
                    f"MATCH (p:Patient {{id: '{p_id}'}}), (d:Diagnosis {{id: '{d_id}'}}) "
                    f"MERGE (p)-[:MAC_BENH {{type: 'PrimaryDiag'}}]->(d);\n"
                )

            # Medication edge
            for m_col in ['metformin', 'insulin', 'glimepiride', 'glipizide', 'glyburide', 'pioglitazone']:
                val = str(row[m_col]).lower()
                if val in ['yes', 'up', 'down', 'steady']:
                    m_id = m_col.capitalize()
                    lines.append(
                        f"MATCH (p:Patient {{id: '{p_id}'}}), (m:Medication {{id: '{m_id}'}}) "
                        f"MERGE (p)-[:DUNG_THUOC {{status: '{val}'}}]->(m);\n"
                    )

            # Lab edge
            a1c = str(row['A1Cresult'])
            if a1c in ['>8', '>7', 'Norm']:
                l_id = f"LAB_A1C_{a1c.replace('>', 'GT_')}"
                lines.append(
                    f"MATCH (p:Patient {{id: '{p_id}'}}), (l:LabResult {{id: '{l_id}'}}) "
                    f"MERGE (p)-[:CO_KET_QUA_XN]->(l);\n"
                )

    # 7. Các câu truy vấn mẫu cho Thầy chấm điểm
    lines.append("// ------------------------------------------------------------------------------")
    lines.append("// PHẦN 7: CÂU HỎI TRUY VẤN CYPHER MẪU PHỤC VỤ GIẢNG VIÊN ĐÁNH GIÁ VÀ CHẤM ĐIỂM")
    lines.append("// ------------------------------------------------------------------------------\n")
    lines.append("// 1. Thống kê tổng số lượng Node theo từng nhãn thực thể:")
    lines.append("// CALL db.labels() YIELD label")
    lines.append("// MATCH (n) WHERE label in labels(n)")
    lines.append("// RETURN label, count(n) AS SoLuong ORDER BY SoLuong DESC;\n")
    lines.append("// 2. Xem mạng lưới điều trị của Bệnh nhân dùng thuốc Metformin:")
    lines.append("// MATCH (p:Patient)-[r:DUNG_THUOC]->(m:Medication {id: 'Metformin'})")
    lines.append("// RETURN p, r, m LIMIT 25;\n")
    lines.append("// 3. Truy vấn tri thức y khoa ADA: Các biến chứng cấp của Đái tháo đường Type 1:")
    lines.append("// MATCH (d:Disease {id: 'Dai_thao_duong_Type_1'})-[r]->(t)")
    lines.append("// RETURN d.name, type(r), t.name, r.description;\n")

    with open(OUTPUT_CYPHER, 'w', encoding='utf-8') as f:
        for item in lines:
            if not item.endswith('\n'):
                f.write(item + '\n')
            else:
                f.write(item)

    file_size_kb = os.path.getsize(OUTPUT_CYPHER) / 1024
    print(f"✅ ĐÃ TẠO THÀNH CÔNG FILE CYPHER DUMP: {OUTPUT_CYPHER}")
    print(f"   -> Dung lượng: {file_size_kb:.1f} KB")
    print(f"   -> Tổng số dòng lệnh Cypher: {len(lines)}")

if __name__ == '__main__':
    main()
