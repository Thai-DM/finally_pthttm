# 🤖 KẾ HOẠCH GIẢI MÃ 6 AGENT — HỆ ĐA TÁC TỬ BỆNH ĐÁI THÁO ĐƯỜNG (CHƯƠNG 6)

> **Mục tiêu:** Giải thích tường minh **6 con Agent** là ai, **toàn bộ danh sách chức năng & từng phương thức của mỗi con**, **chúng phối hợp theo thứ tự nào**, **vì sao cần tách 6 con mà không gộp chung**, và **chỉ rõ chính xác file + số dòng code của từng con** để bạn vừa hiểu sâu vừa dễ dàng tra cứu khi viết báo cáo hoặc bảo vệ đồ án.

---

## 🗺️ 1. Luồng Chạy Thực Tế Khi Người Dùng Hỏi 1 Câu

![Tổng quan Dự án Hệ Đa Tác Tử Hỗ Trợ Chẩn Đoán & Chăm Sóc Đái Tháo Đường](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/figures/tong_quan_toan_bo_du_an.png)

```mermaid
flowchart TD
    UI["👤 Người dùng (Streamlit / FastAPI UI)\nNhập chỉ số + Câu hỏi"] --> A6_IN["6️⃣ DiabetesMultiAgentCoordinator\n(consult() — Tổng đài tiếp nhận & dọn dữ liệu)"]
    A6_IN --> A1["1️⃣ TriageSafetyAgent\nLuật sinh tồn < 70 / >= 250 & Chặn eGFR < 30"]
    A6_IN --> A2["2️⃣ DiagnosticAgent\nDeep Learning MoE V2 (Fallback MLP 4L)\nXuất prob, severity, XAI, router_gates[4]"]
    A1 & A2 --> A5["5️⃣ DiabetesRLAgent (Safe Dueling DDQN)\nOrchestrator (17-d -> 6 acts) + Treatment (8-d -> 5 phác đồ)"]

    A5 -- "Nếu cần tra cứu y khoa\n(QUERY_NEO4J_GRAPHRAG / HYBRID)" --> A3["3️⃣ ClinicalKnowledgeAgent\nNeo4j Aura Cloud (+ fallback 42 triplets)\n+ Hybrid RAG (5 PDF CDC + ADA 2024)"]
    A5 -- "Nếu cần thực đơn / vận động\n(GENERATE_LIFESTYLE / DIAG / ASK)" --> A4["4️⃣ LifestyleNutritionAgent\nBMI, BMR/TDEE, Thực đơn GI < 55"]
    A5 -- "Nếu chỉ cần trả lời nhanh" --> SKIP["⚡ Bỏ qua Agent không cần thiết\n(skipped_by_rl = True -> Giảm độ trễ)"]

    A3 & A4 & SKIP --> A6_OUT["6️⃣ DiabetesMultiAgentCoordinator\nGhép doctor_response (10 nhánh) -> Trả về UI"]
    A6_OUT --> FB["👍/👎 Phản hồi người dùng\nsubmit_feedback() -> Online RL Update (A5)"]

    classDef ui fill:#fffbeb,stroke:#d97706,stroke-width:2px;
    classDef a1 fill:#fef2f2,stroke:#dc2626,stroke-width:2px;
    classDef a2 fill:#dcfce7,stroke:#16a34a,stroke-width:2px;
    classDef a3 fill:#eff6ff,stroke:#2563eb,stroke-width:2px;
    classDef a4 fill:#fefce8,stroke:#ca8a04,stroke-width:2px;
    classDef a5 fill:#f0fdfa,stroke:#0d9488,stroke-width:2.5px;
    classDef a6 fill:#f5f3ff,stroke:#7c3aed,stroke-width:2.5px;
    class UI,FB ui;
    class A1 a1;
    class A2 a2;
    class A3 a3;
    class A4 a4;
    class A5 a5;
    class A6_IN,A6_OUT a6;
```

---

## 📋 2. Bảng Tra Cứu Nhanh Vị Trí Code & Nhóm Chức Năng Của 6 Agent Cốt Lõi & 2 Agent Mở Rộng

![Vai trò & Tác dụng 8 Agent (6 Agent Cốt lõi & 2 Agent Thực tiễn)](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/figures/arch_6_agents_minh_hoa.png)

