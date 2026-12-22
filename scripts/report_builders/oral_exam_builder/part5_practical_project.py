# -*- coding: utf-8 -*-
"""
Part 5: Practical Applications and Diabetes Multi-Agent Project (Questions 39 - 51)
Phong cách: Giải thích rõ khái niệm/cơ chế trước khi đi vào số liệu thật -> văn nói 30s -> code & demo thật.
"""

QUESTIONS_PART5 = [
    # -------------------------------------------------------------
    # GROUP A: DEEP LEARNING APPLICATIONS (Q39 - Q42)
    # -------------------------------------------------------------
    {
        "id": 39,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (A. Deep Learning)",
        "question_en": "Explain your diabetes prediction application. What dataset did you use? What are the input features, target variable, Deep Learning architecture, and prediction output?",
        "question_vi": "Giải thích ứng dụng dự đoán bệnh tiểu đường của nhóm: bộ dữ liệu, đặc trưng đầu vào, biến mục tiêu, kiến trúc Deep Learning và đầu ra dự đoán.",
        "theory": {
            "points": [
                ("1. Bộ dữ liệu sử dụng (Nâng cấp từ Pima đơn lẻ lên 5 Cohort đa nguồn)",
                 "• **Phiên bản V1 (`train_diabetes_deep_models.py`):** Dùng tập chuẩn kinh điển Pima Indians (`768` hồ sơ, `8` chỉ số sinh hóa).\n"
                 "• **Phiên bản V2 hiện tại (`train_diabetes_moe_transformer.py`):** Hợp nhất **62.288 hồ sơ bệnh nhân** từ 5 tập dữ liệu quốc tế (`Pima 768` + `Early Symptoms 520` + `Iraqi Lab HbA1c 1.000` + `US EHR 35.000` + `CDC BRFSS 25.000`), tách riêng `49.830` ca train và `12.458` ca test theo nguyên tắc chống rò rỉ dữ liệu."),
                ("2. Đặc trưng đầu vào & Biến mục tiêu (Input Features & Target)",
                 "• **Đầu vào V2:** Gồm **14 chỉ số số** (Glucose, HbA1c, BMI, Huyết áp, Tuổi, Insulin, Độ dày da, Di truyền DPF, Số lần mang thai, Tăng huyết áp, Tim mạch, Mỡ máu, Vận động, Hút thuốc/Giới tính) + **14 bit mặt nạ thiếu dữ liệu (`missing mask`)** giúp mạng phân biệt 'chỉ số bình thường' với 'chưa đi xét nghiệm' + **48 chiều từ khóa triệu chứng/tiền sử**.\n"
                 "• **Biến mục tiêu (Target):** Nhãn nhị phân `Outcome` (`0`: Không mắc bệnh, `1`: Mắc ĐTĐ) kèm điểm biến chứng phụ trợ `severity (0–100)`."),
                ("3. Kiến trúc Deep Learning & Đầu ra dự đoán (MoE V2 + Deep MLP Fallback)",
                 "• **Kiến trúc chính V2 (`DiabetesMultimodalMoETransformer`, `413.110` tham số):** Kết hợp **FT-Transformer** (biến từng chỉ số thành token kèm Attention để tự tìm chỉ số quan trọng) với **Shared + Routed SwiGLU Sparse MoE** gồm **4 'Chuyên gia' con** (`Top-2`) và nhánh **SwiGLU Residual Fusion** -> lưu tại `diabetes_moe_transformer.pt`.\n"
                 "• **Mô hình nền V1 dự phòng (`DeepDiabetesMLP`):** Mạng PyTorch 4 tầng (`8 -> 64 -> 32 -> 16 -> 1`) dùng `BatchNorm + LeakyReLU + Dropout + Sigmoid` (`deep_diabetes_mlp.pt`).\n"
                 "• **Đầu ra dự đoán:** Trả ra Xác suất nguy cơ mắc ĐTĐ (`0% – 100%`), Điểm biến chứng (`0 – 100`), Tỷ lệ phân bổ 4 chuyên gia và Top các yếu tố góp phần gây bệnh (XAI).")
            ],
            "oral_cheat_sheet": "Ứng dụng dự đoán tiểu đường của nhóm nâng cấp từ DeepDiabetesMLP (Pima 768 ca) lên MoE Transformer V2 (413.110 tham số) huấn luyện trên 62.288 hồ sơ từ 5 nguồn. Đầu vào gồm 14 chỉ số lâm sàng, 14 bit đánh dấu thiếu xét nghiệm và 48 chiều văn bản triệu chứng; đầu ra trả về xác suất nguy cơ ĐTĐ (%), điểm biến chứng và giải thích các yếu tố tác động mạnh nhất."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_moe_transformer.py & train_diabetes_moe_transformer.py",
            "component": "DiabetesMultimodalMoETransformer (dòng 236–360) & DeepDiabetesMLP",
            "snippet": """# Kiến trúc V2 trong diabetes_moe_transformer.py (dòng 236-294):
class DiabetesMultimodalMoETransformer(nn.Module):
    # Input: x_num [B, 14], x_mask [B, 14], x_text [B, 48]
    # FT-Transformer Tokenizer + Text Tokens -> 3 khối Attention + Top-2 Sparse MoE (4 Experts)
    # Output: logits [B, 1], severity [B, 1], aux_loss, diag_info (router_gates & attention)""",
            "demo_guide": "Mở scripts/diabetes_moe_transformer.py dòng 125–295 chỉ lớp `SparseMoELayer` (4 Experts, top_k=2) và chỉ file trọng số thật `deploy/saved_models/diabetes_moe_transformer.pt`."
        }
    },
    {
        "id": 40,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (A. Deep Learning)",
        "question_en": "Explain how you developed and deployed your diabetes prediction application. Describe the interaction between the user interface, backend, trained model, and prediction service.",
        "question_vi": "Giải thích cách phát triển và triển khai ứng dụng dự đoán tiểu đường: sự tương tác giữa giao diện người dùng (UI), backend, mô hình đã huấn luyện và dịch vụ dự đoán.",
        "theory": {
            "points": [
                ("Hai giao diện Web triển khai thực tế dùng chung một lõi Backend/Agent",
                 "1. **Web App Chăm sóc Đái tháo đường (FastAPI cổng 8000):** Chạy qua `run_webapp.py` (`backend/main.py` + `frontend/`), thiết kế tối ưu cho người dùng hàng ngày gồm 3 Hồ sơ gia đình, Khám AI, 6 Tiện ích chăm sóc (Sổ tay đường huyết, Món Việt & Mâm cơm, Lịch uống thuốc 24h, Giả lập What-If, Thực đơn 7 ngày & Đi chợ, Lịch tái khám) và Trợ lý Giọng nói Tiếng Việt.\n"
                 "2. **Giao diện thử nghiệm Streamlit (cổng 8501):** (`deploy/app.py`, `deploy/diabetes_dashboard_tab.py`) hiển thị chi tiết chỉ số nghiên cứu, Cypher Neo4j sống và Tab Hỏi đáp GraphRAG."),
                ("Luồng tương tác 4 tầng từ lúc người dùng bấm nút đến khi hiện kết quả",
                 "• **Tầng 1 — Giao diện UI (`frontend/js/app.js` / Streamlit):** Thu thập thông số người bệnh (gõ tay hoặc nói tiếng Việt qua Web Speech API) rồi gửi gói JSON `ConsultRequest` qua HTTP `POST /api/consult`.\n"
                 "• **Tầng 2 — Backend tiền xử lý (`backend/main.py`):** Kiểm tra dữ liệu hợp lệ bằng Pydantic (`PatientPayload`), tự tính BMI nếu thiếu và gọi `extract_metrics_from_chat()` bắt các con số đường huyết/HbA1c bệnh nhân gõ trong câu chat.\n"
                 "• **Tầng 3 — Mô hình giữ sẵn trên RAM (`DiabetesMultiAgentCoordinator` singleton):** Ngay lúc bật server, trọng số MoE V2, bộ chuẩn hóa `diabetes_moe_bundle.pkl`, Safe Dueling DDQN và GraphRAG đã được nạp sẵn lên RAM để tránh trễ.\n"
                 "• **Tầng 4 — Dịch vụ dự đoán & Phản hồi đa phương tiện:** Coordinator trả về JSON chứa chẩn đoán + tư vấn + độ trễ (`total_latency_ms`), giao diện vẽ biểu đồ cảnh báo và có thể phát giọng đọc Tiếng Việt qua `POST /api/tts`.")
            ],
            "oral_cheat_sheet": "Nhóm phát triển song song Web App FastAPI cổng 8000 và Streamlit cổng 8501. Khi chạy, giao diện gửi dữ liệu bệnh nhân tới API /api/consult -> Backend kiểm tra Pydantic và bóc thêm chỉ số trong tin nhắn -> Coordinator đã nạp sẵn MoE V2, Safe RL và Neo4j trong RAM thực thi tức thì -> trả JSON chẩn đoán về vẽ cảnh báo và đọc TTS Tiếng Việt."
        },
        "code": {
            "file_path": "baitaptieuluan/backend/main.py, run_webapp.py & frontend/js/app.js",
            "component": "Endpoint POST /api/consult (dòng 271–322) & POST /api/tts (dòng 489–550)",
            "snippet": """# Giao tiếp UI <-> Backend <-> Model trong backend/main.py (dòng 271-322):
@app.post("/api/consult")
def run_consultation(req: ConsultRequest) -> Dict[str, Any]:
    p_dict = req.patient.model_dump()
    auto_extracted = extract_metrics_from_chat(req.query, only_self_report=True)
    result = coordinator.consult(p_dict, req.query)   # Dùng model giữ sẵn trên RAM
    result["total_latency_ms"] = round((time.time() - t0) * 1000.0, 1)
    return result""",
            "demo_guide": "Mở backend/main.py dòng 254–322 và chạy `python run_webapp.py` để bật trực tiếp Web App tại `http://127.0.0.1:8000`."
        }
    },
    {
        "id": 41,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (A. Deep Learning)",
        "question_en": "Compare your diabetes prediction application with your stock price prediction and house price prediction applications. Explain the differences in input data, prediction objectives, model outputs, and evaluation metrics.",
        "question_vi": "So sánh ứng dụng dự đoán tiểu đường với ứng dụng dự đoán giá cổ phiếu và dự đoán giá nhà: khác biệt về dữ liệu đầu vào, mục tiêu dự đoán, đầu ra mô hình và độ đo đánh giá.",
        "theory": {
            "points": [
                ("1. Ứng dụng Dự đoán Đái tháo đường (`diabetes_moe_transformer.py`)",
                 "• **Dữ liệu đầu vào:** Dữ liệu bảng tĩnh đa phương thức (14 chỉ số xét nghiệm/sinh hóa + 14 mặt nạ thiếu + 48D văn bản triệu chứng của từng bệnh nhân độc lập).\n"
                 "• **Mục tiêu:** **Phân loại nhị phân** (Bệnh nhân Có hay Không mắc ĐTĐ) kèm ước lượng điểm nguy cơ biến chứng.\n"
                 "• **Đầu ra:** Xác suất rủi ro `[0% – 100%]` qua Sigmoid + điểm biến chứng `0–100`.\n"
                 "• **Độ đo:** `ROC-AUC` (`0,9300`), `Accuracy` (`92,29%`), `Recall` (`53,51%`), `F1-Score` (`63,77%`)."),
                ("2. Ứng dụng Dự báo Chuỗi thời gian / Chứng khoán (`run_benchmarks.py` PyTorchTS & `multi_domain_service.py`)",
                 "• **Dữ liệu đầu vào:** Chuỗi dữ liệu phụ thuộc chặt chẽ thứ tự thời gian (cửa sổ `lookback` quá khứ nối tiếp nhau; kèm giá cổ phiếu VN30 `FPT.VN, HPG.VN, VCB.VN` lấy trực tiếp và ngữ liệu tài chính).\n"
                 "• **Mục tiêu:** **Hồi quy chuỗi thời gian** (dự báo mức giá/giá trị phiên kế tiếp).\n"
                 "• **Đầu ra:** Một con số thực liên tục không giới hạn biên (`nn.Linear(h_dim, 1)`).\n"
                 "• **Độ đo:** `MSE`, `RMSE`, `MAE` (đo khoảng cách sai lệch giữa giá dự báo và giá thật)."),
                ("3. Ứng dụng Định giá Nhà Việt Nam (`backend/multi_domain_service.py` `predict_housing()`)",
                 "• **Dữ liệu đầu vào:** Dữ liệu bảng phi thời gian (`30.223` căn nhà Việt Nam trong `housing_rf_bundle.pkl`) gồm Diện tích, Mặt tiền, Đường rộng, Số tầng, Phòng ngủ/tắm + One-hot Hướng nhà, Pháp lý, Nội thất.\n"
                 "• **Mục tiêu:** **Hồi quy dữ liệu bảng** (định giá bất động sản bằng `RandomForestRegressor`).\n"
                 "• **Đầu ra:** Mức giá thực tế theo **tỷ VNĐ** (kèm biên dao động `±10%` và đơn giá `triệu/m²`).\n"
                 "• **Độ đo:** `R²` (mức độ giải thích biến thiên giá), `MAE`, `RMSE`.")
            ],
            "oral_cheat_sheet": "3 bài toán khác nhau rõ rệt ở 4 điểm: (1) Dữ liệu: Tiểu đường là bảng chỉ số y tế tĩnh, Cổ phiếu là chuỗi thời gian tuần tự, Giá nhà là bảng đặc điểm nhà ở; (2) Mục tiêu: Tiểu đường là Phân loại, Cổ phiếu và Giá nhà là Hồi quy; (3) Đầu ra: Xác suất % vs Giá trị thực liên tục; (4) Độ đo: ROC-AUC/Recall vs MSE/MAE/R²."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_moe_transformer.py, run_benchmarks.py & backend/multi_domain_service.py",
            "component": "MoE V2 (Tiểu đường) vs PyTorchTS LSTM (Chuỗi thời gian) vs predict_housing() (Giá nhà)",
            "snippet": """# 1. Tiểu đường (MoE V2)        -> Phân loại: sigmoid -> ROC-AUC = 0.9305
# 2. Chuỗi thời gian (PyTorchTS)-> Hồi quy chuỗi: Linear -> eval_reg(MSE, MAE, RMSE)
# 3. Giá nhà VN (multi_domain_service.py, dòng 124-189, N=30.223):
pred_ty = max(0.5, float(model.predict(vec)[0]))
unit_trieu = (pred_ty * 1000.0) / max(area, 1.0)""",
            "demo_guide": "Mở backend/multi_domain_service.py dòng 38–189 (`housing_rf_bundle.pkl` & `_get_live_quotes`), scripts/run_benchmarks.py dòng 744–785 (`PyTorchTS`), và benchmark_results_moe_transformer.json."
        }
    },
    {
        "id": 42,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (A. Deep Learning)",
        "question_en": "Demonstrate how a new input sample is processed by one of your deployed Deep Learning applications. Trace the process from user input to prediction output.",
        "question_vi": "Chứng minh cách một mẫu đầu vào mới được xử lý bởi ứng dụng Deep Learning đã triển khai. Theo vết toàn bộ từ lúc nhập liệu tới khi ra kết quả dự đoán.",
        "theory": {
            "points": [
                ("Mẫu bệnh nhân thử nghiệm thực tế",
                 "Người dùng nhập chỉ số: `Glucose = 172 mg/dL, HbA1c = 8.2%, BMI = 29.5 kg/m², Huyết áp = 135 mmHg, Tuổi = 58, eGFR = 62` kèm câu hỏi: *'Đường huyết 172, HbA1c 8.2% có biến chứng gì không?'*."),
                ("Theo vết 6 chặng xử lý chi tiết từ UI tới kết quả cuối",
                 "• **Chặng 1 (Gửi dữ liệu qua API `/api/consult`):** Giao diện gom chỉ số và câu hỏi thành gói JSON gửi lên `backend/main.py`.\n"
                 "• **Chặng 2 (Tách số trong chat & Gắn mặt nạ thiếu dữ liệu):** `extract_metrics_from_chat()` rà lại câu chat để tự cập nhật chỉ số nếu người dùng gõ tay; sau đó `DiagnosticAgent._prepare_moe_inputs()` xếp các chỉ số vào đúng 14 ô chuẩn — ô nào có số thật gắn `mask = 1.0`, ô nào chưa xét nghiệm (như Insulin) gắn `mask = 0.0` rồi điền trung vị và chuẩn hóa `z-score` bằng `apply_masked_scaler()`.\n"
                 "• **Chặng 3 (Mã hóa văn bản triệu chứng/tiền sử):** `encode_clinical_text()` trích lọc từ khóa y khoa thành vector `48` chiều để ghép vào nhánh đa phương thức.\n"
                 "• **Chặng 4 (Chạy qua mạng MoE Transformer V2):** Dữ liệu truyền qua FT-Transformer Feature Tokenizer -> 3 tầng Attention & Noisy Top-2 Sparse MoE (kích hoạt 2/4 chuyên gia).\n"
                 "• **Chặng 5 (Tính xác suất & Điểm giải thích XAI):** Hàm `torch.sigmoid(logits)` trả nguy cơ mắc ĐTĐ (`~99–100%`), điểm biến chứng (`~81/100`), tỷ lệ 4 chuyên gia và Top chỉ số đóng góp lớn nhất (`HbA1c`, `Text Tiền sử`, `Glucose`).\n"
                 "• **Chặng 6 (Đưa lên Dashboard & Phản hồi Đa tác tử):** Kết quả chuyển cho `DiabetesRLAgent` (`ORCHESTRATE_HYBRID_RESPONSE`) rồi trả lên Web hiển thị thẻ cảnh báo đỏ + giải thích XAI + thực đơn.")
            ],
            "oral_cheat_sheet": "Trace 6 chặng xử lý một ca bệnh mới: UI gửi JSON lên `/api/consult` -> `extract_metrics_from_chat()` rà số trong chat -> `_prepare_moe_inputs()` xếp 14 chỉ số kèm mặt nạ thiếu `x_mask` và chuẩn hóa StandardScaler từ Train -> `encode_clinical_text()` tạo vector 48D -> Forward qua `DiabetesMultimodalMoETransformer` ra xác suất %, điểm biến chứng và giải thích Attention XAI -> trả kết quả lên Web."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py",
            "component": "DiagnosticAgent._prepare_moe_inputs() & DiagnosticAgent.run() (dòng 140–368)",
            "snippet": """# Theo vết bên trong DiagnosticAgent.run() (diabetes_multi_agent_system.py):
x_num, x_mask, x_txt, missing_ratio = self._prepare_moe_inputs(patient_data, user_query)
with torch.no_grad():
    logits, sev, _, diag = self.moe_model(x_num, x_mask, x_txt)
    prob = float(torch.sigmoid(logits).item())        # Xác suất mắc bệnh [0, 1]
    complication_score = float(sev.clamp(0.0, 100.0).item())""",
            "demo_guide": "Mở scripts/diabetes_multi_agent_system.py dòng 190–368 giải thích `_prepare_moe_inputs()`, rồi thao tác trực tiếp trên Web `localhost:8000` nhập `Glucose=172, HbA1c=8.2` bấm Tư vấn."
        }
    },

    # -------------------------------------------------------------
    # GROUP B: DIABETES MULTI-AGENT SYSTEM ARCHITECTURE (Q43 - Q51)
    # -------------------------------------------------------------
    {
        "id": 43,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (B. Multi-Agent)",
        "question_en": "Present the overall architecture of your Multi-Agent Development for Diabetes project. Explain the main components and their relationships. Why did you choose a Multi-Agent System instead of a single-agent architecture?",
        "question_vi": "Trình bày kiến trúc tổng thể dự án Hệ đa tác tử cho bệnh Đái tháo đường: các thành phần chính, mối quan hệ và lý do chọn Đa tác tử thay cho Đơn tác tử.",
        "theory": {
            "points": [
                ("Kiến trúc tổng thể 3 tầng của dự án Đái tháo đường",
                 "• **Tầng 1 — Giao diện Web & Giọng nói:** Web App FastAPI (`backend/main.py` + `frontend/` cổng `8000` gồm 3 Hồ sơ gia đình, 6 Tiện ích chăm sóc và Trợ lý Giọng nói Tiếng Việt) cùng giao diện học thuật Streamlit (`deploy/app.py` cổng `8501`).\n"
                 "• **Tầng 2 — Hệ 8 Tác tử cộng tác qua Bảng trạng thái Blackboard:** Gồm **6 Tác tử lâm sàng cốt lõi** (`TriageSafetyAgent`, `DiagnosticAgent`, `ClinicalKnowledgeAgent`, `LifestyleNutritionAgent`, `DiabetesRLAgent`, `DiabetesMultiAgentCoordinator`) và **2 Tác tử dinh dưỡng thực tiễn** (`NutritionLookupAgent`, `MenuCrawlerAgent`).\n"
                 "• **Tầng 3 — Nền tảng Mô hình & Tri thức:** MoE Transformer V2 + Safe Dueling DDQN (`deploy/saved_models/*.pt`), Hệ 7 luật `DiabetesRuleEngine`, Đồ thị tri thức Neo4j Aura (`310` nodes/`833` rels) + Hybrid GraphRAG (`233` chunks) và API mở Wikipedia/OpenFoodFacts."),
                ("4 lý do chọn Hệ Đa Tác Tử (MAS) thay vì một Agent đơn lẻ",
                 "1. **An toàn y tế là tối thượng:** Phải tách `TriageSafetyAgent` dùng luật cứng độc lập với mô hình Deep Learning để luôn bắt trúng 100% ca cấp cứu và chống chỉ định thuốc.\n"
                 "2. **Mỗi việc giao đúng công nghệ mạnh nhất:** Chẩn đoán bảng dùng FT-Transformer+MoE, điều phối dùng Safe DDQN, tra cứu quan hệ dùng Neo4j Cypher+BM25, tra món ăn dùng Wikipedia 2-pass.\n"
                 "3. **Tối ưu thời gian phản hồi:** `DiabetesRLAgent` biết bỏ qua truy vấn Neo4j (`skipped_by_rl`) ở những câu hỏi chỉ số đơn giản.\n"
                 "4. **Dễ bảo trì & mở rộng thêm tính năng mới:** Nhóm ghép thêm 2 tác tử dinh dưỡng live và giọng nói mà không ảnh hưởng lõi chẩn đoán lâm sàng.")
            ],
            "oral_cheat_sheet": "Dự án có kiến trúc 3 tầng: Tầng Giao diện (FastAPI cổng 8000 + Streamlit cổng 8501), Tầng 8 Tác tử cộng tác qua Blackboard (6 tác tử lâm sàng cốt lõi + 2 tác tử dinh dưỡng live), và Tầng Nền tảng (MoE V2, 7 Luật ADA, Safe DDQN, Neo4j Hybrid GraphRAG). Nhóm chọn Đa tác tử thay Đơn tác tử để tách lớp bảo vệ an toàn tuyệt đối, chuyên môn hóa thuật toán và tiết kiệm thời gian gọi công cụ."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py & figures/arch_6_agents_minh_hoa.png",
            "component": "DiabetesMultiAgentCoordinator & 8 lớp Agent trong hệ thống",
            "snippet": """# 6 Tác tử lâm sàng cốt lõi + 2 Tác tử dinh dưỡng mở rộng:
# TriageSafetyAgent (L61) | DiagnosticAgent (L140) | ClinicalKnowledgeAgent (L370)
# LifestyleNutritionAgent (L572) | DiabetesRLAgent (diabetes_rl_agent.py)
# DiabetesMultiAgentCoordinator (L2027) | NutritionLookupAgent (L756) | MenuCrawlerAgent (L1262)""",
            "demo_guide": "Mở hình `figures/tong_quan_toan_bo_du_an.png` và `figures/arch_6_agents_minh_hoa.png` để thuyết minh sơ đồ kiến trúc, sau đó cuộn qua các class trong `diabetes_multi_agent_system.py`."
        }
    },
    {
        "id": 44,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (B. Multi-Agent)",
        "question_en": "Identify the agents in your diabetes Multi-Agent System. For each agent, explain its responsibility, input, output, and interaction with other agents.",
        "question_vi": "Xác định các tác tử trong Hệ đa tác tử bệnh tiểu đường: trách nhiệm, đầu vào, đầu ra và tương tác của từng tác tử.",
        "theory": {
            "points": [
                ("6 Tác tử lâm sàng cốt lõi (Core Clinical Agents)",
                 "• **1. TriageSafetyAgent (Gác cổng an toàn, L61):** *Trách nhiệm:* Kiểm 7 luật cấp cứu & chống chỉ định. *Vào:* Glucose, thuốc, eGFR, triệu chứng. *Ra:* Cờ cấp cứu `is_emergency` & cảnh báo đỏ. *Tương tác:* Buộc `DiabetesRLAgent` kích hoạt khóa khẩn cấp.\n"
                 "• **2. DiagnosticAgent (Chẩn đoán Học sâu, L140):** *Trách nhiệm:* Chạy MoE Transformer V2 / Deep MLP. *Vào:* 14 chỉ số + text. *Ra:* Xác suất bệnh, điểm biến chứng, 4 router gates, Top Attention, tỷ lệ thiếu. *Tương tác:* Ghi đặc trưng bệnh lên Blackboard.\n"
                 "• **3. DiabetesRLAgent (`diabetes_rl_agent.py`):** *Trách nhiệm:* Chọn chiến lược điều phối (6 chọn 1) & phác đồ điều trị (5 chọn 1) bằng Safe Dueling DDQN + học thêm từ nút 👍/👎. *Vào:* State 17D/8D + Safety Mask.\n"
                 "• **4. ClinicalKnowledgeAgent (Tra cứu Y văn, L370):** *Trách nhiệm:* Kéo dẫn chứng từ Neo4j Aura (`310` nodes/`833` rels) & HybridRAG (`233` chunks CDC). *Vào:* Câu hỏi + ngữ cảnh. *Ra:* Bộ ba đồ thị & trích đoạn PDF. *Tương tác:* Chạy khi RL bật.\n"
                 "• **5. LifestyleNutritionAgent (Dinh dưỡng lâm sàng, L572):** *Trách nhiệm:* Tính BMI châu Á, BMR/TDEE, khẩu phần Low-GI & lịch vận động 150 phút/tuần.\n"
                 "• **6. DiabetesMultiAgentCoordinator (Nhạc trưởng, L2027):** *Trách nhiệm:* Điều khiển luồng `consult()`, ghép tư vấn theo ngữ cảnh và tiếp nhận phản hồi."),
                ("2 Tác tử dinh dưỡng thực tiễn mở rộng trên Web App",
                 "• **7. NutritionLookupAgent (L756):** Tra cứu & so sánh món ăn live 3 tầng (14 món chuẩn -> Wikipedia VI + OpenFoodFacts **không dùng cache JSON** -> phân rã nguyên liệu 2-Pass có dấu & hạ đồ chiên rán xuống Vàng).\n"
                 "• **8. MenuCrawlerAgent (L1262):** Cào món Low-GI lập thực đơn 7 ngày lọc theo bệnh nền (giảm muối khi tăng huyết áp, lọc eGFR < 60, kiêng dị ứng) và xuất Danh sách đi chợ.")
            ],
            "oral_cheat_sheet": "Hệ gồm 8 tác tử: 6 tác tử lâm sàng (TriageSafety chặn cấp cứu, Diagnostic chạy MoE V2, DiabetesRLAgent quyết định chiến lược & phác đồ, ClinicalKnowledge kéo Neo4j+RAG, LifestyleNutrition tính BMR/TDEE, Coordinator tổng hợp consult()) cộng 2 tác tử dinh dưỡng live cho Web App là NutritionLookupAgent không cache và MenuCrawlerAgent lập thực đơn 7 ngày."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py & diabetes_rl_agent.py",
            "component": "Toàn bộ 8 Class Agent độc lập",
            "snippet": """class TriageSafetyAgent: ...          # L61  - 7 luật cấp cứu & chống chỉ định
class DiagnosticAgent: ...            # L140 - MoE V2 + Deep MLP fallback
class ClinicalKnowledgeAgent: ...     # L370 - Neo4j Aura + Hybrid RAG 233 chunks
class LifestyleNutritionAgent: ...    # L572 - BMI, BMR/TDEE & thực đơn Low-GI
class NutritionLookupAgent: ...       # L756 - Tra cứu live không cache JSON
class MenuCrawlerAgent: ...           # L1262- Thực đơn 7 ngày & danh sách đi chợ
class DiabetesMultiAgentCoordinator: ... # L2027- Nhạc trưởng Blackboard""",
            "demo_guide": "Mở scripts/diabetes_multi_agent_system.py (bấm Ctrl+K Ctrl+0 thu gọn hàm trong VS Code) để chỉ ngay cho giảng viên đủ 7 class tại file này + `DiabetesRLAgent` ở `scripts/diabetes_rl_agent.py`."
        }
    },
    {
        "id": 45,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (B. Multi-Agent)",
        "question_en": "Explain how your Deep Learning diabetes prediction model is integrated into the Multi-Agent System. Which agent invokes the prediction model? How is the prediction result communicated to other agents?",
        "question_vi": "Giải thích cách mô hình Deep Learning dự đoán tiểu đường tích hợp vào Hệ đa tác tử: tác tử nào gọi mô hình và kết quả được truyền cho các tác tử khác thế nào?",
        "theory": {
            "points": [
                ("Tác tử phụ trách & Cách đóng gói mô hình (`DiagnosticAgent`)",
                 "Chỉ có duy nhất **`DiagnosticAgent`** (`diabetes_multi_agent_system.py` dòng 140) nắm giữ và thực thi mô hình PyTorch. Trong hàm khởi tạo `__init__()`, nó nạp `diabetes_moe_transformer.pt` kèm bộ chuẩn hóa `diabetes_moe_bundle.pkl` (cờ `self.use_moe = True`) và giữ sẵn `DeepDiabetesMLP` (`deep_diabetes_mlp.pt`) để dự phòng. Các tác tử khác không cần biết chi tiết kiến trúc bên trong."),
                ("Cách truyền đạt kết quả sang các tác tử khác qua Bảng trạng thái Blackboard",
                 "Khi `Coordinator.consult()` gọi `diag_res = self.diagnostic_agent.run(patient_data, user_query)`, kết quả trả về dưới dạng dictionary chuẩn gồm: `risk_probability` (xác suất bệnh), `complication_score` (điểm biến chứng), `router_gates` (tỷ trọng 4 chuyên gia) và `missing_labs_ratio` (tỷ lệ chỉ số bị thiếu).\n"
                 "Ngay sau đó:\n"
                 "  1. `DiabetesRLAgent.select_orchestrator_action()` nhận trực tiếp các giá trị này ghép thành vector 17D -> nếu thiếu xét nghiệm nhiều sẽ tự động chọn `ASK_MISSING_BIOMARKERS`.\n"
                 "  2. `LifestyleNutritionAgent` & `Coordinator` đọc mức độ rủi ro để tùy biến cường độ khuyên kiêng đường và hiển thị bảng giải thích Top Attention XAI.")
            ],
            "oral_cheat_sheet": "Chỉ duy nhất DiagnosticAgent bọc và chạy mô hình MoE V2 (cùng fallback Deep MLP). Sau khi tính ra xác suất bệnh, điểm biến chứng, trọng số 4 chuyên gia và tỷ lệ thiếu xét nghiệm, kết quả được trả về dạng dictionary lên Blackboard để DiabetesRLAgent đưa vào trạng thái 17D quyết định bước đi tiếp theo."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py",
            "component": "DiagnosticAgent.run() (L290–368) -> rl_agent.select_orchestrator_action() (L2096)",
            "snippet": """# Đường truyền dữ liệu từ DiagnosticAgent sang RL & Coordinator trong consult():
diag_res = self.diagnostic_agent.run(patient_data, user_query=user_query)
rl_decision = self.rl_agent.select_orchestrator_action(
    is_emergency=triage_res["is_emergency"],
    moe_prob=diag_res["risk_probability"],
    complication_score=diag_res.get("complication_score", 0.0),
    router_gates=diag_res.get("router_gates"),
    missing_labs_ratio=diag_res.get("missing_labs_ratio", 0.0), ...
)""",
            "demo_guide": "Mở scripts/diabetes_multi_agent_system.py dòng 2075–2125 chỉ chính xác đoạn `diag_res` được truyền sang `rl_decision`."
        }
    },
    {
        "id": 46,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (B. Multi-Agent)",
        "question_en": "Explain how the Knowledge Graph and Neo4j are used in your diabetes project. What entities and relationships have you implemented? Demonstrate an example of a Cypher query used by your system.",
        "question_vi": "Giải thích cách Knowledge Graph và Neo4j được dùng trong dự án: những thực thể, quan hệ đã triển khai và minh họa một truy vấn Cypher thật của hệ thống.",
        "theory": {
            "points": [
                ("Vai trò & Quy mô Neo4j Aura Cloud trong dự án",
                 "Nhóm dùng **Neo4j Aura Cloud** (`neo4j+s://08029be7.databases.neo4j.io`, database `08029be7`) làm kho tri thức y khoa xác thực, được `build_diabetes_kg_from_csv_pdf.py` xây dựng từ **7 bộ CSV (~711.000 hồ sơ)** và **5 tài liệu PDF CDC (84 trang)** + chuẩn ADA 2024. Payload V2 (`kg_v2_payload.json`) chứa **310 nodes** và **833 relationships**."),
                ("Các Thực thể và Mối quan hệ đã cài đặt",
                 "• **Nhãn Nút:** `:MedicalKnowledgeEntity`, `:Disease`, `:Medication` (Metformin, SGLT2i, Insulin...), `:Symptom` (4 nhiều), `:Biomarker` (HbA1c, Glucose, BMI, Cr/eGFR, TG), `:Comorbidity` (Tăng huyết áp, Tim mạch, Mỡ máu, Đột quỵ), `:Complication`, `:LifestyleFactor`, `:DatasetSource`, `:DocumentChunk`.\n"
                 "• **Quan hệ:** `CHONG_CHI_DINH_VOI`, `CHONG_CHI_DINH_TUYET_DOI`, `XU_TRI_THEO_QUYTAC`, `DUOC_CHI_DINH_KHI`, `DONG_MAC_VA_TANG_NGUY_CO`, `CO_CHI_SO_XET_NGHIEM`, `CO_TRIEU_CHUNG`, `GIAM_NGUY_CO_BENH`, `NGUY_CO_BIEN_CHUNG_MAN`, `MINED_FROM_CSV`, `MENTIONS`, `HAS_CHUNK`."),
                ("Câu truy vấn Cypher thật đang chạy trong `Neo4jKGEngine.get_entity_subgraph`",
                 "MATCH (src)-[rel]-(dst)\n"
                 "WHERE (src.id = $entity_id OR toLower(src.name) CONTAINS toLower($entity_id))\n"
                 "  AND NOT src:Patient AND NOT dst:Patient\n"
                 "RETURN DISTINCT src.id AS head, type(rel) AS relation, rel.risk_ratio AS risk_ratio,\n"
                 "       rel.cohort_n AS cohort_n, dst.id AS tail, dst.name AS tail_name\n"
                 "LIMIT 18;")
            ],
            "oral_cheat_sheet": "Neo4j Aura (08029be7) lưu 310 nodes và 833 quan hệ tổng hợp từ 7 CSV (~711k ca) và 5 PDF CDC (84 trang). Hệ thống cài đủ các nhãn Disease, Medication, Symptom, Biomarker, Comorbidity, Complication, DocumentChunk cùng 12 loại quan hệ y khoa và dùng Cypher `get_entity_subgraph()` ưu tiên lấy quan hệ lâm sàng trước thống kê CSV/PDF."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/neo4j_kg_engine.py & datasets/knowledge_graph/kg_v2_payload.json",
            "component": "Neo4jKGEngine.get_entity_subgraph() (dòng 59–89) & /api/neo4j/summary",
            "snippet": """# Câu Cypher ưu tiên tri thức lâm sàng -> CSV mining -> CDC PDF (neo4j_kg_engine.py, L61-87):
MATCH (src)-[rel]-(dst)
WHERE (src.id = $entity_id OR toLower(src.name) CONTAINS toLower($entity_id))
  AND NOT src:Patient AND NOT dst:Patient
WITH src, rel, dst, CASE
  WHEN type(rel) IN ['CHONG_CHI_DINH_VOI','DUOC_CHI_DINH_KHI','DONG_MAC_VA_TANG_NGUY_CO', ...] THEN 0
  WHEN type(rel) IN ['MINED_FROM_CSV'] THEN 1 ELSE 2 END AS priority
ORDER BY priority ASC RETURN DISTINCT src.id AS head, type(rel) AS relation, dst.name AS tail_name LIMIT 18""",
            "demo_guide": "Mở scripts/neo4j_kg_engine.py dòng 59–89 chỉ câu Cypher thật, sau đó gọi `/api/neo4j/summary` hoặc chạy query trực tiếp trên Tab Cypher Streamlit."
        }
    },
    {
        "id": 47,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (B. Multi-Agent)",
        "question_en": "Explain how RAG is integrated into your diabetes assistant. How does the system retrieve relevant information and generate a response based on its knowledge base? How do you reduce unsupported or hallucinated answers?",
        "question_vi": "Giải thích cách tích hợp RAG vào trợ lý tiểu đường: cơ chế truy xuất thông tin, sinh phản hồi trên cơ sở tri thức và các biện pháp giảm thiểu ảo giác (hallucination).",
        "theory": {
            "points": [
                ("1. Tích hợp Hybrid GraphRAG vào Trợ lý Đái tháo đường",
                 "`GraphRAGSystem` (`scripts/graph_rag_hybrid.py`) và `ClinicalKnowledgeAgent` (`diabetes_multi_agent_system.py` L370) chạy trên kho `diabetes_corpus_v2.json` (**233 đoạn văn bản CDC PDF + ADA 2024**) kết hợp **Neo4j Aura Cloud**."),
                ("2. Cách truy xuất & sinh câu trả lời trên cơ sở tri thức",
                 "• **Tìm văn bản lai (RRF):** `HybridRAGRetriever` chạy song song **Okapi BM25** (bắt chuẩn tên thuốc/xét nghiệm) và **Dense N-gram Cosine** (tìm gần ý nghĩa), gộp hạng theo RRF (`1/(60+rank)`) và tự dịch từ khóa Việt->Anh để lôi được tài liệu gốc CDC PDF.\n"
                 "• **Tìm đồ thị Neo4j:** Bóc thực thể theo alias map song ngữ và kéo tối đa 15 bộ ba (có fallback cục bộ `diabetes_triplets.json`).\n"
                 "• **Sinh câu trả lời có cấu trúc:** `_synthesize_answer()` & `Coordinator` xuất kết luận kèm bằng chứng thống kê `risk_ratio`/`cohort_n` và mục trích dẫn tên file PDF + số trang."),
                ("3. Bốn lớp chặn đứng 'Ảo giác' (Hallucination) và thông tin sai lệch",
                 "1. **Đối chiếu chéo Graph + Text:** Độ trung thực `Faithfulness` đạt **0,9375** (cao hơn hẳn `0,7720` của Vector thuần túy trong `benchmark_results_kgrag.json`).\n"
                 "2. **Sinh phản hồi bám chặt bằng chứng & đính kèm trích dẫn:** Không tự bịa ngưỡng xét nghiệm nằm ngoài kho 233 chunks & 42 bộ ba chuẩn.\n"
                 "3. **Chốt chặn 7 luật an toàn `DiabetesRuleEngine` & Action Masking (`-1e9`):** Phủ quyết cứng các lời khuyên gây hại (như kê Metformin khi `eGFR < 30`).\n"
                 "4. **Chống nhầm lẫn trong tra cứu món ăn live:** `NutritionLookupAgent` tách 2 Pass khớp có dấu (`'miền'` không nhầm `'miến'`), bỏ hẳn Cache JSON sai cũ và áp guardrail hạ đồ chiên rán xuống Vàng.")
            ],
            "oral_cheat_sheet": "RAG trong dự án kết hợp Okapi BM25 + Dense Cosine RRF trên 233 chunks CDC/ADA với đồ thị Neo4j Aura, giúp Faithfulness đạt 0,9375. Nhóm chống ảo giác bằng 4 lớp: đối chiếu chéo đồ thị Neo4j, bắt buộc trích dẫn tên file/trang tài liệu thật, bọc 7 luật cứng DiabetesRuleEngine + Action Masking -1e9, và khớp có dấu 2-Pass khi tra món ăn."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/rag_engine.py & graph_rag_hybrid.py",
            "component": "HybridRAGRetriever.search() & GraphRAGSystem._synthesize_answer() (L269–469)",
            "snippet": """# Ghép bằng chứng Neo4j KG + CDC PDF vào câu trả lời (graph_rag_hybrid.py, L443-455):
kg_evidence = [f"`{t['head_name']}` ─[{t['relation']}]→ `{t['tail_name']}`: {t['description']}"
               for t in triplets if t.get("cohort_n") or t.get("relation") in ("CHONG_CHI_DINH_VOI", ...)]
pdf_docs = [d for d in docs if d.get("category") == "CDC_PDF_Guideline"]
if pdf_docs:
    ans_deepdive.append(f"Trích dẫn CDC ({pdf_docs[0]['source']} - Trang {pdf_docs[0].get('page')}): ...")""",
            "demo_guide": "Mở scripts/graph_rag_hybrid.py dòng 176–267 & 442–468 chỉ cách trích dẫn Neo4j & CDC PDF, và mở benchmark_results_kgrag.json đối chiếu `Faithfulness = 0.9375`."
        }
    },
    {
        "id": 48,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (B. Multi-Agent)",
        "question_en": "Describe the complete execution flow of your Multi-Agent System when a user asks a question about diabetes. Explain the roles of the coordinator agent, prediction agent, knowledge retrieval agent, and response agent, if these components are present in your implementation.",
        "question_vi": "Mô tả luồng thực thi hoàn chỉnh của Hệ đa tác tử khi người dùng đặt câu hỏi về bệnh tiểu đường, nêu rõ vai trò tác tử điều phối, dự đoán, truy xuất tri thức và tổng hợp phản hồi.",
        "theory": {
            "points": [
                ("Luồng thực thi 7 bước trong hàm điều phối `consult()` (`L2041–2150`)",
                 "• **Bước 1 — Tiếp nhận & Bóc chỉ số (`DiabetesMultiAgentCoordinator`):** Nhận `patient_data` và `user_query`, dùng `extract_metrics_from_chat()` lấy các con số đường huyết/HbA1c nếu bệnh nhân gõ trực tiếp vào ô chat.\n"
                 "• **Bước 2 — Kiểm tra an toàn khẩn cấp (`TriageSafetyAgent`):** Quét ngay 7 luật lâm sàng: phát hiện hạ đường huyết `< 54 / < 70`, nguy cơ DKA `>= 250`, HHS `>= 600` hoặc chống chỉ định Metformin khi `eGFR < 30`.\n"
                 "• **Bước 3 — Suy luận Học sâu (`DiagnosticAgent`):** Chạy `MoE Transformer V2` trên 14 chỉ số + `missing mask` + 48D văn bản để xuất xác suất mắc bệnh, điểm biến chứng và tỷ lệ thiếu xét nghiệm.\n"
                 "• **Bước 4 — Điều phối chiến lược & Chọn phác đồ (`DiabetesRLAgent`):** Gom dữ kiện thành trạng thái 17D + Safety Mask để chọn 1 trong 6 hành động (`rl_action_name`) và chọn phác đồ tham khảo (trạng thái 8D).\n"
                 "• **Bước 5 — Truy xuất tri thức có điều kiện (`ClinicalKnowledgeAgent`):** Nếu `rl_action_name` là `QUERY_NEO4J_GRAPHRAG` hoặc `ORCHESTRATE_HYBRID_RESPONSE`, tác tử mới gọi Neo4j + HybridRAG `233` chunks (còn ca cấp cứu/đơn giản đánh dấu `skipped_by_rl = True` để phản hồi nhanh).\n"
                 "• **Bước 6 — Tính toán dinh dưỡng (`LifestyleNutritionAgent`):** Tính BMI chuẩn châu Á, BMR/TDEE cá nhân và thực đơn Low-GI.\n"
                 "• **Bước 7 — Tổng hợp phản hồi (`Coordinator`):** Đóng vai *Response Agent* rẽ nhánh định dạng câu trả lời tiếng Việt hoàn chỉnh (nếu thiếu chỉ số sẽ nhắc bổ sung HbA1c/eGFR) trả về UI.")
            ],
            "oral_cheat_sheet": "Luồng chạy thực tế nằm trong hàm `consult()` gồm 7 bước trên bảng trạng thái chung Blackboard: Coordinator nhận câu hỏi & tách số -> TriageSafety kiểm tra cấp cứu/thuốc -> Diagnostic chạy MoE V2 -> DiabetesRLAgent chọn chiến lược 17D và phác đồ 8D -> bật có điều kiện ClinicalKnowledge kéo Neo4j+RAG -> LifestyleNutrition tính BMR/TDEE -> Coordinator tổng hợp câu trả lời cuối."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py",
            "component": "DiabetesMultiAgentCoordinator.consult() (dòng 2041–2150+)",
            "snippet": """# Toàn bộ luồng thực thi trong consult() (diabetes_multi_agent_system.py, L2075-2149):
triage_res   = self.triage_agent.run(glucose=glucose, medication=medication, egfr=egfr, symptoms=symptoms)
diag_res     = self.diagnostic_agent.run(patient_data, user_query=user_query)
rl_decision  = self.rl_agent.select_orchestrator_action(is_emergency=triage_res["is_emergency"],
    moe_prob=diag_res["risk_probability"], router_gates=diag_res.get("router_gates"), ...)
treatment_rl = self.rl_agent.recommend_treatment_policy(glucose=glucose, hba1c=hba1c, egfr=egfr, ...)
if rl_action_name in ("QUERY_NEO4J_GRAPHRAG", "ORCHESTRATE_HYBRID_RESPONSE"):
    knowledge_res = self.knowledge_agent.run(user_query, patient_data=patient_data)
nutrition_res = self.nutrition_agent.run(patient_data)""",
            "demo_guide": "Mở scripts/diabetes_multi_agent_system.py dòng 2075–2180 để chỉ từng dòng code chạy nối tiếp khớp 100% với 7 bước vừa trình bày."
        }
    },
    {
        "id": 49,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (B. Multi-Agent)",
        "question_en": "Demonstrate your completed Multi-Agent System on your laptop. Choose one realistic user scenario and explain the processing steps, agent interactions, retrieved knowledge, and final response.",
        "question_vi": "Demo Hệ đa tác tử hoàn chỉnh trên máy tính: chọn một kịch bản người dùng thực tế và giải thích các bước xử lý, tương tác tác tử, tri thức truy xuất và câu trả lời cuối cùng.",
        "theory": {
            "points": [
                ("Kịch bản Demo 1 — Phòng khám Bác sĩ Ảo Đa tác tử (`http://127.0.0.1:8000`)",
                 "• **Thao tác:** Bật `python run_webapp.py`, mở trình duyệt `http://127.0.0.1:8000`, chọn hồ sơ **Bố** (`Glucose = 172 mg/dL, HbA1c = 8.2%, eGFR = 25 mL/phút`) rồi gõ hoặc bấm micro nói: *'Đường huyết 172, thận yếu eGFR 25 có uống được Metformin không?'*.\n"
                 "• **Diễn biến xử lý & Tương tác giữa các Agent:**\n"
                 "  1. `TriageSafetyAgent` kích hoạt `RULE_05_METFORMIN_CONTRAINDICATION` (`eGFR = 25 < 30` -> nguy cơ nhiễm toan acid lactic).\n"
                 "  2. `DiagnosticAgent` chạy MoE V2 xuất xác suất nguy cơ cao, điểm biến chứng và Top Attention (`HbA1c`, `Text Tiền sử`).\n"
                 "  3. `DiabetesRLAgent` khóa cứng `METFORMIN_MONOTHERAPY` (`MASKED_UNSAFE`) trên Treatment mask, chọn `ORCHESTRATE_HYBRID_RESPONSE`.\n"
                 "  4. `ClinicalKnowledgeAgent` kéo từ Neo4j bộ ba `[Metformin] -[CHONG_CHI_DINH_VOI]-> [Suy thận eGFR<30]` + trích dẫn CDC PDF.\n"
                 "  5. `LifestyleNutritionAgent` tính thực đơn & lượng calo phù hợp -> Coordinator hiển thị câu trả lời cảnh báo không dùng Metformin + nút 👍/👎 cập nhật RL + nút phát giọng đọc Tiếng Việt."),
                ("Kịch bản Demo 2 — Trình diễn nhanh 2 Tác tử Dinh dưỡng Live & Giọng nói",
                 "• Mở tiện ích **Món Việt & Mâm cơm**: gõ `'gà rán'` bấm Tìm -> `NutritionLookupAgent` gọi Wikipedia live không cache JSON (không nhầm sang `'miến'`), trả `380 kcal, 12g Carb, GI 28` và guardrail hạ xuống `Vàng - Trung bình`.\n"
                 "• Mở tiện ích **Thực đơn & Đi chợ**: sinh Thực đơn 7 ngày (`MenuCrawlerAgent`) rồi bấm **Nghe đọc Thực đơn** -> `splitSpeechChunks()` cắt đoạn `<= 175` ký tự gọi nối tiếp `POST /api/tts` (`11/11` chunks MP3) đọc trơn tru trọn vẹn Thứ 2 tới Chủ nhật.")
            ],
            "oral_cheat_sheet": "Bật python run_webapp.py mở localhost:8000: Demo 1 thử ca Glucose 172, eGFR 25 hỏi Metformin để cho thấy Triage + RL Mask khóa Metformin, MoE V2 báo nguy cơ & XAI, Neo4j/CDC trả dẫn chứng. Demo 2 thử tra 'gà rán' live không cache ra Vàng Trung bình 380 kcal và bấm nghe TTS đọc trọn vẹn Thực đơn 7 ngày."
        },
        "code": {
            "file_path": "baitaptieuluan/run_webapp.py, backend/main.py & frontend/js/app.js",
            "component": "Web App FastAPI cổng 8000 (6 Tiện ích + Voice TTS chunked) & Streamlit cổng 8501",
            "snippet": """# Lệnh bật Demo trực tiếp ngay trên laptop:
# 1) Web App chính FastAPI (Khám AI + 6 Tiện ích + Giọng nói Tiếng Việt):
#    env\\Scripts\\python.exe run_webapp.py    -> http://127.0.0.1:8000
# 2) Streamlit Dashboard học thuật (2 Tabs + Live Cypher):
#    env\\Scripts\\streamlit run deploy/app.py  -> http://localhost:8501""",
            "demo_guide": "Bật sẵn trình duyệt `http://127.0.0.1:8000` trước khi vào bàn thi để trình diễn mượt mà cả Phòng khám AI, bấm nút 👍/👎 RL và 6 Tiện ích chăm sóc hàng ngày."
        }
    },
    {
        "id": 50,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (B. Multi-Agent)",
        "question_en": "How do you evaluate your Multi-Agent System? Discuss the evaluation of the Deep Learning model, knowledge retrieval quality, response accuracy, agent coordination, response time, and overall system reliability.",
        "question_vi": "Nhóm đánh giá Hệ đa tác tử như thế nào: mô hình Deep Learning, chất lượng truy xuất tri thức, độ chính xác phản hồi, điều phối tác tử, thời gian phản hồi và độ tin cậy tổng thể?",
        "theory": {
            "points": [
                ("1. Đánh giá mô hình Deep Learning (`benchmark_results_moe_transformer.json` & `benchmark_results_diabetes.json`)",
                 "• **MoE Transformer V2 (`413.110` tham số, `12.458` ca kiểm thử đa nguồn):** **Accuracy = 92,29%**, **Precision = 78,90%**, **Recall = 53,51%**, **F1 = 63,77%**, **ROC-AUC = 0,9300** (trong đó Early Symptoms `0,9996`, Iraqi Lab `0,9979`, US EHR `0,9735`, CDC BRFSS `0,8104`, Pima `0,8065`).\n"
                 "• **Baseline V1 Pima 768 ca:** PyTorch `DeepDiabetesMLP` đạt **ROC-AUC = 0,9133**, Accuracy `85,06%`, F1 `77,23%`."),
                ("2. Đánh giá chất lượng truy xuất tri thức (`benchmark_results_kgrag.json`)",
                 "• **Hybrid GraphRAG** đạt **Recall = 0,7508**, **Hit Rate = 0,7500**, **MRR = 0,7500** và **Faithfulness (Độ trung thực) = 0,9375** — vượt xa Vector thuần (`Recall 0,1479`, `Faithfulness 0,7720`) và KG thuần (`Recall 0,6833`, `Faithfulness 0,9150`)."),
                ("3. Đánh giá Điều phối tác tử & Phác đồ an toàn (`benchmark_results_safe_rl.json`)",
                 "• **Orchestrator (500 tập):** `Safe Dueling DDQN` đạt Mean Reward **16,070**, tự động hỏi xét nghiệm thiếu **33,0%**, và **0,0% vi phạm an toàn** (so với **45,2%** vi phạm của Tabular Q-Learning cũ).\n"
                 "• **Treatment Policy (400 bệnh nhân x 6 lần khám):** Đạt **61,75%** kiểm soát HbA1c mục tiêu (so với `50,5%` luật tĩnh), hạ trung bình `2,981%` HbA1c và **0,0% vi phạm chống chỉ định**."),
                ("4. Thời gian phản hồi, kiểm thử Web/Giọng nói & Độ tin cậy tổng thể",
                 "• **Độ trễ:** Truy xuất Hybrid GraphRAG trung bình **85,92 ms**, suy luận MoE + Safe RL chỉ mất vài ms (`3,29 ms/ca` cho MoE V2 trên CPU).\n"
                 "• **Kiểm thử End-to-End Web App:** `node --check` exit `0`; **42/42** bài test lệnh thoại tiếng Việt đạt; `POST /api/tts` phát đủ **11/11 chunks** Thực đơn 7 ngày (`1.559` ký tự); `NutritionLookupAgent` live không cache trả đúng `Gà rán` (`380 kcal, 12g Carb, GI 28, Vàng Trung bình`), `Gà luộc` (`Xanh`).\n"
                 "• **Độ tin cậy:** Tự fallback mượt sang `diabetes_triplets.json` cục bộ khi Neo4j Aura ngoại tuyến.")
            ],
            "oral_cheat_sheet": "Đánh giá toàn hệ thống qua 4 bộ số đo thực nghiệm: (1) Deep Learning MoE V2 đạt Accuracy 92,29%, F1 63,77% và ROC-AUC 0,9300 trên 12.458 ca; (2) Hybrid GraphRAG đạt Faithfulness 0,9375 và Recall 0,7508 trong 85,92 ms; (3) Safe Dueling DDQN đạt 0,0% vi phạm an toàn và 61,75% kiểm soát HbA1c mục tiêu; (4) Web App vượt qua 42/42 bài test giọng nói và 11/11 chunks TTS."
        },
        "code": {
            "file_path": "baitaptieuluan/benchmark_results_{moe_transformer,safe_rl,kgrag,diabetes}.json",
            "component": "4 tệp JSON đo lường định lượng gốc + endpoint /api/benchmarks",
            "snippet": """// Tóm tắt 4 file kết quả thật trong thư mục baitaptieuluan/:
// - benchmark_results_moe_transformer.json -> Accuracy 0.9229, F1 0.6377, ROC_AUC 0.9300 (12,458 test)
// - benchmark_results_safe_rl.json         -> safety_violation_pct: 0.0% (500 eps & 400 pts)
// - benchmark_results_kgrag.json           -> faithfulness: 0.9375, recall: 0.7508 (85.92 ms)
// - benchmark_results_diabetes.json        -> Deep MLP Pima ROC_AUC: 0.9133""",
            "demo_guide": "Mở trực tiếp 4 file JSON trên hoặc gọi `http://127.0.0.1:8000/api/benchmarks` (backend/main.py dòng 389) để giảng viên kiểm chứng số liệu thật."
        }
    },
    {
        "id": 51,
        "category": "5. Practical Applications and Diabetes Multi-Agent Project (B. Multi-Agent)",
        "question_en": "Discuss the limitations and potential risks of your diabetes Multi-Agent System. How would you improve the architecture, agent coordination, knowledge quality, security, and deployment in a future version?",
        "question_vi": "Phân tích hạn chế và rủi ro tiềm ẩn của Hệ đa tác tử Đái tháo đường; hướng cải tiến về kiến trúc, điều phối tác tử, chất lượng tri thức, bảo mật an toàn và triển khai tương lai.",
        "theory": {
            "points": [
                ("5 Hạn chế & Rủi ro tiềm ẩn hiện tại (Nêu thẳng thắn theo Quy tắc 6 của đề thi)",
                 "1. **Đặc thù dữ liệu quốc tế vs người Việt:** 5 tập dữ liệu huấn luyện (Pima, Iraqi Lab, US EHR, CDC BRFSS) chưa phản ánh đầy đủ thể trạng và thói quen ăn uống của người Việt; trên tập CDC BRFSS mất cân bằng nặng, Recall ở ngưỡng mặc định 0.5 còn khiêm tốn (`25,11%`) dù đã cải thiện hơn 5 lần so với bản trước.\n"
                 "2. **Chính sách RL mới đánh giá trên môi trường mô phỏng:** Hai môi trường `ClinicalOrchestratorEnv` và `ClinicalTreatmentEnv` mô phỏng quy luật sinh lý hợp lý chứ chưa qua thử nghiệm lâm sàng thực địa.\n"
                 "3. **Rủi ro bệnh nhân phụ thuộc AI (Yêu cầu giám sát y tế):** Hệ thống CHỈ đóng vai trò **hỗ trợ sàng lọc, theo dõi hàng ngày và tham khảo y khoa**, tuyệt đối không thay thế bác sĩ nội tiết trực tiếp thăm khám và kê đơn.\n"
                 "4. **Phụ thuộc kết nối Internet bên ngoài:** Neo4j Aura Cloud, Wikipedia VI / OpenFoodFacts API, Google TTS (`/api/tts`) và Web Speech API (tối ưu trên Chrome/Edge) sẽ bị hạn chế khi ngoại tuyến hoàn toàn.\n"
                 "5. **Bảo mật & Quyền riêng tư:** Hồ sơ gia đình trên Web hiện lưu cục bộ ở `localStorage` của trình duyệt, chưa có đăng nhập phân quyền đa thiết bị."),
                ("5 Hướng nâng cấp trong phiên bản tương lai",
                 "• **Dữ liệu & Hiệu chỉnh ngưỡng (Threshold Tuning):** Thu thập dữ liệu khám nội tiết Việt Nam và tinh chỉnh ngưỡng phân loại riêng cho dữ liệu cộng đồng lệch lớp.\n"
                 "• **Chuẩn hóa tri thức Việt hóa sâu:** Nạp bảng thành phần thực phẩm của Viện Dinh dưỡng Quốc gia & danh mục thuốc Bộ Y tế Việt Nam vào Neo4j.\n"
                 "• **Kết hợp LLM có kiểm chứng từng phát biểu (Grounded Generation):** Tích hợp mô hình ngôn ngữ y khoa cục bộ đối chiếu từng câu với đồ thị Neo4j.\n"
                 "• **Bảo mật & Federated Learning:** Bổ sung xác thực OAuth2/JWT, mã hóa hồ sơ y tế và huấn luyện phân tán Federated Learning giữa các bệnh viện không cần gom bệnh án gốc.\n"
                 "• **IoT & Edge Offline:** Kết nối cảm biến đo đường huyết liên tục (CGM) 24/7 và xuất mô hình nhẹ (ONNX / TTS offline) để chạy tốt ngay cả khi phòng khám mất Internet.")
            ],
            "oral_cheat_sheet": "5 hạn chế hiện tại: Dữ liệu huấn luyện là nguồn quốc tế & BRFSS bị lệch lớp; RL mới kiểm chứng trên giả lập sinh lý; AI chỉ hỗ trợ tham khảo dưới giám sát bác sĩ; phụ thuộc Internet cho Neo4j/Wikipedia/TTS; hồ sơ còn lưu localStorage. Hướng phát triển: thu thập dữ liệu nội tiết Việt Nam + hiệu chỉnh ngưỡng, đưa Viện Dinh dưỡng VN vào Neo4j, xác thực bảo mật + Federated Learning, kết nối cảm biến CGM IoT và chạy offline."
        },
        "code": {
            "file_path": "baitaptieuluan/docs/TONG_HOP_6_AGENTS_CHUONG_6.md & reports/BaoCao_Project_PTHTTT_HeDaTacTu_TieuDuong.docx",
            "component": "Mục 6.8.3 (Hạn chế còn lại) & 6.8.4 (Hướng phát triển) trong báo cáo Project",
            "snippet": """# Tóm tắt phân định rõ ĐÃ LÀM vs TƯƠNG LAI (đúng Quy tắc 4 & 6 Đề thi):
# - ĐÃ CÀI ĐẶT: MoE V2, Safe Dueling DDQN, Neo4j Aura 310 nodes, HybridRAG 233 chunks,
#               8 Agents, Web App FastAPI (6 tiện ích + Voice TTS) & Streamlit
# - TƯƠNG LAI: Data bệnh viện VN, Viện Dinh dưỡng VN, OAuth2/Federated Learning, CGM IoT""",
            "demo_guide": "Mở docs/TONG_HOP_6_AGENTS_CHUONG_6.md hoặc báo cáo BaoCao_Project mục 6.8 để phân tách rành mạch tính năng đã hiện thực trên máy với lộ trình tương lai."
        }
    }
]
