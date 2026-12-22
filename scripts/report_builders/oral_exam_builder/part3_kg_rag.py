# -*- coding: utf-8 -*-
"""
Part 3: Knowledge Graphs, Neo4j and RAG (Questions 19 - 28)
Phong cách: Định nghĩa trực quan -> cơ chế & ví dụ Đái tháo đường -> văn nói 30s -> code thật.
"""

QUESTIONS_PART3 = [
    {
        "id": 19,
        "category": "3. Knowledge Graphs, Neo4j and RAG",
        "question_en": "What is a Knowledge Graph? Explain entities, relationships, properties, and attributes. Give an example from the diabetes domain.",
        "question_vi": "Đồ thị tri thức (Knowledge Graph) là gì? Giải thích thực thể, mối quan hệ, thuộc tính (properties/attributes) và nêu ví dụ trong miền Đái tháo đường.",
        "theory": {
            "points": [
                ("Định nghĩa Đồ thị tri thức (Knowledge Graph là gì?)",
                 "Trong cơ sở dữ liệu bảng SQL thông thường, thông tin nằm rời rạc trong các hàng cột khô khan; muốn biết 'thuốc nào chống chỉ định với biến chứng nào của bệnh gì' phải nối (JOIN) nhiều bảng rất chậm. **Đồ thị tri thức (Knowledge Graph)** tổ chức kiến thức thành một **'bản đồ tư duy liên kết mạng lưới'**: mọi sự vật/khái niệm là các điểm tròn (Nút) nối với nhau bằng các mũi tên mang ý nghĩa (Quan hệ), giúp AI nhìn ra ngay bức tranh ngữ cảnh đa chiều."),
                ("Giải thích 4 thành phần cấu tạo",
                 "• **Thực thể (Entities / Nodes):** Là những đối tượng, khái niệm có thật ngoài đời (ví dụ: *Bệnh Đái tháo đường Type 2*, *Thuốc Metformin*, *Chỉ số HbA1c*, *Suy thận nặng*).\n"
                 "• **Mối quan hệ (Relationships / Edges):** Là các **mũi tên có hướng** mô tả sự liên kết giữa 2 thực thể (ví dụ mũi tên `CHONG_CHI_DINH_VOI` hay `CO_TRIEU_CHUNG`).\n"
                 "• **Thuộc tính (Properties & Attributes):** Là những nhãn **thông tin chi tiết** đính kèm lên trên nút hoặc mũi tên dưới dạng `tên_thuộc_tính: giá_trị`. Ví dụ nút mang `id, name, domain`; mũi tên mang `description, risk_ratio, cohort_n`."),
                ("Ví dụ cụ thể trong dự án Đái tháo đường",
                 "Nút `Metformin` (`id='KB_DRUG_METFORMIN'`, thuộc tính `name='Metformin'`) nối bằng mũi tên `CHONG_CHI_DINH_VOI` (mang thuộc tính mô tả nguy cơ nhiễm toan acid lactic) tới nút `Suy thận nặng (eGFR < 30)`. Hoặc nút `Tăng huyết áp` nối `DONG_MAC_VA_TANG_NGUY_CO` (thuộc tính `risk_ratio: 4.02`, `cohort_n: 253680`) tới nút `Diabetes Mellitus`.")
            ],
            "oral_cheat_sheet": "Knowledge Graph là cách lưu tri thức giống một bản đồ tư duy dạng mạng lưới gồm các Thực thể (nút tròn), Quan hệ có hướng (mũi tên nối) và Thuộc tính (cặp tên-giá trị gắn lên nút và mũi tên). Trong tiểu đường của nhóm em, ví dụ nút Metformin nối mũi tên CHONG_CHI_DINH_VOI tới nút Suy thận eGFR < 30 kèm thuộc tính risk_ratio và mô tả y khoa."
        },
        "code": {
            "file_path": "baitaptieuluan/datasets/knowledge_graph/kg_v2_payload.json & db_diabet.cypher",
            "component": "310 Nodes & 833 Relationships nạp trên Neo4j Aura (08029be7)",
            "snippet": """# Thực thể & Thuộc tính thực tế trong Neo4j Aura của dự án:
# - Labels chính: :MedicalKnowledgeEntity, :Medication, :Disease, :Symptom, :Biomarker,
#                 :Comorbidity, :Complication, :LifestyleFactor, :DatasetSource, :DocumentChunk
# - Thuộc tính trên cạnh: rel.description, rel.risk_ratio, rel.odds_ratio, rel.cohort_n, rel.pdf_file""",
            "demo_guide": "Mở datasets/knowledge_graph/diabetes_triplets.json xem cấu trúc 42 bộ ba chuẩn và mở scripts/neo4j_kg_engine.py dòng 59–88 chỉ các thuộc tính `risk_ratio`, `cohort_n`, `pdf_file` trên cạnh."
        }
    },
    {
        "id": 20,
        "category": "3. Knowledge Graphs, Neo4j and RAG",
        "question_en": "Explain the graph representation of knowledge using subject-predicate-object triples. Construct at least five triples for a simple diabetes Knowledge Graph.",
        "question_vi": "Giải thích biểu diễn tri thức bằng bộ ba (Subject - Predicate - Object). Xây dựng tối thiểu 5 bộ ba tri thức cho Đồ thị Đái tháo đường.",
        "theory": {
            "points": [
                ("Định nghĩa biểu diễn bằng bộ ba (Subject - Predicate - Object)",
                 "Mỗi câu khẳng định kiến thức hoàn chỉnh đều có thể chẻ nhỏ thành một **mảnh ghép đơn vị gồm 3 phần** theo cấu trúc ngữ pháp `(Chủ thể – Vị từ/Quan hệ – Đối tượng)`, viết gọn trong đồ thị là `(Head, Relation, Tail)`:\n"
                 "• **Subject (Chủ thể / Head):** Đối tượng xuất phát (gốc mũi tên).\n"
                 "• **Predicate (Vị từ / Relation):** Loại quan hệ (nhãn mũi tên).\n"
                 "• **Object (Đối tượng / Tail):** Đối tượng đích (ngọn mũi tên).\n"
                 "Khi ghép hàng trăm bộ ba có chung đầu-cuối lại với nhau, ta tự động có một Đồ thị Tri thức hoàn chỉnh."),
                ("6 bộ ba tri thức thực tế trích từ `diabetes_triplets.json` của dự án",
                 "1. `(Metformin, CHONG_CHI_DINH_VOI, Suy thận eGFR < 30)` — Nguy cơ nhiễm toan acid lactic.\n"
                 "2. `(Empagliflozin SGLT2i, GIAM_NGUY_CO_BENH, Suy tim & Bệnh thận)` — Bảo vệ tim mạch và thận.\n"
                 "3. `(Đái tháo đường, CO_TRIEU_CHUNG, Tiểu nhiều Polyuria)` — Tỷ số chênh OR = 37,6 (tập 520 ca).\n"
                 "4. `(Tăng huyết áp, DONG_MAC_VA_TANG_NGUY_CO, Đái tháo đường)` — Nguy cơ gấp ~4,0 lần (CDC BRFSS 253k).\n"
                 "5. `(Vận động thể lực đều đặn, GIAM_NGUY_CO_BENH, Đái tháo đường)` — Giảm 45% nguy cơ (RR = 0,55).\n"
                 "6. `(Chỉ số HbA1c >= 6.5%, CO_CHI_SO_XET_NGHIEM, Đái tháo đường Type 2)` — Chuẩn chẩn đoán ADA 2024.")
            ],
            "oral_cheat_sheet": "Biểu diễn tri thức bằng bộ ba S-P-O nghĩa là tách mỗi kiến thức thành 1 câu ngắn 3 vế: Chủ thể – Mối quan hệ – Đối tượng, tương ứng mũi tên Head -> Relation -> Tail. Nhóm em biểu diễn toàn bộ đồ thị tiểu đường bằng các bộ ba này như: (Metformin, CHONG_CHI_DINH_VOI, Suy thận), (Tăng huyết áp, TANG_NGUY_CO, Tiểu đường), (Vận động, GIAM_NGUY_CO, Tiểu đường)."
        },
        "code": {
            "file_path": "baitaptieuluan/datasets/knowledge_graph/diabetes_triplets.json & scripts/neo4j_kg_engine.py",
            "component": "42 bộ ba lâm sàng chuẩn & lớp TransE học vector nhúng (h + r ≈ t) (L149)",
            "snippet": """# Trong scripts/neo4j_kg_engine.py (dòng 149-185), thuật toán TransE học bộ ba (h, r, t):
class TransE(nn.Module):
    def forward(self, heads, rels, tails):
        h_e = F.normalize(self.ent_emb(heads), p=2, dim=1)
        r_e = self.rel_emb(rels)
        t_e = F.normalize(self.ent_emb(tails), p=2, dim=1)
        return torch.norm(h_e + r_e - t_e, p=1, dim=1)   # Kỳ vọng vector h + r xấp xỉ t""",
            "demo_guide": "Mở datasets/knowledge_graph/diabetes_triplets.json xem 42 bộ ba thật, sau đó mở scripts/neo4j_kg_engine.py dòng 149 giải thích TransE."
        }
    },
    {
        "id": 21,
        "category": "3. Knowledge Graphs, Neo4j and RAG",
        "question_en": "What is Neo4j? Explain the property graph model. How are nodes, relationships, and properties stored and represented?",
        "question_vi": "Neo4j là gì? Giải thích mô hình Property Graph. Các nút, mối quan hệ và thuộc tính được lưu trữ và biểu diễn như thế nào?",
        "theory": {
            "points": [
                ("Định nghĩa Neo4j là gì?",
                 "**Neo4j** là Hệ quản trị Cơ sở dữ liệu Đồ thị thuần túy (Native Graph Database) phổ biến nhất thế giới. Khác với SQL lưu dữ liệu theo từng bảng chữ nhật rồi mỗi lần liên kết phải tìm kiếm `JOIN` rất tốn thời gian khi nhảy qua 3–4 bảng, Neo4j được thiết kế **lưu trực tiếp đồ thị trên đĩa**: mỗi nút nắm sẵn địa chỉ trỏ thẳng tới nút hàng xóm (**Index-Free Adjacency**), giúp đi qua nhiều bước quan hệ cực nhanh."),
                ("Mô hình Labeled Property Graph (Property Graph là gì?)",
                 "Là mô hình biểu diễn dữ liệu của Neo4j gồm 3 thành phần lưu trữ cụ thể:\n"
                 "• **Nodes (Nút):** Đại diện thực thể, được gắn một hoặc nhiều **Nhãn (Labels)** để phân nhóm nhanh (ví dụ `:Medication`, `:Disease`) và chứa danh sách cặp `key: value`.\n"
                 "• **Relationships (Mối quan hệ):** Luôn có **chiều mũi tên rõ ràng** (bắt đầu từ Node nguồn, kết thúc ở Node đích), bắt buộc có **1 Tên loại (Type)** duy nhất (như `CHONG_CHI_DINH_VOI`) và lưu sẵn con trỏ tới hai đầu.\n"
                 "• **Properties (Thuộc tính):** Các cặp khóa–giá trị (chuỗi, số, danh sách) lưu trực tiếp cả trên Node lẫn trên Relationship mà không cần tạo bảng trung gian như SQL."),
                ("Triển khai thực tế trong dự án",
                 "Nhóm lưu cơ sở tri thức trên **Neo4j Aura Cloud** (`neo4j+s://08029be7.databases.neo4j.io`, database `08029be7`) gồm `310` nodes và `833` relationships thông qua lớp `Neo4jKGEngine` (kết hợp cơ chế dự phòng local sang `diabetes_triplets.json` nếu mất mạng).")
            ],
            "oral_cheat_sheet": "Neo4j là cơ sở dữ liệu đồ thị thuần túy lưu theo mô hình Property Graph: Node có Nhãn và Thuộc tính; Relationship là mũi tên có hướng, có Type và cũng mang Thuộc tính riêng được như Risk Ratio hay mô tả. Nhờ cơ chế Index-Free Adjacency trỏ thẳng nút kề nhau, Neo4j duyệt quan hệ nhiều bước nhanh hơn SQL JOIN rất nhiều."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/neo4j_kg_engine.py",
            "component": "class Neo4jKGEngine (dòng 40–58) kết nối Neo4j Aura Cloud qua Bolt",
            "snippet": """class Neo4jKGEngine:
    def __init__(self, uri=NEO4J_URI, user=NEO4J_USERNAME, password=NEO4J_PASSWORD, database=NEO4J_DATABASE):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def query(self, cypher: str, parameters: dict = None):
        session_kwargs = {"database": self.database} if self.database else {}
        with self.driver.session(**session_kwargs) as session:
            result = session.run(cypher, parameters or {})
            return [record.data() for record in result]""",
            "demo_guide": "Mở scripts/neo4j_kg_engine.py dòng 35–58 và gọi endpoint `/api/neo4j/summary` (`backend/main.py` dòng 335) để trình chiếu số node/relationship sống trên Neo4j Aura."
        }
    },
    {
        "id": 22,
        "category": "3. Knowledge Graphs, Neo4j and RAG",
        "question_en": "Explain the basic Cypher query language. Write Cypher queries to create a Patient, a Disease, and a relationship between them. Then retrieve the corresponding information.",
        "question_vi": "Giải thích ngôn ngữ truy vấn Cypher cơ bản. Viết truy vấn Cypher tạo nút Patient, nút Disease, quan hệ giữa chúng rồi truy xuất lại thông tin tương ứng.",
        "theory": {
            "points": [
                ("Định nghĩa ngôn ngữ Cypher là gì?",
                 "**Cypher** là ngôn ngữ truy vấn dành riêng cho đồ thị Neo4j (vai trò giống SQL đối với cơ sở dữ liệu bảng). Điểm đặc biệt của Cypher là dùng **ký hiệu vẽ trực quan bằng chữ (ASCII-art)**: cặp ngoặc tròn `()` tượng trưng cho nút tròn (Node), còn mũi tên ngoặc vuông `-[:QUAN_HE]->` tượng trưng cho cạnh nối, giúp đọc câu lệnh là hình dung ngay hình dáng đồ thị.\n"
                 "• Từ khóa cốt lõi: `CREATE` (tạo mới), `MERGE` (tạo nếu chưa có để tránh trùng), `MATCH` (tìm mẫu khớp trên đồ thị), `WHERE` (lọc điều kiện), `RETURN` (trả dữ liệu ra)."),
                ("1. Câu lệnh Cypher tạo nút Patient, Disease và quan hệ giữa chúng",
                 "MERGE (p:Patient {id: 'BN_001', name: 'Nguyễn Văn A', glucose: 172, hba1c: 8.2})\n"
                 "MERGE (d:Disease {id: 'Dai_thao_duong_Type_2', name: 'Đái tháo đường Type 2'})\n"
                 "MERGE (p)-[r:HAS_DIAGNOSIS {risk_score: 0.91, status: 'HIGH_RISK'}]->(d)\n"
                 "RETURN p, r, d;"),
                ("2. Câu lệnh Cypher truy xuất lại thông tin vừa tạo",
                 "MATCH (p:Patient {id: 'BN_001'})-[r:HAS_DIAGNOSIS]->(d:Disease)\n"
                 "RETURN p.name AS BenhNhan, p.hba1c AS HbA1c, type(r) AS QuanHe, r.risk_score AS NguyCo, d.name AS BenhLy;"),
                ("Lưu ý bảo mật khi chạy Cypher trên API Web của dự án",
                 "Trong `backend/main.py` (`/api/neo4j/query`), nhóm chặn các từ khóa ghi (`CREATE`, `MERGE`, `DELETE`, `SET`...) bằng `WRITE_CYPHER_PATTERN` để người dùng trên giao diện web chỉ được phép thực thi lệnh đọc `MATCH/RETURN` an toàn.")
            ],
            "oral_cheat_sheet": "Cypher là ngôn ngữ truy vấn cho đồ thị Neo4j, rất trực quan vì vẽ nút bằng ngoặc tròn () và quan hệ bằng mũi tên -[:TYPE]->. Dùng MERGE để tạo không trùng nút Patient, Disease cùng cạnh nối ở giữa; dùng MATCH ... WHERE ... RETURN để tìm và đọc lại dữ liệu. Trên Web API của đồ án em chỉ mở lệnh đọc MATCH để bảo mật."
        },
        "code": {
            "file_path": "baitaptieuluan/backend/main.py & scripts/check_neo4j_status.py",
            "component": "execute_cypher_query() (/api/neo4j/query, dòng 362–385) kiểm tra an toàn Cypher",
            "snippet": """# Endpoint thực thi truy vấn Cypher đọc an toàn (backend/main.py, dòng 362-375):
@app.post("/api/neo4j/query")
def execute_cypher_query(req: CypherRequest) -> Dict[str, Any]:
    if WRITE_CYPHER_PATTERN.search(req.cypher):
        raise HTTPException(status_code=400, detail="Chỉ hỗ trợ truy vấn đọc Cypher.")
    with driver.session(database=NEO4J_DATABASE) as session:
        rows = session.run(req.cypher).data()
    return {"rows": rows[:req.limit], "count": len(rows)}""",
            "demo_guide": "Mở backend/main.py dòng 362–385 và chạy thử câu `MATCH (n) RETURN labels(n), count(n)` qua Streamlit Tab 1 (Sub-tab Cypher) hoặc `/api/neo4j/query`."
        }
    },
    {
        "id": 23,
        "category": "3. Knowledge Graphs, Neo4j and RAG",
        "question_en": "Design a simple Knowledge Graph for diabetes. Identify appropriate entities and relationships among patients, symptoms, risk factors, measurements, diseases, and recommendations.",
        "question_vi": "Thiết kế một Knowledge Graph cho bệnh đái tháo đường: xác định các thực thể và mối quan hệ giữa bệnh nhân, triệu chứng, yếu tố nguy cơ, chỉ số đo, bệnh lý và khuyến nghị.",
        "theory": {
            "points": [
                ("Nguyên tắc thiết kế Schema Đồ thị Đái tháo đường",
                 "Để hỗ trợ cả tư vấn triệu chứng, cảnh báo chống chỉ định thuốc lẫn gợi ý lối sống, đồ thị cần nối thông được từ **hồ sơ người bệnh** sang **triệu chứng/chỉ số**, sang **bệnh lý/biến chứng** và kết nối tới **khuyến nghị thuốc/dinh dưỡng chuẩn ADA**."),
                ("1. Danh sách các nhóm Thực thể (Entities)",
                 "• **Patient (Bệnh nhân):** Hồ sơ ca bệnh hoặc nguồn cohort (`:Patient`, `:DatasetSource`).\n"
                 "• **Symptoms (Triệu chứng — :Symptom):** Hội chứng 4 nhiều (Tiểu nhiều, Khát nhiều, Ăn nhiều, Sụt cân), Nhìn mờ.\n"
                 "• **Risk Factors (Yếu tố nguy cơ — :Comorbidity, :LifestyleFactor):** Tăng huyết áp, Bệnh tim mạch, Béo phì, Hút thuốc lá, Vận động thể lực.\n"
                 "• **Measurements (Chỉ số đo sinh học — :Biomarker):** HbA1c, Glucose lúc đói, BMI, eGFR/Creatinine, Triglyceride.\n"
                 "• **Diseases & Complications (Bệnh lý — :Disease, :Complication):** Tiền đái tháo đường, ĐTĐ Type 1/Type 2, Suy thận eGFR < 30, DKA, Bệnh võng mạc.\n"
                 "• **Recommendations & Guidelines (Khuyến nghị — :Medication, :DocumentChunk):** Metformin, Empagliflozin SGLT2i, Insulin, đoạn hướng dẫn 5 PDF CDC."),
                ("2. Hệ thống Mối quan hệ kết nối giữa các nhóm (Relationships)",
                 "• `(Disease)-[:CO_TRIEU_CHUNG]->(Symptom)` và `(Disease)-[:CO_CHI_SO_XET_NGHIEM]->(Biomarker)`\n"
                 "• `(Comorbidity)-[:DONG_MAC_VA_TANG_NGUY_CO {risk_ratio}]->(Disease)` vs `(LifestyleFactor)-[:GIAM_NGUY_CO_BENH {risk_ratio}]->(Disease)`\n"
                 "• `(Medication)-[:DUOC_CHI_DINH_KHI]->(Disease)` và `(Medication)-[:CHONG_CHI_DINH_VOI]->(Complication)`\n"
                 "• `(Disease)-[:NGUY_CO_BIEN_CHUNG_MAN]->(Complication)` và `(DocumentChunk)-[:MENTIONS]->(Entity)`")
            ],
            "oral_cheat_sheet": "Sơ đồ Knowledge Graph Đái tháo đường gồm 6 nhóm nút chính: Patient/Cohort, Symptom (4 nhiều), Risk Factors (Tăng huyết áp, BMI, Vận động), Biomarker (Glucose, HbA1c, eGFR), Disease/Complication (ĐTĐ Type 1/2, Suy thận, DKA) và Recommendation (Metformin, SGLT2i, Insulin, CDC PDF); nối với nhau qua các cạnh CO_TRIEU_CHUNG, TANG/GIAM_NGUY_CO, DUOC_CHI_DINH_KHI và CHONG_CHI_DINH_VOI."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/neo4j_kg_engine.py & graph_rag_hybrid.py",
            "component": "Nhãn thực thể thực tế (_load_entities_cache dòng 68–77) & 11 quan hệ ưu tiên (L67–72)",
            "snippet": """# Schema thực tế đang truy vấn trên Neo4j Aura (graph_rag_hybrid.py, dòng 68-78):
MATCH (e)
WHERE (e:MedicalKnowledgeEntity OR e:Medication OR e:Disease
       OR e:Symptom OR e:Biomarker OR e:Comorbidity OR e:Complication
       OR e:LifestyleFactor OR e:DatasetSource)
  AND NOT e:Patient AND NOT e:DocumentChunk
RETURN e.id AS id, e.name AS name, coalesce(e.type, labels(e)[0]) AS type""",
            "demo_guide": "Mở scripts/graph_rag_hybrid.py dòng 68–78 chỉ rõ đủ các Labels thật đang chạy trên Neo4j Aura Cloud, và mở scripts/neo4j_kg_engine.py dòng 67–72 xem danh sách tên các loại cạnh."
        }
    },
    {
        "id": 24,
        "category": "3. Knowledge Graphs, Neo4j and RAG",
        "question_en": "Explain how Neo4j can support knowledge retrieval and reasoning. Give an example of traversing multiple relationships to retrieve relevant information.",
        "question_vi": "Giải thích cách Neo4j hỗ trợ truy xuất tri thức và suy luận. Nêu ví dụ duyệt qua nhiều mối quan hệ (multi-hop traversal) để truy xuất thông tin liên quan.",
        "theory": {
            "points": [
                ("Cách Neo4j hỗ trợ Truy xuất và Suy luận (Reasoning)",
                 "Tìm kiếm văn bản thông thường chỉ tìm được đoạn văn có chứa đúng từ khóa đứng cạnh nhau. Nếu thông tin A nằm ở mục bệnh lý còn thông tin C nằm ở mục dược lý, tìm kiếm từ khóa sẽ bị 'đứt mạch'. Neo4j giải quyết bằng **Duyệt đồ thị đa chặng (Multi-hop Traversal)**: đi theo chuỗi các cạnh nối tiếp nhau từ nút A → nút B → nút C để phát hiện ra các mối liên hệ bắc cầu ẩn sâu."),
                ("Ví dụ duyệt đa chặng thực tế (Multi-hop Traversal)",
                 "• **Câu hỏi:** *'Tôi bị tiểu đường Type 2 đã có biến chứng suy thận nặng eGFR = 25 thì dùng thuốc Metformin có sao không?'*\n"
                 "• **Đường đi suy luận qua nhiều bước (Multi-hop):**\n"
                 "  Bước 1: `(ĐTĐ Type 2)` ──`[:NGUY_CO_BIEN_CHUNG_MAN]`──> `(Suy thận mạn eGFR < 30)`\n"
                 "  Bước 2: `(Suy thận eGFR < 30)` <──`[:CHONG_CHI_DINH_VOI]`── `(Metformin)`\n"
                 "  Bước 3 (tìm lựa chọn thay thế): `(Empagliflozin / Insulin)` ──`[:DUOC_CHI_DINH_KHI / BAO_VE]`──> `(Thận & Tim mạch)`\n"
                 "Nhờ đó `Neo4jKGEngine` vừa kéo ra cảnh báo chống chỉ định Metformin (với priority 0 cao nhất trong `get_entity_subgraph`), vừa tìm chuỗi đường đi ngắn nhất giữa 2 khái niệm y khoa bất kỳ bằng `find_causal_path(start_id, end_id, max_hops=4)`.")
            ],
            "oral_cheat_sheet": "Neo4j hỗ trợ truy xuất chính xác và suy luận bắc cầu qua nhiều bước trung gian (multi-hop) thay vì tìm từ khóa rời rạc. Ví dụ đi từ Đái tháo đường Type 2 -> biến chứng Suy thận eGFR < 30 -> phát hiện CHONG_CHI_DINH_VOI Metformin, rồi tìm nhánh thuốc thay thế an toàn nhờ hàm get_entity_subgraph() và find_causal_path(shortestPath 4 bước)."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/neo4j_kg_engine.py",
            "component": "get_entity_subgraph() (dòng 59–89) & find_causal_path() (dòng 91–100)",
            "snippet": """# Duyệt đường đi ngắn nhất tối đa 4 chặng trên Neo4j (neo4j_kg_engine.py, dòng 91-100):
def find_causal_path(self, start_id: str, end_id: str, max_hops: int = 4):
    cypher = f\"\"\"
    MATCH p = shortestPath((start:MedicalEntity {{id: $start_id}})-[*..{max_hops}]-(end:MedicalEntity {{id: $end_id}}))
    RETURN [node in nodes(p) | node.name] AS path_nodes,
           [rel in relationships(p) | type(rel)] AS path_relations,
           length(p) AS length
    \"\"\"
    return records[0] if records else None""",
            "demo_guide": "Mở scripts/neo4j_kg_engine.py dòng 59–100 giải thích thứ tự ưu tiên 3 tầng quan hệ trong `get_entity_subgraph()` và đường đi `[*..4]` trong `find_causal_path()`."
        }
    },
    {
        "id": 25,
        "category": "3. Knowledge Graphs, Neo4j and RAG",
        "question_en": "What is Retrieval-Augmented Generation (RAG)? Explain why a RAG system combines information retrieval with a Large Language Model (LLM).",
        "question_vi": "Retrieval-Augmented Generation (RAG) là gì? Giải thích tại sao hệ thống RAG kết hợp truy xuất thông tin với Mô hình Ngôn ngữ Lớn (LLM).",
        "theory": {
            "points": [
                ("Định nghĩa RAG (Retrieval-Augmented Generation là gì?)",
                 "Hiểu một cách đơn giản nhất, **RAG giống như việc cho AI làm 'bài thi mở sách'** thay vì bắt nó nhớ thuộc lòng: trước khi trả lời câu hỏi của người dùng, hệ thống chạy đi **Tra cứu (Retrieval)** những đoạn tài liệu y khoa chuẩn xác nhất liên quan tới câu hỏi, rồi đưa các bằng chứng đó kèm vào ngữ cảnh để **Tổng hợp câu trả lời (Generation)** bám sát tài liệu."),
                ("4 lý do bắt buộc phải kết hợp Bộ Truy xuất (Retrieval) + LLM / Bộ tổng hợp",
                 "1. **Chống 'ảo giác' (Hallucination):** LLM thuần túy khi không biết rất hay tự bịa ra tên thuốc, liều lượng nghe cực kỳ tự tin nhưng sai lệch chết người trong y tế.\n"
                 "2. **Cập nhật kiến thức mới tức thì, không tốn tiền Train lại:** Khi Bộ Y tế hay ADA ra phác đồ mới 2024 hoặc có thêm PDF thống kê CDC mới, chỉ cần nạp file vào kho RAG là AI dùng được ngay, không phải huấn luyện lại mô hình khổng lồ.\n"
                 "3. **Có nguồn trích dẫn minh bạch (Citations):** Mọi câu khuyên đều đính kèm bằng chứng: trích từ trang nào của tài liệu CDC PDF nào hay thống kê bao nhiêu nghìn ca.\n"
                 "4. **Bảo vệ dữ liệu chuyên sâu:** Kho tài liệu riêng (`diabetes_corpus_v2.json` 233 đoạn) nằm gọn trong hệ thống, chỉ rút đúng 3 đoạn liên quan lúc hỏi.")
            ],
            "oral_cheat_sheet": "RAG là kỹ thuật 'cho AI mở sách tra tài liệu trước khi trả lời': kết hợp bước Truy xuất dữ liệu chuẩn xác với bước Sinh câu trả lời. Việc kết hợp này giúp AI không bịa chuyện (giảm ảo giác), dễ dàng cập nhật phác đồ mới không cần train lại mô hình, và luôn kèm được trích dẫn nguồn cụ thể cho người bệnh kiểm chứng."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/graph_rag_hybrid.py & datasets/knowledge_graph/diabetes_corpus_v2.json",
            "component": "GraphRAGSystem.answer_query() & _synthesize_answer() (233 chunks CDC/ADA)",
            "snippet": """# Bước Retrieval trước -> Generation sau trong GraphRAGSystem (graph_rag_hybrid.py):
docs = retriever.search(query, top_k=3)         # 1. Tra cứu mở sách (BM25 + Dense Cosine RRF)
# ... truy vấn đồ thị Neo4j Aura -> all_triplets[:15]
result["answer"] = self._synthesize_answer(     # 2. Tổng hợp câu trả lời bám chặt bằng chứng
    query=query, domain="Diabetes", bot_role=bot_role, mode=mode, docs=docs, triplets=all_triplets[:15]
)""",
            "demo_guide": "Mở scripts/graph_rag_hybrid.py dòng 176–267 chỉ rõ thứ tự bắt buộc: truy xuất `docs` + `triplets` gắn vào `citations` xong rồi mới gọi `_synthesize_answer()`."
        }
    },
    {
        "id": 26,
        "category": "3. Knowledge Graphs, Neo4j and RAG",
        "question_en": "Describe the complete architecture of a RAG system. Explain document ingestion, text chunking, embedding generation, vector storage, retrieval, and response generation.",
        "question_vi": "Mô tả kiến trúc hoàn chỉnh của hệ thống RAG: nạp tài liệu, chia đoạn (chunking), tạo vector nhúng (embedding), lưu trữ vector, truy xuất và sinh câu trả lời.",
        "theory": {
            "points": [
                ("1. Nạp tài liệu (Document Ingestion)",
                 "Thu thập và đọc văn bản từ tài liệu gốc (PDF, CSV, JSON). Trong dự án, `build_diabetes_kg_from_csv_pdf.py` dùng PyMuPDF (`fitz.open`) đọc **5 tài liệu PDF chính thức của CDC** (84 trang), kết hợp chuẩn ADA 2024 / BYT và số liệu thống kê từ **7 tệp CSV**."),
                ("2. Chia nhỏ văn bản (Text Chunking) — 'Cắt miếng vừa miệng có gối đầu'",
                 "Một file PDF dài chục trang không thể nhồi cả vào bộ nhớ tìm kiếm một lúc được -> phải cắt thành từng đoạn nhỏ gọi là **chunks**. Dự án cắt đoạn **800 ký tự** có **gối đầu (overlap) 120 ký tự** giữa đoạn trước và đoạn sau để tránh bị cắt ngang giữa câu làm mất ý -> tạo thành **233 chunks** chuẩn trong `diabetes_corpus_v2.json`."),
                ("3. Tạo biểu diễn tìm kiếm / Embedding (Embedding & Indexing)",
                 "Chuyển văn bản chữ viết thành con số để máy tính so sánh được độ giống nhau. Trong `scripts/rag_engine.py`, mỗi chunk được mã hóa theo **2 góc độ**: (a) Trọng số từ khóa `OkapiBM25`; (b) Vector ngữ nghĩa 1-gram & 2-gram `DenseVectorRetriever` chuẩn hóa chuẩn L2."),
                ("4. Lưu trữ (Vector & Knowledge Storage)",
                 "Lưu toàn bộ đoạn văn bản cùng chỉ mục vector vào bộ nhớ tìm kiếm nhanh (`diabetes_corpus_v2.json` + vector index trên RAM) và đồng bộ nút `:DocumentChunk` lên Neo4j Aura."),
                ("5. Truy xuất & Xếp hạng lai (Retrieval & Hybrid RRF)",
                 "Khi người dùng hỏi, `HybridRAGRetriever` tìm song song bằng BM25 + Vector Cosine rồi trộn bảng xếp hạng bằng công thức **Reciprocal Rank Fusion (RRF)**: `điểm = 1/(60 + hạng_BM25) + 1/(60 + hạng_Vector)`, đồng thời dịch từ khóa Việt->Anh để lôi được cả tài liệu CDC PDF."),
                ("6. Sinh câu trả lời (Response Generation)",
                 "Ghép top 3 đoạn văn bản + bộ ba đồ thị tìm được vào `_synthesize_answer()` để trả lời có cấu trúc 3 phần rõ ràng kèm mục trích dẫn nguồn PDF/trang.")
            ],
            "oral_cheat_sheet": "Kiến trúc RAG hoàn chỉnh chạy qua 6 khâu: (1) Nạp 5 PDF CDC + ADA; (2) Chia chunk dài 800 ký tự gối đầu 120 ký tự để không đứt nghĩa thành 233 chunks; (3) Biểu diễn số bằng Okapi BM25 và Dense Vector; (4) Lưu kho JSON & Neo4j; (5) Truy xuất lai trộn bằng RRF 1/(60+hạng); (6) Sinh câu trả lời gắn trích dẫn."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/rag_engine.py & build_diabetes_kg_from_csv_pdf.py",
            "component": "OkapiBM25 (L34), DenseVectorRetriever (L90) & HybridRAGRetriever RRF (L151)",
            "snippet": """# Hybrid Search trộn điểm xếp hạng BM25 + Vector Cosine bằng RRF (rag_engine.py, L151-178):
class HybridRAGRetriever:
    def search(self, query: str, top_k: int = 3, rrf_k: int = 60):
        bm25_res = self.bm25.search(query, top_k=top_k * 2)
        dense_res = self.dense.search(query, top_k=top_k * 2)
        scores = {}
        for rank, (doc, _) in enumerate(bm25_res):
            scores[doc['id']] = scores.get(doc['id'], 0.0) + 1.0 / (rrf_k + rank + 1)
        for rank, (doc, _) in enumerate(dense_res):
            scores[doc['id']] = scores.get(doc['id'], 0.0) + 1.0 / (rrf_k + rank + 1)""",
            "demo_guide": "Mở scripts/rag_engine.py dòng 34–190 giải thích cách tự cài OkapiBM25 từ đầu và công thức gộp thứ hạng RRF."
        }
    },
    {
        "id": 27,
        "category": "3. Knowledge Graphs, Neo4j and RAG",
        "question_en": "Compare traditional keyword retrieval, vector similarity search, and Knowledge Graph retrieval. What are their advantages and limitations?",
        "question_vi": "So sánh truy xuất từ khóa truyền thống (Keyword/BM25), tìm kiếm tương đồng vector (Vector Search) và truy xuất Đồ thị tri thức (KG Retrieval). Nêu ưu và nhược điểm của từng cách.",
        "theory": {
            "points": [
                ("1. Truy xuất từ khóa truyền thống (Keyword / Okapi BM25)",
                 "• **Cách hoạt động:** Đếm xem từ trong câu hỏi có xuất hiện trùng mặt chữ trong tài liệu hay không (ưu tiên từ hiếm).\n"
                 "• **Ưu điểm:** Cực nhanh, bắt rất chuẩn mã bệnh, tên thuốc hoặc chỉ số cụ thể (`HbA1c`, `SGLT2`, `eGFR < 30`, `DKA`).\n"
                 "• **Nhược điểm:** Bó tay với từ đồng nghĩa hoặc khác ngôn ngữ (tìm `'đường huyết cao'` sẽ trượt văn bản viết `'hyperglycemia'`)."),
                ("2. Tìm kiếm tương đồng Vector (Vector Similarity Search)",
                 "• **Cách hoạt động:** Biến câu hỏi và văn bản thành tọa độ vector rồi đo góc gần nhau (Cosine Similarity).\n"
                 "• **Ưu điểm:** Rất nhanh (`0,22 ms` trong benchmark), hiểu được câu văn gần ý nghĩa ngay cả khi không trùng y hệt từ.\n"
                 "• **Nhược điểm:** Dễ bị loãng ngữ nghĩa trên câu dài và **không biết suy luận logic bắc cầu** nhiều bước (trên 20 câu test của đồ án, Vector-only đạt `Recall = 0,1479`, `Faithfulness = 0,7720`)."),
                ("3. Truy xuất Đồ thị tri thức (Neo4j Knowledge Graph)",
                 "• **Cách hoạt động:** Tìm đúng tên thực thể rồi đi theo các mũi tên quan hệ đã xác thực.\n"
                 "• **Ưu điểm:** Độ tin cậy cực cao, suy luận được chuỗi nguyên nhân – chống chỉ định chuẩn xác (`Recall = 0,6833`, `Faithfulness = 0,9150`).\n"
                 "• **Nhược điểm:** Chỉ trả ra các cặp liên kết khô khan chứ thiếu văn cảnh giải thích dài, mất ~`77,60 ms` nối cloud."),
                ("4. Vì sao dự án gộp thành Hybrid GraphRAG?",
                 "Kết hợp cả BM25 + Vector + Neo4j KG giúp tận dụng ưu điểm của cả 3: **Recall tăng lên `0,7508`** và **Độ trung thực Faithfulness đạt `0,9375`** với độ trễ chỉ `85,92 ms`.")
            ],
            "oral_cheat_sheet": "Keyword/BM25 tìm đúng mặt chữ tên thuốc/mã bệnh nhưng kẹt từ đồng nghĩa; Vector tìm theo ngữ nghĩa nhanh nhưng yếu suy luận quan hệ (Recall chỉ 0,148); Neo4j KG suy luận quan hệ chuẩn xác không bịa (Faithfulness 0,915) nhưng thiếu giải thích văn bản. Kết hợp thành Hybrid GraphRAG đạt tốt nhất: Recall 0,7508 và Faithfulness 0,9375."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/benchmark_kg_rag.py & benchmark_results_kgrag.json",
            "component": "evaluate_retrieval() & run_benchmarks() đối sánh 3 phương pháp",
            "snippet": """// Số liệu đối sánh thực nghiệm lưu tại benchmark_results_kgrag.json:
{
  "vector_only": { "precision": 0.2000, "recall": 0.1479, "faithfulness": 0.7720, "latency_ms": 0.22 },
  "kg_only":     { "precision": 0.4611, "recall": 0.6833, "faithfulness": 0.9150, "latency_ms": 77.60 },
  "graph_rag":   { "precision": 0.4611, "recall": 0.7508, "faithfulness": 0.9375, "latency_ms": 85.92 }
}""",
            "demo_guide": "Mở benchmark_results_kgrag.json và scripts/benchmark_kg_rag.py dòng 83–158 để chỉ trực tiếp bảng đo thực nghiệm giữa 3 phương pháp."
        }
    },
    {
        "id": 28,
        "category": "3. Knowledge Graphs, Neo4j and RAG",
        "question_en": "How can Neo4j Knowledge Graphs and RAG be integrated into a diabetes intelligent assistant? Explain how the system retrieves relevant knowledge and generates grounded responses.",
        "question_vi": "Làm thế nào tích hợp Neo4j Knowledge Graph và RAG vào trợ lý thông minh bệnh tiểu đường? Giải thích cách hệ thống truy xuất tri thức và sinh phản hồi có căn cứ.",
        "theory": {
            "points": [
                ("Mô hình tích hợp Neo4j + RAG trong dự án (`GraphRAGSystem` & `ClinicalKnowledgeAgent`)",
                 "Thay vì chỉ dựa vào 1 kênh văn bản dễ thiếu logic y khoa, nhóm gộp song song **Kênh Đồ thị Neo4j** (cung cấp quan hệ nhân quả & chống chỉ định cứng) và **Kênh Hybrid RAG 233 chunks** (cung cấp giải thích hướng dẫn chi tiết từ CDC/ADA)."),
                ("Quy trình 4 bước từ câu hỏi đến câu trả lời có căn cứ",
                 "1. **Nhận diện thực thể (`extract_entities()`):** Khi người dùng hỏi (ví dụ về Metformin và Suy thận), hệ thống ánh xạ từ khóa sang ID thực thể chuẩn (`KB_DRUG_METFORMIN`, `BIO_Cr`) kèm từ khóa tiếng Anh để tìm chéo CDC PDF.\n"
                 "2. **Truy xuất Kênh Đồ thị (`Neo4jKGEngine.get_entity_subgraph`):** Chạy Cypher kéo tối đa 15–18 bộ ba quan hệ kèm số liệu thực nghiệm (`risk_ratio`, `cohort_n`). Nếu Neo4j Aura mất kết nối Internet, hệ thống tự động đọc `diabetes_triplets.json` cục bộ không bị sập.\n"
                 "3. **Truy xuất Kênh Văn bản (`HybridRAGRetriever`):** Lấy top 3 đoạn hướng dẫn chuẩn nhất (luôn giữ ít nhất 1 dẫn chứng PDF CDC có ghi rõ tên tài liệu & số trang).\n"
                 "4. **Tổng hợp có căn cứ (`_synthesize_answer()`):** Ghép phân tích chuyên môn cùng mục *'Bằng chứng đối chiếu Neo4j KG'* và danh sách nguồn trích dẫn (`citations`), tuyệt đối không tự bịa số liệu ngoài kho.")
            ],
            "oral_cheat_sheet": "Hệ thống tích hợp song song 2 kênh: nhận diện thực thể trong câu hỏi -> gọi Neo4j Aura lấy các bộ ba quan hệ (có dự phòng file triplets local nếu mất mạng) và gọi HybridRAG (BM25+Dense) trên 233 chunks CDC/ADA -> hợp nhất thành câu trả lời có cả giải thích chi tiết lẫn trích dẫn trang tài liệu xác thực."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/graph_rag_hybrid.py & scripts/diabetes_multi_agent_system.py",
            "component": "GraphRAGSystem.answer_query() (dòng 156–267) & ClinicalKnowledgeAgent.run() (L370–570)",
            "snippet": """# Tích hợp 2 kênh trong GraphRAGSystem.answer_query() (graph_rag_hybrid.py):
docs = retriever.search(query, top_k=3)                   # Kênh 1: Hybrid RAG 233 chunks
matched_entities = self.extract_entities(query, domain)   # Nhận diện thực thể
for ent in matched_entities:
    subgraph = self.kg_engine.get_entity_subgraph(ent['id'], hops=1) # Kênh 2: Neo4j Cypher
result["answer"] = self._synthesize_answer(query, domain, bot_role, mode, docs, all_triplets)""",
            "demo_guide": "Mở Tab 2 Streamlit (`deploy/app.py` dòng 56–127) gõ câu hỏi về Metformin hoặc hội chứng 4 nhiều, sau đó bấm mở mục '📄 Nguồn tham khảo y khoa' để chỉ rõ bằng chứng Neo4j & CDC trả về."
        }
    }
]
