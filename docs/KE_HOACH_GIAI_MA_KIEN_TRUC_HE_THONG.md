# 🗺️ KẾ HOẠCH GIẢI MÃ KIẾN TRÚC HỆ THỐNG THÔNG MINH (PTHTTT)
### *Bản đồ tra cứu vị trí Code, Chức năng, Logic thuật toán & Kịch bản bảo vệ vấn đáp*

---

## 📌 TỔNG QUAN BỨC TRANH KIẾN TRÚC
Sơ đồ của bạn thể hiện **Kiến trúc Hợp nhất của một Hệ thống Trợ lý Thông minh Ra quyết định Đa tác tử (Unified Intelligent Multi-Agent Decision Support System)**. 

Hệ thống được chia thành **4 tầng cốt lõi** gắn kết chặt chẽ với nhau:
1. **Nhánh Trí tuệ Nhân tạo Truyền thống & Học sâu (Dữ liệu số/Bảng):** `Cơ sở dữ liệu (DB)` $\rightarrow$ `Deep Learning` $\rightarrow$ `Dự đoán` & `Phân loại`.
2. **Nhánh Tri thức & Tạo sinh Tăng cường (Dữ liệu ngữ nghĩa/Đồ thị):** `Kho tri thức (KB)` $\rightarrow$ `RAG (Retrieval-Augmented Generation)` $\rightarrow$ `LLM`.
3. **Trung tâm Điều phối Đa tác tử:** `Agent` kết nối với `Công cụ (Tool)` và `LLM`.
4. **Tầng Cơ chế Điều khiển (Control Mechanism):** Ràng buộc và tối ưu hóa Agent thông qua `Rule Engine (Luật an toàn)` và `Reinforcement Learning (Học tăng cường)`.

```mermaid
flowchart TD
    subgraph S1 ["1. TẦNG DỮ LIỆU & HỌC SÂU (PREDICTION PIPELINE)"]
        DB["💾 Cơ sở dữ liệu (DB)\n(diabetes.csv, DB y tế)"] --> DL["🧠 Deep Learning\n(MLP, CNN-1D, ResNet-1D)"]
        DL --> P1["📈 Dự đoán (Prediction)\n(Xác suất nguy cơ, xu hướng)"]
        DL --> P2["🏷️ Phân loại (Classification)\n(Nhãn 0: Âm tính, 1: Tiểu đường)"]
    end

    subgraph S2 ["2. TẦNG TRI THỨC & RAG (KNOWLEDGE PIPELINE)"]
        KB["📚 Kho tri thức (KB)\n(Corpus ADA/WHO + Neo4j Aura Graph)"] --> RAG["🔍 RAG / GraphRAG\n(TF-IDF + Cypher Traversal)"]
    end

    subgraph S3 ["3. TẦNG ĐIỀU PHỐI ĐA TÁC TỬ (AGENT & TOOLS)"]
        TOOLS["⚙️ Công cụ (Tools)\n(Inference API, Graph Engine, Calc)"] <--> AGENT["🤖 Agent (Master Coordinator)\n(Lập kế hoạch, Gọi tool, Điều phối)"]
        RAG --> LLM["💡 LLM (Ngôn ngữ lớn)\n(Suy luận lâm sàng, Sinh phản hồi)"]
        AGENT --> LLM
    end

    subgraph S4 ["4. TẦNG CƠ CHẾ ĐIỀU KHIỂN (CONTROL MECHANISM)"]
        RL["🏆 Reinforcement Learning\n(Q-Learning, Tối ưu hành vi)"] --> AGENT
        RULE["📜 Rule Engine\n(Guardrails, Cấp cứu 15-15, Chống chỉ định)"] --> AGENT
    end

    classDef db fill:#e0f2fe,stroke:#0284c7,stroke-width:2px;
    classDef dl fill:#dcfce7,stroke:#16a34a,stroke-width:2px;
    classDef out fill:#fef3c7,stroke:#d97706,stroke-width:2px;
    classDef kb fill:#f3e8ff,stroke:#9333ea,stroke-width:2px;
    classDef rag fill:#e0e7ff,stroke:#4f46e5,stroke-width:2px;
    classDef agent fill:#fee2e2,stroke:#dc2626,stroke-width:2px;
    classDef llm fill:#fef9c3,stroke:#ca8a04,stroke-width:2px;
    classDef ctrl fill:#ccfbf1,stroke:#0d9488,stroke-width:2px;

    class DB db;
    class DL dl;
    class P1,P2 out;
    class KB kb;
    class RAG rag;
    class AGENT,TOOLS agent;
    class LLM llm;
    class RL,RULE ctrl;
```

---

## 🔍 CHI TIẾT GIẢI MÃ TỪNG MÔ-ĐUN (MAPPING TO CODE)

