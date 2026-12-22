# 🌐 TỔNG HỢP CHUẨN HÓA SONG NGỮ VIỆT – ANH, KNOWLEDGE GRAPH (3.884 NODES) & CYPHER NEO4J

> **Mục tiêu tài liệu:** Giải thích trọn vẹn từ gốc đến ngọn cách hệ thống **nối dữ liệu/truy vấn tiếng Việt với kho tri thức CSV & PDF tiếng Anh**, cấu trúc thực tế bên trong **`3.884` nút / `17.139` cạnh** trên Neo4j Aura (`08029be7`), cách dùng [db_diabet.cypher](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/db_diabet.cypher), quy trình **thêm (add) dữ liệu mới vào KB**, cùng **bộ lệnh Cypher thực chiến** để demo mượt mà trên Neo4j Aura Studio / Streamlit / FastAPI.

---

## 🗺️ PHẦN 1: SƠ ĐỒ TỔNG QUAN CẦU NỐI SONG NGỮ VIỆT $\leftrightarrow$ ANH

Máy tính **không tự hiểu** chữ `"tăng huyết áp"` tiếng Việt tương đương với `"HighBP"` hay `"hypertension"` tiếng Anh. Toàn bộ sự "bắt tay" giữa 2 ngôn ngữ trong dự án thực chất được thiết kế qua **4 lớp cầu nối trung gian** từ lúc nạp dữ liệu đến lúc trả lời:

```mermaid
flowchart TD
    Q["👤 Người dùng hỏi Tiếng Việt\n(VD: 'Tiểu nhiều, huyết áp cao, uống Metformin bị suy thận' hoặc từ mới 'cứng cơ bắp')"] --> SOT["📘 Single Source of Truth\nbilingual_ontology_config.json (36 nhóm)\n+ medical_lexicon.py"]
    SOT --> P1["1. Mạng Deep Learning MoE V2\nget_moe_bilingual_concepts() (16 khái niệm chuẩn MD5)\n-> Băm cùng ID vào Vector 48 chiều"]
    SOT --> P2["2. Tìm kiếm PDF CDC Tiếng Anh\nexpand_query_vi_to_en() (33 ánh xạ Việt -> Anh)\n-> Okapi BM25 + Dense Vector RRF"]
    SOT --> P3["3. Truy vấn Đồ thị Neo4j Aura\nextract_medical_keywords_smart() + SemanticKGNodeIndex (673 nút)\n-> Neo Cypher theo node_ids + name / english_name"]

    subgraph KG["🔗 ĐỒ THỊ TRI THỨC LAI SONG NGỮ (3.884 Nút | 17.139 Cạnh)"]
        direction LR
        PDF["5 PDF CDC Tiếng Anh\n(221 DocumentChunk)"] -- "MENTIONS\n(ENTITY_KEYWORDS)" --> CORE["Nút Y Khoa Chuẩn\n(name=Việt + english_name=Anh)"]
        CSV["7 CSV Mỹ (>711k ca)\n(2.978 Patient + 495 Diagnosis)"] -- "MINED_FROM_CSV / DUNG_THUOC" --> CORE
        CORE -- "EQUIVALENT_TO\n(9 cạnh cầu nối)" --> ADA["27 Nút Luật ADA 2024 / BYT\n(100% Tiếng Việt)"]
    end

    P1 & P2 & P3 --> KG
    KG --> OUT["💬 Tổng hợp Câu trả lời Tiếng Việt\n+ Kèm trích dẫn trang PDF CDC tiếng Anh & Bộ ba Neo4j"]

    classDef user fill:#eff6ff,stroke:#1d4ed8,stroke-width:1.5px;
    classDef bridge fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px;
    classDef kg fill:#ecfdf5,stroke:#059669,stroke-width:2px;
    class Q user;
    class P1,P2,P3 bridge;
    class PDF,CSV,CORE,ADA,OUT kg;
```

---

## 🔗 PHẦN 2: CHI TIẾT 4 CƠ CHẾ NỐI TIẾNG ANH $\leftrightarrow$ TIẾNG VIỆT TRONG MÃ NGUỒN

