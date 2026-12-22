# -*- coding: utf-8 -*-
"""Chương 3 (Thiết kế hệ thống) & Chương 4 (Luồng hoạt động của hệ thống)."""

from report_style import count_lines


def build_ch3_and_ch4(e):
    # ==========================================================================
    # CHƯƠNG 3. THIẾT KẾ HỆ THỐNG
    # ==========================================================================
    e.add_h1("CHƯƠNG 3. THIẾT KẾ HỆ THỐNG", page_break=True)
    e.add_p(
        "Chương này đặc tả thiết kế kiến trúc tổng thể, phân rã sáu tác tử và công cụ chuyên môn, chính sách "
        "Học tăng cường sâu an toàn (Safe Deep RL), mô hình Kho tri thức Neo4j / GraphRAG, mạng Học sâu "
        "Multimodal FT-Transformer + Sparse MoE V2, cùng thiết kế giao diện Web Streamlit."
    )

    e.add_h2("3.1. Tổng quan kiến trúc")
    e.add_p(
        "Hệ thống được thiết kế theo mô hình kiến trúc ba tầng kết hợp Blackboard dùng chung: Tầng giao diện "
        "Web Streamlit tiếp nhận hồ sơ sinh hóa và câu hỏi ngôn ngữ tự nhiên; Tầng điều phối đa tác tử "
        "(6 Agents) thực thi kiểm soát an toàn tuyến đầu, ra quyết định điều phối qua Safe Dueling DDQN "
        "và phân công tác vụ; Tầng nền tảng tri thức & mô hình tính toán gồm mạng MoE V2, Hệ luật lâm sàng "
        "và cụm Hybrid GraphRAG (Neo4j Aura + BM25 + Dense Vector)."
    )
    e.add_image_figure(
        "arch_du_an_minh_hoa.png",
        "Hình 3.1. Kiến trúc tổng thể ba tầng của Hệ Đa Tác Tử Hỗ Trợ Bệnh Đái Tháo Đường",
        width_inches=5.8,
    )
    e.add_image_figure(
        "tong_quan_toan_bo_du_an.png",
        "Hình 3.2. Sơ đồ tích hợp toàn dự án: Dữ liệu 5 CSV + 5 PDF CDC, MoE V2, Safe Deep RL, GraphRAG và 6 Agents",
        width_inches=5.8,
    )

    e.add_h2("3.2. Kiến trúc phân lớp và tổ chức mã nguồn")
    e.add_p(
        "Toàn bộ mã nguồn thực thi được tổ chức tách biệt thành hai lớp chính: thư mục scripts/ chứa lõi thuật toán "
        "(chẩn đoán học sâu, học tăng cường, đồ thị tri thức, hệ đa tác tử) và thư mục deploy/ chứa ứng dụng Web "
        "Streamlit cùng trọng số mô hình đã đóng gói (.pt, .pkl). Bảng 3.1 thống kê kích thước từng module (đo trực tiếp trên đĩa)."
    )

    rows_mod = [
        ["scripts/diabetes_rule_engine.py", str(count_lines("scripts/diabetes_rule_engine.py")), "7 luật an toàn lâm sàng ADA 2024 / BYT (cấp cứu & chống chỉ định)"],
        ["scripts/diabetes_moe_transformer.py", str(count_lines("scripts/diabetes_moe_transformer.py")), "Định nghĩa Multimodal FT-Transformer + Noisy Top-2 Sparse MoE V2"],
        ["scripts/train_diabetes_moe_transformer.py", str(count_lines("scripts/train_diabetes_moe_transformer.py")), "Pipeline hợp nhất 5 cohort, Anti-Leakage split & train MoE V2"],
        ["scripts/diabetes_safe_dqn_rl.py", str(count_lines("scripts/diabetes_safe_dqn_rl.py")), "Mạng SafeDuelingDQN, Action Masking, ReplayBuffer & 2 môi trường mô phỏng"],
        ["scripts/train_safe_dqn_rl.py", str(count_lines("scripts/train_safe_dqn_rl.py")), "Huấn luyện và benchmark Orchestrator & Clinical Treatment Safe DDQN"],
        ["scripts/diabetes_rl_agent.py", str(count_lines("scripts/diabetes_rl_agent.py")), "Bộ bọc chính sách suy luận RL, lưu checkpoint và cập nhật Online Like/Dislike"],
        ["scripts/diabetes_multi_agent_system.py", str(count_lines("scripts/diabetes_multi_agent_system.py")), "5 tác tử chuyên môn, Fallback DeepDiabetesMLP và Coordinator trung tâm"],
        ["scripts/build_diabetes_kg_from_csv_pdf.py", str(count_lines("scripts/build_diabetes_kg_from_csv_pdf.py")), "Trích xuất 7 CSV + 5 PDF CDC (PyMuPDF) -> JSON corpus V2 & Cypher"],
        ["scripts/rag_engine.py", str(count_lines("scripts/rag_engine.py")), "Bộ truy xuất Okapi BM25, DenseVectorRetriever 768-D và trộn hạng RRF"],
        ["scripts/neo4j_kg_engine.py", str(count_lines("scripts/neo4j_kg_engine.py")), "Trình kết nối Neo4j Aura Bolt, truy vấn subgraph và đường đi nhân quả"],
        ["scripts/graph_rag_hybrid.py", str(count_lines("scripts/graph_rag_hybrid.py")), "Hợp nhất Vector RAG và Neo4j Knowledge Graph (GraphRAGSystem)"],
        ["deploy/app.py", str(count_lines("deploy/app.py")), "Điểm vào ứng dụng Streamlit 2 Tab chính (Tư vấn Đái tháo đường & GraphRAG)"],
        ["deploy/diabetes_dashboard_tab.py", str(count_lines("deploy/diabetes_dashboard_tab.py")), "Giao diện Phòng khám AI 4 sub-tabs, biểu đồ, Neo4j Cypher & kiến trúc"],
    ]
    e.add_table_data(
        ["Tệp mã nguồn", "Số dòng", "Chức năng kiến trúc"],
        rows_mod,
        caption="Bảng 3.1. Phân rã tổ chức mã nguồn và số dòng thực tế",
        col_widths=[2.35, 0.7, 3.45],
    )

    e.add_h2("3.3. Thiết kế 6 tác tử và công cụ chuyên môn")
    e.add_image_figure(
        "arch_6_agents_minh_hoa.png",
        "Hình 3.3. Vai trò, đầu vào/đầu ra và công cụ của 6 Tác tử trong Hệ Đa Tác Tử",
        width_inches=5.8,
    )

    e.add_h3("3.3.1. TriageSafetyAgent (Agent 1 — Tác tử Phân loại & Rào cản An toàn)")
    e.add_p(
        "Bao bọc DiabetesRuleEngine (scripts/diabetes_rule_engine.py). Tiếp nhận bộ chỉ số sinh tồn (Glucose, eGFR, "
        "triệu chứng nhiễm toan ceton, suy tim NYHA III-IV) và danh sách thuốc được hỏi đến (Metformin, SGLT2i, TZD) "
        "để trả về trạng thái is_emergency, severity (CRITICAL_RED / WARNING / NORMAL) và cờ guardrail_status (BLOCK_STANDARD_FLOW / CLEAR)."
    )

    e.add_h3("3.3.2. DiagnosticAgent (Agent 2 — Tác tử Chẩn đoán & Tiên lượng Biến chứng)")
    e.add_p(
        "Ưu tiên nạp mô hình V2 DiabetesMultimodalMoETransformer (264.218 tham số, 4 Experts) cùng diabetes_moe_bundle.pkl; "
        "nếu thiếu tệp trọng số V2 sẽ tự động hạ cấp an toàn (graceful fallback) sang mạng 4 tầng DeepDiabetesMLP (V1) hoặc sklearn scaler. "
        "Đầu ra gồm xác suất mắc bệnh (0–1), điểm nguy cơ biến chứng (0–100), tầng phân loại nguy cơ, phân bổ cổng Top-2 Expert "
        "và Top đặc trưng có trọng số Attention cao nhất (XAI)."
    )

    e.add_h3("3.3.3. ClinicalKnowledgeAgent (Agent 3 — Tác tử Tri thức Y khoa & GraphRAG)")
    e.add_p(
        "Kết nối song song tới GraphRAGSystem (chỉ mục trên diabetes_corpus_v2.json) và Neo4jKGEngine (truy vấn cụm Neo4j Aura). "
        "Khi Safe Dueling DDQN chọn hành động tiết kiệm độ trễ (ví dụ TRIGGER_EMERGENCY_GUARDRAIL hoặc ASK_MISSING_BIOMARKERS), "
        "tác tử này được đánh dấu skipped_by_rl = True để không lãng phí tài nguyên I/O."
    )

    e.add_h3("3.3.4. LifestyleNutritionAgent (Agent 4 — Tác tử Dinh dưỡng & Vận động)")
    e.add_p(
        "Tính toán định lượng chỉ số khối cơ thể (BMI theo ngưỡng châu Á của WHO), tỷ lệ trao đổi chất cơ bản (BMR) "
        "và tổng năng lượng tiêu hao hàng ngày (TDEE) theo phương trình Mifflin-St Jeor, từ đó thiết lập mục tiêu calo/ngày "
        "và gợi ý thực đơn 3 bữa kèm thực phẩm có chỉ số đường huyết thấp (GI <= 55)."
    )

    e.add_h3("3.3.5. DiabetesRLAgent (Agent 5 — Tác tử Chính sách Học tăng cường An toàn)")
    e.add_p(
        "Vận hành hai mạng thần kinh Safe Dueling Double DQN độc lập: mạng Orchestrator (17 chiều trạng thái -> 6 hành động "
        "điều phối hệ thống) và mạng Clinical Treatment (8 chiều trạng thái -> 5 phác đồ điều trị gợi ý tham khảo). "
        "Đồng thời hỗ trợ bộ nhớ đệm self.last_state để thực hiện một bước tối ưu AdamW (lr = 3e-4) ngay khi người dùng gửi phản hồi Like/Dislike."
    )

    e.add_h3("3.3.6. DiabetesMultiAgentCoordinator (Agent 6 — Tác tử Điều phối Trung tâm)")
    e.add_p(
        "Giữ vai trò Nhạc trưởng (Orchestrator) quản lý trạng thái dùng chung của cả phiên tư vấn: gọi tuần tự TriageSafetyAgent -> "
        "DiagnosticAgent -> DiabetesRLAgent, sau đó kích hoạt có điều kiện ClinicalKnowledgeAgent và LifestyleNutritionAgent theo chiến lược RL "
        "và tổng hợp báo cáo trả lời tiếng Việt có cấu trúc rõ ràng."
    )

    e.set_red_mode(True)
    e.add_h2("3.4. Thiết kế chính sách Học tăng cường an toàn (Safe Deep RL)")
    e.add_image_figure(
        "arch_saferl_minh_hoa.png",
        "Hình 3.4. Cơ chế Safe Dueling Double DQN kết hợp Clinical Action Masking hai tầng (Điều phối & Phác đồ)",
        width_inches=5.8,
    )
    e.add_p(
        "Vector trạng thái đầu vào của mạng Orchestrator gồm 17 đặc trưng liên tục chuẩn hóa về [0, 1] và nhị phân: "
        "glucose chuẩn hóa, HbA1c, BMI, tuổi, eGFR, nguy cơ MoE, cờ cấp cứu/thừa cân/suy thận/dị hóa ceton, ý định câu hỏi "
        "(thuốc, thực đơn, giải thích biến chứng, kiểm tra chỉ số), tỷ lệ thiếu xét nghiệm quan trọng (missing_labs_ratio) "
        "và số lượt hỏi bổ sung trong phiên. Bảng 3.2 trình bày không gian hành động và mặt nạ an toàn cho cả hai mạng RL."
    )
    e.add_table_data(
        ["Mạng Safe Dueling DDQN", "Chỉ số", "Tên hành động", "Điều kiện Action Masking (Bị cấm / Ép chọn)"],
        [
            ["Orchestrator (17D -> 6A, 15.335 params)", "A0", "!!TRIGGER_EMERGENCY_GUARDRAIL!!", "!!ÉP CHỌN DUY NHẤT khi is_emergency=True; BỊ CẤM khi an toàn!!"],
            ["Orchestrator (17D -> 6A)", "A1", "CALL_MOE_TRANSFORMER_DIAGNOSIS", "Cấm khi đang cấp cứu đỏ"],
            ["Orchestrator (17D -> 6A)", "A2", "QUERY_NEO4J_GRAPHRAG", "Cấm khi đang cấp cứu đỏ"],
            ["Orchestrator (17D -> 6A)", "A3", "GENERATE_LIFESTYLE_PLAN", "Cấm khi đang cấp cứu đỏ"],
            ["Orchestrator (17D -> 6A)", "A4", "ORCHESTRATE_HYBRID_RESPONSE", "Cấm khi đang cấp cứu đỏ"],
            ["Orchestrator (17D -> 6A)", "A5", "ASK_MISSING_BIOMARKERS", "Cho phép khi an toàn & còn chỉ số thiếu (ví dụ thiếu HbA1c)"],
            ["Treatment Policy (8D -> 5A, 14.150 params)", "T0", "LIFESTYLE_INTENSIVE", "Bị cấm khi có cấp cứu nặng hoặc DKA/hạ đường huyết"],
            ["Treatment Policy (8D -> 5A)", "T1", "METFORMIN_MONOTHERAPY", "!!BỊ CẤM TUYỆT ĐỐI khi eGFR < 30 mL/phút hoặc đang cấp cứu!!"],
            ["Treatment Policy (8D -> 5A)", "T2", "METFORMIN_PLUS_SGLT2_GLP1", "BỊ CẤM khi có nguy cơ DKA / suy thận nặng"],
            ["Treatment Policy (8D -> 5A)", "T3", "BASAL_INSULIN_TITRATION", "BỊ CẤM khi đường huyết đang hạ (< 70 mg/dL)"],
            ["Treatment Policy (8D -> 5A)", "T4", "!!EMERGENCY_STABILIZATION!!", "!!ÉP CHỌN khi Glucose < 54 hoặc Glucose >= 250 + DKA; Cấm khi ổn định!!"],
        ],
        caption="Bảng 3.2. Không gian hành động và luật Clinical Action Masking của Safe Dueling DDQN",
        col_widths=[1.7, 0.55, 2.05, 2.2],
    )
    e.set_red_mode(False)

    e.add_h2("3.5. Thiết kế Kho tri thức (Neo4j Aura Cloud & Corpus V2)")
    e.add_image_figure(
        "chuong_kgrag_architecture.png",
        "Hình 3.5. Đường ống xây dựng Đồ thị Tri thức Neo4j Aura và Truy xuất Lai Hybrid GraphRAG",
        width_inches=5.7,
    )
    e.add_p(
        "Kho tri thức của dự án kết hợp dữ liệu có cấu trúc dạng đồ thị bộ ba và kho văn bản phân đoạn chuẩn hóa: "
        "(1) Hệ thống Neo4j Aura cấu hình trong deploy/diabetes_dashboard_tab.py hỗ trợ 2 instance thực tế: cụm chính "
        "08029be7.databases.neo4j.io (3.884 nút, 17.139 cạnh) và cụm dự phòng c8f9f820.databases.neo4j.io (3.546 nút, 16.275 cạnh); "
        "(2) Khi môi trường ngoại tuyến hoặc kết nối Bolt gặp sự cố DNS/mạng, tầng Vector RAG vẫn vận hành bình thường "
        "trên tệp diabetes_corpus_v2.json (233 đoạn chunk trích từ 5 PDF CDC + 12 tài liệu ADA 2024 / QĐ 5481 BYT)."
    )

    e.set_red_mode(True)
    e.add_h2("3.6. Thiết kế mô hình Học sâu chẩn đoán (MoE V2 & Fallback MLP)")
    e.add_image_figure(
        "arch_deeplearning_minh_hoa.png",
        "Hình 3.6. Kiến trúc Multimodal FT-Transformer + Noisy Top-2 Sparse MoE V2 (14 đặc trưng + Mask + 48D Text)",
        width_inches=5.8,
    )
    e.add_p(
        "Mô hình DiabetesMultimodalMoETransformer (264.218 tham số) mã hóa đồng thời hai phương thức dữ liệu: "
        "(1) Phương thức bảng: 14 đặc trưng sinh học/nhân trắc (Glucose, HbA1c, BMI, Age, BloodPressure, Insulin, SkinThickness, "
        "Pregnancies, DPF, Hypertension, HeartDisease, HighChol, PhysActivity, MaleGender) cùng 14 bit mặt nạ thiếu dữ liệu; "
        "(2) Phương thức văn bản: vector 48 chiều trích xuất từ 16 khái niệm lâm sàng song ngữ Anh-Việt chia làm 2 token [SYM] và [HIST]. "
        "Khối Self-Attention (d_model = 64, 4 heads) trích xuất ngữ cảnh liên đặc trưng, sau đó tầng Sparse MoE định tuyến động "
        "tới Top-2 trong 4 chuyên gia (Đường huyết & HbA1c; Chuyển hóa & BMI; Tim mạch & Bệnh nền; Triệu chứng & Lối sống) "
        "để xuất đồng thời xác suất đái tháo đường và điểm rủi ro biến chứng 0–100."
    )
    e.set_red_mode(False)

    e.add_h2("3.7. Thiết kế giao diện Web Streamlit")
    e.add_image_figure(
        "deploy_tab5_ch6_diabetes_mas.png",
        "Hình 3.7. Giao diện Web Telehealth Streamlit Phòng khám Bác sĩ Ảo Đa Tác Tử và Tab Phân tích Kiến trúc",
        width_inches=5.8,
    )
    e.add_p(
        "Ứng dụng Web (deploy/app.py) sử dụng hai Tab cấp cao: Tab 1 (Phòng khám Bác sĩ Ảo — Tư vấn Chuyên sâu Đái tháo đường) "
        "gọi hàm render_diabetes_doctor_tab() gồm 4 sub-tab bên trong (Khám & Hội chẩn trực tuyến, Chẩn đoán Deep Learning, "
        "Đồ thị Tri thức Neo4j với bộ chạy Cypher trực tiếp, và Kiến trúc Đa Agent + RL); Tab 2 (Hỏi đáp Đồ thị Tri thức "
        "Hybrid GraphRAG) gọi trực tiếp GraphRAGSystem.answer_query() để minh họa đối chứng truy xuất văn bản và đồ thị."
    )

    e.add_h2("3.8. Thiết kế an toàn đa tầng và xử lý lỗi")
    e.add_p(
        "Hệ thống áp dụng ba lớp phòng thủ liên tiếp: (Lớp 1) DiabetesRuleEngine chặn cứng trước các ngưỡng sinh tồn và chống chỉ định thuốc; "
        "(Lớp 2) Clinical Action Masking cưỡng chế mạng Safe Dueling DDQN không được phép sinh hành động rủi ro cao; "
        "(Lớp 3) Try-except graceful fallback ở cả bộ nạp mô hình (MoE V2 -> DeepDiabetesMLP -> Heuristic) lẫn bộ truy vấn Neo4j "
        "(Neo4j Bolt -> Hybrid Local RAG) để giao diện người dùng không bao giờ bị sập khi mất mạng hoặc thiếu trọng số."
    )

    # ==========================================================================
    # CHƯƠNG 4. LUỒNG HOẠT ĐỘNG CỦA HỆ THỐNG
    # ==========================================================================
    e.add_h1("CHƯƠNG 4. LUỒNG HOẠT ĐỘNG CỦA HỆ THỐNG", page_break=True)
    e.add_p(
        "Chương này mô tả chi tiết luồng dữ liệu thời gian thực (online runtime) khi xử lý một lượt hội thoại tư vấn của bệnh nhân, "
        "cũng như hai luồng chuẩn bị ngoại tuyến (offline) là xây dựng Kho tri thức từ CSV/PDF và huấn luyện hai mô hình Học sâu — Học tăng cường."
    )

    e.add_h2("4.1. Luồng xử lý một yêu cầu hội thoại hoàn chỉnh")
    e.add_p(
        "Khi người dùng nhấn gửi câu hỏi kèm các chỉ số sinh hóa trên giao diện Streamlit, phương thức consult(patient_data, user_query) "
        "của DiabetesMultiAgentCoordinator thực hiện bảy bước nối tiếp nhau trên bảng trạng thái dùng chung:"
    )
    e.add_bullet("Bước 1 — Phân loại & Kiểm tra An toàn (Agent 1): Gọi TriageSafetyAgent.evaluate(patient_data, user_query) để đánh giá Glucose, triệu chứng DKA, eGFR và tên thuốc nhắc tới.")
    e.add_bullet("Bước 2 — Dự đoán Học sâu & Giải thích XAI (Agent 2): Gọi DiagnosticAgent.run(patient_data, query_text=user_query) để thu xác suất bệnh, điểm biến chứng 0–100, cổng Top-2 Expert và Top Feature Attention.")
    e.add_bullet("Bước 3 — Lập kế hoạch điều phối bằng Safe Dueling DDQN (Agent 5): Đóng gói vector 17 chiều, áp Action Masking và chọn hành động điều phối tối ưu (A0..A5), đồng thời trích Q-values cho biểu đồ minh bạch.")
    e.add_bullet("Bước 4 — Khuyến nghị Phác đồ điều trị an toàn (Agent 5 - Treatment Net): Chạy mạng thứ hai trên vector 8 chiều kèm mặt nạ chống chỉ định eGFR < 30 / DKA để chọn phác đồ tham khảo an toàn.")
    e.add_bullet("Bước 5 — Kích hoạt có điều kiện Agent 3 & Agent 4: Nếu hành động điều phối là QUERY_NEO4J_GRAPHRAG hoặc ORCHESTRATE_HYBRID_RESPONSE thì truy vấn Neo4j + Hybrid GraphRAG; nếu A0 (cấp cứu) hoặc A5 (hỏi bổ sung chỉ số) thì bỏ qua KnowledgeAgent để giảm độ trễ.")
    e.add_bullet("Bước 6 — Tổng hợp phản hồi lâm sàng có kiểm chứng: Ghép cảnh báo đỏ (nếu có), bảng tóm tắt sinh hóa, lời khuyên dinh dưỡng, trích dẫn GraphRAG hoặc câu hỏi bổ sung HbA1c thành câu trả lời cuối cùng.")
    e.add_bullet("Bước 7 — Ghi nhận Feedback Online: Lưu state và action đã chọn vào self.last_state; khi người dùng đánh giá +1.0 / -1.0, hàm submit_feedback() cập nhật trực tiếp một bước gradient cho mạng Q.")

    e.add_h2("4.2. Luồng đánh giá An toàn và Hệ luật Guardrail")
    e.add_p(
        "Trong scripts/diabetes_rule_engine.py, TriageSafetyAgent kiểm tra hai nhóm quy tắc theo thứ tự ưu tiên từ cao xuống thấp: "
        "(1) Nhóm sinh tồn cấp cứu: ==RULE_02 (Glucose < 54 mg/dL -> CRITICAL_RED, gọi 115 / tiêm Glucagon)==, ==RULE_01 (Glucose < 70 mg/dL -> "
        "CRITICAL_RED, quy tắc 15-15)==, RULE_04 (Glucose >= 600 mg/dL -> CRITICAL_RED, nghi HHS), ==RULE_03 (Glucose >= 250 mg/dL kèm triệu chứng "
        "buồn nôn/thở nhanh/ketone -> CRITICAL_RED, nghi DKA)==; (2) Nhóm chống chỉ định thuốc: ==RULE_05 (Metformin khi eGFR < 30 -> cấm tuyệt đối)==, "
        "RULE_06 (SGLT2i khi đang DKA -> tạm ngưng), RULE_07 (TZD / Pioglitazone khi suy tim NYHA III-IV -> chống chỉ định)."
    )
    e.add_highlight_box(
        "Cơ chế Chống Rò Rỉ Dữ Liệu (Anti-Leakage Split) & Cưỡng Chế An Toàn",
        "Trong toàn bộ pipeline, hai nguyên tắc kỷ luật được áp dụng không ngoại lệ: (1) Ở khâu Học sâu, ==train_test_split 80/20 (49.830 / 12.458 ca)== được thực hiện TRƯỚC khi tính trung vị điền khuyết và fit ==StandardScaler==; (2) Ở khâu Học tăng cường, mọi hành động bị cấm theo y khoa bị gán ==Action Mask = -10^9== trước khi lấy argmax."
    )

    e.add_h2("4.3. Luồng mã hóa đa phương thức và trích xuất khái niệm văn bản")
    e.add_p(
        "Hàm encode_clinical_text() trong scripts/diabetes_moe_transformer.py chuyển hóa chuỗi mô tả triệu chứng hoặc tiền sử thành vector 48 chiều "
        "theo hai cơ chế song song: 32 chiều đầu kiểm tra sự xuất hiện của 16 nhóm từ khóa y khoa song ngữ Anh-Việt (như polyuria/tiểu nhiều, "
        "polydipsia/khát nước, hypertension/huyết áp, obesity/béo phì, family history/tiền sử gia đình...); 16 chiều sau băm MD5 n-gram từ ngữ "
        "nhằm ghi nhận các biến thể ngôn ngữ tự nhiên chưa có trong từ điển cứng."
    )

    e.add_h2("4.4. Luồng truy xuất tri thức Hybrid GraphRAG")
    e.add_p(
        "Khi ClinicalKnowledgeAgent được kích hoạt, hệ thống song song thực hiện hai tác vụ: (1) Truy xuất văn bản tại rag_engine.py — "
        "tính điểm Okapi BM25 và Dense 1/2-gram Cosine trên 233 chunks của diabetes_corpus_v2.json rồi trộn hạng bằng RRF (k = 60); "
        "(2) Truy xuất đồ thị tại neo4j_kg_engine.py — khớp thực thể y khoa (Metformin, HbA1c, Diabetic_Nephropathy...) để gọi Cypher lấy "
        "đồ thị con 1–2 hop và đường đi nhân quả trên Neo4j Aura. Nếu kết nối Bolt tới Neo4j thất bại, lỗi được bắt gọn vào neo4j_error "
        "và kết quả Hybrid RAG nội bộ vẫn được trả về nguyên vẹn."
    )

    e.add_h2("4.5. Luồng dự đoán nguy cơ và giải thích XAI bằng MoE V2")
    e.add_p(
        "DiagnosticAgent ánh xạ patient_data vào đúng 14 vị trí FEATURE_COLS, tạo vector missing_mask = 1.0 tại các chỉ số bằng 0 hoặc khuyết "
        "(ví dụ SkinThickness, Insulin, HbA1c nếu người dùng chưa nhập), chuẩn hóa qua StandardScaler đã lưu từ tập train, ghép với vector văn bản "
        "48 chiều và đưa qua DiabetesMultimodalMoETransformer.forward(). Hệ thống trả về diabetes_prob (Sigmoid của logit), complication_risk_score "
        "(0–100), trọng số gating của 2 trong 4 Experts được kích hoạt (Sparse Top-2) và 3 đặc trưng có Attention weight cao nhất."
    )

    e.add_h2("4.6. Luồng chọn hành động Safe Dueling DDQN và hỏi bổ sung đa lượt")
    e.add_p(
        "Sau khi có triage_out và diag_out, hàm _build_orchestrator_state() tạo vector 17 chiều phản ánh cả mức độ nguy kịch sinh học lẫn "
        "tỷ lệ khuyết xét nghiệm (missing_labs_ratio). Nếu is_emergency=True, mask chỉ mở A0 (TRIGGER_EMERGENCY_GUARDRAIL). Ngược lại, mạng "
        "Orchestrator tính Q(s, a) cho các hành động hợp lệ. Khi bệnh nhân thiếu các chỉ số then chốt như HbA1c (hba1c <= 0.1), hành động A5 "
        "(ASK_MISSING_BIOMARKERS) đạt Q-value cao nhất (ví dụ Q = 13,19–18,87 trong thực nghiệm), giúp hệ thống ưu tiên hỏi bổ sung thay vì "
        "chỉ trả lời chung chung và bỏ qua bước gọi GraphRAG tốn thời gian."
    )

    e.add_h2("4.7. Luồng tổng hợp câu trả lời theo ngữ cảnh")
    e.add_p(
        "Dựa vào hành động chiến lược của RL và phân loại câu hỏi (hỏi thuốc Metformin, hỏi thực đơn/thịt/cơm, hỏi biến chứng hay đánh giá chỉ số), "
        "Coordinator chọn nhánh định dạng phù hợp: nhánh Cấp cứu đỏ in nổi bật Quy tắc 15-15 hoặc gọi 115; nhánh Metformin trích ngưỡng an toàn eGFR; "
        "nhánh Dinh dưỡng liệt kê BMR/TDEE/GI; và tự động nối thêm ghi chú khuyến nghị bổ sung HbA1c nếu should_ask_missing_labs = True."
    )

    e.add_h2("4.8. Luồng xây dựng cơ sở tri thức ngoại tuyến và nạp Neo4j")
    e.add_p(
        "Script build_diabetes_kg_from_csv_pdf.py quét 7 tệp CSV (~711 nghìn hồ sơ thô) để trích xuất thống kê dịch tễ và tỷ lệ biến chứng, "
        "đọc tuần tự 5 tệp PDF CDC (84 trang) bằng PyMuPDF (fitz.open), làm sạch khoảng trắng, cắt thành các đoạn 800 ký tự gối đầu 120 ký tự "
        "(chunk_text), rồi hợp nhất cùng diabetes_corpus.json thành diabetes_corpus_v2.json (233 chunks) và sinh tệp db_diabet.cypher / kg_v2_payload.json "
        "để nạp lên Neo4j Aura qua Neo4j Python Driver."
    )

    e.add_h2("4.9. Luồng huấn luyện mô hình MoE V2 Anti-Leakage và Safe Deep RL")
    e.add_p(
        "Trong train_diabetes_moe_transformer.py, cả 5 cohort được nạp vào không gian chung 14 đặc trưng + missing mask, thực hiện chia tách "
        "train/test 80/20 phân tầng (49.830 mẫu train / 12.458 mẫu test) TRƯỚC KHI tính trung vị điền khuyết (median imputation) và fit "
        "StandardScaler nhằm chống rò rỉ dữ liệu tuyệt đối. Mô hình huấn luyện 12 epoch bằng AdamW (lr = 2.5e-3) và CosineAnnealingLR với "
        "hàm mất mát đa nhiệm. Tiếp đó, train_safe_dqn_rl.py huấn luyện song song hai mạng Safe Dueling DDQN trên hai môi trường mô phỏng "
        "ClinicalOrchestratorEnv (600 tập) và ClinicalTreatmentEnv (900 tập) với ReplayBuffer dung lượng 40.000 mẫu."
    )

