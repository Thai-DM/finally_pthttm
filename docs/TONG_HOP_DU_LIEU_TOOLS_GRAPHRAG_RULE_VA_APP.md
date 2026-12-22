# 🗂️ KẾ HOẠCH GIẢI MÃ TOÀN BỘ PHẦN CÒN LẠI CỦA DỰ ÁN
### *(Đọc Dữ liệu Excel/CSV & PDF, Kho Tri thức Neo4j, GraphRAG, Rule Engine, Tools, Tổng hợp Phản hồi & Web App)*

> **Mục tiêu:** Hoàn thiện bức tranh 100% dự án cùng với 2 file Plan trước ([Deep Learning & Deep RL](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/docs/TONG_HOP_DEEP_LEARNING_VA_DEEP_RL.md) và [6 Agents Chương 6](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/docs/TONG_HOP_6_AGENTS_CHUONG_6.md)). Tài liệu này giải thích rõ **từng khối còn lại trên sơ đồ tổng thể**: Dữ liệu đọc từ Excel/CSV & PDF thế nào, Tools & Neo4j GraphRAG chạy ra sao, Rule Engine chặn gì, và giao diện Streamlit ghép tất cả lại ở đâu.

---

## 🗺️ 1. Bản Đồ Kết Nối Các Phần Còn Lại Trên Sơ Đồ Tổng Thể

```mermaid
flowchart LR
    subgraph DATA ["1. ĐỌC & CHUẨN HÓA DỮ LIỆU"]
        CSV["📊 Excel / CSV (5–7 bộ)\npandas.read_csv()\ntrain_diabetes_moe_transformer.py\n& build_diabetes_kg_from_csv_pdf.py"]
        PDF["📄 5 PDF CDC + ADA 2024\nPyMuPDF fitz.open() + chunk_text()\n(800 ký tự, overlap 120)"]
    end

    subgraph KB ["2. KHO TRI THỨC & RETRIEVAL TOOLS"]
        CORPUS["📚 RAG Corpus V2 (233 chunks)\ndiabetes_corpus_v2.json"]
        HYB["🔍 HybridRAGRetriever\nOkapi BM25 + Dense Cosine + RRF\n(scripts/rag_engine.py)"]
        NEO["🕸️ Neo4j Aura Cloud (08029be7)\n3,884 Nodes | 17,139 Edges\n(scripts/neo4j_kg_engine.py)"]
    end

    subgraph CTRL ["3. LUẬT AN TOÀN & TỔNG HỢP"]
        RULE["🛡️ DiabetesRuleEngine\n7 Luật cứng (<70, >=250, eGFR<30)\n(scripts/diabetes_rule_engine.py)"]
        SYN["💬 Khối Tổng hợp Phản hồi\nGuardrail-first Template Synthesis\n(consult() trong Coordinator)"]
    end

    subgraph UI ["4. ỨNG DỤNG WEB TRIỂN KHAI"]
        APP["🖥️ Web App Đái tháo đường (FastAPI + Streamlit)\n1) Web Clinical Portal (Cổng 8000, 6 Tiện ích + Voice TTS)\n2) Streamlit Dashboard (Cổng 8501, Ch.2–6 + Live Cypher)"]
    end

    CSV --> NEO
    PDF --> CORPUS & NEO
    CORPUS --> HYB
    HYB & NEO --> SYN
    RULE --> SYN
    SYN --> APP
    HYB & NEO --> APP

    classDef data fill:#eff6ff,stroke:#2563eb,stroke-width:2px;
    classDef kb fill:#f5f3ff,stroke:#7c3aed,stroke-width:2px;
    classDef ctrl fill:#fef2f2,stroke:#dc2626,stroke-width:2px;
    classDef ui fill:#fffbeb,stroke:#d97706,stroke-width:2px;
    class CSV,PDF data;
    class CORPUS,HYB,NEO kb;
    class RULE,SYN ctrl;
    class APP ui;
```

---

## 📊 2. Cách Đọc Dữ Liệu Từ Excel/CSV (`datasets/`)

Trong dự án, dữ liệu dạng bảng (CSV mở bằng Excel) được dùng ở **2 đường ống khác nhau** với cách đọc riêng:

