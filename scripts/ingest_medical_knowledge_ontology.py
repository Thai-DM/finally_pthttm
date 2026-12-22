# -*- coding: utf-8 -*-
"""
Script: ingest_medical_knowledge_ontology.py
Mục đích: Nạp Đồ Thị Tri Thức Y Khoa Chuyên Sâu (Medical Knowledge Graph Ontology)
vào CẢ 2 INSTANCE NEO4J AURA CLOUD:
- Instance 1: c8f9f820 (AuraDB Professional)
- Instance 2: 08029be7 (AuraDB Free - Instance01)

Bao gồm:
1. Thực thể Bệnh lý, Triệu chứng, Biến chứng (ICD-9 liên đới).
2. Quy tắc Dược lý ADA 2024 & Bộ Y tế: Chỉ định, Chống chỉ định (Suy thận eGFR < 30), Cơ chế, Tác dụng phụ.
3. Thực phẩm & Chỉ số GI (GI thấp < 55 vs GI cao > 70).
4. Phác đồ Xử trí Cấp cứu (Hạ đường huyết < 70, Quy tắc 15).
5. Liên kết bắc cầu giữa 2.978 Bệnh nhân 130 Bệnh viện Hoa Kỳ và Tri thức Y khoa Chuẩn hóa.
"""

import os
import sys
from neo4j import GraphDatabase

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

NEO4J_TARGETS = [
    {
        "name": "c8f9f820 (Professional)",
        "uri": "neo4j+s://c8f9f820.databases.neo4j.io",
        "auth": ("neo4j", "J4wukyJ-HAXoTvja8x6hpSm9RmgkvX1dz7lFWwyApR0"),
        "db": "neo4j"
    },
    {
        "name": "08029be7 (Instance01 Free)",
        "uri": "neo4j+s://08029be7.databases.neo4j.io",
        "auth": ("08029be7", "9kqx_kso4fhOQjEgjXRXFMMqI6SzfdW6if3_6NPstwE"),
        "db": "08029be7"
    }
]