### 1️⃣ Khối Cơ sở dữ liệu (DB - Database)
* **Vị trí trong sơ đồ:** Góc trên bên trái (Icon thùng dữ liệu màu xanh).
* **Nội dung trong hình:** *Dữ liệu lịch sử, Dữ liệu hiện tại, Dữ liệu đã xử lý.*
* **Chức năng:** Lưu trữ toàn bộ dữ liệu nguồn phục vụ huấn luyện, làm sạch dữ liệu nhiễu và tiếp nhận dữ liệu thời gian thực từ người dùng.
* **Logic sử dụng trong dự án:**
  - *Dữ liệu lịch sử:* Bộ dữ liệu chuẩn Pima Indians Diabetes gồm 768 bản ghi bệnh nhân với 8 đặc trưng y sinh học.
  - *Tiền xử lý dữ liệu:* Xử lý các giá trị 0 phi lý trong y tế (Glucose, Huyết áp, BMI, Insulin bằng 0 là lỗi đo đạc) bằng phương pháp gán giá trị trung vị (`Median Imputation`), sau đó chuẩn hóa thang đo chuẩn `StandardScaler`.
  - *Dữ liệu hiện tại:* Nhận các thông số sinh học thời gian thực do người dùng/bác sĩ nhập trên giao diện.
