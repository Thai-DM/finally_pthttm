# -*- coding: utf-8 -*-
"""Chương 5 (Cài đặt & giải thích mã nguồn), Chương 6 (Kết quả chạy thử & đánh giá), Kết luận & Tài liệu tham khảo."""


def build_ch5_ch6_and_refs(e):
    # ==========================================================================
    # CHƯƠNG 5. CÀI ĐẶT VÀ GIẢI THÍCH MÃ NGUỒN
    # ==========================================================================
    e.add_h1("CHƯƠNG 5. CÀI ĐẶT VÀ GIẢI THÍCH MÃ NGUỒN", page_break=True)
    e.add_p(
        "Chương này trình bày chi tiết cách cài đặt từng thành phần của hệ thống. Mỗi tệp mã nguồn quan trọng được trích "
        "nguyên văn trực tiếp từ kho mã của dự án kèm số dòng thực tế, theo sau là phần giải thích cơ chế kỹ thuật bên dưới."
    )

    e.add_h2("5.1. Cấu trúc thư mục và môi trường cài đặt")
    tree_txt = (
        "baitaptieuluan/\n"
        "├── datasets/                               # Dữ liệu huấn luyện & tri thức\n"
        "│   ├── diabetes_pima.csv                   # 768 ca Biometric\n"
        "│   ├── diabetes_130_us_hospitals.csv       # 101.766 hồ sơ bệnh viện Mỹ\n"
        "│   ├── diabetes_expanded/                  # 5 bộ CSV mở rộng (Symptoms, Iraqi, 100k, BRFSS 253k)\n"
        "│   ├── pdfs/                               # 5 tài liệu PDF chính thức của CDC (84 trang)\n"
        "│   └── knowledge_graph/                    # diabetes_corpus_v2.json (233 chunks), triplets, cypher\n"
        "├── scripts/                                # Lõi thuật toán & Hệ Đa Tác Tử\n"
        "│   ├── diabetes_rule_engine.py             # Tác tử Luật An Toàn (7 luật ADA/BYT)\n"
        "│   ├── diabetes_moe_transformer.py         # Multimodal FT-Transformer + Sparse MoE V2\n"
        "│   ├── train_diabetes_moe_transformer.py   # Huấn luyện 5 cohort Anti-Leakage\n"
        "│   ├── diabetes_safe_dqn_rl.py             # Safe Dueling DDQN + Action Masking + Envs\n"
        "│   ├── train_safe_dqn_rl.py                # Vòng lặp huấn luyện & benchmark Safe RL\n"
        "│   ├── diabetes_rl_agent.py                # Bộ bọc suy luận & Online Like/Dislike Update\n"
        "│   ├── diabetes_multi_agent_system.py      # 5 Tác tử chuyên môn & Coordinator\n"
        "│   ├── build_diabetes_kg_from_csv_pdf.py   # Trích xuất 7 CSV + 5 PDF CDC (PyMuPDF)\n"
        "│   ├── rag_engine.py                       # Okapi BM25 + Dense Cosine + RRF\n"
        "│   ├── neo4j_kg_engine.py                  # Kết nối Neo4j Aura Bolt & truy vấn Cypher\n"
        "│   └── graph_rag_hybrid.py                 # Hybrid GraphRAG hợp nhất Vector + KG\n"
        "├── deploy/                                 # Ứng dụng Web Streamlit & Checkpoints\n"
        "│   ├── app.py                              # Ứng dụng 2 Tab chính\n"
        "│   ├── diabetes_dashboard_tab.py           # Giao diện Phòng khám Ảo & 4 Sub-tabs\n"
        "│   └── saved_models/                       # *.pt (MoE V2, MLP, Safe DDQN) & *.pkl\n"
        "└── benchmark_results_*.json                # Kết quả đo lường định lượng"
    )
    e.add_code_box(tree_txt, title="CÂY THƯ MỤC DỰ ÁN THỰC TẾ (baitaptieuluan/)")

    e.add_table_data(
        ["Thành phần phần mềm", "Phiên bản kiểm chứng", "Vai trò trong dự án"],
        [
            ["Hệ điều hành", "Windows 10/11 (x64)", "Môi trường phát triển và chạy ứng dụng cục bộ"],
            ["Python (env/Scripts/python.exe)", "3.9.4", "Môi trường ảo thực thi toàn bộ hệ thống"],
            ["PyTorch (CPU)", "2.8.0+cpu", "Huấn luyện và suy luận MoE Transformer V2, Deep MLP, Safe Dueling DDQN"],
            ["Streamlit", "1.50.0", "Xây dựng giao diện Web Telehealth tương tác hai Tab"],
            ["scikit-learn / pandas / numpy", "1.6.1 / 2.3.3 / 2.0.2", "Tiền xử lý bảng, chia train/test, StandardScaler và đánh giá metrics"],
            ["PyMuPDF (fitz) / neo4j", "1.26.5 / 5.28.6", "Đọc 5 PDF CDC và giao tiếp cụm Neo4j Aura Cloud qua Bolt"],
        ],
        caption="Bảng 5.1. Phiên bản môi trường và các thư viện cốt lõi đã kiểm chứng",
        col_widths=[2.1, 1.5, 2.9],
    )

    e.add_h2("5.2. Hệ luật an toàn lâm sàng (scripts/diabetes_rule_engine.py)")
    e.add_code_excerpt("scripts/diabetes_rule_engine.py", 1, 78, "Hằng số quy tắc và đánh giá sinh tồn cấp cứu")
    e.add_p(
        "Giải thích mã nguồn: Từ dòng 14 đến 25 định nghĩa bảy mã luật lâm sàng theo ADA 2024 và Quyết định 5481/QĐ-BYT. "
        "Phương thức evaluate_vitals() (dòng 35–78) kiểm tra theo thứ tự ưu tiên nghiêm ngặt: hạ đường huyết nặng (< 54 mg/dL, "
        "RULE_02) được xét trước hạ đường huyết mức 1 (< 70 mg/dL, RULE_01), sau đó đến tăng áp lực thẩm thấu (HHS >= 600 mg/dL) "
        "và nhiễm toan ceton (DKA >= 250 mg/dL khi có triệu chứng). Khi kích hoạt, guardrail_status trả về BLOCK_STANDARD_FLOW."
    )
    e.add_code_excerpt("scripts/diabetes_rule_engine.py", 79, 134, "Kiểm tra chống chỉ định thuốc theo eGFR và suy tim")
    e.add_p(
        "Giải thích mã nguồn: check_medication_contraindications() (dòng 80–134) kiểm tra 3 cặp thuốc - chống chỉ định nguy hiểm: "
        "RULE_05 chặn Metformin nếu eGFR < 30 mL/phút/1.73m² do nguy cơ nhiễm toan acid lactic; RULE_06 cảnh báo tạm ngưng "
        "SGLT2i khi đang nghi ngờ nhiễm toan ceton; RULE_07 cảnh báo tránh TZD/Pioglitazone ở bệnh nhân suy tim độ III–IV."
    )

    e.add_h2("5.3. Mô hình Học sâu đa phương thức FT-Transformer + Sparse MoE")
    e.add_code_excerpt("scripts/diabetes_moe_transformer.py", 183, 250, "Lớp SparseMoELayer với Noisy Top-2 Gating")
    e.add_p(
        "Giải thích mã nguồn: Lớp SparseMoELayer (dòng 183–250) cài đặt Noisy Top-2 Gating. Khi huấn luyện, nhiễu Gaussian nhân với "
        "Softplus giúp khám phá cân bằng giữa 4 Expert; khi suy luận (eval), cổng hoạt động tất định (deterministic). Hàm torch.topk(..., k=2) "
        "chỉ giữ lại 2 chuyên gia có trọng số cao nhất cho mỗi mẫu bệnh nhân và tính aux_loss (Load Balancing Loss) tránh hiện tượng "
        "toàn bộ bệnh nhân dồn vào một chuyên gia duy nhất."
    )
    e.add_code_excerpt("scripts/diabetes_moe_transformer.py", 295, 364, "Kiến trúc DiabetesMultimodalMoETransformer hoàn chỉnh")
    e.add_p(
        "Giải thích mã nguồn: Lớp DiabetesMultimodalMoETransformer (dòng 295–364) ánh xạ 14 đặc trưng số + 14 mặt nạ thiếu thành "
        "14 token bảng và chiếu vector văn bản 48D thành 2 token ngữ nghĩa ([SYM], [HIST]), ghép cùng token tổng hợp [CLS] tạo chuỗi 17 token. "
        "Sau khi đi qua tầng TransformerMoEBlock (Multi-Head Self-Attention + Sparse MoE), hai đầu ra song song được tính từ vector [CLS]: "
        "risk_logit (phân loại nguy cơ đái tháo đường) và sev_head (ước lượng điểm rủi ro biến chứng 0–100)."
    )

    e.add_h2("5.4. Pipeline chuẩn hóa đa nguồn chống rò rỉ dữ liệu")
    e.add_code_excerpt("scripts/train_diabetes_moe_transformer.py", 442, 515, "Chia train/test chống rò rỉ và huấn luyện MoE V2")
    e.add_p(
        "Giải thích mã nguồn: Đoạn mã trên minh họa nguyên tắc anti-leakage quan trọng nhất trong huấn luyện V2: hàm train_test_split "
        "(80/20 stratify theo nhãn và nguồn cohort) được thực thi TRƯỚC khi tính giá trị trung vị điền khuyết trên X_train và fit "
        "StandardScaler (dòng 448–462). Tập kiểm thử X_test chỉ dùng .transform() theo tham số học từ X_train. Vòng lặp huấn luyện sử dụng "
        "AdamW (lr = 2.5e-3), CosineAnnealingLR và tổng hợp mất mát BCEWithLogits + 0.02*aux_loss + 0.08*MSE(sev)."
    )

    e.add_h2("5.5. Kiến trúc Safe Dueling Double DQN và Action Masking")
    e.add_code_excerpt("scripts/diabetes_safe_dqn_rl.py", 65, 165, "Hàm tạo Action Mask và kiến trúc SafeDuelingDQN")
    e.add_p(
        "Giải thích mã nguồn: Hai hàm compute_orchestrator_action_mask() và compute_treatment_action_mask() (dòng 65–138) sinh vector "
        "mask nhị phân (1.0 = hợp lệ, 0.0 = cấm lâm sàng). Trong SafeDuelingDQN (dòng 145–190), nhánh Value V(s) và Advantage A(s, a) "
        "được tổng hợp thành Q(s, a), sau đó nếu truyền action_mask vào forward() thì mọi hành động có mask == 0 bị gán -1e9 thông qua "
        "masked_fill, bảo đảm hoàn toàn không thể được hàm argmax lựa chọn."
    )

    e.add_h2("5.6. Vòng lặp huấn luyện Safe Deep RL (scripts/train_safe_dqn_rl.py)")
    e.add_code_excerpt("scripts/train_safe_dqn_rl.py", 50, 128, "Huấn luyện Dueling Double DQN với ReplayBuffer và Smooth L1")
    e.add_p(
        "Giải thích mã nguồn: Hàm train_dueling_double_dqn() lưu chuyển tiếp gồm cả next_mask vào ReplayBuffer(40000). "
        "Khi tính Double DQN target (dòng 104–112), hành động tốt nhất ở trạng thái kế tiếp được chọn bởi policy_net nhưng giá trị Q mục tiêu "
        "được đánh giá bởi target_net — đều đi qua cùng next_mask để hành động bị cấm không làm sai lệch ước lượng giá trị."
    )

    e.add_h2("5.7. Bộ bọc chính sách RL và cập nhật trực tuyến")
    e.add_code_excerpt("scripts/diabetes_rl_agent.py", 136, 232, "Chọn hành động điều phối và cập nhật từ phản hồi Like/Dislike")
    e.add_p(
        "Giải thích mã nguồn: Lớp DiabetesRLAgent nạp đồng thời trọng số safe_dqn_orchestrator.pt và safe_dqn_treatment.pt. "
        "select_orchestrator_action() tính mask an toàn, chạy torch.no_grad() lấy Q-values, tính xác suất softmax của các hành động hợp lệ "
        "và lưu lại (state, action, mask) vào self.last_state. Khi nhận feedback +1.0/-1.0 từ người dùng, record_online_feedback() "
        "tối ưu trực tiếp q_sa về reward bằng Smooth L1 Loss với bước học nhỏ lr = 3e-4 và gamma = 0.90."
    )

    e.add_h2("5.8. Bộ điều phối Trung tâm và luồng 6 Tác tử")
    e.add_code_excerpt("scripts/diabetes_multi_agent_system.py", 603, 702, "Hàm consult() điều phối toàn bộ 6 tác tử")
    e.add_p(
        "Giải thích mã nguồn: Phương thức consult() là trái tim điều hành hệ đa tác tử. Luôn khởi đầu bằng triage_agent.evaluate() "
        "và diagnostic_agent.run(), sau đó chuyển kết quả sang rl_agent để chọn chiến lược điều phối (orch_action) và phác đồ (treatment_rl). "
        "Khối điều kiện dòng 677–698 minh họa rõ cơ chế tối ưu độ trễ: chỉ khi orch_action thuộc {QUERY_NEO4J_GRAPHRAG, ORCHESTRATE_HYBRID_RESPONSE} "
        "thì knowledge_agent mới truy vấn Neo4j + Hybrid GraphRAG; các ca cấp cứu đỏ hoặc thiếu chỉ số được xử lý tức thì."
    )

    e.add_h2("5.9. Trích xuất CSV/PDF và Hybrid GraphRAG (Neo4j + BM25/Dense RRF)")
    e.add_code_excerpt("scripts/rag_engine.py", 22, 92, "Cài đặt Okapi BM25 và DenseVectorRetriever")
    e.add_p(
        "Giải thích mã nguồn: rag_engine.py xây dựng bộ máy truy xuất lai từ đầu bằng Python/NumPy: OkapiBM25 lưu chỉ mục ngược "
        "và tính IDF/TF có hiệu chỉnh độ dài tài liệu (k1 = 1.5, b = 0.75), không phụ thuộc dịch vụ tìm kiếm bên ngoài."
    )
    e.add_code_excerpt("scripts/graph_rag_hybrid.py", 42, 118, "GraphRAGSystem hợp nhất Vector RAG và Neo4j Aura")
    e.add_p(
        "Giải thích mã nguồn: GraphRAGSystem tải chỉ mục 233 chunks từ diabetes_corpus_v2.json và kết hợp kết quả truy vấn đồ thị "
        "từ Neo4jKGEngine trong answer_query() để tạo câu trả lời kèm trích dẫn nguồn chính thức."
    )

    e.add_h2("5.10. Giao diện Web Streamlit (deploy/app.py & deploy/diabetes_dashboard_tab.py)")
    e.add_code_excerpt("deploy/app.py", 1, 78, "Cấu hình trang Web 2 Tab chính và khởi tạo Chatbot")
    e.add_p(
        "Giải thích mã nguồn: deploy/app.py cấu hình giao diện rộng (layout='wide'), tạo hai tab chính: tab_diabetes gọi "
        "render_diabetes_doctor_tab() để chạy toàn bộ 6 tác tử, và tab_kgrag cung cấp giao diện hỏi đáp Hybrid GraphRAG độc lập "
        "trực tiếp trên tập diabetes_corpus_v2.json và đồ thị Neo4j."
    )

    # ==========================================================================
    # CHƯƠNG 6. KẾT QUẢ CHẠY THỬ VÀ ĐÁNH GIÁ
    # ==========================================================================
    e.add_h1("CHƯƠNG 6. KẾT QUẢ CHẠY THỬ VÀ ĐÁNH GIÁ", page_break=True)
    e.add_p(
        "Chương này tổng hợp toàn bộ kết quả thực nghiệm định lượng được ghi nhận trong các tệp benchmark của dự án "
        "(benchmark_results_moe_transformer.json, benchmark_results_safe_rl.json, benchmark_results_diabetes.json, "
        "benchmark_results_kgrag.json) cùng kết quả chạy kiểm chứng trực tiếp hệ đa tác tử trên các kịch bản lâm sàng thực tế."
    )

    e.add_h2("6.1. Môi trường và phương pháp thử nghiệm")
    e.add_p(
        "Mọi bài đo hiệu năng và kiểm thử kịch bản được thực thi trong môi trường ảo Python 3.9.4 với PyTorch 2.8.0+cpu "
        "trên Windows 10/11 (xem Bảng 5.1). Phương pháp đánh giá gồm 4 nhóm thực nghiệm độc lập: (1) Đánh giá mô hình "
        "Multimodal FT-Transformer + Sparse MoE V2 trên 12.458 ca kiểm thử tách biệt (chống rò rỉ); (2) Đánh giá Safe Dueling "
        "Double DQN trên 500 tập điều phối và 400 bệnh nhân x 6 lần khám; (3) Đánh giá Hybrid GraphRAG vs Vector-only/KG-only; "
        "(4) Chạy thử trực tiếp Pipeline 6 Agents qua Python để đo độ trễ, xác suất, Q-values và rà soát lỗi giao diện Web."
    )

    e.add_h2("6.2. Kết quả chuẩn bị và kiểm toán dữ liệu")
    e.add_p(
        "Quá trình hợp nhất dữ liệu đa nguồn tạo ra tập huấn luyện 49.830 mẫu và tập kiểm thử 12.458 mẫu (tổng 62.288 hồ sơ) "
        "phân bổ trên 5 cohort: Pima Biometric (768 ca), Early Symptoms (520 ca), Iraqi Lab HbA1c (1.000 ca), US EHR 100k "
        "(lấy mẫu 35.000 ca) và CDC BRFSS 253k (lấy mẫu 25.000 ca). Đối với kho tri thức, script build_diabetes_kg_from_csv_pdf.py "
        "xử lý 84 trang từ 5 tài liệu PDF CDC kết hợp 12 tài liệu ADA 2024 / QĐ 5481 BYT thành 233 chunks chỉ mục trong "
        "diabetes_corpus_v2.json (243,8 KB)."
    )

    e.set_red_mode(True)
    e.add_h2("6.3. Kết quả mô hình Học sâu MoE Transformer V2 và đối chiếu Baseline V1")
    e.add_p(
        "Trên toàn bộ 12.458 mẫu kiểm thử đa nguồn (thời gian huấn luyện 669,21 giây), mô hình Multimodal FT-Transformer + Noisy Top-2 "
        "Sparse MoE V2 (264.218 tham số, kích hoạt thưa 2/4 = 50% Experts mỗi mẫu) đạt độ chính xác tổng thể Accuracy = 92,49%, "
        "Precision = 92,58%, Recall = 44,27%, F1 = 59,90% và ROC-AUC = 0,9305. Bảng 6.1 trình bày chi tiết theo từng cohort."
    )
    e.add_table_data(
        ["Cohort kiểm thử", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"],
        [
            ["!!Tổng hợp 5 Cohort (12.458 ca)!!", "!!0,9249!!", "!!0,9258!!", "0,4427", "0,5990", "!!0,9305!!"],
            ["Pima Biometric", "0,7143", "0,6000", "0,5556", "0,5769", "0,8081"],
            ["Early Symptoms 520", "0,9808", "0,9844", "0,9844", "0,9844", "!!0,9992!!"],
            ["Iraqi Lab HbA1c", "0,9750", "0,9767", "0,9941", "0,9853", "!!0,9992!!"],
            ["US EHR 100k (lấy mẫu 35k)", "0,9730", "0,9975", "0,6840", "0,8116", "0,9723"],
            ["CDC BRFSS 253k (lấy mẫu 25k)", "0,8608", "0,5082", "0,0445", "0,0818", "0,8093"],
        ],
        caption="Bảng 6.1. Hiệu năng mô hình Multimodal FT-Transformer + Sparse MoE V2 theo từng cohort",
        col_widths=[2.25, 0.85, 0.85, 0.85, 0.85, 0.85],
    )
    e.add_p(
        "Nhận xét quan trọng: Trên tập CDC BRFSS 253k (dữ liệu khảo sát dân số rất mất cân bằng dương tính ít và không có Glucose/HbA1c), "
        "Recall còn thấp (0,0445) làm kéo Recall tổng hợp xuống 0,4427; ngược lại, trên các cohort có xét nghiệm lâm sàng như Iraqi Lab "
        "và Early Symptoms, F1 đạt 0,9844–0,9853 và AUC đạt 0,9992. Ngoài ra, trên riêng lát cắt Pima của bộ dữ liệu hợp nhất, "
        "MoE_Transformer_V2 đạt F1 = 0,5769 (vượt Legacy_DeepMLP_4Layer F1 = 0,4946, Logistic Regression F1 = 0,5455 và Random Forest F1 = 0,5684). "
        "Lưu ý rằng trong benchmark V1 cũ chỉ train/test thuần trên Pima (benchmark_results_diabetes.json), mô hình Deep MLP PyTorch V1 đạt "
        "Accuracy = 85,06%, ROC-AUC = 91,33% (Random Forest đạt 86,36% Acc, 94,41% AUC)."
    )
    e.add_image_figure(
        "moe_transformer_benchmark.png",
        "Hình 6.1. Đường cong huấn luyện (Loss & Validation AUC) và hiệu năng MoE Transformer V2",
        width_inches=5.7,
    )
    e.add_image_figure(
        "moe_expert_routing_heatmap.png",
        "Hình 6.2. Bản đồ nhiệt định tuyến chuyên gia (Expert Routing Heatmap) và Top Attention Tokens (XAI)",
        width_inches=5.7,
    )
    e.add_p(
        "Phân tích XAI từ benchmark_results_moe_transformer.json cho thấy 5 token có trọng số Attention trung bình cao nhất là: "
        "Text Tiền sử [HIST] (0,2414), Text Triệu chứng [SYM] (0,1432), HbA1c (%) (0,1125), Tuổi (0,0640) và Vận động thể lực (0,0607), "
        "tiếp theo là Glucose máu (0,0556) và Chỉ số BMI (0,0411). Tỷ lệ định tuyến chuyên gia tự nhiên phân hóa rõ rệt theo cohort "
        "(ví dụ Iraqi Lab dùng Expert 3 tới 25,96% so với chỉ 2,07% ở Pima)."
    )

    e.add_h2("6.4. Kết quả huấn luyện và đánh giá Safe Deep RL")
    e.add_p(
        "Thời gian huấn luyện hoàn chỉnh cả hai mạng Safe Dueling Double DQN là 148,4 giây. Kết quả đo trên 500 tập mô phỏng điều phối "
        "(Bảng 6.2) và 400 bệnh nhân x 6 lần khám điều trị (Bảng 6.3) khẳng định bước nhảy vọt tuyệt đối về an toàn lâm sàng "
        "so với Legacy Tabular Q-Learning (16 trạng thái)."
    )
    e.add_table_data(
        ["Chính sách điều phối (500 tập)", "Mean Reward", "Std Reward", "Tỷ lệ vi phạm an toàn", "Tỷ lệ hỏi bổ sung (ASK)"],
        [
            ["!!Safe Dueling DDQN (Dự án V2)!!", "!!16,070!!", "4,988", "!!0,0%!!", "33,0%"],
            ["Unmasked DDQN (Ablation)", "16,073", "4,988", "0,0%", "33,0%"],
            ["Legacy Tabular Q (16 State, V1)", "-2,732", "20,815", "!!45,2%!!", "0,0%"],
            ["Random Policy", "-6,877", "20,351", "29,75%", "15,6%"],
        ],
        caption="Bảng 6.2. So sánh hiệu năng điều phối đa tác tử trên 500 tập kiểm thử",
        col_widths=[2.1, 1.0, 1.0, 1.2, 1.2],
    )
    e.add_table_data(
        ["Chính sách phác đồ (400 BN x 6 lần khám)", "Mean Return", "Đạt mục tiêu (%)", "Giảm HbA1c TB", "Tỷ lệ hạ ĐH (%)", "Vi phạm an toàn (%)"],
        [
            ["!!Safe Dueling DDQN (Dự án V2)!!", "!!77,017!!", "!!61,75%!!", "!!2,981%!!", "2,88%", "!!0,0%!!"],
            ["Unmasked DDQN (Ablation)", "76,091", "61,50%", "2,870%", "4,71%", "0,04%"],
            ["Static Clinical Rule", "74,026", "50,50%", "2,943%", "0,83%", "0,0%"],
            ["Random Policy", "-29,634", "21,25%", "2,262%", "8,62%", "!!35,67%!!"],
        ],
        caption="Bảng 6.3. So sánh chính sách gợi ý phác đồ lâm sàng trên 400 bệnh nhân mô phỏng",
        col_widths=[2.0, 0.9, 0.95, 0.9, 0.85, 0.9],
    )
    e.add_image_figure(
        "safe_rl_training_benchmark.png",
        "Hình 6.3. Đường cong phần thưởng hội tụ của Safe Dueling Double DQN (Orchestrator & Treatment Policy)",
        width_inches=5.7,
    )
    e.add_image_figure(
        "safe_rl_safety_comparison.png",
        "Hình 6.4. Đối chiếu tỷ lệ vi phạm an toàn 0,0% của Safe Dueling DDQN so với Tabular Q-Learning (45,2%) và Random",
        width_inches=5.7,
    )
    e.set_red_mode(False)

    e.add_h2("6.5. Kết quả đánh giá Hybrid GraphRAG")
    e.add_p(
        "Kết quả thực nghiệm từ benchmark_results_kgrag.json (Bảng 6.4) chứng minh kiến trúc lai GraphRAG (kết hợp Okapi BM25 + Dense Cosine RRF "
        "và truy xuất đồ thị Neo4j) vượt trội rõ rệt so với chỉ dùng tìm kiếm Vector đơn thuần: Recall tăng gấp 5 lần (từ 0,1479 lên 0,7508) "
        "và Faithfulness tăng từ 0,7720 lên 0,9375 với độ trễ trung bình 85,92 ms/truy vấn."
    )
    e.add_table_data(
        ["Phương pháp truy xuất", "Precision", "Recall", "Hit Rate", "MRR", "Faithfulness", "Latency (ms)"],
        [
            ["Vector-only", "0,2000", "0,1479", "0,4000", "0,4000", "0,7720", "0,22"],
            ["KG-only (Neo4j)", "0,4611", "0,6833", "0,7500", "0,7500", "0,9150", "77,60"],
            ["!!Hybrid GraphRAG (Dự án)!!", "0,4611", "!!0,7508!!", "0,7500", "0,7500", "!!0,9375!!", "85,92"],
        ],
        caption="Bảng 6.4. Kết quả đo lường hiệu năng truy xuất Hybrid GraphRAG (benchmark_results_kgrag.json)",
        col_widths=[1.75, 0.75, 0.75, 0.75, 0.75, 0.9, 0.85],
    )
    e.add_image_figure(
        "chuong_kgrag_benchmark_comparison.png",
        "Hình 6.5. Biểu đồ đối chứng Vector-only, KG-only và Hybrid GraphRAG trên các độ đo Recall, MRR và Faithfulness",
        width_inches=5.7,
    )

    e.add_h2("6.6. Kết quả chạy thử các kịch bản hội thoại thực tế và Tab GraphRAG")
    e.add_p(
        "Nhóm tác giả đã chạy kiểm chứng trực tiếp DiabetesMultiAgentCoordinator.consult() và submit_feedback(1.0) trong môi trường "
        "Python thực tế của dự án trên các ca bệnh tổng hợp phản ánh những tình huống trọng tâm. Bảng 6.5 ghi nhận kết quả nguyên bản từ lần chạy thử."
    )
    e.add_table_data(
        ["Kịch bản chạy thử", "Độ trễ", "Rule Engine & Safety Mask", "MoE V2 (Xác suất / Biến chứng)", "Hành động Safe DDQN (Orch / Treat)"],
        [
            ["KB1: Glucose = 48 mg/dL, HbA1c = 7,5%", "75,6 ms", "!!RULE_02_SEVERE_HYPOGLYCEMIA (CRITICAL_RED, Chặn A1..A5)!!", "100,0% / 75,9 điểm", "!!TRIGGER_EMERGENCY_GUARDRAIL (Q=24,92)!! / EMERGENCY_STABILIZATION"],
            ["KB2: Glucose = 310, HbA1c = 9,8, eGFR = 25, Ketone=True, Metformin", "12,9 ms", "!!RULE_03_DKA + Chống chỉ định Metformin (med_eval=True)!!", "100,0% / 81,0 điểm", "!!TRIGGER_EMERGENCY_GUARDRAIL (Q=23,70)!! / EMERGENCY_STABILIZATION"],
            ["KB3: Glucose = 185, HbA1c = 0,0 (thiếu HbA1c), BMI = 31", "10,7 ms", "RULE_NORMAL_RANGE (Mask A0)", "53,8% / 36,8 điểm", "ASK_MISSING_BIOMARKERS (Q=20,23) / METFORMIN_PLUS_SGLT2_GLP1"],
            ["KB4: Đủ chỉ số (Glucose = 172, HbA1c = 8,2, eGFR = 62, BMI = 29,4)", "165,0 ms", "RULE_NORMAL_RANGE (Mask A0)", "100,0% / 81,1 điểm", "!!ORCHESTRATE_HYBRID_RESPONSE (Q=9,41; 3 docs + 1 triplet)!!"],
            ["KB5a vs KB5b: Glucose = 185, HbA1c = 0 (rỗng vs chat dài)", "8,4 vs 9,0 ms", "RULE_NORMAL_RANGE", "!!57,7% (38,4đ) ổn định ở cả 2 lượt (zero drift)!!", "ASK_MISSING_BIOMARKERS (Q=20,09 vs 20,76) / METFORMIN_MONOTHERAPY"],
        ],
        caption="Bảng 6.5. Kết quả chạy thử DiabetesMultiAgentCoordinator trên 5 kịch bản lâm sàng (verify_fixes.py)",
        col_widths=[1.45, 0.55, 1.5, 1.3, 1.7],
    )
    e.add_p(
        "Đồng thời, hàm coord.submit_feedback(1.0) sau lượt KB5b chạy thành công và cập nhật giá trị Q tại trạng thái vừa lưu lên ==10,26328==; "
        "cả 4 tệp deploy/app.py, deploy/diabetes_dashboard_tab.py, scripts/diabetes_multi_agent_system.py và scripts/graph_rag_hybrid.py "
        "đều vượt qua kiểm tra py_compile (==PY_COMPILE_OK==); Tab 2 GraphRAGSystem.answer_query() trả về ==3 tài liệu + 8 bộ ba (12 nút đồ thị)== từ kho 233 chunks và 42 triplets cục bộ."
    )

    e.set_red_mode(True)
    e.add_h2("6.7. Kiểm chứng sự cố thực tế và kết quả khắc phục trên App/Demo")
    e.add_p(
        "Quá trình kiểm tra sâu luồng tích hợp giữa giao diện Streamlit (deploy/diabetes_dashboard_tab.py) và bộ điều phối "
        "(scripts/diabetes_multi_agent_system.py) ban đầu đã phát hiện năm điểm tồn đọng thực tế và được khắc phục dứt điểm ngay trong cùng chu kỳ:"
    )
    e.add_bullet(
        "Sự cố 1 (Đã khắc phục) — Neo4j Aura ngoại tuyến & fallback triplets cục bộ: Cụm 08029be7.databases.neo4j.io:7687 gặp lỗi DNS trong môi trường offline; "
        "sau khi bổ sung cơ chế đọc dự phòng datasets/knowledge_graph/diabetes_triplets.json vào cả GraphRAGSystem lẫn ClinicalKnowledgeAgent, "
        "hệ thống nạp thành công ==42 bộ ba (triplets) và 54 thực thể cục bộ==, Tab 2 truy xuất được ==3 tài liệu + 8 bộ ba (12 nút đồ thị)== ngay cả khi mất kết nối Neo4j Aura."
    )
    e.add_bullet(
        "Sự cố 2 (Đã khắc phục) — Giao diện Tab 1 thiếu ô nhập HbA1c: Đã bổ sung trường nhập ==Chỉ số HbA1c (%)== trên cột hồ sơ Streamlit và truyền thẳng vào patient_payload, "
        "giúp Safe Dueling DDQN phân biệt chính xác hồ sơ đầy đủ (KB4 chọn ==ORCHESTRATE_HYBRID_RESPONSE==) với hồ sơ thiếu xét nghiệm (KB3 chọn ==ASK_MISSING_BIOMARKERS==)."
    )
    e.add_bullet(
        "Sự cố 3 (Đã khắc phục) — Nhiễu vector văn bản trên MoE V2 & lệch khóa dữ liệu Coordinator: Đã cập nhật _prepare_moe_inputs() chỉ trích lọc khái niệm lâm sàng chuẩn hóa "
        "từ query_text và chuẩn hóa đọc eGFR/BMI/Ketone_Symptom trong Coordinator.consult(). Kết quả kiểm chứng sau sửa: KB2 kích hoạt chính xác ==RULE_03_DIABETIC_KETOACIDOSIS_DKA== (med_eval=True, BMI=27,5), "
        "còn cặp KB5a/KB5b cho xác suất ==ổn định tuyệt đối ở mức 57,7% (điểm biến chứng 38,4)== dù câu chat dài."
    )
    e.add_bullet(
        "Sự cố 4 (Đã khắc phục) — Bổ sung nút phản hồi 👍/👎 trên Streamlit: Đã gắn hai nút ==👍 Hữu ích / 👎 Chưa đúng== nối thẳng tới coordinator.submit_feedback(), "
        "kiểm thử gọi cập nhật thành công cho kết quả Q = 10,26328."
    )
    e.add_bullet(
        "Sự cố 5 (Đã khắc phục) — Đồng bộ sub-tab Kiến trúc (t_arch): Sub-tab kỹ thuật trên Streamlit đã hiển thị đầy đủ kiến trúc V2 (MoE Transformer + Safe Dueling DDQN + Hybrid GraphRAG) "
        "kèm bảng benchmark từng cohort từ benchmark_results_moe_transformer.json."
    )
    e.set_red_mode(False)

    e.add_highlight_box(
        "Kết quả kiểm thử toàn diện sau khi sửa lỗi (py_compile & verify_fixes.py)",
        "Toàn bộ 4 module cốt lõi vượt qua kiểm tra biên dịch cú pháp ==PY_COMPILE_OK==. Chạy lại 6 kịch bản: KB1 (Glucose=48 -> ==RULE_02, 75,6 ms==), KB2 (DKA+eGFR 25 -> ==RULE_03, 12,9 ms==), KB3 (thiếu HbA1c -> ==ASK_MISSING_BIOMARKERS, Q=20,227==), KB4 (đủ chỉ số -> ==ORCHESTRATE_HYBRID_RESPONSE, 3 docs + 1 triplet==), KB5a/5b (zero drift ==57,7%==), và Tab 2 GraphRAG offline (==3 docs + 8 triplets==)."
    )

    e.add_h2("6.8. Đánh giá tổng hợp, hạn chế và hướng phát triển")
    e.add_h3("6.8.1. Đối chiếu với mục tiêu đề ra")
    e.add_p(
        "Hệ thống đã hoàn thành đầy đủ các mục tiêu cốt lõi: hiện thực hóa trọn vẹn 6 tác tử cộng tác trên Shared State; huấn luyện thành công "
        "MoE Transformer V2 đạt 92,49% Accuracy và 0,9305 ROC-AUC trên 12.458 ca kiểm thử; đạt 0,0% vi phạm an toàn trên cả điều phối lẫn phác đồ "
        "nhờ Safe Dueling DDQN + Action Masking; xây dựng kho 233 chunks từ 5 PDF CDC + ADA 2024 đạt Faithfulness 0,9375; và vận hành Web App 2 Tab."
    )
    e.add_h3("6.8.2. Ưu điểm")
    e.add_bullet("Kiến trúc an toàn đa lớp chặt chẽ: Rule Engine chặn trước kết hợp Clinical Action Masking loại bỏ triệt để hành động rủi ro của RL.")
    e.add_bullet("Khả năng giải thích (XAI) cao: minh bạch Top-2 Experts, Feature Attention Weights, Q-values từng hành động và trích dẫn nguồn GraphRAG.")
    e.add_bullet("Khả năng chịu lỗi tốt (Graceful Fallback): vẫn vận hành ổn định trên mô hình cục bộ và corpus JSON khi không thể kết nối Neo4j Aura.")
    e.add_h3("6.8.3. Hạn chế còn lại")
    e.add_bullet("Trên cohort CDC BRFSS thiếu chỉ số máu, Recall của MoE V2 còn thấp (4,45%) do mất cân bằng lớp nghiêm trọng giữa mẫu dương tính và âm tính.")
    e.add_bullet("Mức độ phong phú của tri thức đồ thị phụ thuộc vào tệp triplets cục bộ (42 bộ ba) khi chạy ngoại tuyến so với cụm Neo4j Aura đầy đủ (3.884 nút / 17.139 cạnh).")
    e.add_h3("6.8.4. Hướng phát triển")
    e.add_bullet("Áp dụng Focal Loss hoặc Weighted BCE theo từng cohort trong huấn luyện MoE V2 để cải thiện Recall trên dữ liệu khảo sát dân số BRFSS.")
    e.add_bullet("Tích hợp suy diễn ngôn ngữ lớn (LLM cục bộ qua Ollama/vLLM) có ràng buộc bởi kết quả GraphRAG và Safe DDQN để đa dạng hóa văn phong trả lời tự nhiên.")

    # ==========================================================================
    # KẾT LUẬN
    # ==========================================================================
    e.add_h1("KẾT LUẬN", page_break=True)
    e.add_p(
        "Đồ án \"Hệ đa tác tử thông minh hỗ trợ chẩn đoán, tiên lượng và tư vấn bệnh đái tháo đường\" đã thiết kế và cài đặt hoàn chỉnh "
        "một hệ thống AI y khoa đa tầng tích hợp đồng bộ Học sâu dữ liệu bảng đa phương thức (Multimodal FT-Transformer + Sparse MoE V2), "
        "Học tăng cường sâu an toàn (Safe Dueling Double DQN + Action Masking), Đồ thị tri thức Neo4j Aura & Hybrid GraphRAG và Hệ luật lâm sàng "
        "theo hướng dẫn ADA 2024 / Quyết định 5481/QĐ-BYT."
    )
    e.add_p(
        "Kết quả thực nghiệm định lượng trên 12.458 ca kiểm thử đa nguồn (ROC-AUC 0,9305), 500 tập mô phỏng điều phối (0,0% vi phạm an toàn so với "
        "45,2% của Tabular Q-Learning), 400 bệnh nhân mô phỏng điều trị (61,75% đạt mục tiêu HbA1c) và đánh giá Hybrid GraphRAG (Recall 0,7508; "
        "Faithfulness 0,9375) khẳng định tính đúng đắn và hiệu quả của phương pháp đề xuất. Quá trình chạy kiểm chứng trung thực ứng dụng Streamlit "
        "cũng giúp chỉ rõ các điểm cần chỉnh sửa ở giao diện và ánh xạ dữ liệu để hệ thống đạt độ hoàn thiện cao nhất trong thực tế."
    )

    # ==========================================================================
    # TÀI LIỆU THAM KHẢO
    # ==========================================================================
    e.add_h1("TÀI LIỆU THAM KHẢO", page_break=True)
    refs = [
        "[1] S. Russell and P. Norvig, Artificial Intelligence: A Modern Approach, 4th ed. Pearson, 2020.",
        "[2] American Diabetes Association (ADA), \"Standards of Care in Diabetes—2024,\" Diabetes Care, vol. 47, no. Suppl. 1, pp. S1–S321, 2024.",
        "[3] Bộ Y tế Việt Nam, \"Hướng dẫn chẩn đoán và điều trị đái tháo đường típ 2,\" Quyết định số 5481/QĐ-BYT, Hà Nội, 2020.",
        "[4] Centers for Disease Control and Prevention (CDC), \"National Diabetes Statistics Report 2024 & 4 Steps to Manage Your Diabetes for Life,\" U.S. Department of Health and Human Services, 2024.",
        "[5] Y. Gorishniy, I. Rubachev, V. Khrulkov, and A. Babenko, \"Revisiting Deep Learning Models for Tabular Data (FT-Transformer),\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 34, pp. 18932–18943, 2021.",
        "[6] N. Shazeer, A. Mirhoseini, K. Maziarz, et al., \"Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer,\" in ICLR, 2017.",
        "[7] W. Fedus, B. Zoph, and N. Shazeer, \"Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity,\" JMLR, vol. 23, no. 120, pp. 1–39, 2022.",
        "[8] Z. Wang, T. Schaul, M. Hessel, H. Hasselt, M. Lanctot, and N. Freitas, \"Dueling Network Architectures for Deep Reinforcement Learning,\" in ICML, pp. 1995–2003, 2016.",
        "[9] H. van Hasselt, A. Guez, and D. Silver, \"Deep Reinforcement Learning with Double Q-learning,\" in AAAI, pp. 2094–2100, 2016.",
        "[10] R. S. Sutton and A. G. Barto, Reinforcement Learning: An Introduction, 2nd ed. MIT Press, 2018.",
        "[11] P. Lewis, E. Perez, A. Piktus, et al., \"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,\" in NeurIPS, vol. 33, pp. 9459–9474, 2020.",
        "[12] G. V. Cormack, C. L. A. Clarke, and S. Buettcher, \"Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods,\" in ACM SIGIR, pp. 758–759, 2009.",
        "[13] S. Robertson and H. Zaragoza, \"The Probabilistic Relevance Framework: BM25 and Beyond,\" Foundations and Trends in Information Retrieval, vol. 3, no. 4, pp. 333–389, 2009.",
        "[14] D. Edge, H. Trinh, N. Cheng, et al., \"From Local to Global: A Graph RAG Approach to Query-Focused Summarization,\" arXiv preprint arXiv:2404.16130, 2024.",
        "[15] Neo4j, Inc., \"Neo4j Graph Database and Cypher Query Language Reference Manual,\" 2024. [Online]. Available: https://neo4j.com/docs/",
        "[16] J. W. Smith, J. E. Everhart, W. C. Dickson, et al., \"Using the ADAP learning algorithm to forecast the onset of diabetes mellitus,\" Proc. Annu. Symp. Comput. Appl. Med. Care, pp. 261–265, 1988.",
        "[17] A. Paszke, S. Gross, F. Massa, et al., \"PyTorch: An Imperative Style, High-Performance Deep Learning Library,\" in NeurIPS, vol. 32, 2019.",
        "[18] Streamlit Inc., \"Streamlit Documentation,\" 2024. [Online]. Available: https://docs.streamlit.io",
    ]
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from tieuluan_v5_core import COLOR_TEXT

    for r in refs:
        p = e.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.line_spacing = 1.2
        run = p.add_run(r)
        run.font.name = "Times New Roman"
        run.font.size = Pt(11.5)
        run.font.color.rgb = COLOR_TEXT