# Danh mục Thực thể Tri thức Y khoa
ENTITIES = [
    # Bệnh lý & Trạng thái chuyển hóa
    {"id": "KB_DIAB_TYPE2", "name": "Đái tháo đường Type 2", "type": "Disease", "category": "Endocrine", "desc": "Rối loạn chuyển hóa đặc trưng bởi đề kháng insulin phối hợp suy giảm tiết insulin tương đối"},
    {"id": "KB_DIAB_TYPE1", "name": "Đái tháo đường Type 1", "type": "Disease", "category": "Endocrine", "desc": "Bệnh tự miễn phá hủy tế bào beta đảo tụy dẫn đến thiếu hụt insulin tuyệt đối"},
    {"id": "KB_PREDIABETES", "name": "Tiền đái tháo đường (Prediabetes)", "type": "Condition", "category": "Endocrine", "desc": "HbA1c từ 5.7 - 6.4% hoặc Glucose đói 100 - 125 mg/dL, có thể đảo ngược bằng lối sống"},
    {"id": "KB_HYPO_EMERGENCY", "name": "Hạ đường huyết cấp cứu (<70 mg/dL)", "type": "Emergency", "category": "Vitals", "desc": "Nồng độ glucose máu giảm dưới 70 mg/dL (3.9 mmol/L), nguy cơ tổn thương não cấp"},
    {"id": "KB_DKA_EMERGENCY", "name": "Nhiễm toan ceton đái tháo đường (DKA)", "type": "Emergency", "category": "AcuteComplication", "desc": "Cấp cứu nội khoa do thiếu insulin nặng dẫn đến tích tụ thể ceton và toan chuyển hóa"},
    
    # Biến chứng mạn tính
    {"id": "KB_NEPHROPATHY", "name": "Bệnh thận đái tháo đường (Suy thận mạn)", "type": "Complication", "category": "Microvascular", "desc": "Tổn thương màng đáy cầu thận gây microalbumin niệu tiến triển suy giảm độ lọc cầu thận eGFR"},
    {"id": "KB_RETINOPATHY", "name": "Bệnh võng mạc đái tháo đường", "type": "Complication", "category": "Microvascular", "desc": "Tổn thương mao mạch đáy mắt gây phù hoàng điểm, xuất huyết và nguy cơ mù lòa"},
    {"id": "KB_NEUROPATHY", "name": "Bệnh thần kinh ngoại biên đái tháo đường", "type": "Complication", "category": "Microvascular", "desc": "Mất cảm giác bảo vệ đau nóng lạnh ở bàn chân, dị cảm châm chích đầu ngón"},
    {"id": "KB_FOOT_ULCER", "name": "Loét bàn chân đái tháo đường", "type": "Complication", "category": "Surgical", "desc": "Hậu quả phối hợp của mất cảm giác thần kinh và thiếu máu nuôi cục bộ, nguy cơ đoạn chi"},
    {"id": "KB_CVD_CAD", "name": "Biến chứng tim mạch & Xơ vữa mạch vành", "type": "Complication", "category": "Macrovascular", "desc": "Tăng nguy cơ nhồi máu cơ tim, đột quỵ và suy tim sung huyết gấp 2-4 lần"},

    # Thuốc & Dược lý học
    {"id": "KB_DRUG_METFORMIN", "name": "Metformin (Biguanide)", "type": "Medication", "category": "OralHypoglycemic", "desc": "Thuốc lựa chọn đầu tay (First-line) hạ đường huyết không gây tăng cân và không gây hạ đường huyết đơn độc"},
    {"id": "KB_DRUG_SGLT2I", "name": "Thuốc ức chế SGLT2 (Empagliflozin / Dapagliflozin)", "type": "Medication", "category": "OralHypoglycemic", "desc": "Đào thải đường qua nước tiểu, ưu tiên hàng đầu trên bệnh nhân có suy tim hoặc bệnh thận mạn"},
    {"id": "KB_DRUG_SU", "name": "Thuốc Sulfonylurea (Gliclazide / Glimepiride)", "type": "Medication", "category": "OralHypoglycemic", "desc": "Kích thích tế bào beta tụy tiết insulin, nguy cơ gây hạ đường huyết kéo dài và tăng cân"},
    {"id": "KB_DRUG_INSULIN", "name": "Insulin (NPH / Glargine / Aspart)", "type": "Medication", "category": "Injectable", "desc": "Hạ đường huyết mạnh nhất, bắt buộc cho Type 1 và Type 2 thất bại thuốc uống hoặc suy thận nặng"},
    {"id": "KB_DRUG_GLP1RA", "name": "Đồng vận thụ thể GLP-1 (Liraglutide / Semaglutide)", "type": "Medication", "category": "Injectable", "desc": "Kích thích tiết insulin phụ thuộc glucose, làm chậm vơi dạ dày và giảm cân rõ rệt"},

    # Tình trạng lâm sàng & Chống chỉ định
    {"id": "KB_RENAL_SEVERE_EGFR30", "name": "Suy thận nặng (eGFR < 30 mL/phút/1.73m2)", "type": "Contraindication", "category": "Renal", "desc": "Độ lọc cầu thận giảm nặng, thận mất khả năng bài tiết thuốc và acid"},
    {"id": "KB_RENAL_MODERATE_EGFR45", "name": "Suy thận trung bình (eGFR 30 - 44 mL/phút/1.73m2)", "type": "Contraindication", "category": "Renal", "desc": "Cần giảm liều thuốc 50% và theo dõi chức năng thận định kỳ mỗi 3 tháng"},
    {"id": "KB_LACTIC_ACIDOSIS", "name": "Nhiễm toan Acid Lactic do thuốc", "type": "AdverseEvent", "category": "Toxicity", "desc": "Biến chứng ngộ độc cực hiếm nhưng tỷ lệ tử vong > 50% khi dùng Metformin trên nền suy thận nặng"},
    {"id": "KB_RULE_15", "name": "Phác đồ Cấp cứu Quy tắc 15 (Rule of 15)", "type": "Protocol", "category": "Emergency", "desc": "Bổ sung 15g đường hấp thu nhanh -> Nghỉ 15 phút đo lại -> Lặp lại nếu glucose vẫn dưới 70 mg/dL"},

    # Dinh dưỡng & Thực phẩm Chỉ số GI
    {"id": "KB_FOOD_BROWN_RICE", "name": "Cơm gạo lứt", "type": "Food", "category": "Carbohydrate", "desc": "Chỉ số GI = 50 (Thấp), giàu chất xơ cám và khoáng chất, làm chậm tốc độ hấp thu đường"},
    {"id": "KB_FOOD_OATMEAL", "name": "Yến mạch nguyên cám", "type": "Food", "category": "Carbohydrate", "desc": "Chỉ số GI = 45 (Thấp), giàu chất xơ hòa tan beta-glucan giúp giảm cholesterol và đề kháng insulin"},
    {"id": "KB_FOOD_SWEET_POTATO", "name": "Khoai lang luộc", "type": "Food", "category": "Carbohydrate", "desc": "Chỉ số GI = 48 (Thấp), chứa tinh bột kháng tiêu hóa chậm, no lâu và không gây vọt đường huyết"},
    {"id": "KB_FOOD_BROCCOLI", "name": "Bông cải xanh (Broccoli)", "type": "Food", "category": "Vegetable", "desc": "Chỉ số GI = 15 (Rất thấp), giàu sulforaphane chống oxy hóa và cải thiện độ nhạy insulin"},
    {"id": "KB_FOOD_SALMON", "name": "Cá hồi áp chảo / hấp", "type": "Food", "category": "Protein", "desc": "Chỉ số GI = 0 (Không chứa đường), dồi dào acid béo Omega-3 bảo vệ tim mạch"},
    {"id": "KB_FOOD_WHITE_BREAD", "name": "Bánh mì trắng / Bánh mì ngọt", "type": "Food", "category": "Carbohydrate", "desc": "Chỉ số GI = 75 (Cao), tinh bột tinh chế phân giải cực nhanh thành glucose, gây vọt đỉnh đường huyết"},
    {"id": "KB_FOOD_STICKY_RICE", "name": "Xôi nếp / Bánh nếp", "type": "Food", "category": "Carbohydrate", "desc": "Chỉ số GI = 85 (Rất cao), 100% amylopectin phân nhánh khiến enzyme thủy phân tức thì"},
    {"id": "KB_FOOD_SODA", "name": "Nước ngọt có gas / Trà sữa ngọt", "type": "Food", "category": "Beverage", "desc": "Chỉ số GI = 80 (Rất cao), chứa siro ngô giàu fructose (HFCS) gây tăng mỡ nội tạng và kháng insulin"}
]

