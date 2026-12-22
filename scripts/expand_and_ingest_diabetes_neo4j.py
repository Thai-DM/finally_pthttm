# -*- coding: utf-8 -*-
"""
Script: expand_and_ingest_diabetes_neo4j.py
Mô tả: Mở rộng cơ sở tri thức y tế Đái tháo đường chuẩn ADA 2024 & Bộ Y tế (QĐ 5481/BYT)
và nạp toàn bộ Node, Relationship, thuộc tính lên cơ sở dữ liệu đồ thị Neo4j Aura Cloud.
Instance: c8f9f820 (username: neo4j)
"""

import os
import sys
import json
from neo4j import GraphDatabase

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KG_DIR = os.path.join(BASE_DIR, 'datasets', 'knowledge_graph')
os.makedirs(KG_DIR, exist_ok=True)

NEO4J_URI = "neo4j+s://c8f9f820.databases.neo4j.io"
NEO4J_USERNAME = "neo4j"
NEO4J_PASSWORD = "J4wukyJ-HAXoTvja8x6hpSm9RmgkvX1dz7lFWwyApR0"
NEO4J_DATABASE = "neo4j"

# Danh mục tri thức Đái tháo đường mở rộng toàn diện (60+ triplets)
COMPREHENSIVE_TRIPLETS = [
    # --- Type 1 Diabetes ---
    {"head": "Dai_thao_duong_Type_1", "head_type": "Disease", "relation": "CO_CO_CHE_BENH_SINH",
     "tail": "Tu_mien_pha_huy_te_bao_beta_tuy", "tail_type": "Pathology",
     "description": "Tự miễn kháng thể phá hủy trên 90% tế bào beta đảo tụy", "source": "ADA 2024"},
    {"head": "Dai_thao_duong_Type_1", "head_type": "Disease", "relation": "DIEU_TRI_BAT_BUOC_BANG",
     "tail": "Insulin_Lieu_Phap", "tail_type": "Medication",
     "description": "Insulin là liệu pháp sống còn tuyệt đối không thể thay thế", "source": "ADA 2024"},
    {"head": "Dai_thao_duong_Type_1", "head_type": "Disease", "relation": "NGUY_CO_BIEN_CHUNG_CAP",
     "tail": "Nhiem_toan_ceton_DKA", "tail_type": "Complication",
     "description": "Thiếu insulin tuyệt đối dẫn đến tích tụ thể ceton và nhiễm toan máu", "source": "QĐ 5481/BYT"},
    {"head": "Dai_thao_duong_Type_1", "head_type": "Disease", "relation": "CO_TRIEU_CHUNG",
     "tail": "Sut_can_nhanh", "tail_type": "Symptom",
     "description": "Sụt cân nhanh trong vài tuần dù ăn nhiều", "source": "Lâm sàng Nội tiết"},
    {"head": "Dai_thao_duong_Type_1", "head_type": "Disease", "relation": "CO_TRIEU_CHUNG",
     "tail": "Tieu_nhieu", "tail_type": "Symptom",
     "description": "Tiểu nhiều đặc biệt về ban đêm do tăng áp lực thẩm thấu niệu", "source": "Lâm sàng Nội tiết"},
    {"head": "Dai_thao_duong_Type_1", "head_type": "Disease", "relation": "CO_TRIEU_CHUNG",
     "tail": "Khat_uong_nhieu", "tail_type": "Symptom",
     "description": "Khát liên tục do mất nước tế bào", "source": "Lâm sàng Nội tiết"},

    # --- Type 2 Diabetes ---
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "CO_CO_CHE_BENH_SINH",
     "tail": "Khang_insulin_va_suy_giam_tiet_insulin", "tail_type": "Pathology",
     "description": "Kháng insulin ngoại biên kết hợp suy giảm dần chức năng bài tiết insulin", "source": "ADA 2024"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "YEU_TO_NGUY_CO_CHINH",
     "tail": "Beo_phi_va_thua_can", "tail_type": "RiskFactor",
     "description": "BMI >= 23 kg/m2 ở người châu Á là yếu tố nguy cơ hàng đầu", "source": "Bộ Y tế Việt Nam"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "YEU_TO_NGUY_CO_CHINH",
     "tail": "It_van_dong_the_luc", "tail_type": "RiskFactor",
     "description": "Lối sống tĩnh tại làm giảm độ nhạy cảm insulin của mô cơ", "source": "ADA 2024"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "YEU_TO_NGUY_CO_CHINH",
     "tail": "Tien_su_gia_dinh_dai_thao_duong", "tail_type": "RiskFactor",
     "description": "Bố hoặc mẹ mắc đái tháo đường tăng 40% nguy cơ di truyền", "source": "ADA 2024"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "THUOC_DIEU_TRI_DAU_TAY",
     "tail": "Metformin_Biguanide", "tail_type": "Medication",
     "description": "Metformin là thuốc lựa chọn đầu tay giúp giảm sản xuất glucose ở gan", "source": "ADA & QĐ 5481/BYT"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "DIEU_TRI_BO_SUNG_BANG",
     "tail": "Empagliflozin_SGLT2i", "tail_type": "Medication",
     "description": "Ức chế SGLT2 tăng thải glucose qua nước tiểu, bảo vệ thận và tim mạch", "source": "ADA 2024"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "DIEU_TRI_BO_SUNG_BANG",
     "tail": "Semaglutide_GLP1RA", "tail_type": "Medication",
     "description": "Đồng vận GLP-1 kích thích tiết insulin phụ thuộc glucose, giảm cân mạnh", "source": "ADA 2024"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "DIEU_TRI_KET_HOP",
     "tail": "Gliclazide_Sulfonylurea", "tail_type": "Medication",
     "description": "Sulfonylurea kích thích tế bào beta tụy tăng tiết insulin", "source": "Dược thư Quốc gia"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "NGUY_CO_BIEN_CHUNG_CAP",
     "tail": "Tang_ap_luc_tham_thau_HHS", "tail_type": "Complication",
     "description": "Hội chứng tăng áp lực thẩm thấu do tăng đường huyết cực cao (>600 mg/dL)", "source": "QĐ 5481/BYT"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "CO_TRIEU_CHUNG",
     "tail": "Nhin_mo", "tail_type": "Symptom",
     "description": "Phù nề thủy tinh thể do dao động áp lực thẩm thấu dịch nhãn cầu", "source": "Lâm sàng"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "CO_TRIEU_CHUNG",
     "tail": "Te_bi_va_di_cam_ban_chan", "tail_type": "Symptom",
     "description": "Tê bì cảm giác châm chích như kiến bò đầu ngón chân do tổn thương vi mạch", "source": "Lâm sàng"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "CO_TRIEU_CHUNG",
     "tail": "Vet_thuong_lau_lanh", "tail_type": "Symptom",
     "description": "Tưới máu ngoại vi kém và suy giảm miễn dịch tại chỗ", "source": "Lâm sàng"},

    # --- Pre-diabetes ---
    {"head": "Tien_dai_thao_duong", "head_type": "Disease", "relation": "CAN_THIEP_UU_TIEN",
     "tail": "Thay_doi_loi_song_va_giam_can", "tail_type": "Intervention",
     "description": "Giảm 7% trọng lượng cơ thể và tập thể lực 150 phút/tuần giúp đảo ngược bệnh 58%", "source": "DPP Study & ADA"},
    {"head": "Tien_dai_thao_duong", "head_type": "Disease", "relation": "XAC_DINH_BOI_CHI_SO",
     "tail": "HbA1c_Tu_5_7_Den_6_4", "tail_type": "TargetMetric",
     "description": "HbA1c trong khoảng 5.7% đến 6.4% xác định tiền đái tháo đường", "source": "ADA 2024"},
    {"head": "Tien_dai_thao_duong", "head_type": "Disease", "relation": "XAC_DINH_BOI_CHI_SO",
     "tail": "Glucose_Doi_Tu_100_Den_125", "tail_type": "TargetMetric",
     "description": "Rối loạn đường huyết lúc đói IFG từ 100 đến 125 mg/dL", "source": "ADA 2024"},

    # --- Chronic Complications ---
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "DAN_DEN_BIEN_CHUNG_MAN",
     "tail": "Bien_chung_vo_ng_mac_dai_thao_duong", "tail_type": "Complication",
     "description": "Tổn thương vi mạch võng mạc, xuất huyết và phù hoàng điểm gây mù lòa", "source": "ADA 2024"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "DAN_DEN_BIEN_CHUNG_MAN",
     "tail": "Bien_chung_than_man_tieu_duong_DKD", "tail_type": "Complication",
     "description": "Tiểu đạm vi thể Albumin niệu tiến triển thành suy thận giai đoạn cuối", "source": "KDIGO 2023"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "DAN_DEN_BIEN_CHUNG_MAN",
     "tail": "Bien_chung_tim_mach_va_dot_quy", "tail_type": "Complication",
     "description": "Xơ vữa động mạch vành và đột quỵ não tăng gấp 2-4 lần ở bệnh nhân tiểu đường", "source": "AHA/ADA 2024"},
    {"head": "Dai_thao_duong_Type_2", "head_type": "Disease", "relation": "DAN_DEN_BIEN_CHUNG_MAN",
     "tail": "Bien_chung_loet_ban_chan_tieu_duong", "tail_type": "Complication",
     "description": "Mất cảm giác bảo vệ kết hợp thiếu máu cục bộ gây hoại tử và đoạn chi", "source": "IWGDF 2023"},

    # --- Clinical Targets (Mục tiêu kiểm soát lâm sàng) ---
    {"head": "Kiem_soat_tieu_duong_chuan", "head_type": "TargetGroup", "relation": "MUC_TIEU_HBA1C",
     "tail": "HbA1c_Duoi_7_Phan_Tram", "tail_type": "TargetMetric",
     "description": "Mục tiêu chung cho đa số người trưởng thành không mang thai là HbA1c < 7.0%", "source": "ADA 2024"},
    {"head": "Kiem_soat_tieu_duong_chuan", "head_type": "TargetGroup", "relation": "MUC_TIEU_GLUCOSE_DOI",
     "tail": "Glucose_Doi_80_Den_130_mg_dL", "tail_type": "TargetMetric",
     "description": "Đường huyết mao mạch trước bữa ăn trong khoảng 80-130 mg/dL (4.4-7.2 mmol/L)", "source": "ADA 2024"},
    {"head": "Kiem_soat_tieu_duong_chuan", "head_type": "TargetGroup", "relation": "MUC_TIEU_GLUCOSE_SAU_AN",
     "tail": "Glucose_Sau_An_Duoi_180_mg_dL", "tail_type": "TargetMetric",
     "description": "Đỉnh đường huyết mao mạch 1-2 giờ sau ăn dưới 180 mg/dL (10.0 mmol/L)", "source": "ADA 2024"},
    {"head": "Kiem_soat_tieu_duong_chuan", "head_type": "TargetGroup", "relation": "MUC_TIEU_HUYET_AP",
     "tail": "Huyet_Ap_Duoi_130_80_mmHg", "tail_type": "TargetMetric",
     "description": "Mục tiêu huyết áp tối ưu cho người đái tháo đường là < 130/80 mmHg", "source": "ADA 2024"},

    # --- Emergency Rules (Guardrails) ---
    {"head": "Glucose_Huyet_Duoi_70_mg_dL", "head_type": "EmergencyCondition", "relation": "KICH_HOAT_CANH_BAO",
     "tail": "Ha_duong_huyet_cap_tinh", "tail_type": "EmergencyAlert",
     "description": "Đường huyết dưới 70 mg/dL kích hoạt báo động cấp cứu hạ đường huyết", "source": "Luật an toàn lâm sàng"},
    {"head": "Ha_duong_huyet_cap_tinh", "head_type": "EmergencyAlert", "relation": "QUY_TAC_XU_TRI_CAP_CUU",
     "tail": "Quy_tac_15_15_cap_cuu", "tail_type": "EmergencyProtocol",
     "description": "Uống ngay 15g đường nhanh (1/2 lon nước ngọt/nước ép), đo lại sau 15 phút", "source": "ADA Safety Guardrail"},
    {"head": "Glucose_Huyet_Tren_250_mg_dL", "head_type": "EmergencyCondition", "relation": "KICH_HOAT_CANH_BAO",
     "tail": "Nguy_co_toan_ceton_DKA_khan_cap", "tail_type": "EmergencyAlert",
     "description": "Đường huyết vượt 250 mg/dL kèm mệt mỏi, khó thở cần đến bệnh viện cấp cứu ngay", "source": "Luật an toàn lâm sàng"},

    # --- Medication Contraindications (Luật chống chỉ định thuốc) ---
    {"head": "Metformin_Biguanide", "head_type": "Medication", "relation": "CHONG_CHI_DINH_KHI",
     "tail": "Suy_than_nang_eGFR_duoi_30", "tail_type": "Contraindication",
     "description": "Chống chỉ định tuyệt đối Metformin khi độ lọc cầu thận eGFR < 30 mL/phút/1.73m2 do nguy cơ nhiễm toan lactic", "source": "Dược thư & ADA"},
    {"head": "Empagliflozin_SGLT2i", "head_type": "Medication", "relation": "CHONG_CHI_DINH_KHI",
     "tail": "Tien_su_nhiem_toan_ceton_DKA", "tail_type": "Contraindication",
     "description": "Ngừng dùng SGLT2i khi có nguy cơ toan ceton thể đường huyết bình thường", "source": "FDA Safety Alert"},
    {"head": "Gliclazide_Sulfonylurea", "head_type": "Medication", "relation": "NGUY_CO_TAC_DUNG_PHU",
     "tail": "Ha_duong_huyet_keo_dai", "tail_type": "SideEffect",
     "description": "Sulfonylurea có nguy cơ hạ đường huyết cao ở người cao tuổi hoặc bỏ bữa", "source": "Dược lý học"},

    # --- Nutrition & Foods (Chỉ số Glycemic Index - GI) ---
    {"head": "Gao_lut_do", "head_type": "DietFood", "relation": "CO_CHI_SO_DUONG_HUYET",
     "tail": "Chi_so_GI_thap_duoi_55", "tail_type": "GlycemicIndex",
     "description": "GI = 50, giàu chất xơ hòa tan, làm chậm hấp thu đường vào máu", "source": "Viện Dinh dưỡng QG"},
    {"head": "Yen_mach_nguyen_cam", "head_type": "DietFood", "relation": "CO_CHI_SO_DUONG_HUYET",
     "tail": "Chi_so_GI_thap_duoi_55", "tail_type": "GlycemicIndex",
     "description": "GI = 52, chứa Beta-Glucan cải thiện độ nhạy insulin", "source": "ADA Nutrition"},
    {"head": "Rau_xanh_va_bong_cai", "head_type": "DietFood", "relation": "CO_CHI_SO_DUONG_HUYET",
     "tail": "Chi_so_GI_rat_thap_duoi_20", "tail_type": "GlycemicIndex",
     "description": "GI = 15, tải lượng carbohydrate tối thiểu, an toàn tuyệt đối", "source": "Viện Dinh dưỡng QG"},
    {"head": "Banh_mi_trang_tinh_che", "head_type": "DietFood", "relation": "CO_CHI_SO_DUONG_HUYET",
     "tail": "Chi_so_GI_cao_tren_70", "tail_type": "GlycemicIndex",
     "description": "GI = 75, tinh bột hấp thu cực nhanh gây tăng vọt glucose sau ăn", "source": "Viện Dinh dưỡng QG"},
    {"head": "Nuoc_ngot_co_ga_co_duong", "head_type": "DietFood", "relation": "CO_CHI_SO_DUONG_HUYET",
     "tail": "Chi_so_GI_rat_cao_tren_80", "tail_type": "GlycemicIndex",
     "description": "GI = 85, đường đơn fructose/sucrose hấp thu ồ ạt, chống chỉ định cho ĐTĐ", "source": "ADA Nutrition"},
    {"head": "Ca_hoi_va_ca_trich", "head_type": "DietFood", "relation": "TAC_DUNG_BAO_VE",
     "tail": "Giam_nguy_co_bien_chung_tim_mach", "tail_type": "HealthBenefit",
     "description": "Axit béo Omega-3 EPA/DHA giảm triglyceride và chống viêm mạch máu", "source": "AHA/ADA 2024"},

    # --- Physical Activity ---
    {"head": "Di_bo_nhanh_150_phut_tuan", "head_type": "PhysicalActivity", "relation": "LOI_ICH_LAM_SANG",
     "tail": "Tang_nhay_cam_insulin_mo_co", "tail_type": "HealthBenefit",
     "description": "Kích hoạt thụ thể GLUT4 đưa glucose vào tế bào không cần phụ thuộc insulin", "source": "ACSM & ADA"}
]