| STT | Tên Class Agent | Chức năng tổng quát | Công nghệ lõi bên trong | Vị trí File & Dòng Code chính xác |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `TriageSafetyAgent` | Sàng lọc cấp cứu sinh tồn & kiểm tra chống chỉ định thuốc | Rule Engine (`DiabetesRuleEngine`, 7 luật) | [diabetes_multi_agent_system.py#L61-L80](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L61-L80) |
| **2** | `DiagnosticAgent` | Chuẩn hóa 14 chỉ số + text lâm sàng, chẩn đoán `%` bệnh, điểm biến chứng & XAI | `Multimodal FT-Transformer + Sparse MoE V2` *(Fallback: `DeepDiabetesMLP`)* | [diabetes_multi_agent_system.py#L140-L364](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L140-L364) |
| **3** | `ClinicalKnowledgeAgent` | Bóc tách từ khóa y khoa, truy vấn Neo4j Aura (+ fallback JSON triplets) & Hybrid RAG | **Neo4j Aura Cloud** + `HybridRAGRetriever` (`BM25 + Dense RRF`) | [diabetes_multi_agent_system.py#L370-L563](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L370-L563) |
| **4** | `LifestyleNutritionAgent` | Phân loại BMI, tính BMR/TDEE/Calo mục tiêu, lên thực đơn `GI < 55` & lịch tập | Công thức `Mifflin-St Jeor` + Luật dinh dưỡng châu Á | [diabetes_multi_agent_system.py#L572-L625](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L572-L625) |
| **5** | `DiabetesRLAgent` | Điều phối bật/tắt Agent, chọn phác đồ an toàn & học trực tuyến từ 👍/👎 | **Safe Dueling Double DQN** + Action Masking (`-1e9`) + Online TD | [diabetes_rl_agent.py#L69-L295](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_rl_agent.py#L69-L295) |
| **6** | `DiabetesMultiAgentCoordinator` | Khởi tạo 5 Agent, dọn input, gọi tuần tự & rẽ nhánh RL, tổng hợp 10 nhánh trả lời & nhận feedback | Multi-Agent Orchestration + Guardrail Priority Synthesis | [diabetes_multi_agent_system.py#L2027-L2462](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L2027-L2462) |
| **Mở rộng A** | `NutritionLookupAgent` | Tra cứu & so sánh BẤT KỲ món ăn nào theo 3 tầng trực tiếp (không cache JSON lỗi thời) | Kho 14 món + Wikipedia VI + OpenFoodFacts + Bộ phân rã Việt | [diabetes_multi_agent_system.py#L756-L1146](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L756-L1146) |
| **Mở rộng B** | `MenuCrawlerAgent` | Cào món Việt từ Wikipedia, lọc bệnh nền (Tăng HA/Thận/GI) & lập thực đơn 7 ngày | 46+ món gốc + Wikipedia Category Crawler + Bộ lọc lâm sàng | [diabetes_multi_agent_system.py#L1262-L1643](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L1262-L1643) |

*(Điểm gọi từ giao diện Web Streamlit nằm ở [diabetes_dashboard_tab.py#L219](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/diabetes_dashboard_tab.py#L219), nút 👍/👎 ở [#L341-L353](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/diabetes_dashboard_tab.py#L341-L353) và nút gửi câu hỏi ở [#L404](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/diabetes_dashboard_tab.py#L404)).*

---

## ⚖️ 2.1. Phân Biệt Nhanh: Con Nào Theo Luật, Con Nào Theo Học Tăng Cường (RL)?

> [!IMPORTANT]
> **Giải đáp nhanh câu hỏi hay bị nhầm:** Không phải cả 6 Agent đều chạy bằng Học tăng cường (RL), cũng không phải cả 6 đều là `if-else` theo luật. Hệ thống kết hợp **Hybrid**: **Agent 5 (`DiabetesRLAgent`)** dùng **Học tăng cường sâu** để **ra lệnh điều phối**, còn bên trong các Agent 1–4 dùng đúng công nghệ sở trường của từng việc.

| Con Agent | Bản chất chạy bên trong | Tóm gọn 1 câu |
| :--- | :--- | :--- |
| **1. `TriageSafetyAgent`** | **Theo Luật cứng (`Rule Engine`)** | Bắt buộc dùng luật (`< 70 mg/dL`, `>= 250`, `eGFR < 30`) để chặn cấp cứu & kỵ thuốc tức thì. |
| **2. `DiagnosticAgent`** | **Theo Deep Learning (`MoE V2` / `MLP`)** | Dùng mạng nơ-ron học sâu (train từ 62,288 ca) tính `% nguy cơ`, `biến chứng` & `XAI`. |
| **3. `ClinicalKnowledgeAgent`** | **Theo GraphRAG (`Neo4j + Hybrid RAG`)** | Truy vấn đồ thị & 5 PDF CDC + ADA 2024 lấy dẫn chứng chuẩn, chống bịa kiến thức. |
| **4. `LifestyleNutritionAgent`** | **Theo Công thức + Luật dinh dưỡng** | Tính BMR/TDEE, phân loại BMI châu Á và xuất thực đơn `GI < 55`. |
| **5. `DiabetesRLAgent`** | **Theo Học tăng cường sâu (`Safe Deep RL`)** | **ĐÂY LÀ CON HỌC TĂNG CƯỜNG!** Chạy `Safe Dueling DDQN` quyết định bật/tắt Agent 3–4, hỏi thêm XN và chọn phác đồ an toàn (`0.0%` vi phạm). |
| **6. `Coordinator`** | **Điều phối + Tổng hợp câu trả lời** | Nhận & làm sạch input $\rightarrow$ gọi Agent 1 & 2 $\rightarrow$ nghe lệnh Agent 5 để bật/tắt Agent 3, 4 $\rightarrow$ tự viết câu trả lời tiếng Việt. |

---

## 🔍 3. Toàn Bộ Chức Năng & Chi Tiết Code Của Từng Agent

---

### 1️⃣ `TriageSafetyAgent` — Chốt chặn An toàn & Cấp cứu (Sub-Agent 1)
- 📍 **Vị trí code:** [scripts/diabetes_multi_agent_system.py#L61-L80](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L61-L80) *(gọi `DiabetesRuleEngine` từ [diabetes_rule_engine.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_rule_engine.py))*.

#### 📌 Danh sách chức năng đầy đủ của Agent 1:
1. **Giữ tham chiếu bộ luật lâm sàng (`__init__`, dòng 62–65):** Kết nối trực tiếp tới `DiabetesRuleEngine` gồm 7 luật (`RULE_01` đến `RULE_07`) chuẩn ADA 2024 & QĐ 5481/BYT.
2. **Sàng lọc sinh tồn cấp cứu (`run()` -> `evaluate_vitals`, dòng 69):**
   - Bắt hạ đường huyết nặng độ 2 (`Glucose < 54 mg/dL` -> `RULE_02`, báo động đỏ gọi 115 / Glucagon).
   - Bắt hạ đường huyết độ 1 (`Glucose < 70 mg/dL` -> `RULE_01`, Quy tắc 15-15).
   - Bắt hội chứng tăng áp lực thẩm thấu HHS (`Glucose >= 600 mg/dL` -> `RULE_04`).
   - Bắt nhiễm toan ceton DKA (`Glucose >= 250 mg/dL` kèm triệu chứng buồn nôn/thở nhanh/ketone -> `RULE_03`).
3. **Kiểm tra chống chỉ định dùng thuốc (`run()` -> `evaluate_medication_contraindications`, dòng 70–72):**
   - Cấm tuyệt đối `Metformin` khi suy thận nặng `eGFR < 30` (`RULE_05`).
   - Cảnh báo tạm ngưng `SGLT2i` khi nghi DKA (`RULE_06`) và tránh `TZD/Pioglitazone` khi suy tim NYHA III–IV (`RULE_07`).
4. **Xuất công tắc khẩn cấp (`return`, dòng 74–80):** Trả về `vital_evaluation`, `medication_evaluation`, `is_emergency` (`True/False`) và `severity` (`CRITICAL_RED` / `WARNING` / `NORMAL`) cho Coordinator & Agent 5.

> [!IMPORTANT]
> **Lý do tại sao phải có:** Trong y tế, **không được phép tin hoàn toàn vào xác suất của AI**. Nếu bệnh nhân đang tụt đường huyết `48 mg/dL` (sắp hôn mê), hệ thống phải cắt ngang để cứu người ngay theo Quy tắc 15-15 chứ không chờ mô hình AI phân tích dài dòng.

```python
class TriageSafetyAgent:
    def __init__(self, rule_engine: DiabetesRuleEngine):
        self.name = "Triage & Safety Guardrail Agent"
        self.role = "Sàng lọc dấu hiệu sinh tồn khẩn cấp và kiểm tra luật chống chỉ định lâm sàng"
        self.rule_engine = rule_engine

    def run(self, glucose: float, symptoms: List[str] = None,
            medication: str = None, egfr: float = 90.0) -> Dict[str, Any]:
        vital_res = self.rule_engine.evaluate_vitals(glucose, symptoms)
        med_res = None
        if medication:
            med_res = self.rule_engine.evaluate_medication_contraindications(medication, egfr)

        return {
            "agent_name": self.name,
            "vital_evaluation": vital_res,
            "medication_evaluation": med_res,
            "is_emergency": vital_res["triggered"],
            "severity": vital_res["severity"]
        }
```

---

### 2️⃣ `DiagnosticAgent` — Bác sĩ Chẩn đoán Học sâu (Sub-Agent 2)
- 📍 **Vị trí code:** [scripts/diabetes_multi_agent_system.py#L140-L364](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L140-L364) *(nạp kiến trúc từ [diabetes_moe_transformer.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_moe_transformer.py))*.

#### 📌 Danh sách chức năng đầy đủ của Agent 2:
1. **Nạp mô hình ưu tiên V2 & cơ chế tự lùi dự phòng (`__init__`, dòng 141–180):**
   - Ưu tiên nạp `DiabetesMultimodalMoETransformer` (`diabetes_moe_transformer.pt`) kèm `diabetes_moe_bundle.pkl`.
   - Nếu thiếu file V2, tự động fallback về mạng 4 tầng `DeepDiabetesMLP` (`deep_diabetes_mlp.pt` + `diabetes_scaler_bundle.pkl`).
2. **Đọc & chuẩn hóa linh hoạt từng chỉ số (`_extract_feature`, dòng 183–202):** Chấp nhận cả tên biến viết hoa/thường hoặc tiếng Việt/Anh (`"male"/"nam"/"có"/"1"`), đồng thời phân biệt giữa giá trị thật và giá trị bị thiếu (`zero_is_missing=True` trả `mask = 0.0`).
3. **Đóng gói đầu vào đa phương thức + chống nhiễu câu chat (`_prepare_moe_inputs`, dòng 204–255):**
   - Tạo vector `14` chỉ số đã scale + `14` bit mặt nạ thiếu `x_mask`.
   - Ghép triệu chứng `symptoms`, thuốc `medication`, và **chỉ lọc các khái niệm y khoa chuẩn thuộc `CLINICAL_BILINGUAL_CONCEPTS` từ `query_text`** (loại bỏ nhiễu từ chat tự nhiên) để băm thành vector `48D`.
4. **Suy luận chẩn đoán, tiên lượng biến chứng & XAI (`run`, dòng 257–311):**
   - Xuất `probability` (`0.0–1.0`) và `complication_risk_score` (`5.0–100.0`).
   - Lấy Top-2 chuyên gia được cổng Router chọn (`active_experts`, `router_gates`) và Top-3 đặc trưng có điểm Self-Attention cao nhất (`top_attention_features`).
5. **Phân tầng nguy cơ & liệt kê chỉ số bất thường (`run`, dòng 312–364):**
   - Gán nhãn 4 mức (`Nguy cơ thấp`, `Trung bình/Tiền ĐTĐ`, `Cao`, `Rất cao`) kèm mã màu UI (`risk_color`).
   - Tự phát hiện các mốc vượt chuẩn ADA (`Glucose >= 100 / >= 126`, `HbA1c >= 5.7 / >= 6.5`, `BMI >= 23 / >= 25`, `BloodPressure >= 130`).

> [!IMPORTANT]
> **Lý do tại sao phải có:** Luật `if-else` ở Agent 1 chỉ bắt được ca cấp cứu cực đoan, không thể nhận diện sớm nguy cơ tiềm ẩn từ sự tương tác phi tuyến giữa 14 chỉ số sinh học và triệu chứng tự nhiên.

```python
# Trích đoạn lõi suy luận trong DiagnosticAgent.run() (dòng 263-290)
if self.use_moe and self.moe_model is not None and self.moe_bundle is not None:
    model_name = "Multimodal FT-Transformer + Sparse MoE (4 Experts, Top-2)"
    tensor_x, tensor_m, tensor_t = self._prepare_moe_inputs(patient_metrics, query_text=query_text)
    with torch.no_grad():
        logits, severity, _aux, info = self.moe_model(tensor_x, tensor_m, tensor_t)
        prob = float(torch.sigmoid(logits).item())
        complication_score = float(min(100.0, max(5.0, severity.item())))

        router_gates = info["router_gates"][0].cpu().numpy()
        top2_idx = np.argsort(router_gates)[::-1][:2]
        active_experts = [f"{EXPERT_NAMES[i]} ({router_gates[i] * 100:.1f}%)" for i in top2_idx]

        attn_scores = info["cls_attention"][0].cpu().numpy()
        top_attn_idx = np.argsort(attn_scores)[::-1][:3]
```

---

### 3️⃣ `ClinicalKnowledgeAgent` — Bác sĩ Tra cứu Đồ thị Tri thức & GraphRAG (Sub-Agent 3)
- 📍 **Vị trí code:** [scripts/diabetes_multi_agent_system.py#L371-L557](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L371-L557) & [scripts/medical_lexicon.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/medical_lexicon.py).

#### 📌 Danh sách chức năng đầy đủ của Agent 3:
1. **Nạp kho tri thức văn bản & đồ thị cục bộ (`__init__`, dòng 372–384):**
   - Nạp `diabetes_corpus_v2.json` (`233 chunks` từ 5 PDF CDC + ADA 2024 / QĐ 5481 BYT) và khởi tạo `HybridRAGRetriever` (`BM25 + Dense Cosine RRF`).
   - Nạp sẵn **`880` bộ ba** qua `_load_local_kg_triplets()` (`diabetes_triplets.json` + cạnh phi-`Patient` từ `kg_full_payload.json` / `kg_v2_payload.json`) làm nguồn fallback cục bộ.
2. **Bóc tách thực thể & từ khóa thông minh (`extract_medical_keywords_with_nodes`, dòng 385–391):** Đọc `36` khái niệm chuẩn từ Single Source of Truth (`bilingual_ontology_config.json`) có kiểm tra biên từ (`_match_alias`); nếu gặp từ mới/lạ tự động fallback sang **`SemanticKGNodeIndex`** (`673` nút phi-`Patient`, Word + Char N-gram TF-IDF) để tìm đúng `node_ids` thay vì ép cứng về `["type 2"]`.
3. **Truy vấn Đồ thị Neo4j Aura Cloud & fallback offline (`query_neo4j_knowledge_and_stats`, dòng 393–531):**
   - Chạy Cypher ưu tiên khớp trực tiếp `h.id IN $node_ids OR t.id IN $node_ids` kết hợp `CONTAINS $kw` để lấy tối đa 4 bộ ba `(head, rel, tail, description, source)` từ đồ thị Ontology Neo4j.
   - Chạy Cypher thống kê số bệnh nhân & số ngày nằm viện trung bình trên bộ dữ liệu 130 bệnh viện Hoa Kỳ (ví dụ `458` ca dùng `Metformin`, `1.553` ca ĐTĐ mã ICD `250`).
   - **Cơ chế dự phòng offline:** Nếu Neo4j Aura không kết nối được, tự động lọc `self.local_triplets` (`880` bộ ba) theo thứ tự ưu tiên `node_ids` trước rồi mới tới từ khóa văn bản.
4. **Truy xuất dẫn chứng văn bản (`retrieve_corpus_evidence`, dòng 533–544):** Gọi `HybridRAGRetriever.search(query, top_k=3)` (hoặc fallback đếm từ khóa nếu thiếu retriever).
5. **Đóng gói gói bằng chứng GraphRAG (`run`, dòng 546–557):** Trả về `query_keyword`, `graph_triplets`, `kaggle_stats`, `executed_cypher`, `latency_ms` và `corpus_documents`.

> [!IMPORTANT]
> **Lý do tại sao phải có:** Mô hình Deep Learning (`MoE V2`) chỉ giỏi tính xác suất từ số liệu, **không chứa văn bản phác đồ điều trị hay chống chỉ định chi tiết**. Nếu không có Agent 3 kéo dẫn chứng chuẩn, câu trả lời rất dễ bị thiếu căn cứ hoặc bịa thông tin.

```python
# Trích ClinicalKnowledgeAgent.run() (dòng 552-563)
def run(self, query: str) -> Dict[str, Any]:
    neo_res = self.query_neo4j_knowledge_and_stats(query)
    text_evidence = self.retrieve_corpus_evidence(query)
    return {
        "agent_name": self.name,
        "query_keyword": neo_res["primary_kw"],
        "all_keywords": neo_res["all_keywords"],
        "graph_triplets": neo_res["facts"],
        "kaggle_stats": neo_res["kaggle_stats"],
        "executed_cypher": neo_res["executed_cypher"],
        "latency_ms": neo_res["latency_ms"],
        "corpus_documents": text_evidence
    }
```

---

### 4️⃣ `LifestyleNutritionAgent` — Chuyên gia Dinh dưỡng & Vận động (Sub-Agent 4)
- 📍 **Vị trí code:** [scripts/diabetes_multi_agent_system.py#L569-L620](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L569-L620).

#### 📌 Danh sách chức năng đầy đủ của Agent 4:
1. **Tính & phân loại thể trạng BMI theo chuẩn châu Á WPRO (`run`, dòng 579–591):** Tính $BMI = \text{kg} / \text{m}^2$ và phân vào 5 mức (`< 18.5` Gầy, `< 23` Chuẩn châu Á, `< 25` Thừa cân nhẹ, `< 30` Béo phì độ I, `>= 30` Béo phì độ II).
2. **Tính chuyển hóa cơ bản BMR & tổng năng lượng TDEE (`run`, dòng 593–600):** Áp dụng phương trình **Mifflin-St Jeor** phân biệt nam/nữ (`+5` / `-161`) nhân hệ số vận động (`1.2` đến `1.725`).
3. **Đặt mục tiêu calo giảm cân an toàn (`run`, dòng 601):** Nếu `BMI >= 23.0` (thừa cân/béo phì), tự động giảm `450 kcal/ngày` so với TDEE.
4. **Thiết kế thực đơn 4 bữa GI thấp & bài tập (`run`, dòng 603–620):** Trả về thực đơn Sáng/Trưa/Chiều/Tối với các món Việt có `GI <= 50` (cháo yến mạch, cơm gạo lứt, khoai lang...) và khuyến nghị đi bộ/đạp xe `30–40 phút/ngày` sau ăn 30 phút.

> [!IMPORTANT]
> **Lý do tại sao phải có:** Quản lý Đái tháo đường Type 2 không chỉ có thuốc mà 50% nằm ở ăn uống và vận động. Việc tách riêng Agent 4 giúp tính toán định lượng năng lượng & thực đơn Việt Nam chuẩn xác, không bị trộn lẫn với logic tra cứu thuốc của Agent 3.

```python
class LifestyleNutritionAgent:
    def run(self, weight_kg: float, height_cm: float, age: int,
            is_male: bool = True, activity_level: str = "moderate") -> Dict[str, Any]:
        height_m = height_cm / 100.0
        bmi = weight_kg / (height_m ** 2) if height_m > 0 else 24.0
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + (5 if is_male else -161)
        tdee = bmr * {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "active": 1.725}.get(activity_level.lower(), 1.4)
        target_calories = tdee - 450.0 if bmi >= 23.0 else tdee
        ...
```

---

### 5️⃣ `DiabetesRLAgent` — Bộ não Điều phối & Phác đồ An toàn (Agent 5 — Safe Deep RL)
- 📍 **Vị trí code:** [scripts/diabetes_rl_agent.py#L69-L295](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_rl_agent.py#L69-L295) *(dùng mạng `SafeDuelingDQN` từ [diabetes_safe_dqn_rl.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_safe_dqn_rl.py))*.

#### 📌 Danh sách chức năng đầy đủ của Agent 5:
1. **Nạp kép 2 mạng Safe Dueling DDQN + dự phòng Tabular Q-Table (`__init__`, dòng 70–123):**
   - Nạp `safe_dqn_orchestrator.pt` (17D $\rightarrow$ 6 hành động, 15,335 params) và `safe_dqn_treatment.pt` (8D $\rightarrow$ 5 phác đồ, 14,150 params) cùng optimizer `AdamW(lr=3e-4)` cho học trực tuyến.
   - Giữ bảng `q_table` 16 trạng thái (`encode_state`, `select_action`, dòng 280–295) làm fallback nếu thiếu checkpoint PyTorch.
2. **Quyết định chiến lược điều phối 6 Agent (`select_orchestrator_action`, dòng 127–201):**
   - Đóng gói vector 17 chiều (từ `is_emergency`, `moe_prob`, `complication_score`, 4 cổng MoE, chỉ số sinh hóa, `missing_labs_ratio`, `domain`).
   - Áp **Action Masking**: ép chọn `A0: TRIGGER_EMERGENCY_GUARDRAIL` nếu đang cấp cứu đỏ; ngược lại mở `A1..A5` và tự phát hiện khi thiếu `HbA1c` để chọn `A5: ASK_MISSING_BIOMARKERS`.
   - Lưu `(state, mask, action)` vào `self._last_transition` và tính xác suất tin cậy `policy_confidence`.
3. **Khuyến nghị phác đồ điều trị có khóa an toàn (`recommend_treatment_policy`, dòng 203–255):**
   - Đóng gói vector 8 chiều (tự ước lượng `HbA1c` tạm từ Glucose nếu `hba1c <= 0`), áp **Treatment Action Masking** để khóa cứng `-1e9` phác đồ nguy hiểm (cấm `METFORMIN_MONOTHERAPY` khi `eGFR < 30`, cấm thường quy khi DKA/hạ ĐH nặng).
   - Trả về `recommended_action`, mô tả tiếng Việt `recommended_description_vi`, danh sách thuốc bị chặn `blocked_unsafe_actions` và bảng `q_values`.
4. **Cập nhật trực tuyến từ phản hồi người dùng (`record_online_feedback`, dòng 257–275):**
   - Khi nhận reward từ nút 👍/👎, chạy 1 bước lan truyền ngược `Smooth L1 Loss` trên `self.orch_net` với `clip_grad_norm_(1.0)` để điều chỉnh điểm Q ngay trên trạng thái vừa tư vấn (`_last_transition`).

> [!IMPORTANT]
> **Lý do tại sao phải có:** Nếu không có Agent 5, Coordinator sẽ phải chạy `if-else` cứng nhắc (hoặc câu nào cũng chạy hết mọi Agent rất chậm, hoặc dùng luật tĩnh chỉ kiểm soát được `50.5%`, hoặc dùng Q-table cũ bị `45.2%` vi phạm). Agent 5 giúp hệ thống **tự tối ưu chiến lược điều phối & phác đồ** mà **an toàn `0.0%` vi phạm**.

```python
# Trích select_orchestrator_action() trong diabetes_rl_agent.py (dòng 168-181)
s_t = torch.from_numpy(state_np).unsqueeze(0)
m_t = torch.from_numpy(mask_np).unsqueeze(0)
with torch.no_grad():
    raw_q = self.orch_net(s_t, action_mask=None)[0].numpy()
    masked_q = self.orch_net(s_t, action_mask=m_t)[0]
    chosen_idx = int(torch.argmax(masked_q).item())
```

---

### 6️⃣ `DiabetesMultiAgentCoordinator` — Tổng đài Trưởng Tổng hợp (Agent 6 — Master Coordinator)
- 📍 **Vị trí code:** [scripts/diabetes_multi_agent_system.py#L2027-L2462](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L2027-L2462) *(hàm `submit_feedback()` ở dòng 2036, `consult()` từ dòng 2041, 10 nhánh phản hồi từ dòng 2193–2443)*.

#### 📌 Danh sách chức năng đầy đủ của Agent 6:
1. **Khởi tạo & quản lý vòng đời cả hệ thống (`__init__`, dòng 2028–2034):** Tạo và giữ kết nối tới `rule_engine`, `rl_agent` (Agent 5), `triage_agent` (Agent 1), `diagnostic_agent` (Agent 2), `knowledge_agent` (Agent 3) và `nutrition_agent` (Agent 4).
2. **Tiếp nhận & chuẩn hóa dữ liệu đầu vào (`consult`, dòng 2041–2082):**
   - Đọc linh hoạt các khóa viết hoa/thường (`HbA1c` / `HbA1c_level`, `eGFR` / `egfr`, `BMI` / `weight_kg` + `height_cm`) và trích tự động chỉ số tự khai trong câu chat (`extract_metrics_from_chat`).
   - Tự chuyển cờ boolean `Ketone_Symptom` / `has_ketone_symptoms` thành triệu chứng `"ketone buồn nôn thở nhanh"` cho Agent 1.
   - Tính biến nguy cơ tim mạch `cv_risk` cho Agent 5.
3. **Điều phối tuyến đầu & gom trạng thái cho RL (`consult`, dòng 2084–2135):**
   - Gọi Agent 1 (`triage_agent.run`) và Agent 2 (`diagnostic_agent.run`) trước.
   - Phân loại nhanh chủ đề câu hỏi (`domain`: `'medication'`, `'complication'`, `'nutrition'`, `'general'`) và tỷ lệ thiếu xét nghiệm `missing_labs_ratio`.
   - Gửi toàn bộ tín hiệu sang Agent 5 (`select_orchestrator_action` + `recommend_treatment_policy`) để lấy chiến lược điều phối và phác đồ tham khảo.
4. **Rẽ nhánh bật/tắt có điều kiện Agent 3 & Agent 4 (`consult`, dòng 2137–2165):**
   - Chỉ gọi Agent 3 khi Agent 5 chọn `QUERY_NEO4J_GRAPHRAG` hoặc `ORCHESTRATE_HYBRID_RESPONSE`; ngược lại ghi nhận `skipped_by_rl = True`.
   - Chỉ gọi Agent 4 khi không cấp cứu (`not is_emergency`) và hành động RL yêu cầu tư vấn/chẩn đoán/hỏi bổ sung.
5. **Tổng hợp câu trả lời tiếng Việt (`consult`, dòng 2167–2453):**
   - **Nếu `is_emergency == True`:** Ngắt luồng tư vấn thường, xuất cảnh báo khẩn cấp + Quy tắc 15-15 / gọi 115.
   - **Nếu an toàn:** So khớp câu hỏi có dấu + không dấu (`contains_term`) qua **10 mức ưu tiên** (Metformin/eGFR < 30; Biến chứng 4 cơ quan; Báo cáo đánh giá toàn diện 5 mục; Chỉ số ĐH; Thịt/Đạm; Tinh bột/GI; Hoa quả; Sữa/Đồ uống; Vận động; Tư vấn tổng quát) và tự nối thêm lời nhắc bổ sung **HbA1c** nếu Agent 5 chọn `ASK_MISSING_BIOMARKERS`.
   - Trả về dictionary 8 khóa (`is_emergency`, `doctor_response`, `triage_out`, `diag_out`, `kg_out`, `nutrition_out`, `rl_expl`, `treatment_rl`).
6. **Quy đổi & chuyển tiếp phản hồi người dùng (`submit_feedback`, dòng 2036–2039):** Chuyển điểm UI (`0.0` / `1.0`) thành `reward = (score - 0.5) * 20.0` (`-10.0` / `+10.0`) rồi gọi `self.rl_agent.record_online_feedback(reward)` để Agent 5 học trực tuyến.

> [!IMPORTANT]
> **Lý do tại sao phải có:** Các Agent 1–5 chỉ trả về dữ liệu kỹ thuật rời rạc (`dict`, xác suất, bộ ba Neo4j, số calo). Người dùng cần **1 đầu mối duy nhất** tiếp nhận yêu cầu, phối hợp nhịp nhàng các Agent theo đúng thứ tự an toàn và chuyển đổi kết quả kỹ thuật thành ngôn ngữ tư vấn bác sĩ dễ hiểu.

```python
# Trích luồng điều phối trong DiabetesMultiAgentCoordinator.consult() (dòng 676-729)
triage_out = self.triage_agent.run(glucose=glucose, symptoms=symptoms, medication=medication, egfr=egfr)
diag_out = self.diagnostic_agent.run(patient_data, query_text=user_query)

rl_expl = self.rl_agent.select_orchestrator_action(
    is_emergency=is_emergency,
    moe_prob=float(diag_out.get("probability", 0.5)),
    complication_score=float(diag_out.get("complication_risk_score", 25.0)),
    router_gates=diag_out.get("router_gates"),
    glucose=glucose, hba1c=hba1c, bmi=bmi_est, egfr=egfr,
    has_medication=bool(medication), missing_labs_ratio=missing_labs_ratio, domain=domain,
)
rl_action_name = rl_expl["chosen_action_name"]

run_kg = rl_action_name in ("QUERY_NEO4J_GRAPHRAG", "ORCHESTRATE_HYBRID_RESPONSE")
run_nutri = (
    rl_action_name in ("GENERATE_LIFESTYLE_PLAN", "ORCHESTRATE_HYBRID_RESPONSE",
                       "CALL_MOE_TRANSFORMER_DIAGNOSIS", "ASK_MISSING_BIOMARKERS")
    and not is_emergency
)
```

---

## 🌐 4. Hai Agent Mở Rộng & Tiện Ích Thực Tiễn Trên Web App Đái Tháo Đường

Để 6 Agent cốt lõi phục vụ trực tiếp trên nền tảng Web App hàng ngày ([backend/main.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/backend/main.py) & [frontend/js/app.js](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/frontend/js/app.js)), `diabetes_multi_agent_system.py` bổ sung 2 Agent chuyên trách dinh dưỡng chạy **0 API key trả phí**:

### 🅰️ `NutritionLookupAgent` — Tra cứu & So sánh Bất kỳ Món ăn nào (Live 3 Tầng, Không Cache JSON)
- 📍 **Vị trí code:** [scripts/diabetes_multi_agent_system.py#L756-L1146](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L756-L1146)
- **Tầng 1 (DB 14 món chuẩn):** Khớp nhanh `VIETNAMESE_FOOD_DB` khi không có biến thể chế biến riêng (`ít đường`, `chiên`, `rán`).
- **Tầng 2 (Live Web 0-Key):** Truy vấn trực tiếp **Wikipedia Tiếng Việt** (lọc tiêu đề khớp món ăn) & **OpenFoodFacts API** (với sữa, ngũ cốc, đồ uống đóng gói). *Không lưu cache JSON trung gian để bảo đảm kết quả luôn phản ánh đúng logic phân tích mới nhất.*
- **Tầng 3 (Phân rã nguyên liệu `_estimate_by_ingredients`):**
  - **Pass 1** nhận diện trên chính tên món nhập vào (tinh bột $\rightarrow$ rau/salad $\rightarrow$ thịt/đạm/xúc xích $\rightarrow$ bánh/snack); **Pass 2** chỉ tra Wikipedia **có dấu** khi tên món lạ để chống trùng từ đồng âm (*tránh `"miền"` khớp `"miến"`, `"chế biến"` khớp `"chè"`*).
  - **Đèn giao thông lâm sàng:** Tự động chặn nhãn `🟢 Thân thiện` và hạ xuống **`🟡 Trung bình`** đối với đồ chiên/rán/quay/nhiều dầu mỡ hoặc thịt chế biến sẵn (`gà rán`, `xúc xích`...), đồng thời tách `12g Carb, GI ~28` cho nhóm chiên tẩm bột.
  - **`compare(dish_a, dish_b)`:** Chạy song song 2 luồng tìm kiếm qua `ThreadPoolExecutor` và so sánh theo `(GI, Carb, kcal)`.

### 🅱️ `MenuCrawlerAgent` — Cào Wikipedia & Lập Thực Đơn 7 Ngày Cá Nhân Hóa
- 📍 **Vị trí code:** [scripts/diabetes_multi_agent_system.py#L1262-L1643](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L1262-L1643)
- Khởi tạo từ **46+ món ăn Việt Low-GI**, hỗ trợ cào mở rộng từ Wikipedia Tiếng Việt (lọc chỉ giữ món đã chế biến) và phân vùng phong cách (`3 miền`, `Miền Bắc`, `Miền Nam`, `Thanh đạm`, `Nấu nhanh`).
- Áp dụng **bộ lọc bệnh nền lâm sàng** (`Tăng huyết áp` giảm muối, `Suy thận eGFR < 60` giảm đạm/kali cao, kiêng hải sản/thịt bò/đồ nước) trước khi sinh thực đơn 7 ngày (`Thứ 2 → Chủ nhật`) và nhóm thành **Danh sách đi chợ 7 ngày** (`build_grocery_list_from_menu`).

| Hàm tiện ích lâm sàng đồng hành | Chức năng & Vị trí dòng code |
| :--- | :--- |
| `calculate_ckd_epi_egfr()` | Tính $eGFR$ từ Creatinine ($\mu\text{mol/L}$ / $\text{mg/dL}$), tuổi, giới tính (`#L1148`) |
| `build_daily_medication_schedule()` & `build_ics_calendar()` | Lập timeline 24h theo đơn thuốc bác sĩ & xuất Google Calendar `.ics` (`#L1161`, `#L1217`) |
| `build_goal_roadmap_and_menu()` | Lập lộ trình tuần, kcal mục tiêu & thực đơn cho Giả lập What-If (`#L1645`) |
| `analyze_meal_plate()` | Tính tổng năng lượng, Carb, tải đường GL & phút đi bộ bù cho Mâm cơm 1 bữa (`#L1749`) |
| `build_checkup_ics()` | Xuất lịch xét nghiệm định kỳ (HbA1c, Thận, Mỡ máu, Đáy mắt, Tái khám) ra `.ics` (`#L1909`) |

---

## 🎤 5. Mẹo Trả Lời Hội Đồng Trong 30 Giây Về 6 Agent
> *"Thưa thầy cô, hệ đa tác tử Chương 6 của em gồm **6 Agent phối hợp theo thứ tự**: Người dùng hỏi qua **Agent 6 (`Coordinator`)** $\rightarrow$ chạy **Agent 1 (`TriageSafety`)** kiểm tra cấp cứu trước $\rightarrow$ **Agent 2 (`DiagnosticAgent`)** dùng Deep Learning `MoE V2` tính nguy cơ & XAI $\rightarrow$ đưa sang **Agent 5 (`DiabetesRLAgent`)** dùng `Safe Dueling DDQN` quyết định bật **Agent 3 (`ClinicalKnowledge` — Neo4j GraphRAG)** hay **Agent 4 (`LifestyleNutrition`)** và chọn phác đồ an toàn `0%` vi phạm $\rightarrow$ cuối cùng **Agent 6** tổng hợp trả lời bác sĩ cho người dùng; kèm `NutritionLookupAgent` (tra món trực tiếp Wikipedia + phân tích thành phần) và `MenuCrawlerAgent` phục vụ thực tế trên Web App."*