### 2.1. Đường ống A — Đọc 5 bộ CSV để huấn luyện Deep Learning (`62,288` hồ sơ)
- 📍 **Vị trí code:** [scripts/train_diabetes_moe_transformer.py#L88-L245](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_diabetes_moe_transformer.py#L88-L245)

> [!NOTE]
> **Cách đọc thực tế:** Dùng `pandas.read_csv()` đọc từng file CSV trong `datasets/` và `datasets/diabetes_expanded/`, sau đó mỗi hàm `load_*_cohort()` ánh xạ cột riêng của file đó vào **khuôn chung `14` cột `FEATURE_COLS` + mặt nạ `x_mask` + văn bản `x_text` (`48` chiều)**:
> 1. `load_pima_cohort()` đọc `diabetes_pima.csv` (**768** ca): cột `Glucose`, `BloodPressure`, `Insulin`, `BMI` bằng `0` bị gán `x_mask = 0` (thiếu); tự suy `Hypertension = 1` nếu huyết áp tâm trương $\ge 90$.
> 2. `load_symptoms_cohort()` đọc `diabetes_early_stage_symptoms.csv` (**520** ca): đọc `Age`, `Gender`, gom các cột triệu chứng có giá trị `"yes"` đưa qua `encode_clinical_text()`.
> 3. `load_iraqi_lab_cohort()` đọc `diabetes_iraqi_lab_hba1c_renal.csv` (**1,000** ca): đọc `HbA1c`, `BMI`, `AGE`, `Chol >= 5.2` (`HighCholesterol`), đẩy `Urea > 7.5` / `Cr > 105` / `TG >= 2.0` vào nhánh text.
> 4. `load_ehr_100k_cohort()` đọc `diabetes_prediction_100k.csv` (lấy mẫu phân tầng `stratify` **35,000** từ 100k ca): ánh xạ `blood_glucose_level`, `HbA1c_level`, `bmi`, `age`, `hypertension`, `heart_disease`, `smoking_history`.
> 5. `load_brfss_cohort()` đọc `diabetes_brfss_binary_253k.csv` (lấy mẫu phân tầng **25,000** từ 253k ca): ánh xạ `BMI`, đổi nhóm tuổi mã `1..13` thành tuổi xấp xỉ (`17 + 5*code`), `HighBP`, `HeartDiseaseorAttack`, `HighChol`, `Smoker`, `PhysActivity`.

> [!IMPORTANT]
> **Lý do cách đọc này hay hơn `pd.concat` bình thường:** Mỗi file CSV ngoài đời đặt tên cột và đơn vị khác nhau (`HbA1c_level` vs `HbA1c`, `HighBP` vs `hypertension`, `no info` trong `smoking_history`). Viết từng loader riêng giúp chuẩn hóa sạch schema và phân biệt rõ cột thiếu (`x_mask = 0`).

```python
# Trích từ scripts/train_diabetes_moe_transformer.py (dòng 88-102)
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
```

### 2.2. Đường ống B — Khai phá tri thức thống kê từ 7 bộ CSV vào Đồ thị Neo4j
- 📍 **Vị trí code:** [scripts/build_diabetes_kg_from_csv_pdf.py#L57-L360](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/build_diabetes_kg_from_csv_pdf.py#L57-L360)
- **Cách đọc & tác dụng:** Đọc thêm các tập lớn (kể cả `diabetes_130_us_hospitals.csv`, `diabetic_data_hospital.csv`, `diabetes_brfss_012_253k.csv`) để tính các chỉ số thực nghiệm (`cohort_n`, `risk_ratio`, `odds_ratio`, tỷ lệ tái nhập viện 30 ngày `readmit_30d_pct`) rồi sinh thành các nút `DatasetSource`, `MedicalEntity` và quan hệ `MINED_FROM_CSV` trong file Cypher đẩy lên Neo4j Aura.

---

## ➕ 2.3. Cách Add / Nạp Thêm Data Mới Vào Hệ Thống

Tùy bạn muốn thêm dữ liệu cho nhánh **Học sâu (bảng CSV/Excel)**, nhánh **RAG (tài liệu PDF/văn bản)** hay nhánh **Graph (Neo4j Aura Cloud)**, quy trình thực hiện như sau:

| Muốn Add thêm loại dữ liệu nào? | Đặt file ở đâu? | File code xử lý & Lệnh chạy | Đầu ra sau khi nạp |
| :--- | :--- | :--- | :--- |
| **1. Tải sẵn 5 CSV mở rộng + 5 PDF CDC từ mạng** | Tự lưu vào `datasets/diabetes_expanded/` & `datasets/pdfs/` | [download_expanded_diabetes_data.py#L33-L115](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/download_expanded_diabetes_data.py#L33-L115)<br>`.\env\Scripts\python.exe scripts\download_expanded_diabetes_data.py` | Tải 5 CSV + 5 PDF CDC & ghi `data_manifest.json`. |
| **2. Add thêm file Excel/CSV mới để train AI (`MoE V2`)** | Lưu `.csv` vào `datasets/` *(nếu là `.xlsx`, xuất sang `.csv` hoặc đọc bằng `pd.read_excel`)* | Viết thêm hàm `load_<ten>_cohort()` trong [train_diabetes_moe_transformer.py#L88-L245](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_diabetes_moe_transformer.py#L88-L245) để map cột vào 14 đặc trưng `FEATURE_COLS` + chạy train lại. | Cập nhật `diabetes_moe_transformer.pt` & `diabetes_moe_bundle.pkl`. |
| **3. Add thêm file PDF mới hoặc bài viết tiếng Việt vào RAG & KG** | Bỏ file `.pdf` vào `datasets/pdfs/` *(hoặc thêm mục tiếng Việt vào [enrich_diabetes_corpus.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/enrich_diabetes_corpus.py))* | Chạy [build_diabetes_kg_from_csv_pdf.py#L684-L698](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/build_diabetes_kg_from_csv_pdf.py#L684-L698):<br>`.\env\Scripts\python.exe scripts\build_diabetes_kg_from_csv_pdf.py` | Sinh lại **`diabetes_corpus_v2.json`** (cho RAG), **`kg_v2_payload.json`** & **`db_diabet_v2.cypher`**. |
| **4. Đẩy (Push) dữ liệu đồ thị lên Neo4j Aura Cloud** | Đọc từ `datasets/knowledge_graph/kg_v2_payload.json` | Chạy [push_cypher_to_neo4j.py#L67-L160](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/push_cypher_to_neo4j.py#L67-L160):<br>`.\env\Scripts\python.exe scripts\push_cypher_to_neo4j.py --fallback-default` *(thêm `--clear` nếu muốn xóa cũ nạp lại)* | Dùng `UNWIND` batch (`200` phần tử/lần) `MERGE` toàn bộ Node & Edge lên Neo4j Aura (`08029be7`). |

> [!TIP]
> **Mẹo kiểm tra cấu hình khi đẩy Neo4j:** `push_cypher_to_neo4j.py` hỗ trợ đọc biến `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`, `NEO4J_DATABASE` từ file `.env`, truyền qua CLI `--uri ... --user ... --password ...`, hoặc dùng cờ `--fallback-default` để lấy sẵn cấu hình từ `neo4j_kg_engine.py`.

---

## 📄 3. Cách Đọc 5 Tài Liệu PDF CDC & Xây Kho Tri Thức (`datasets/pdfs/`)

- 📍 **Vị trí code:** [scripts/build_diabetes_kg_from_csv_pdf.py#L425-L535](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/build_diabetes_kg_from_csv_pdf.py#L425-L535) & [scripts/enrich_diabetes_corpus.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/enrich_diabetes_corpus.py)

> [!NOTE]
> **5 file PDF chính thống từ CDC trong `datasets/pdfs/`:**
> `CDC_4_Steps_Manage_Diabetes_For_Life.pdf`, `CDC_Diabetes_Kickstart_Healthy_Eating.pdf`, `CDC_National_Diabetes_Statistics_2020.pdf`, `CDC_National_Diabetes_Statistics_2024.pdf`, `CDC_Preventing_Type2_Diabetes.pdf`.
>
> **Quy trình 4 bước đọc PDF (`extract_pdf_knowledge`):**
> 1. Mở từng file PDF bằng thư viện **PyMuPDF (`fitz.open(fpath)`)** và trích text từng trang (`doc[pno].get_text("text")`).
> 2. Cắt đoạn bằng hàm **`chunk_text(chunk_size=800, overlap=120)`**, tự động cắt tại dấu chấm gần cuối đoạn để không bị đứt giữa câu.
> 3. **Lọc rác mục lục:** Chỉ giữ lại đoạn nào khớp ít nhất 1 từ khóa y khoa trong `ENTITY_KEYWORDS` $\rightarrow$ tạo nút `DocumentChunk` kèm quan hệ `HAS_CHUNK` (từ PDF) và `MENTIONS` (tới thực thể y khoa trên Neo4j).
> 4. Gộp toàn bộ chunk PDF tiếng Anh với **12 tài liệu chuẩn tiếng Việt** (ADA 2024 & Bộ Y tế QĐ 5481/BYT từ `diabetes_corpus.json`) $\rightarrow$ xuất thành kho **`diabetes_corpus_v2.json` (`233` tài liệu/chunks)** và kịch bản **`db_diabet_v2.cypher`**.

```python
# Trích từ scripts/build_diabetes_kg_from_csv_pdf.py (dòng 452-494)
doc = fitz.open(fpath)
for pno in range(len(doc)):
    raw_txt = doc[pno].get_text("text").strip()
    if len(raw_txt) < 120:
        continue
    for idx, seg in enumerate(chunk_text(raw_txt)):
        cid = f"CHUNK_{slugify_id(fname)}_p{pno+1}_{idx+1}"
        low = seg.lower()
        matched_entities = [eid for eid, kws in ENTITY_KEYWORDS.items() if any(kw in low for kw in kws) and eid in nodes]
        if not matched_entities:
            continue
```

---

## 🛠️ 4. Hệ Thống Công Cụ (`Tools`), Vị Trí Kết Nối Graph (Neo4j) & Vị Trí RAG

### 4.1. Kết nối Graph (Neo4j Aura Cloud) nằm ở ĐÂU trong code?

Trong toàn dự án, việc kết nối tới **Neo4j Aura (`08029be7.databases.neo4j.io`)** và truy vấn đồ thị nằm ở **4 vị trí rõ ràng** sau:

1. **Module kết nối lõi (`Neo4jKGEngine`):** [scripts/neo4j_kg_engine.py#L35-L100](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/neo4j_kg_engine.py#L35-L100)
   - Khai báo `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`, `NEO4J_DATABASE`.
   - Khởi tạo driver chính thức bằng `GraphDatabase.driver(uri, auth=(user, password))` (dòng 46).
   - Cung cấp `query()`, `get_entity_subgraph()` (kéo đồ thị con 1–2 hop quanh thực thể, ưu tiên cạnh lâm sàng $\rightarrow$ CSV $\rightarrow$ PDF), `find_causal_path()` (`shortestPath`) và `export_to_networkx()` / `TransE`.
2. **Trong Agent 3 (`ClinicalKnowledgeAgent`):** [scripts/diabetes_multi_agent_system.py#L385-L531](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L385-L531) & [scripts/medical_lexicon.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/medical_lexicon.py)
   - Hàm `query_neo4j_knowledge_and_stats()` bóc tách từ khóa + `node_ids` qua `extract_medical_keywords_smart()` (đọc `36` khái niệm chuẩn trong `bilingual_ontology_config.json` + fallback `SemanticKGNodeIndex` trên `673` nút), chạy Cypher khớp `h.id IN $node_ids OR t.id IN $node_ids` và đếm thống kê bệnh nhân 130 bệnh viện (`Metformin`, `Insulin`, mã `250`).
   - Nếu Neo4j Aura mất mạng/lỗi DNS, tự động chuyển sang lọc ưu tiên `node_ids` trên **`880 bộ ba`** hợp nhất bởi `_load_local_kg_triplets()`.
3. **Trong bộ ghép GraphRAG (`GraphRAGSystem`):** [scripts/graph_rag_hybrid.py#L38-L136](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/graph_rag_hybrid.py#L38-L136) & [#L178-L234](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/graph_rag_hybrid.py#L178-L234)
   - `__init__()` giữ `self.kg_engine = Neo4jKGEngine()`, nạp `self.entities` (`104` thực thể live hoặc `410` thực thể offline) và dựng `self.semantic_node_index = SemanticKGNodeIndex(self.entities)`.
   - Khi `extract_entities()` không khớp từ điển cứng `get_graphrag_alias_map()`, tự động fallback sang `SemanticKGNodeIndex.search()`; khi `answer_query(..., mode="graph_rag"|"kg_only")` chạy, gọi `self.kg_engine.get_entity_subgraph(...)` (hoặc fallback `880` bộ ba cục bộ khi offline).
4. **Trên giao diện Web & API:**
   - **Streamlit:** [deploy/diabetes_dashboard_tab.py#L33-L60](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/diabetes_dashboard_tab.py#L33-L60) cấu hình `NEO4J_INSTANCES` (`08029be7` chính `3,884 nodes / 17,139 rels` & `c8f9f820` dự phòng `3,546 nodes / 16,275 rels`) + hàm `execute_neo4j_query()` chạy Cypher trực tiếp ở sub-tab `t_kg`.
   - **FastAPI:** [backend/main.py#L8-L10](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/backend/main.py#L8-L10) cung cấp endpoint `/api/neo4j/summary` và `/api/neo4j/query`.

---

### 4.2. RAG nằm ở ĐÂU trong code?

Hệ thống RAG chia làm **2 tầng** từ lõi thuật toán tìm kiếm văn bản đến nơi gọi thực tế:

1. **Tầng Lõi RAG thuần túy (`HybridRAGRetriever`):** [scripts/rag_engine.py#L34-L181](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/rag_engine.py#L34-L181)
   - **`OkapiBM25` (dòng 34–84):** Tự cài từ đầu (`k1 = 1.5`, `b = 0.75`), tính `IDF` chuẩn Robertson-Spärck Jones để bắt trúng từ khóa y khoa chính xác (`HbA1c`, `Metformin`, `eGFR`).
   - **`DenseVectorRetriever` (dòng 90–145):** Vector hóa unigram (`+1.0`) và bigram (`+1.5`) chuẩn hóa $L_2$, đo Cosine Similarity để bắt ngữ nghĩa cụm từ.
   - **`HybridRAGRetriever` (dòng 151–181):** Chạy song song BM25 + Dense rồi trộn hạng bằng **Reciprocal Rank Fusion (`RRF`, `rrf_k = 60`)**.
2. **Tầng Kết hợp Đồ thị + RAG (`GraphRAGSystem`):** [scripts/graph_rag_hybrid.py#L38-L53](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/graph_rag_hybrid.py#L38-L53) & [#L161-L236](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/graph_rag_hybrid.py#L161-L236)
   - Nạp tệp **`diabetes_corpus_v2.json` (`233 chunks`)** vào `self.dia_retriever = HybridRAGRetriever(self.dia_corpus)`.
   - Trong `answer_query()`: **Bước 1** gọi `retriever.search(query, top_k=3)` (kèm hàm `expand_query_vi_to_en()` đọc `33` ánh xạ Việt $\rightarrow$ Anh từ config chung để tìm trúng cả chunk PDF CDC); **Bước 2** lấy thêm bộ ba đồ thị từ Neo4j/`880` bộ ba JSON; **Bước 3** `_synthesize_answer()` ghép văn bản RAG + đồ thị thành câu trả lời có nguồn trích dẫn.
3. **Nơi gọi RAG trong hệ 6 Agents & giao diện Web:**
   - **Agent 3 (`ClinicalKnowledgeAgent`):** [scripts/diabetes_multi_agent_system.py#L371-L545](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L371-L545) giữ `self.retriever = HybridRAGRetriever(self.corpus)` và gọi `retrieve_corpus_evidence(query)` khi Agent 5 cho phép.
   - **Tab 2 Web Streamlit (`📚 Hỏi Đáp Tri Thức Tiểu Đường`):** [deploy/app.py#L115-L127](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/app.py#L115-L127) gọi thẳng `grag_sys.answer_query(active_prompt, mode="graph_rag")`.

---

### 4.3. Bảng Tóm Tắt Tools & GraphRAG

| Công cụ / Engine | File mã nguồn | Cơ chế hoạt động bên trong | Hiệu năng / Tác dụng |
| :--- | :--- | :--- | :--- |
| **0. Bilingual SSOT & Semantic Index** | [scripts/medical_lexicon.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/medical_lexicon.py) | Đọc `bilingual_ontology_config.json` (36 khái niệm) + chỉ mục vector `SemanticKGNodeIndex` trên `673` nút phi-`Patient` + `_load_local_kg_triplets()` (`880` bộ ba). | Thống nhất MoE / PDF / GraphRAG / Multi-Agent; loại bỏ fallback cứng `["type 2"]`. |
| **1. Hybrid RAG (`BM25 + Dense + RRF`)** | [scripts/rag_engine.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/rag_engine.py) | Chạy Okapi BM25 + Dense 1/2-gram Cosine + trộn hạng RRF (`k=60`) trên `diabetes_corpus_v2.json` (`233 chunks`). | Không cần API embedding ngoài; bắt cả từ khóa chính xác lẫn cụm nghĩa. |
| **2. Neo4j Aura KG Engine** | [scripts/neo4j_kg_engine.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/neo4j_kg_engine.py) | `GraphDatabase.driver` kết nối **`08029be7`**, chạy `get_entity_subgraph()` & `find_causal_path()`, kèm fallback `880 triplets` khi offline. | Tìm đúng quan hệ nhân quả *(Thuốc – Chống chỉ định – Biến chứng)*. |
| **3. Hợp nhất `GraphRAGSystem`** | [scripts/graph_rag_hybrid.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/graph_rag_hybrid.py) | Hợp nhất Neo4j KG với `HybridRAGRetriever`, `expand_query_vi_to_en()` và `SemanticKGNodeIndex`. | Đạt **Recall `0.2683`** & **Faithfulness `0.8210`** trên benchmark live 20 kịch bản (`332.42 ms`). |

---

## 🛡️ 5. Khối Cơ Chế Điều Khiển Luật (`DiabetesRuleEngine` — Guardrails)

- 📍 **Vị trí code:** [scripts/diabetes_rule_engine.py#L13-L134](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_rule_engine.py#L13-L134)

> [!IMPORTANT]
> **7 Luật cứng bắt buộc (`self.rules_catalog`) bảo vệ sinh mạng trước & sau khi AI suy luận:**
> - `RULE_01`: Glucose `< 70 mg/dL` $\rightarrow$ Cảnh báo hạ đường huyết, kích hoạt **Quy tắc 15-15** (15g đường nhanh, đo lại sau 15 phút).
> - `RULE_02`: Glucose `< 54 mg/dL` $\rightarrow$ Báo động đỏ cấp cứu độ 2 (Glucagon / gọi 115, `BLOCK_STANDARD_FLOW`).
> - `RULE_03`: Glucose `>= 250 mg/dL` + triệu chứng toan (*nôn, thở nhanh, đau bụng...*) $\rightarrow$ Báo động DKA.
> - `RULE_04`: Glucose `>= 600 mg/dL` $\rightarrow$ Báo động hôn mê tăng áp lực thẩm thấu (HHS).
> - `RULE_05`: **`eGFR < 30`** $\rightarrow$ **Chống chỉ định tuyệt đối Metformin** (nguy cơ toan lactic).
> - `RULE_06`: Tiền sử DKA $\rightarrow$ Thận trọng / tạm ngừng **SGLT2i**.
> - `RULE_07`: Suy tim NYHA III–IV $\rightarrow$ Chống chỉ định **Pioglitazone (TZD)**.

---

## 💬 6. Khối Tổng Hợp Phản Hồi (Ô "LLM / Tổng hợp" Trên Sơ Đồ)

- 📍 **Vị trí code:** [scripts/diabetes_multi_agent_system.py#L753-L999](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L753-L999)

> [!WARNING]
> **Minh bạch kỹ thuật đúng sự thật code:** Ở bản hiện tại, khối sinh câu trả lời bác sĩ (`doctor_response` trong `consult()`) **KHÔNG gọi LLM API ngoài (như GPT/Gemini) để tự bịa văn bản**, mà dùng **Cơ chế Tổng hợp Phản hồi Có Cấu trúc + Guardrail Priority (Template & Clinical Grounding Synthesis)**:
> 1. Nếu `is_emergency == True` $\rightarrow$ phát ngay kịch bản cấp cứu Quy tắc 15-15 hoặc 115.
> 2. Nếu bình thường $\rightarrow$ phát hiện ý định câu hỏi (`contains_term` nhận diện cả tiếng Việt có dấu & không dấu: thuốc/Metformin/eGFR, ăn uống/GI, biến chứng, chỉ số...), rồi lắp ghép đúng các dữ kiện thật đã được kiểm chứng từ **Rule Engine + Deep Learning MoE V2 + Treatment Safe RL + Dinh dưỡng GI < 55** thành câu trả lời bác sĩ hoàn chỉnh (kèm lời nhắc bổ sung HbA1c nếu Safe RL chọn `ASK_MISSING_BIOMARKERS`).
> - *Lợi thế khi bảo vệ hội đồng:* Câu trả lời **không phụ thuộc API key trả phí, phản hồi nhanh, ổn định và không mắc lỗi ảo giác LLM** ngoài ngữ cảnh y khoa.

---

## 🌐 7. Kiến Trúc Web App Triển Khai Đái Tháo Đường (`Cổng 8000` FastAPI & `Cổng 8501` Streamlit)

![Kiến trúc Web App Chăm sóc Đái tháo đường & Trợ lý Giọng nói Đa tác tử](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/figures/arch_diabetes_webapp_voice.png)

Hệ thống cung cấp **2 giao diện Web** dùng chung lõi `DiabetesMultiAgentCoordinator` + Neo4j GraphRAG cho bài toán Đái tháo đường:

### 7.1. Giao diện Chính: Web App Chăm Sóc Đái Tháo Đường (FastAPI `backend/main.py` + Vanilla SPA `frontend/`)
- 📍 **Khởi chạy:** `.\env\Scripts\python.exe run_webapp.py` $\rightarrow$ **`http://127.0.0.1:8000`** *(Swagger UI: `/docs`)*.
- 📍 **Tài nguyên chính:** [backend/main.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/backend/main.py) (middleware `disable_static_cache` đặt `Cache-Control: no-store`), [frontend/index.html](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/frontend/index.html) & [frontend/js/app.js](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/frontend/js/app.js).

1. **Phòng khám Bác sĩ Ảo & Hồ sơ Gia đình (`/api/consult`, `/api/feedback`):**
   - Quản lý **3 hồ sơ gia đình** (`Bản thân`, `Bố`, `Mẹ` qua `localStorage`), nhập 14 chỉ số lâm sàng + đổi nhanh đơn vị `mmol/L → mg/dL`, tính `eGFR` từ Creatinine theo công thức CKD-EPI (`/api/diabetes/egfr`), chọn 8 triệu chứng & 7 tình huống khẩn cấp (`Suy thận eGFR 25`, `Tụt đường huyết < 70`...).
   - Hiển thị Gauge `%` nguy cơ tiểu đường, phân tầng, điểm biến chứng và khung chat thời gian thực kèm phản hồi `👍 Hữu ích / 👎 Chưa đúng` nối về Safe Deep RL.
2. **6 Tiện ích Chăm sóc Hàng ngày (`Cách C`):**
   - **Sổ tay Đường huyết:** Ghi nhận lần đo (`mg/dL`/`mmol/L`), thống kê KPI, ước tính `HbA1c` & biểu đồ xu hướng SVG.
   - **Món Việt & Mâm cơm (`/api/diabetes/food-lookup`, `/food-compare`, `/meal-plan`):** `NutritionLookupAgent` tra trực tiếp **Wikipedia Tiếng Việt + OpenFoodFacts + Phân rã nguyên liệu** (**không dùng cache JSON** để bảo đảm luôn cập nhật; tự chặn nhãn xanh cho món chiên/rán/chế biến sẵn như *Gà rán*, *Xúc xích* $\rightarrow$ `🟡 Trung bình`) + Bộ ghép mâm tính tổng năng lượng, Carb & tải đường GL.
   - **Đơn thuốc Bác sĩ & Lịch 24h (`/api/diabetes/schedule`, `/calendar-ics`):** Tự thêm/xóa thuốc trong đơn, nhắc giờ Web Audio + thông báo máy, xuất Google Calendar `.ics`.
   - **Giả lập What-If (`/api/diabetes/simulate`):** Mô phỏng cân nặng/Glucose/HbA1c mục tiêu và lập lộ trình tuần + định mức kcal.
   - **Thực đơn 7 ngày & Đi chợ (`/api/diabetes/generate-menu`, `/grocery-list`):** `MenuCrawlerAgent` tạo thực đơn 7 ngày theo vùng miền & lọc bệnh nền (`Tăng huyết áp`, `eGFR < 60`), checklist 6 thói quen, giỏ đi chợ tự động & tải phiếu `.txt`/`.ics`.
   - **Lịch Tái khám Định kỳ (`/api/diabetes/checkup-ics`):** Theo dõi chu kỳ xét nghiệm (HbA1c, Thận, Mỡ máu, Đáy mắt, Lĩnh thuốc) & xuất `.ics`.
3. **Hệ thống Trợ lý Giọng nói Tiếng Việt & TTS (`/api/tts`):**
   - **Web Speech API (`vi-VN`) + Chế độ `🎧 Rảnh tay`:** Tạm dừng mic khi hệ thống đang đọc để **chống vọng âm (anti-echo)** và tự bật lại sau khi đọc xong; nói `"Dừng lại"` để ngắt mọi lúc.
   - **Hiểu ngữ cảnh & tự điền biểu mẫu Y tế:** Hỗ trợ điền từng ô hoặc nhiều thông số cùng lúc bằng giọng nói (chỉ số sức khỏe cột trái, tính `eGFR` từ Creatinine, ghi sổ tay kèm ghi chú, tra cứu/so sánh món & ghép mâm cơm, kê đơn thuốc, chạy Giả lập What-If, tích checklist, cập nhật ngày tái khám).
   - **Vietnamese TTS ổn định với văn bản dài (`/api/tts` + `splitSpeechChunks`):** Tự tách văn bản thành từng câu $\le 175$ ký tự và pre-fetch tuần tự từng file MP3 chuẩn từ backend nên đọc trọn vẹn **đủ Thực đơn 7 ngày (`Thứ 2 → Chủ nhật`), Lịch 24h & tư vấn dài**.

| Cụm API Đái tháo đường trên `backend/main.py` | Endpoints chính |
| :--- | :--- |
| **Lõi Hội chẩn, XAI, RL & Neo4j** | `GET /api/health`, `POST /api/consult`, `POST /api/feedback`, `GET /api/neo4j/summary`, `POST /api/neo4j/query`, `GET /api/benchmarks` |
| **Tiện ích Chăm sóc & Dinh dưỡng** | `GET /api/diabetes/tools`, `POST /api/diabetes/{egfr, schedule, calendar-ics, simulate, generate-menu, food-lookup, food-compare, meal-plan, grocery-list, checkup-ics}` |
| **Giọng nói Tiếng Việt (Zero-Key)** | `GET /api/tts`, `POST /api/tts` *(trả `audio/mpeg` cho từng câu/cụm câu tiếng Việt)* |

### 7.2. Giao diện Thử nghiệm Học thuật: Streamlit Dashboard (`deploy/app.py`, Cổng `8501`)
- 📍 **Vị trí code:** [deploy/app.py#L44-L129](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/app.py#L44-L129) và [deploy/diabetes_dashboard_tab.py#L219-L535](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/diabetes_dashboard_tab.py#L219-L535).

> [!TIP]
> **Ứng dụng Streamlit gồm `2` Tab chuyên biệt:**
> 1. **Tab 1 (`🩺 Bác Sĩ Ảo Tiểu Đường` — `diabetes_dashboard_tab.py`):** Form nhập chỉ số, khung chat gọi `consult()`, nút **`👍 Hữu ích` / `👎 Chưa đúng`** gọi `submit_feedback()` cập nhật Online RL, và mục **`⚙️ Công nghệ đằng sau`** chạy trực tiếp 5 truy vấn Cypher trên Neo4j Aura (`08029be7`) & xem benchmark V2.
> 2. **Tab 2 (`📚 Hỏi Đáp Tri Thức Tiểu Đường` — `app.py`):** Gọi trực tiếp `GraphRAGSystem.answer_query(..., mode="graph_rag")` kèm fallback `diabetes_triplets.json` khi offline và expander **`📄 Nguồn tham khảo y khoa`** trích dẫn từ `diabetes_corpus_v2.json`.