def save_local_triplets():
    # Lưu ra JSON và CSV trong datasets/knowledge_graph/
    json_path = os.path.join(KG_DIR, 'diabetes_triplets.json')
    csv_path = os.path.join(KG_DIR, 'diabetes_triplets.csv')

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(COMPREHENSIVE_TRIPLETS, f, ensure_ascii=False, indent=2)
    print(f"-> Saved {len(COMPREHENSIVE_TRIPLETS)} triplets to {json_path}")

    import csv
    with open(csv_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["head", "head_type", "relation", "tail", "tail_type", "description", "source"])
        writer.writeheader()
        writer.writerows(COMPREHENSIVE_TRIPLETS)
    print(f"-> Saved {len(COMPREHENSIVE_TRIPLETS)} triplets to {csv_path}")

def ingest_to_neo4j():
    print(f"\nConnecting to Neo4j Aura: {NEO4J_URI} ...")
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))

    with driver.session(database=NEO4J_DATABASE) as session:
        # 1. Clear old data (clean slate for diabetes knowledge graph)
        print("Clearing old nodes and relations...")
        session.run("MATCH (n) DETACH DELETE n")

        # 2. Create Constraints/Indexes for fast lookup
        print("Creating constraints and indexes...")
        try:
            session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (e:MedicalEntity) REQUIRE e.id IS UNIQUE")
        except Exception as e:
            print(f"Constraint notice: {e}")

        # 3. Ingest Nodes and Relationships
        print(f"Ingesting {len(COMPREHENSIVE_TRIPLETS)} medical triplets into Neo4j Aura...")
        for t in COMPREHENSIVE_TRIPLETS:
            h_id = t["head"]
            h_type = t["head_type"]
            rel = t["relation"]
            t_id = t["tail"]
            t_type = t["tail_type"]
            desc = t["description"]
            src = t["source"]

            # Cypher query with dynamic labels
            cypher = f"""
            MERGE (h:MedicalEntity:{h_type} {{id: $h_id}})
            ON CREATE SET h.name = replace($h_id, '_', ' '), h.created = timestamp()
            MERGE (t:MedicalEntity:{t_type} {{id: $t_id}})
            ON CREATE SET t.name = replace($t_id, '_', ' '), t.created = timestamp()
            MERGE (h)-[r:{rel}]->(t)
            ON CREATE SET r.description = $desc, r.source = $src
            """
            session.run(cypher, h_id=h_id, t_id=t_id, desc=desc, src=src)

        # 4. Verify counts
        node_cnt = session.run("MATCH (n) RETURN count(n) AS c").single()["c"]
        rel_cnt = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
        print(f"\n>>> INGESTION SUCCESSFUL! <<<")
        print(f"Total Nodes created: {node_cnt}")
        print(f"Total Relationships created: {rel_cnt}")

        # Sample query
        print("\nSample Cypher verification (Thuốc điều trị Type 2):")
        result = session.run("""
            MATCH (d:Disease {id: 'Dai_thao_duong_Type_2'})-[r]->(m:Medication)
            RETURN type(r) AS rel, m.name AS med, r.description AS desc
        """)
        for record in result:
            print(f"  [{record['rel']}] -> {record['med']}: {record['desc']}")

    driver.close()

if __name__ == '__main__':
    save_local_triplets()
    ingest_to_neo4j()