### 2.1. Bảng Tra cứu Nhanh 4 Cầu nối Song ngữ

| Vị trí cầu nối | Tệp mã nguồn & Dòng | Cơ chế nối Tiếng Anh $\leftrightarrow$ Tiếng Việt | Ví dụ thực tế |
| :--- | :--- | :--- | :--- |
| **0. Nguồn chân lý duy nhất (SSOT)** | [bilingual_ontology_config.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/datasets/knowledge_graph/bilingual_ontology_config.json) + [medical_lexicon.py#L73-L375](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/medical_lexicon.py#L73-L375) | Tập trung `36` khái niệm y khoa song ngữ + `extra_pdf_entity_bridges`, hàm `_match_alias()` kiểm tra biên từ (tránh khớp nhầm chuỗi con như `"cá"` trong `"acarbose"`) và `SemanticKGNodeIndex` (Word + Char N-gram TF-IDF trên `673` nút phi-`Patient`). | Mọi module đọc từ một nguồn cấu hình; hỏi từ lạ `"cứng cơ bắp"` tự khớp `SYM_muscle_stiffness` (`0.2886`). |
| **1. Đầu vào Deep Learning (`MoE V2`)** | [diabetes_moe_transformer.py#L69-L111](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_moe_transformer.py#L69-L111) + [diabetes_multi_agent_system.py#L204-L257](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L204-L257) | `get_moe_bilingual_concepts()` bảo toàn chính xác thứ tự **`16` khái niệm `CLINICAL_BILINGUAL_CONCEPTS`** + `alias_map` (`14` cột) ép từ khóa Việt có/không dấu & Anh băm vào **cùng ô vector 48 chiều** (`+2.0`), giữ nguyên 100% vector hash MD5 của checkpoint đã huấn luyện. | `"tiểu nhiều"` / `"tieu nhieu"` (Việt) và `"polyuria"` (CSV Anh) cùng băm qua khóa `"concept_polyuria"`. |
| **2. Truy xuất 221 đoạn PDF CDC tiếng Anh** | [graph_rag_hybrid.py#L164-L173](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/graph_rag_hybrid.py#L164-L173) | `expand_query_vi_to_en()` (`33` ánh xạ Việt $\rightarrow$ Anh từ config chung, hỗ trợ cả không dấu) tự động mở rộng câu hỏi tiếng Việt sang cụm từ khóa tiếng Anh để truy xuất bổ sung dẫn chứng `CDC_PDF_Guideline`. | `"tăng huyết áp"` $\rightarrow$ `"blood pressure hypertension"` để tìm đúng trang PDF CDC. |
| **3. Lưu & Nối thực thể trên Đồ thị Neo4j** | [build_diabetes_kg_from_csv_pdf.py#L406-L500](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/build_diabetes_kg_from_csv_pdf.py#L406-L500) & [#L619-L670](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/build_diabetes_kg_from_csv_pdf.py#L619-L670) | (a) Gắn song song `name` (Việt) + `english_name` (Anh) lên **cùng 1 nút**;<br>(b) **`ENTITY_KEYWORDS`** (`18` nhóm từ `get_pdf_entity_keywords()`) nối `DocumentChunk` tiếng Anh sang nút Việt bằng cạnh **`MENTIONS`**;<br>(c) **`9` cạnh cầu nối `EQUIVALENT_TO`** nối nút CSV Mỹ sang nút quy tắc ADA/BYT tiếng Việt. | `Metformin` (19.988 ca Mỹ) $\xrightarrow{\text{EQUIVALENT\_TO}}$ `KB_DRUG_METFORMIN`; trang PDF có `"renal"` $\xrightarrow{\text{MENTIONS}}$ `Suy_than_man_eGFR_duoi_30`. |
| **4. Truy vấn Cypher & Dịch mô tả Cạnh** | [diabetes_multi_agent_system.py#L385-L531](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L385-L531) + [neo4j_kg_engine.py#L59-L89](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/neo4j_kg_engine.py#L59-L89) + [graph_rag_hybrid.py#L96-L136](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/graph_rag_hybrid.py#L96-L136) | `extract_medical_keywords_smart()` trả cả `keywords` và `node_ids` (fallback sang `SemanticKGNodeIndex` nếu không khớp từ điển cứng); câu Cypher khớp **`h.id IN $node_ids OR t.id IN $node_ids`** kết hợp `CONTAINS`, và dùng `CASE` dịch mô tả cạnh tiếng Anh ngay trong Cypher. | `"Thuốc acarbose..."` $\rightarrow$ `node_ids=['Acarbose', ...]`; `"cứng cơ bắp"` $\rightarrow$ `['SYM_muscle_stiffness']`. |

### 2.2. Tại sao truy vấn Tiếng Việt vẫn bắt được Cạnh Tiếng Anh?
Trong tổng số `17.139` cạnh, có **`~95,6%` là tiếng Việt không dấu** (khoảng `49` loại như `MAC_BENH`, `DUNG_THUOC`, `CHONG_CHI_DINH_VOI`, `CO_TRIEU_CHUNG`...) và chỉ **`6` loại cạnh mang tên tiếng Anh** (`762 / 17.139` cạnh $\approx 4,4\%$ gồm: `MENTIONS` `485`, `HAS_CHUNK` `221`, `MINED_FROM_CSV` `44`, `EQUIVALENT_TO` `9`, `IS_SUBTYPE_OF` `2`, `PROGRESSES_TO_RISK` `1`).

Hệ thống **không bắt người dùng gõ tên cạnh**, mà truy vấn theo kiểu **Neo từ Nút (`Entity-Anchored Traversal`)**:
1. Tìm trúng nút bằng tên Việt (`h.name`), tên Anh (`h.english_name`) hoặc mô tả cạnh (`r.description`).
2. Quét `MATCH (src)-[rel]-(dst)` để lấy toàn bộ cạnh kề `rel` bất kể nhãn cạnh là tiếng Anh hay tiếng Việt.
3. Sắp xếp ưu tiên `0 -> 1 -> 2` và dùng `coalesce(rel.description, CASE ... END)` sinh mô tả tiếng Việt đọc hiểu ngay cho người dùng ([neo4j_kg_engine.py#L66-L80](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/neo4j_kg_engine.py#L66-L80)).

---

## 🧩 PHẦN 3: BÊN TRONG `3.884` NÚT & `17.139` CẠNH THỰC TẾ CÓ GÌ?

Kiểm tra trực tiếp trên tệp nguồn [kg_full_payload.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/datasets/knowledge_graph/kg_full_payload.json) và [db_diabet.cypher](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/db_diabet.cypher) (`21.072` dòng, `3.515.482` bytes):

### 3.1. Cơ cấu Ngôn ngữ & Thành phần của KB
- **Đồ thị Neo4j (`3.884` nút — cụm chính `08029be7`):**
  1. **Tầng Tri thức Lõi & Bằng chứng (`~390` nút):**
     - `27` `:MedicalKnowledgeEntity` (chuẩn ADA 2024 / QĐ 5481 BYT — **100% tiếng Việt**).
     - Nhóm thực thể y khoa từ CSV & Ontology (`21` `:Symptom`, `16` `:Medication`, `12` `:Complication`, `9` `:Biomarker`, `4` `:Disease`, `4` `:LifestyleFactor`, `3` `:Comorbidity`, `3` `:RiskFactor`, `4` `:GlycemicIndex`, `2` `:Contraindication`...) — lưu **song ngữ `name` Việt + `english_name` Anh**.
     - `221` `:DocumentChunk` + `5` `:PDFDocument` (trích từ 5 tài liệu PDF CDC — **tiếng Anh**).
     - `7` `:DatasetSource` (đại diện 7 tệp CSV > 711k ca).
  2. **Tầng Dữ liệu Bệnh án Thực chứng (`~3.514` nút = `~90%` tổng số nút):**
     - `2.978` `:Patient` (`P_xxx`, nạp từ `3.500` lượt nhập viện đầu của `diabetes_130_us_hospitals.csv` qua [ingest_heavy_diabetes_graph.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/ingest_heavy_diabetes_graph.py)).
     - `495` `:Diagnosis` (`DIAG_xxx` theo mã ICD-9, các bệnh chính đã Việt hóa).
     - `41` `:MedicalSpecialty` (`Cardiology`, `Endocrinology`...) và `6` `:LabResult`.
- **Kho Văn bản RAG ([diabetes_corpus_v2.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/datasets/knowledge_graph/diabetes_corpus_v2.json) — `233` đoạn):**
  - `12` tài liệu từ [diabetes_corpus.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/datasets/knowledge_graph/diabetes_corpus.json): **100% Tiếng Việt**.
  - `221` đoạn trích `CDC_PDF_Guideline`: **100% Tiếng Anh**.
- **Kho Bộ ba Dự phòng Offline (`_load_local_kg_triplets()` tại [medical_lexicon.py#L225-L292](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/medical_lexicon.py#L225-L292)):** Hợp nhất `42` bộ ba chuẩn trong [diabetes_triplets.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/datasets/knowledge_graph/diabetes_triplets.json) với toàn bộ cạnh phi-`Patient` từ `kg_full_payload.json` và `kg_v2_payload.json` thành **880 bộ ba** (kèm **410 thực thể** cốt lõi cho `GraphRAGSystem` offline và **673 nút** cho `SemanticKGNodeIndex`), tự động kích hoạt khi Neo4j Aura mất mạng.

> [!IMPORTANT]
> **Vai trò thật của `2.978` nút `:Patient` + `495` `:Diagnosis` (cách trả lời chuẩn nếu thầy hỏi):**
> - **Không dùng để suy luận luật y tế** (truy vấn tư vấn của `ClinicalKnowledgeAgent` và `Neo4jKGEngine` chủ động loại bỏ bằng **`WHERE NOT h:Patient AND NOT t:Patient`**).
> - **Dùng làm tầng Dữ liệu Thực chứng (`Clinical Cohort Layer`)** để chạy Cypher thống kê số ca dùng `Metformin`/`Insulin`, số ngày nằm viện trung bình (`kaggle_stats` tại [diabetes_multi_agent_system.py#L481-L505](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L481-L505)) và phục vụ `5` kịch bản truy vấn trực tiếp trên Dashboard Streamlit ([diabetes_dashboard_tab.py#L733-L767](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/diabetes_dashboard_tab.py#L733-L767)).

---

## ➕ PHẦN 4: QUY TRÌNH KHI THÊM (ADD) DỮ LIỆU MỚI VÀO KB

1. **Thêm tài liệu PDF mới:**
   - Đặt file PDF vào `datasets/pdfs/` $\rightarrow$ chạy [build_diabetes_kg_from_csv_pdf.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/build_diabetes_kg_from_csv_pdf.py).
   - Script cắt đoạn (`chunk_size=800`, `overlap=120`), tự động nối cạnh `HAS_CHUNK` & `MENTIONS` qua `ENTITY_KEYWORDS`, gộp vào `diabetes_corpus_v2.json` và xuất câu `MERGE` chuẩn Cypher (nên **không bị trùng nút**), rồi đẩy lên Neo4j qua [push_cypher_to_neo4j.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/push_cypher_to_neo4j.py).
2. **Cách hệ thống đọc dữ liệu vừa add lúc chạy thật (sau nâng cấp Single Source of Truth + Semantic Node Index):**
   - **Tầng Văn bản RAG (`HybridRAGRetriever` — [diabetes_multi_agent_system.py#L533-L545](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L533-L545)):** Tự dựng lại chỉ mục `OkapiBM25` + `DenseVectorRetriever` mỗi khi bật server $\rightarrow$ **hễ add vào `diabetes_corpus_v2.json` là tìm thấy ngay** (nếu là chủ đề tiếng Anh mới, chỉ cần thêm 1 mục vào [bilingual_ontology_config.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/datasets/knowledge_graph/bilingual_ontology_config.json) là đồng bộ cả `vi_to_en`, `ENTITY_KEYWORDS` lẫn `neo4j_aliases`).
   - **Tầng Đồ thị Neo4j (`ClinicalKnowledgeAgent` — [diabetes_multi_agent_system.py#L385-L531](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L385-L531) & `GraphRAGSystem`):** Đi qua `36` nhóm khái niệm trong `bilingual_ontology_config.json`; nếu người dùng hỏi thuật ngữ mới chưa có trong từ điển cứng, **`SemanticKGNodeIndex` tự động quét vector Word + Char N-gram trên toàn bộ nút phi-`Patient`** để trả về đúng `node_ids` cho Cypher (`h.id IN $node_ids OR t.id IN $node_ids`), **không còn bị ép về `["type 2"]` như trước**.

---

## 💻 PHẦN 5: SỬ DỤNG CYPHER & XEM ĐỒ THỊ ĐẸP TRÊN NEO4J AURA STUDIO

### 5.1. Những chỗ chạy Cypher sẵn có trong Đồ án
1. **Tab Streamlit ([diabetes_dashboard_tab.py#L720-L799](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/diabetes_dashboard_tab.py#L720-L799)):** Có sẵn `Custom Cypher Query` + `5` kịch bản chọn cụm `08029be7` (`3.884` nút) hoặc `c8f9f820` (`3.546` nút).
2. **FastAPI Endpoint ([backend/main.py#L340-L385](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/backend/main.py#L340-L385)):**
   - `GET /api/neo4j/summary`: Đếm live nút/cạnh trên Aura `08029be7`.
   - `POST /api/neo4j/query`: Thực thi Cypher đọc (`MATCH`), có **`WRITE_CYPHER_PATTERN`** ([backend/main.py#L98-L101](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/backend/main.py#L98-L101)) chặn `DELETE/DROP/CREATE/MERGE/SET` bảo vệ DB công khai.
3. **Kịch bản Cypher đầy đủ:** [db_diabet.cypher](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/db_diabet.cypher) (`21.072` dòng = `3.884` nút + `17.139` cạnh + `4` câu query mẫu ở `L21064–L21072`).

### 5.2. Khắc phục hiển thị trên Neo4j Aura Query (Tránh dải chấm xám hình trăng khuyết)
Khi chạy `MATCH (n) OPTIONAL MATCH (n)-[r]->(m) RETURN n, r, m` trên Aura Studio, mặc định `Visualization node limit = 1000` và `Record limit = 5000` sẽ cắt `12.139` cạnh phía sau (như các cạnh nối vào `DIAG_429` ở dòng `12.844–18.764` của `db_diabet.cypher`), khiến các nút chưa kịp tải cạnh bị lực đẩy Force-Directed dạt thành **vòng cung chấm xám ở mép phải**.

**Bộ 4 câu Cypher chuẩn để trình bày đẹp nhất cho Thầy xem:**

```cypher
// 1. ĐẸP & RÕ NHẤT: Chỉ hiện Mạng Tri thức Y khoa Lõi (ẩn Patient, Diagnosis ICD-9 và DocumentChunk)
MATCH (h)-[r]->(t)
WHERE NOT h:Patient AND NOT t:Patient
  AND NOT h:Diagnosis AND NOT t:Diagnosis
  AND NOT h:DocumentChunk AND NOT t:DocumentChunk
RETURN h, r, t
LIMIT 250;
```

```cypher
// 2. Xem Tri thức Y khoa Lõi + luôn 5 PDF CDC (DocumentChunk liên kết thực thể)
MATCH (h)-[r]->(t)
WHERE NOT h:Patient AND NOT t:Patient
  AND NOT h:Diagnosis AND NOT t:Diagnosis
RETURN h, r, t
LIMIT 400;
```

```cypher
// 3. Xem thống kê phân bố 3.884 nút theo từng Nhãn
MATCH (n) UNWIND labels(n) AS Label
RETURN Label, count(n) AS SoLuong
ORDER BY SoLuong DESC;
```

```cypher
// 4. Xem FULL toàn đồ thị (Nhớ vào ⚙️ Settings chỉnh Visualization node limit = 5000 & Record limit = 20000 trước)
MATCH (n)-[r]->(m)
RETURN n, r, m
LIMIT 20000;
```

> [!TIP]
> **Mẹo thêm nhanh 1 tri thức mới trực tiếp bằng Cypher (`MERGE` an toàn, chạy trên Aura Console hoặc Streamlit):**
> ```cypher
> MERGE (a:MedicalKnowledgeEntity {id: 'KB_DRUG_SEMAGLUTIDE'})
> ON CREATE SET a.name = 'Semaglutide (GLP-1 RA)', a.english_name = 'semaglutide', a.domain = 'Diabetes'
> WITH a
> MATCH (b:MedicalKnowledgeEntity {id: 'KB_DIAB_TYPE2'})
> MERGE (a)-[r:DUOC_CHI_DINH_CHO]->(b)
> ON CREATE SET r.description = 'Giảm HbA1c, hỗ trợ giảm cân và bảo vệ tim mạch ở ĐTĐ Type 2', r.source = 'ADA 2024'
> RETURN a.name AS ThuocMoi, type(r) AS QuanHe, b.name AS Benh;
> ```

---

## ✅ PHẦN 6: KIỂM CHỨNG THỰC TẾ TRÊN NEO4J AURA LIVE SAU NÂNG CẤP

Kiểm thử trực tiếp trên cụm Neo4j Aura `08029be7` (`3.884` nút, `17.139` quan hệ — chạy đạt chuẩn sau nâng cấp):

1. **Độ đồng bộ MoE V2:** `CLINICAL_BILINGUAL_CONCEPTS` khớp 100% với 16 khái niệm gốc; `encode_clinical_text(...)` giữ nguyên vector `(48,)` (`nonzero = 23`, `sum = 1.356208`).
2. **Truy vấn từ khóa lạ qua `SemanticKGNodeIndex` (không rơi về `["type 2"]`):**
   - `"Tôi bị cứng cơ bắp"` $\rightarrow$ `source = semantic_node_index`, `node_ids = ['SYM_muscle_stiffness']`, Neo4j Aura trả về **2** bộ ba live (`Đái tháo đường -> CO_TRIEU_CHUNG -> Cứng cơ`, nguồn `diabetes_early_stage_symptoms.csv`), latency `853.1 ms`.
   - `"Thuốc acarbose uống thế nào"` $\rightarrow$ `source = unified_lexicon`, `node_ids = ['Acarbose', 'Pioglitazone', 'Rosiglitazone', 'Repaglinide']`, trả **4** bộ ba (`ClinicalKnowledgeAgent`) / **2** bộ ba subgraph (`GraphRAGSystem`), latency `833.7 ms`.
   - `"Bị suy thận eGFR 25 có dùng Metformin được không"` $\rightarrow$ trả **4** bộ ba gồm `Metformin -> CHONG_CHI_DINH_VOI -> Suy thận mạn nặng (eGFR < 30 mL/phút/1.73m²)` (`ADA 2024 & QĐ 5481/BYT`) kèm thống kê Kaggle live `458` bệnh nhân (`4.5` ngày nằm viện TB).
3. **Benchmark đa miền 20 kịch bản ([benchmark_results_kgrag.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/benchmark_results_kgrag.json)):**
   - **Pure Vector RAG:** Precision `0.0500` | Recall `0.0292` | Faithfulness `0.7180` | Latency `25.30 ms`
   - **Pure Neo4j Cypher KG:** Precision `0.0088` | Recall `0.1333` | Faithfulness `0.7500` | Latency `335.44 ms`
   - **GraphRAG (Fusion):** Precision `0.0088` | **Recall `0.2683`** | **Faithfulness `0.8210`** | Latency `332.42 ms`