# Danh mục Quan hệ Tri thức (Knowledge Triples)
RELATIONSHIPS = [
    # Metformin rules
    {"head": "KB_DRUG_METFORMIN", "rel": "DUOC_CHI_DINH_KHI", "tail": "KB_DIAB_TYPE2", 
     "desc": "Lựa chọn đầu tay (First-line) bắt buộc cho Đái tháo đường Type 2 khi HbA1c > 6.5%", "src": "ADA 2024 / QĐ 5481/BYT"},
    {"head": "KB_DRUG_METFORMIN", "rel": "CHONG_CHI_DINH_TUYET_DOI", "tail": "KB_RENAL_SEVERE_EGFR30", 
     "desc": "Chống chỉ định tuyệt đối khi eGFR < 30 mL/phút/1.73m2 do nguy cơ tích tụ thuốc gây nhiễm toan lactic tử vong", "src": "FDA Boxed Warning & ADA 2024"},
    {"head": "KB_DRUG_METFORMIN", "rel": "CAN_CHINH_LIEU", "tail": "KB_RENAL_MODERATE_EGFR45", 
     "desc": "Giảm 50% liều tối đa (tối đa 1000 mg/ngày) khi eGFR từ 30-44 mL/phút và theo dõi eGFR mỗi 3 tháng", "src": "Bộ Y tế Việt Nam 2020"},
    {"head": "KB_DRUG_METFORMIN", "rel": "NGUY_CO_TAI_BIEN", "tail": "KB_LACTIC_ACIDOSIS", 
     "desc": "Nguy cơ nhiễm toan acid lactic khi dùng sai chỉ định trên bệnh nhân suy thận, suy gan hoặc suy tim cấp", "src": "Dược thư Quốc gia"},

    # SGLT2i rules
    {"head": "KB_DRUG_SGLT2I", "rel": "DUOC_CHI_DINH_KHI", "tail": "KB_CVD_CAD", 
     "desc": "Ưu tiên phối hợp độc lập với HbA1c trên bệnh nhân ĐTĐ có suy tim hoặc bệnh tim mạch xơ vữa", "src": "ADA Standards of Care 2024"},
    {"head": "KB_DRUG_SGLT2I", "rel": "DUOC_CHI_DINH_KHI", "tail": "KB_NEPHROPATHY", 
     "desc": "Bảo vệ chức năng thận, làm chậm tốc độ suy giảm eGFR trên bệnh nhân đái tháo đường có tiểu đạm", "src": "KDIGO 2023 Guidelines"},

    # Sulfonylurea rules
    {"head": "KB_DRUG_SU", "rel": "CANH_BAO_NGUY_CO", "tail": "KB_HYPO_EMERGENCY", 
     "desc": "Nguy cơ cao gây cơn hạ đường huyết nặng và kéo dài, đặc biệt ở người cao tuổi hoặc bỏ bữa ăn", "src": "ADA 2024"},

    # Insulin rules
    {"head": "KB_DRUG_INSULIN", "rel": "BAT_BUOC_CHO", "tail": "KB_DIAB_TYPE1", 
     "desc": "Liệu pháp thay thế hormone bắt buộc suốt đời cho bệnh nhân Đái tháo đường Type 1", "src": "ADA 2024"},
    {"head": "KB_DRUG_INSULIN", "rel": "DUOC_CHI_DINH_KHI", "tail": "KB_RENAL_SEVERE_EGFR30", 
     "desc": "Lựa chọn an toàn thay thế khi bệnh nhân suy thận nặng phải ngừng toàn bộ thuốc uống chống chỉ định", "src": "Bộ Y tế"},

    # Biến chứng của ĐTĐ Type 2
    {"head": "KB_DIAB_TYPE2", "rel": "NGUY_CO_BIEN_CHUNG", "tail": "KB_NEPHROPATHY", 
     "desc": "Khoảng 40% bệnh nhân đái tháo đường tiến triển bệnh thận mạn nếu đường huyết không được kiểm soát tốt", "src": "IDF Diabetes Atlas 2023"},
    {"head": "KB_DIAB_TYPE2", "rel": "NGUY_CO_BIEN_CHUNG", "tail": "KB_RETINOPATHY", 
     "desc": "Nguyên nhân hàng đầu gây giảm thị lực và mù lòa ở người trong độ tuổi lao động", "src": "ADA 2024"},
    {"head": "KB_DIAB_TYPE2", "rel": "NGUY_CO_BIEN_CHUNG", "tail": "KB_FOOT_ULCER", 
     "desc": "Mất cảm giác bàn chân khiến vết thương nhỏ bị bỏ sót, dễ hoại tử và dẫn đến nguy cơ cắt cụt chi", "src": "IWGDF 2023"},
    {"head": "KB_DIAB_TYPE2", "rel": "NGUY_CO_BIEN_CHUNG", "tail": "KB_CVD_CAD", 
     "desc": "Biến chứng tim mạch là nguyên nhân gây tử vong hàng đầu (>60%) ở bệnh nhân đái tháo đường Type 2", "src": "AHA/ADA Consensus"},

    # Hạ đường huyết và Quy tắc 15
    {"head": "KB_HYPO_EMERGENCY", "rel": "XU_TRI_THEO_QUY_TAC", "tail": "KB_RULE_15", 
     "desc": "Uống ngay 15g đường nhanh (3 viên đường / 150ml nước ngọt), nghỉ ngơi và đo lại sau 15 phút", "src": "ADA Clinical Guideline 2024"},

    # Thực phẩm GI Thấp
    {"head": "KB_FOOD_BROWN_RICE", "rel": "PHU_HOP_CHO", "tail": "KB_DIAB_TYPE2", 
     "desc": "Chỉ số GI = 50 (Thấp), thay thế cơm trắng giúp đường huyết sau ăn tăng từ từ, giảm gánh nặng tụy", "src": "Viện Dinh dưỡng Quốc gia"},
    {"head": "KB_FOOD_OATMEAL", "rel": "PHU_HOP_CHO", "tail": "KB_DIAB_TYPE2", 
     "desc": "Chỉ số GI = 45 (Thấp), bữa sáng lý tưởng giúp no lâu, giảm cảm giác thèm ăn và giảm đề kháng insulin", "src": "ADA 2024 Nutrition"},
    {"head": "KB_FOOD_SWEET_POTATO", "rel": "PHU_HOP_CHO", "tail": "KB_DIAB_TYPE2", 
     "desc": "Chỉ số GI = 48 (Thấp), tinh bột hấp thu chậm, thích hợp thay thế cơm trắng trong bữa tối", "src": "Viện Dinh dưỡng"},
    {"head": "KB_FOOD_BROCCOLI", "rel": "PHU_HOP_CHO", "tail": "KB_DIAB_TYPE2", 
     "desc": "Chỉ số GI = 15 (Rất thấp), nên ăn rau xanh trước bữa ăn để tạo lớp màng xơ cản trở hấp thu glucose", "src": "ADA 2024"},
    {"head": "KB_FOOD_SALMON", "rel": "PHU_HOP_CHO", "tail": "KB_CVD_CAD", 
     "desc": "Cung cấp đạm nạc và Omega-3 chống viêm, giảm mỡ máu triglyceride và ngăn ngừa xơ vữa động mạch", "src": "AHA Guidelines"},

    # Thực phẩm GI Cao (Cảnh báo)
    {"head": "KB_FOOD_WHITE_BREAD", "rel": "CANH_BAO_CHO", "tail": "KB_DIAB_TYPE2", 
     "desc": "Chỉ số GI = 75 (Cao), gây vọt đỉnh đường huyết sau ăn rất cao, làm tăng phản ứng viêm nội mạc", "src": "Bảng Chỉ số GI Quốc tế"},
    {"head": "KB_FOOD_STICKY_RICE", "rel": "CANH_BAO_CHO", "tail": "KB_DIAB_TYPE2", 
     "desc": "Chỉ số GI = 85 (Rất cao), mật độ tinh bột đậm đặc khiến đường huyết tăng nhanh và duy trì cao kéo dài", "src": "Viện Dinh dưỡng"},
    {"head": "KB_FOOD_SODA", "rel": "CHONG_CHI_DINH_CHO", "tail": "KB_DIAB_TYPE2", 
     "desc": "Đường lỏng HFCS hấp thu tức thì vào máu, hủy hoại tế bào beta tụy và kích thích tích tụ mỡ nội tạng", "src": "ADA 2024"}
]