* **Vị trí Code trong dự án:**
  - 📁 [datasets/diabetes.csv](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/datasets/diabetes.csv): Bộ dữ liệu lịch sử thô.
  - 📁 [scripts/train_diabetes_deep_models.py#L41-L78](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_diabetes_deep_models.py#L41-L78):
    ```python
    def load_and_preprocess_data():
        df = pd.read_csv(DATA_PATH)
        # Xử lý dữ liệu lịch sử bị lỗi 0
        zero_cols = ['Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI']
        for col in zero_cols:
            df[col] = df[col].replace(0, np.nan)
            df[col].fillna(df[col].median(), inplace=True)
        # Chuẩn hóa StandardScaler
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        return train_test_split(X_scaled, y, test_size=0.2, random_state=42)
    ```
  - 📁 [deploy/diabetes_dashboard_tab.py#L130-L200](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/diabetes_dashboard_tab.py#L130-L200): Thu thập dữ liệu hiện tại từ người dùng qua form Streamlit.
* **Kịch bản nói vấn đáp (30s):**
  > *"Thưa thầy cô, khối Cơ sở dữ liệu trong đồ án của em gồm 2 phần: Dữ liệu lịch sử là tập tin `diabetes.csv` được hàm `load_and_preprocess_data()` xử lý khuyết thiếu và chuẩn hóa StandardScaler; và Dữ liệu hiện tại là form nhập liệu bệnh nhân thời gian thực trên giao diện Streamlit."*

---

### 2️⃣ Khối Deep Learning (Mạng nơ-ron Học sâu)
* **Vị trí trong sơ đồ:** Giữa tầng trên (Khung màu xanh lá, icon mạng nơ-ron).
* **Nội dung trong hình:** *Học từ dữ liệu, Trích xuất đặc trưng, Mô hình dự đoán.*
* **Chức năng:** Tự động học các phi tuyến tính phức tạp giữa các chỉ số y tế để tính toán nguy cơ mắc bệnh đái tháo đường.
* **Logic sử dụng trong dự án:**
  - Kiến trúc nơ-ron sâu đa tầng (Deep MLP 4 tầng ẩn) kết hợp `BatchNorm1d` (ổn định phân phối gradient), hàm kích hoạt phi tuyến `ReLU`, và các lớp `Dropout(0.3, 0.2)` để triệt tiêu hiện tượng học vẹt (overfitting).
  - Tầng cuối cùng sử dụng hàm `Sigmoid` đưa đầu ra về khoảng xác suất $P \in [0, 1]$.
  - Tối ưu hóa bằng giải thuật `AdamW` với learning rate decay (`ReduceLROnPlateau`).
* **Vị trí Code trong dự án:**
  - 📁 [scripts/train_diabetes_deep_models.py#L81-L120](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_diabetes_deep_models.py#L81-L120):
    ```python
    class DeepDiabetesMLP(nn.Module):
        def __init__(self, in_features=8):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(in_features, 128),
                nn.BatchNorm1d(128),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(128, 64),
                nn.BatchNorm1d(64),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(64, 32),
                nn.ReLU(),
                nn.Linear(32, 1),
                nn.Sigmoid()
            )
        def forward(self, x):
            return self.net(x)
    ```
  - 📁 [scripts/diabetes_multi_agent_system.py#L99-L184](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L99-L184): Lớp `DiagnosticAgent` phụ trách nạp trọng số mô hình đã huấn luyện và suy luận chẩn đoán.
* **Kịch bản nói vấn đáp (30s):**
  > *"Khối Deep Learning được cài đặt trong class `DeepDiabetesMLP`. Mô hình gồm 4 tầng Linear với cơ chế Batch Normalization và Dropout chống Overfitting, tối ưu bằng AdamW để học trích xuất đặc trưng phi tuyến từ 8 chỉ số lâm sàng."*

---

### 3️⃣ Khối Dự đoán (Prediction)
* **Vị trí trong sơ đồ:** Nhánh trên bên phải (Icon biểu đồ cột màu đỏ).
* **Nội dung trong hình:** *Dự đoán kết quả, Xu hướng, rủi ro...*
* **Chức năng:** Ước lượng xác suất rủi ro mắc bệnh và xu hướng biến chứng của bệnh nhân.
* **Logic sử dụng trong dự án:**
  - Lấy giá trị xác suất đầu ra $p \in [0, 1]$ từ mạng Deep Learning.
  - Phân tầng rủi ro lâm sàng 3 mức:
    * $p < 0.30$: Nguy cơ thấp (An toàn).
    * $0.30 \le p < 0.65$: Nguy cơ trung bình (Tiền tiểu đường / Cần theo dõi).
    * $p \ge 0.65$: Nguy cơ cao (Báo động bệnh lý).
* **Vị trí Code trong dự án:**
  - 📁 [scripts/diabetes_multi_agent_system.py#L135-L165](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L135-L165):
    ```python
    risk_score = float(prob * 100.0)
    if prob < 0.30:
        risk_level = "LOW_RISK"
    elif prob < 0.65:
        risk_level = "MODERATE_RISK"
    else:
        risk_level = "HIGH_RISK"
    ```
  - 📁 [deploy/diabetes_dashboard_tab.py#L260-L310](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/diabetes_dashboard_tab.py#L260-L310): Vẽ thanh Gauge hiển thị % xác suất rủi ro trực quan trên UI.
* **Kịch bản nói vấn đáp (30s):**
  > *"Khối Dự đoán nằm trong hàm `run()` của `DiagnosticAgent`, ánh xạ xác suất liên tục của Deep Learning thành 3 phân tầng nguy cơ y khoa: Thấp, Trung bình, Cao để hỗ trợ bác sĩ nhận định rủi ro."*

---

### 4️⃣ Khối Phân loại (Classification)
* **Vị trí trong sơ đồ:** Nhánh dưới bên phải (Icon thẻ tag màu vàng).
* **Nội dung trong hình:** *Phân loại dữ liệu, Gán nhãn, nhóm...*
* **Chức năng:** Quyết định nhãn nhị phân (Outcome = 0: Không bệnh, Outcome = 1: Mắc bệnh) hoặc phân loại đa lớp chứng từ (MNIST 0-9).
* **Logic sử dụng trong dự án:**
  - Áp dụng ngưỡng phân ngưỡng (Thresholding) $0.5$: $\hat{y} = \mathbb{I}(p \ge 0.5)$.
  - Đánh giá bằng Ma trận nhầm lẫn (Confusion Matrix), Độ chính xác (Accuracy), Độ nhạy (Recall/Sensitivity) để đảm bảo không bỏ sót ca bệnh dương tính.
* **Vị trí Code trong dự án:**
  - 📁 [scripts/train_diabetes_deep_models.py#L185-L215](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_diabetes_deep_models.py#L185-L215):
    ```python
    mlp_preds = (mlp_probs >= 0.5).astype(int)
    cm = confusion_matrix(y_test, mlp_preds)
    f1 = f1_score(y_test, mlp_preds)
    ```
  - 📁 [deploy/app.py#L500-L650](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/app.py#L500-L650): Ứng dụng phân loại số hóa chứng từ ngân hàng bằng CNN (Phân loại 10 lớp chữ số 0-9).
* **Kịch bản nói vấn đáp (30s):**
  > *"Khối Phân loại thực hiện gán nhãn nhị phân 0 hoặc 1 qua ngưỡng 0.5 tại file `train_diabetes_deep_models.py` và xuất ma trận nhầm lẫn Confusion Matrix, đồng thời được mở rộng phân loại 10 lớp số hóa chứng từ trong `app.py`."*

---

### 5️⃣ Khối Kho tri thức (KB - Knowledge Base)
* **Vị trí trong sơ đồ:** Giữa tầng trung tâm bên trái (Icon cuốn sách màu tím).
* **Nội dung trong hình:** *Tài liệu (web, book...), Văn bản, FAQ, Dữ liệu chuyên ngành.*
* **Chức năng:** Lưu trữ toàn bộ tri thức y khoa chuẩn hóa, phác đồ điều trị của Bộ Y tế và Hiệp hội Đái tháo đường Hoa Kỳ (ADA).
* **Logic sử dụng trong dự án:**
  - *Văn bản / FAQ:* Tập dữ liệu JSON lưu trữ các hướng dẫn lâm sàng, dinh dưỡng, thuốc, và biến chứng đái tháo đường.
  - *Đồ thị tri thức (Knowledge Graph):* Lưu trữ trên cơ sở dữ liệu đồ thị Neo4j Aura Cloud theo lược đồ Ontology y tế gồm các thực thể: Bệnh lý, Thuốc, Thực phẩm, Biến chứng, Chỉ số xét nghiệm liên kết qua các quan hệ ngữ nghĩa (`TREATS`, `CONTRAINDICATED_FOR`, `AFFECTS`).
* **Vị trí Code trong dự án:**
  - 📁 [datasets/knowledge_graph/diabetes_corpus.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/datasets/knowledge_graph/diabetes_corpus.json): Kho tài liệu văn bản chuyên ngành và FAQ chuẩn ADA/WHO.
  - 📁 [diabetes_knowledge_graph.cypher](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/diabetes_knowledge_graph.cypher): Kịch bản Cypher khởi tạo Đồ thị tri thức trên Neo4j Aura.
  - 📁 [scripts/neo4j_kg_engine.py#L25-L75](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/neo4j_kg_engine.py#L25-L75): Kết nối cơ sở dữ liệu đồ thị Neo4j Aura Cloud qua giao thức Bolt.
* **Kịch bản nói vấn đáp (30s):**
  > *"Khối Kho tri thức trong hệ thống gồm 2 thành phần: Văn bản hướng dẫn lâm sàng ADA lưu tại `diabetes_corpus.json`, và Đồ thị tri thức Ontology được lưu trữ trên nền tảng Cloud Neo4j Aura thông qua kịch bản `diabetes_knowledge_graph.cypher`."*

---

### 6️⃣ Khối RAG (Retrieval-Augmented Generation)
* **Vị trí trong sơ đồ:** Nằm giữa KB và LLM (Icon kính lúp màu xanh lam).
* **Nội dung trong hình:** *Tìm kiếm thông tin, Trích xuất tri thức, Kết hợp ngữ cảnh.*
* **Chức năng:** Tìm kiếm và truy xuất chính xác các bằng chứng văn bản và bộ ba quan hệ tri thức liên quan trực tiếp đến câu hỏi của người dùng, giải quyết triệt để vấn đề sinh ảo giác (hallucination) của LLM.
* **Logic sử dụng trong dự án:**
  - Sử dụng cơ chế lai **Hybrid GraphRAG**:
    1. *Truy xuất văn bản (Dense/Sparse Retrieval):* Sử dụng TF-IDF và BM25 tra cứu đoạn văn bản có độ tương đồng ngữ nghĩa cao nhất từ Corpus.
    2. *Truy xuất đồ thị (Graph Traversal):* Nhận diện thực thể trong câu hỏi $\rightarrow$ Chạy Cypher mở rộng đồ thị 1-hop / 2-hop trên Neo4j để lấy các bộ ba quan hệ $(Entity_1 \xrightarrow{Relationship} Entity_2)$.
    3. *Kết hợp ngữ cảnh (Fusion):* Hợp nhất văn bản và bộ ba đồ thị thành một ngữ cảnh duy nhất (Context Block) để cung cấp cho LLM.
* **Vị trí Code trong dự án:**
  - 📁 [scripts/rag_engine.py#L30-L95](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/rag_engine.py#L30-L95): Lớp `HybridRAGRetriever` thực hiện tìm kiếm văn bản.
  - 📁 [scripts/graph_rag_hybrid.py#L102-L160](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/graph_rag_hybrid.py#L102-L160):
    ```python
    def answer_query(self, query: str, mode: str = "graph_rag"):
        # 1. Trích xuất thực thể
        entities = self.extract_entities(query, domain="Diabetes")
        # 2. Truy xuất văn bản qua RAG
        retrieved_docs = self.dia_retriever.search(query, top_k=2)
        # 3. Mở rộng đồ thị tri thức Neo4j
        triplets = self.query_graph_triplets(entities)
        # 4. Hợp nhất ngữ cảnh gửi tới LLM
        return self._synthesize_answer(query, docs=retrieved_docs, triplets=triplets)
    ```
* **Kịch bản nói vấn đáp (30s):**
  > *"Khối RAG được cài đặt tại `graph_rag_hybrid.py`. Điểm nổi bật là nhóm em không dùng RAG đơn thuần mà dùng GraphRAG lai: kết hợp cả tìm kiếm văn bản ngữ nghĩa (TF-IDF) với việc truy vấn bộ ba thực thể trên Neo4j để tạo bằng chứng đối chiếu chặt chẽ cho LLM."*

---

### 7️⃣ Khối Agent (Tác tử Điều phối Trung tâm)
* **Vị trí trong sơ đồ:** Vị trí trung tâm (Icon robot màu đỏ/xanh).
* **Nội dung trong hình:** *Lập kế hoạch, Gọi công cụ, Điều phối, Tương tác với LLM.*
* **Chức năng:** Là "nhạc trưởng" điều phối toàn bộ hệ thống: nhận diện ý định người dùng, lập kế hoạch thực thi, gọi các công cụ/agent chuyên biệt, và kiểm soát luồng trao đổi với LLM.
* **Logic sử dụng trong dự án:**
  - Kiến trúc Đa tác tử phân cấp (Hierarchical Multi-Agent):
    * `TriageSafetyAgent`: Đánh giá mức độ an toàn và khẩn cấp ban đầu.
    * `DiagnosticAgent`: Gọi mô hình Deep Learning tính điểm nguy cơ.
    * `ClinicalKnowledgeAgent`: Gọi GraphRAG tra cứu hướng dẫn lâm sàng.
    * `LifestyleNutritionAgent`: Tính toán chỉ số dinh dưỡng, calo và bài tập.
    * `DiabetesMultiAgentCoordinator`: Tác tử mẹ điều phối quy trình hội thoại.
* **Vị trí Code trong dự án:**
  - 📁 [scripts/diabetes_multi_agent_system.py#L411-L470](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L411-L470):
    ```python
    class DiabetesMultiAgentCoordinator:
        def __init__(self):
            self.rule_engine = DiabetesRuleEngine()
            self.rl_agent = DiabetesRLAgent()
            self.triage_agent = TriageSafetyAgent(self.rule_engine)
            self.diagnostic_agent = DiagnosticAgent()
            self.knowledge_agent = ClinicalKnowledgeAgent()
            self.nutrition_agent = LifestyleNutritionAgent()

        def consult(self, patient_data, user_query):
            # Lập kế hoạch & Điều phối gọi từng tác tử con
            triage_out = self.triage_agent.run(...)
            diag_out = self.diagnostic_agent.run(patient_data)
            kg_out = self.knowledge_agent.run(user_query)
            # Tổng hợp dữ liệu và tương tác sinh phản hồi với LLM
            ...
    ```
* **Kịch bản nói vấn đáp (30s):**
  > *"Khối Agent chính là lớp `DiabetesMultiAgentCoordinator` trong file `diabetes_multi_agent_system.py`. Nó đóng vai trò Master Agent, điều phối 4 sub-agent chuyên trách: Triage, Chẩn đoán Deep Learning, Tra cứu Tri thức và Dinh dưỡng để giải quyết trọn vẹn yêu cầu của bệnh nhân."*

---

### 8️⃣ Khối Công cụ (Tools)
* **Vị trí trong sơ đồ:** Bên trái khối Agent (Icon Web, Book, API).
* **Nội dung trong hình:** *Tạo / Gọi tool: Web, Book, API / Dịch vụ khác...*
* **Chức năng:** Cung cấp các hàm chức năng độc lập (Action Tools) để Agent có thể gọi khi cần tính toán số liệu hoặc truy vấn hệ thống ngoài.
* **Logic sử dụng trong dự án:**
  - *Tool 1 (Deep Learning Tool):* API gọi hàm `forward()` của PyTorch để suy luận chỉ số nguy cơ.
  - *Tool 2 (Neo4j Graph Database Tool):* Driver Bolt kết nối Neo4j Aura Cloud để truy vấn Cypher theo thời gian thực.
  - *Tool 3 (Nutrition & Calorie Calculator):* Công cụ tính toán chỉ số khối cơ thể (BMI), diện tích bề mặt cơ thể, và nhu cầu calo khuyến nghị theo tiêu chuẩn ADA.
  - *Tool 4 (Document Retrieval Tool):* Công cụ tra cứu văn bản hướng dẫn y khoa.
* **Vị trí Code trong dự án:**
  - 📁 [scripts/diabetes_multi_agent_system.py#L186-L230](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L186-L230) & [L357-L410](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L357-L410): Các Tool được bao bọc dưới dạng các phương thức độc lập của từng Sub-agent.
  - 📁 [scripts/neo4j_kg_engine.py#L90-L150](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/neo4j_kg_engine.py#L90-L150): Tool truy vấn cơ sở dữ liệu đồ thị.
* **Kịch bản nói vấn đáp (30s):**
  > *"Khối Công cụ là các API chức năng được Agent triệu hồi khi chạy: bao gồm Tool truy vấn Neo4j Aura API qua Bolt, Tool suy luận PyTorch Deep Learning, và Tool tính toán dinh dưỡng lâm sàng BMI/TDEE."*

---

### 9️⃣ Khối LLM (Large Language Model)
* **Vị trí trong sơ đồ:** Nằm bên phải Agent và RAG (Icon bộ não màu vàng).
* **Nội dung trong hình:** *Hiểu ngữ cảnh, Suy luận, Sinh phản hồi, Hỗ trợ ra quyết định.*
* **Chức năng:** Đóng vai trò bộ não ngôn ngữ và suy luận lâm sàng cấp cao: tiếp nhận ngữ cảnh sạch từ RAG, kết hợp với kết quả từ Agent và chỉ số Deep Learning để sinh ra câu trả lời tư vấn ấm áp, đúng ngôn ngữ chuyên ngành y khoa.
* **Logic sử dụng trong dự án:**
  - *Prompt Engineering chuyên khoa:* Tạo System Prompt định hình phong cách bác sĩ lâm sàng chu đáo, có đối chiếu bằng chứng khoa học.
  - *Context Grounding:* Ép LLM chỉ được sử dụng tri thức đã được RAG và Graph xác thực, tuyệt đối không được tự ý bịa đặt phác đồ thuốc hay liều dùng gây nguy hiểm cho người bệnh.
* **Vị trí Code trong dự án:**
  - 📁 [scripts/graph_rag_hybrid.py#L163-L280](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/graph_rag_hybrid.py#L163-L280): Hàm `_synthesize_answer()` chịu trách nhiệm cấu trúc ngữ cảnh và kích hoạt sinh phản hồi.
  - 📁 [scripts/diabetes_multi_agent_system.py#L480-L640](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L480-L640): Logic suy luận tương tác bác sĩ (Conversational Doctor Logic) trả lời trực diện vào băn khoăn của người bệnh.
* **Kịch bản nói vấn đáp (30s):**
  > *"Khối LLM trong hệ thống được điều khiển thông qua hàm `_synthesize_answer()`. LLM tiếp nhận toàn bộ ngữ cảnh đã được tinh chọn từ GraphRAG và mô hình dự đoán, sau đó suy luận và sinh ra lời tư vấn chuẩn xác theo phong cách bác sĩ lâm sàng."*

---

### 🔟 Khối Cơ chế Điều khiển: Rule (Luật an toàn / Guardrails)
* **Vị trí trong sơ đồ:** Dưới cùng bên phải trong khung nét đứt "Cơ chế điều khiển" (Icon danh sách luật màu tím).
* **Nội dung trong hình:** *Luật, ràng buộc, Chính sách hệ thống, Kiểm soát hành vi.*
* **Chức năng:** Thiết lập "Hàng rào an toàn tuyệt đối" (Safety Guardrails) mang tính tiền định (deterministic), không phụ thuộc vào xác suất, đảm bảo tính mạng bệnh nhân và tính hợp pháp y khoa.
* **Logic sử dụng trong dự án:**
  - *Quy tắc cấp cứu Hạ đường huyết (Hypoglycemia Rule):* Nếu đường huyết $< 70$ mg/dL (hoặc $< 54$ mg/dL nguy kịch) $\rightarrow$ Kích hoạt lập tức **Quy tắc 15-15** (uống ngay 15g đường hấp thu nhanh, nghỉ ngơi đo lại sau 15 phút), ghi đè toàn bộ luồng AI thông thường.
  - *Quy tắc cấp cứu Tăng đường huyết & Toan Ceton (DKA/HHS):* Đường huyết $> 250$ mg/dL kèm sốt/thở nhanh hoặc $> 600$ mg/dL $\rightarrow$ Báo động khẩn cấp gọi 115.
  - *Quy tắc Dược lý an toàn:* Bệnh nhân suy thận có mức lọc cầu thận $eGFR < 30$ mL/phút $\rightarrow$ Chống chỉ định tuyệt đối sử dụng thuốc Metformin do nguy cơ nhiễm toan axit lactic.
* **Vị trí Code trong dự án:**
  - 📁 [scripts/diabetes_rule_engine.py#L15-L130](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_rule_engine.py#L15-L130):
    ```python
    class DiabetesRuleEngine:
        def evaluate_vitals(self, glucose: float, symptoms=None):
            if glucose < 54.0:
                return {"triggered": True, "severity": "CRITICAL_RED", "guardrail_status": "BLOCK_STANDARD_FLOW"}
            if glucose < 70.0:
                return {"triggered": True, "severity": "HIGH_WARNING", "protocol": "Quy tắc 15-15"}
            if egfr < 30.0 and "metformin" in medication:
                return {"triggered": True, "severity": "CONTRAINDICATION", "alert": "Chống chỉ định Metformin"}
    ```
  - 📁 [scripts/diabetes_multi_agent_system.py#L48-L72](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_multi_agent_system.py#L48-L72): `TriageSafetyAgent` nạp `DiabetesRuleEngine` để kiểm soát mọi câu trả lời trước khi gửi cho bệnh nhân.
* **Kịch bản nói vấn đáp (30s):**
  > *"Khối Rule được cài đặt tại `diabetes_rule_engine.py`. Đây là cơ chế kiểm soát hành vi sống còn trong y tế: nó cài đặt cứng các luật cấp cứu như Quy tắc 15-15 khi hạ đường huyết và luật chống chỉ định thuốc Metformin khi suy thận để ngăn chặn hoàn toàn sai sót của mô hình AI."*

---

### 1️⃣1️⃣ Khối Cơ chế Điều khiển: Reinforcement Learning (Học tăng cường)
* **Vị trí trong sơ đồ:** Dưới cùng bên trái trong khung nét đứt "Cơ chế điều khiển" (Icon cúp vàng).
* **Nội dung trong hình:** *Học từ phản hồi, Tối ưu hành vi của Agent, Cải thiện qua tương tác.*
* **Chức năng:** Tối ưu hóa chính sách lựa chọn công cụ và hành động của Agent dựa trên hàm thưởng/phạt phản hồi từ môi trường (bác sĩ/bệnh nhân).
* **Logic sử dụng trong dự án:**
  - Thuật toán **Q-Learning** với phương trình cập nhật Bellman:
    $$Q(s, a) \leftarrow Q(s, a) + \alpha \left[ r + \gamma \max_{a'} Q(s', a') - Q(s, a) \right]$$
  - *Không gian Trạng thái (16 trạng thái):* Mã hóa từ bộ 3 tín hiệu: (Mức độ khẩn cấp $\times$ Có dữ liệu chỉ số xét nghiệm hay không $\times$ Lĩnh vực câu hỏi: Thuốc, Dinh dưỡng, Biến chứng hay Chung).
  - *Không gian Hành động (5 hành động):* Kích hoạt Rule khẩn cấp, Gọi chẩn đoán Deep Learning, Truy vấn Neo4j GraphRAG, Tạo kế hoạch dinh dưỡng, hoặc Điều phối phản hồi lai.
  - *Hàm Thưởng (Reward Function):*
    * Thưởng $+10.0$ điểm khi nhận diện đúng ca cấp cứu và kích hoạt Rule bảo vệ.
    * Thưởng $+8.0$ điểm khi hỏi về thuốc và gọi đúng GraphRAG.
    * Phạt nặng $-15.0$ điểm nếu gặp ca cấp cứu mà lại chọn hành động chẩn đoán thông thường hoặc trả lời lan man.
* **Vị trí Code trong dự án:**
  - 📁 [scripts/diabetes_rl_agent.py#L35-L170](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_rl_agent.py#L35-L170):
    ```python
    class DiabetesRLAgent:
        def __init__(self, alpha=0.15, gamma=0.90, epsilon=0.10):
            # Q-Table gồm 16 trạng thái x 5 hành động
            self.q_table = np.load(Q_TABLE_PATH)
        
        def encode_state(self, is_emergency, has_biometrics, domain):
            # Ánh xạ trạng thái môi trường
            ...
        def select_action(self, state_idx):
            # Chọn hành động theo chính sách tối ưu epsilon-greedy
            ...
        def update_policy(self, state, action, reward, next_state):
            # Cập nhật Bellman Equation
            ...
    ```
  - 📁 [deploy/saved_models/diabetes_q_table.npy](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/deploy/saved_models/diabetes_q_table.npy): File lưu ma trận trọng số chính sách Q-Table đã được huấn luyện hội tụ.
* **Kịch bản nói vấn đáp (30s):**
  > *"Khối Reinforcement Learning được cài đặt trong `diabetes_rl_agent.py`. Em áp dụng giải thuật Q-Learning với 16 trạng thái và 5 hành động. Mô hình học qua hàm thưởng phản hồi: thưởng điểm cao khi chọn đúng công cụ y khoa và phạt nặng khi vi phạm an toàn, giúp Agent ngày càng thông minh hơn qua tương tác."*

---

## 🚀 KỊCH BẢN THUYẾT MINH TOÀN DIỆN KHI THI VẤN ĐÁP (2 PHÚT)

Khi thầy cô chiếu bức hình này lên và hỏi: **"Em hãy trình bày kiến trúc tổng thể của hệ thống và chỉ rõ các khối này nằm ở đâu trong code của nhóm?"**, bạn hãy trình bày theo 4 bước chuẩn sau:

1. **Bước 1 (Mở đầu - 15s):**
   > *"Kính thưa các thầy cô trong Hội đồng, sơ đồ này mô tả Hệ thống Hỗ trợ Ra quyết định Y tế Đa tác tử mà nhóm em đã xây dựng hoàn chỉnh. Hệ thống giải quyết bài toán cốt lõi: kết hợp sức mạnh phân tích dữ liệu số của Học sâu (Deep Learning) với khả năng suy luận logic không ảo giác của Đồ thị tri thức (GraphRAG), dưới sự điều phối của Agent và kiểm soát an toàn bởi Rule Engine và RL."*

2. **Bước 2 (Nhánh Dự đoán & Dữ liệu - 30s):**
   > *"Ở nhánh trên, khối **Cơ sở dữ liệu (DB)** là tập dữ liệu `diabetes.csv`. Hàm `load_and_preprocess_data` trong `train_diabetes_deep_models.py` xử lý khuyết thiếu và đưa vào khối **Deep Learning** là mạng `DeepDiabetesMLP`. Mô hình này trích xuất đặc trưng và đưa ra hai đầu ra: **Dự đoán** xác suất nguy cơ liên tục và **Phân loại** nhãn nhị phân có mắc bệnh hay không."*

3. **Bước 3 (Nhánh Tri thức, RAG & LLM - 35s):**
   > *"Ở nhánh giữa, **Kho tri thức (KB)** lưu trữ phác đồ ADA và Đồ thị tri thức trên Cloud Neo4j Aura. Khối **RAG** trong `graph_rag_hybrid.py` là một hệ thống GraphRAG lai: vừa tìm kiếm văn bản vừa duyệt đồ thị tìm bộ ba quan hệ. Ngữ cảnh này được chuyển cho **LLM** để thực hiện suy luận lâm sàng chuẩn xác, triệt tiêu hoàn toàn hiện tượng ảo giác."*

4. **Bước 4 (Agent, Tools & Cơ chế điều khiển - 40s):**
   > *"Tại trung tâm, khối **Agent** là `DiabetesMultiAgentCoordinator` trong `diabetes_multi_agent_system.py`, đóng vai trò điều phối và gọi các **Công cụ (Tool)** như Tool chẩn đoán Deep Learning, Tool truy vấn Neo4j API. Đặc biệt, Agent được điều khiển chặt chẽ bởi hai khối bên dưới: **Rule Engine** trong `diabetes_rule_engine.py` chặn ngay các ca cấp cứu bằng Quy tắc 15-15 hoặc cảnh báo chống chỉ định thuốc; và **Reinforcement Learning** trong `diabetes_rl_agent.py` sử dụng thuật toán Q-Learning để tối ưu hóa chính sách lựa chọn hành vi của Agent qua phản hồi."*

---

## 📊 BẢNG TỔNG HỢP TRA CỨU NHANH (CHEAT SHEET)

| STT | Tên Khối trong Hình | File Code trong Dự án | Hàm / Lớp đại diện | Logic / Thuật toán cốt lõi |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Cơ sở dữ liệu (DB)** | `train_diabetes_deep_models.py` & `diabetes.csv` | `load_and_preprocess_data()` | Median Imputation, StandardScaler, train_test_split (80/20) |
| **2** | **Deep Learning** | `train_diabetes_deep_models.py` | Class `DeepDiabetesMLP` | 4-layer MLP + BatchNorm1d + Dropout + ReLU, tối ưu bằng AdamW |
| **3** | **Dự đoán** | `diabetes_multi_agent_system.py` | `DiagnosticAgent.run()` | Ánh xạ xác suất Sigmoid sang 3 mức nguy cơ: Thấp, Vừa, Cao |
| **4** | **Phân loại** | `train_diabetes_deep_models.py` & `app.py` | `(mlp_probs >= 0.5).astype(int)` | Ngưỡng phân loại nhị phân 0/1, ma trận nhầm lẫn Confusion Matrix, CNN phân loại 10 lớp |
| **5** | **Kho tri thức (KB)** | `diabetes_corpus.json` & Neo4j Aura | Kịch bản `diabetes_knowledge_graph.cypher` | Ontology tri thức y tế Neo4j: Thuốc, Bệnh lý, Biến chứng, Chỉ số |
| **6** | **RAG** | `graph_rag_hybrid.py` & `rag_engine.py` | Class `GraphRAGSystem`, `HybridRAGRetriever` | GraphRAG Fusion: Kết hợp Dense/TF-IDF Retrieval và Cypher Graph Traversal |
| **7** | **Agent** | `diabetes_multi_agent_system.py` | Class `DiabetesMultiAgentCoordinator` | Master Orchestrator điều phối Triage, Diagnostic, Knowledge, Nutrition Sub-agents |
| **8** | **Công cụ (Tool)** | `diabetes_multi_agent_system.py` & `neo4j_kg_engine.py` | PyTorch Inference API, Neo4j Bolt API, Nutrition Calc | Các API thực thi chức năng độc lập cho Agent gọi |
| **9** | **LLM** | `graph_rag_hybrid.py` | Hàm `_synthesize_answer()` | Prompt Engineering bác sĩ nội tiết, lập luận dựa trên bằng chứng ngữ cảnh RAG |
| **10** | **Rule** | `diabetes_rule_engine.py` | Class `DiabetesRuleEngine` | Hàng rào bảo vệ (Guardrails): Quy tắc 15-15 hạ đường huyết, chống chỉ định Metformin |
| **11** | **Reinforcement Learning** | `diabetes_rl_agent.py` | Class `DiabetesRLAgent`, `diabetes_q_table.npy` | Thuật toán Q-Learning (16 trạng thái $\times$ 5 hành động), hàm thưởng phạt an toàn y tế |

---
> 💡 **Mẹo khi thực hành:** Bạn có thể khởi động ngay giao diện Web App tích hợp đầy đủ các khối trên theo 2 cách:
> - **Web App Chăm sóc Đái tháo đường (FastAPI + 6 Tiện ích + Trợ lý Giọng nói):** `cd D:\PHAT-TRIEN-HE-THONG-THONG-MINH\baitaptieuluan && env\Scripts\python.exe run_webapp.py` *(mở `http://127.0.0.1:8000`)*
> - **Streamlit Thử nghiệm Học thuật:** `cd D:\PHAT-TRIEN-HE-THONG-THONG-MINH\baitaptieuluan && env\Scripts\streamlit.exe run deploy/app.py` *(mở `http://127.0.0.1:8501`)*
> - Xem cập nhật chi tiết mới nhất tại [TONG_HOP_6_AGENTS_CHUONG_6.md](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/docs/TONG_HOP_6_AGENTS_CHUONG_6.md) và [TONG_HOP_DU_LIEU_TOOLS_GRAPHRAG_RULE_VA_APP.md](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/docs/TONG_HOP_DU_LIEU_TOOLS_GRAPHRAG_RULE_VA_APP.md).