def ingest_ontology(instance_info):
    name = instance_info["name"]
    uri = instance_info["uri"]
    auth = instance_info["auth"]
    db = instance_info["db"]

    print(f"\n==================================================")
    print(f"BẮT ĐẦU NẠP MEDICAL ONTOLOGY VÀO INSTANCE: {name}")
    print(f"URI: {uri}")
    print(f"==================================================")

    driver = GraphDatabase.driver(uri, auth=auth)
    with driver.session(database=db) as session:
        # 1. Tạo các Nút Tri thức (MedicalKnowledgeEntity)
        print(f"1. Tạo {len(ENTITIES)} Nút Tri thức Chuẩn mực Y khoa...")
        for ent in ENTITIES:
            cypher = """
            MERGE (e:MedicalKnowledgeEntity {id: $id})
            SET e.name = $name,
                e.type = $type,
                e.category = $category,
                e.description = $desc,
                e:MedicalEntity
            """
            session.run(cypher, id=ent["id"], name=ent["name"], type=ent["type"], category=ent["category"], desc=ent["desc"])

        # 2. Tạo các Mối quan hệ Tri thức Chuyên môn
        print(f"2. Tạo {len(RELATIONSHIPS)} Quan hệ Dược lý & Quy tắc Lâm sàng...")
        for rel in RELATIONSHIPS:
            cypher = f"""
            MATCH (h:MedicalKnowledgeEntity {{id: $hid}})
            MATCH (t:MedicalKnowledgeEntity {{id: $tid}})
            MERGE (h)-[r:{rel['rel']}]->(t)
            SET r.description = $desc,
                r.source = $src
            """
            session.run(cypher, hid=rel["head"], tid=rel["tail"], desc=rel["desc"], src=rel["src"])

        # 3. Tạo Cầu nối (Bridge) giữa Nút Thuốc Kaggle hiện có và Khái niệm Tri thức
        print("3. Tạo Cầu nối giữa Nút Thuốc 130 Bệnh viện Kaggle và Khái niệm Dược lý...")
        bridge_meds = [
            ("Metformin", "KB_DRUG_METFORMIN"),
            ("Insulin", "KB_DRUG_INSULIN"),
            ("glipizide", "KB_DRUG_SU"),
            ("glyburide", "KB_DRUG_SU"),
            ("glimepiride", "KB_DRUG_SU"),
            ("pioglitazone", "KB_DRUG_METFORMIN"),
            ("rosiglitazone", "KB_DRUG_METFORMIN")
        ]
        for kaggle_med, kb_id in bridge_meds:
            cypher = """
            MATCH (km:Medication)
            WHERE toLower(km.id) = toLower($kmed) OR toLower(km.name) = toLower($kmed)
            MATCH (kb:MedicalKnowledgeEntity {id: $kbid})
            MERGE (km)-[r:QUY_TAC_DUOC_LY]->(kb)
            SET r.description = 'Liên kết thuốc bệnh án với cẩm nang dược lý ADA'
            """
            session.run(cypher, kmed=kaggle_med, kbid=kb_id)

        # 4. Thống kê lại số lượng
        cnt_nodes = session.run("MATCH (n) RETURN count(n) AS c").data()[0]['c']
        cnt_rels = session.run("MATCH ()-[r]->() RETURN count(r) AS c").data()[0]['c']
        cnt_kb = session.run("MATCH (e:MedicalKnowledgeEntity) RETURN count(e) AS c").data()[0]['c']
        cnt_rules = session.run("MATCH (:MedicalKnowledgeEntity)-[r]->(:MedicalKnowledgeEntity) RETURN count(r) AS c").data()[0]['c']

        print(f"✅ HOÀN TẤT NẠP CHO {name}:")
        print(f"   - Tổng số nút: {cnt_nodes} (Trong đó có {cnt_kb} Nút Tri thức Y khoa Chuẩn mực)")
        print(f"   - Tổng số quan hệ: {cnt_rels} (Trong đó có {cnt_rules} Quan hệ Quy tắc Dược lý & Lâm sàng)")

    driver.close()

if __name__ == "__main__":
    for tgt in NEO4J_TARGETS:
        try:
            ingest_ontology(tgt)
        except Exception as e:
            print(f"❌ Lỗi khi nạp cho {tgt['name']}: {e}")

