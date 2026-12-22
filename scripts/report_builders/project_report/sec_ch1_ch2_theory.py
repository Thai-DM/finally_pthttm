# -*- coding: utf-8 -*-
"""Chương 1 (Giới thiệu bài toán) & Chương 2 (Cơ sở lý thuyết) — 100% Project-specific."""


def build_ch1_and_ch2(e):
    # ==========================================================================
    # CHƯƠNG 1. GIỚI THIỆU BÀI TOÁN
    # ==========================================================================
    e.add_h1("CHƯƠNG 1. GIỚI THIỆU BÀI TOÁN", page_break=True)
    e.add_p(
        "Báo cáo này trình bày toàn bộ quá trình phân tích, thiết kế, cài đặt và đánh giá thực nghiệm cho đồ án "
        "\"Hệ đa tác tử thông minh hỗ trợ chẩn đoán, tiên lượng và tư vấn bệnh đái tháo đường\" trong khuôn khổ học phần "
        "Phát triển các Hệ thống Thông minh. Hệ thống kết hợp sáu tác tử chuyên môn làm việc trên trạng thái dùng chung "
        "(Shared State), điều phối linh hoạt bằng Học tăng cường sâu an toàn (Safe Dueling Double DQN với Action Masking), "
        "tích hợp mô hình Học sâu đa phương thức Multimodal FT-Transformer + Noisy Top-2 Sparse MoE V2, "
        "cơ chế truy xuất lai Hybrid GraphRAG (Neo4j Aura + Okapi BM25 + Dense Cosine RRF) và Hệ luật an toàn lâm sàng."
    )

    e.add_h2("1.1. Bối cảnh và lý do chọn đề tài")
    e.add_p(
        "Đái tháo đường (Diabetes Mellitus) là bệnh rối loạn chuyển hóa mạn tính phổ biến nhất hiện nay, đòi hỏi theo dõi "
        "đồng thời nhiều chỉ số sinh hóa (Glucose đói, HbA1c, BMI, huyết áp, độ lọc cầu thận eGFR), triệu chứng lâm sàng, "
        "bệnh lý nền tim mạch và tuân thủ phác đồ điều trị dài hạn theo khuyến cáo của Hiệp hội Đái tháo đường Hoa Kỳ (ADA 2024) "
        "và Bộ Y tế Việt Nam (Quyết định 5481/QĐ-BYT).",
        bold_prefix="Nhu cầu hỗ trợ quyết định lâm sàng:"
    )
    e.add_p(
        "Việc ứng dụng một mô hình ngôn ngữ lớn (LLM) đơn lẻ hoặc một bộ phân loại đơn lẻ vào tư vấn bệnh đái tháo đường "
        "bộc lộ bốn hạn chế lớn: (1) dễ sinh nội dung không có căn cứ (hallucination) khi hỏi về chống chỉ định thuốc; "
        "(2) không tự tính được xác suất nguy cơ hay điểm biến chứng từ chỉ số sinh hóa thực tế; (3) không xử lý được kịch bản "
        "thiếu xét nghiệm quan trọng như HbA1c để chủ động hỏi bổ sung đa lượt; và (4) thiếu cơ chế rào cản cứng (hard guardrail) "
        "để chặn kịp thời các tình huống nguy kịch như hạ đường huyết nặng (< 54 mg/dL) hoặc chống chỉ định Metformin khi eGFR < 30."
    )

    e.add_h2("1.2. Phát biểu bài toán")
    e.add_p(
        "Bài toán được phát biểu như sau: Cho đầu vào tại một lượt tư vấn gồm hồ sơ sinh hóa - lâm sàng của bệnh nhân "
        "(có thể đầy đủ hoặc bị khuyết một số chỉ số như HbA1c, Insulin, eGFR) và câu hỏi tiếng Việt (hoặc tiếng Anh) "
        "của người dùng, hãy xây dựng một hệ đa tác tử thông minh có khả năng:"
    )
    e.add_bullet("Kiểm tra tức thời các điều kiện cấp cứu và chống chỉ định thuốc dựa trên ==hệ luật tất định (RULE_01..RULE_07)== trước mọi suy luận mềm.")
    e.add_bullet("Phân tích đồng thời dữ liệu bảng 14 đặc trưng kèm mặt nạ thiếu dữ liệu và tín hiệu văn bản để ước lượng ==xác suất đái tháo đường, điểm biến chứng (0–100) và phân bổ chuyên gia (XAI)==.")
    e.add_bullet("Truy xuất tri thức y khoa có trích dẫn nguồn từ đồ thị tri thức Neo4j và kho văn bản phân đoạn chuẩn hóa ADA 2024 / CDC.")
    e.add_bullet("Quyết định chiến lược điều phối 6 tác tử và khuyến nghị phác đồ bằng ==Safe Dueling Double DQN kèm Action Masking sao cho tỷ lệ vi phạm an toàn đạt 0,0%==, đồng thời hỗ trợ hỏi bổ sung khi thiếu chỉ số và học trực tuyến từ phản hồi người dùng.")

    e.add_highlight_box(
        "Điểm nhấn đột phá của Đồ án (Phiên bản V2 so với V1)",
        "Hệ thống nâng cấp đồng bộ hai trụ cột cốt lõi: (1) Thay MLP đơn lẻ trên Pima (768 ca) bằng ==Multimodal FT-Transformer + Noisy Top-2 Sparse MoE (264.218 tham số)== huấn luyện trên ==62.288 hồ sơ hợp nhất từ 5 cohort (ROC-AUC 0,9305)==; và (2) Thay Tabular Q-Learning rời rạc (từng vi phạm an toàn 45,2%) bằng ==Safe Dueling Double DQN + Clinical Action Masking đạt 0,0% vi phạm an toàn==."
    )

    e.add_h2("1.3. Mục tiêu và phạm vi")
    e.add_h3("1.3.1. Mục tiêu")
    e.add_bullet("Xây dựng hoàn chỉnh kiến trúc 6 tác tử chuyên biệt trên trạng thái dùng chung: TriageSafetyAgent, DiagnosticAgent, ClinicalKnowledgeAgent, LifestyleNutritionAgent, DiabetesRLAgent và DiabetesMultiAgentCoordinator.")
    e.add_bullet("Huấn luyện và đánh giá mô hình Multimodal FT-Transformer + Noisy Top-2 Sparse MoE (4 Experts, 264.218 tham số) trên tập hợp nhất 5 bộ dữ liệu lâm sàng công khai (62.288 bản ghi sau lấy mẫu) kèm fallback DeepDiabetesMLP.")
    e.add_bullet("Thiết kế và huấn luyện hai mạng Safe Dueling Double DQN + Clinical Action Masking (Orchestrator 17 chiều / 6 hành động và Clinical Treatment 8 chiều / 5 hành động).")
    e.add_bullet("Xây dựng kho tri thức y khoa từ 7 tệp CSV, 5 tài liệu PDF chính thức của CDC và 12 tài liệu ADA 2024 / QĐ 5481 BYT; đồng bộ Neo4j Aura và triển khai giao diện Web Streamlit hai tab.")

    e.add_h3("1.3.2. Phạm vi")
    e.add_p(
        "Hệ thống là sản phẩm nghiên cứu học thuật phục vụ hỗ trợ tham khảo thông tin sức khỏe và trình diễn công nghệ "
        "Hệ đa tác tử; mọi cảnh báo cấp cứu hoặc gợi ý phác đồ không thay thế chỉ định trực tiếp của bác sĩ chuyên khoa. "
        "Các số liệu kiểm chứng trong báo cáo được đo đạc trên tập kiểm thử tách biệt (anti-leakage split), môi trường mô phỏng "
        "lâm sàng và các kịch bản chạy thử thực tế trên mã nguồn của dự án."
    )

    e.add_h2("1.4. Dữ liệu sử dụng")
    e.add_p(
        "Hệ thống sử dụng ba nhóm nguồn dữ liệu độc lập phục vụ lần lượt cho nhánh Học sâu chẩn đoán, nhánh Kho tri thức GraphRAG "
        "và nhánh Học tăng cường an toàn. Bảng 1.1 tổng hợp các tệp dữ liệu bảng hiện có trong thư mục datasets/ (kiểm đếm trực tiếp từ đĩa)."
    )

    e.add_table_data(
        ["STT", "Tệp dữ liệu (datasets/)", "Số dòng", "Số cột", "Dung lượng", "Vai trò trong dự án"],
        [
            ["1", "diabetes_pima.csv", "768", "9", "23,5 KB", "Cohort Pima Biometric (train/eval MoE V2 & baseline V1)"],
            ["2", "diabetes_early_stage_symptoms.csv", "520", "17", "33,9 KB", "Cohort triệu chứng sớm (Polyuria, Polydipsia...)"],
            ["3", "diabetes_iraqi_lab_hba1c_renal.csv", "1.000", "14", "48,4 KB", "Cohort xét nghiệm phòng lab (HbA1c, Urea, Creatinine)"],
            ["4", "diabetes_prediction_100k.csv", "100.000", "9", "3.721,1 KB", "Cohort EHR 100k (lấy mẫu 35.000 ca cho MoE V2)"],
            ["5", "diabetes_brfss_binary_253k.csv", "253.680", "22", "22.205,2 KB", "Cohort CDC BRFSS (lấy mẫu 25.000 ca cho MoE V2)"],
            ["6", "diabetes_brfss_012_253k.csv", "253.680", "22", "22.205,2 KB", "Cohort BRFSS đa mức 0/1/2 (nạp kho tri thức thống kê)"],
            ["7", "diabetes_130_us_hospitals.csv", "101.766", "50", "18.710,3 KB", "Hồ sơ 130 bệnh viện Mỹ (tổng hợp tri thức thuốc & tái nhập viện)"],
            ["8", "diabetic_data_hospital.csv", "768", "9", "23,3 KB", "Bản sao tương thích schema Pima cho luồng huấn luyện V1"],
        ],
        caption="Bảng 1.1. Thống kê các tệp dữ liệu bảng CSV trong dự án",
        col_widths=[0.45, 2.05, 0.75, 0.6, 0.85, 1.8],
    )

    e.add_p(
        "Đối với nhánh tri thức y khoa phi cấu trúc và bán cấu trúc, script build_diabetes_kg_from_csv_pdf.py trích xuất "
        "trực tiếp 5 tài liệu PDF chính thức của CDC (tổng cộng 84 trang PDF) bằng thư viện PyMuPDF (fitz) và hợp nhất "
        "cùng 12 tài liệu chuẩn hóa ADA 2024 / Quyết định 5481/QĐ-BYT (diabetes_corpus.json) để sinh ra kho văn bản phân đoạn "
        "diabetes_corpus_v2.json (233 đoạn chunk, mỗi đoạn tối đa 800 ký tự, gối đầu 120 ký tự) cùng đồ thị bộ ba JSON và Cypher."
    )

    e.add_table_data(
        ["STT", "Tài liệu nguồn (datasets/pdfs/ & JSON)", "Số trang / Mục", "Dung lượng", "Nội dung tri thức trích xuất"],
        [
            ["1", "CDC_4_Steps_Manage_Diabetes_For_Life.pdf", "20 trang", "1.214,4 KB", "4 bước tự quản lý đường huyết, dinh dưỡng, vận động"],
            ["2", "CDC_Diabetes_Kickstart_Healthy_Eating.pdf", "2 trang", "374,2 KB", "Hướng dẫn chia khẩu phần đĩa ăn lành mạnh"],
            ["3", "CDC_National_Diabetes_Statistics_2020.pdf", "32 trang", "767,9 KB", "Báo cáo thống kê dịch tễ đái tháo đường CDC 2020"],
            ["4", "CDC_National_Diabetes_Statistics_2024.pdf", "15 trang", "5.586,2 KB", "Báo cáo thống kê dịch tễ và biến chứng CDC 2024"],
            ["5", "CDC_Preventing_Type2_Diabetes.pdf", "15 trang", "440,6 KB", "Dự phòng tiền đái tháo đường và giảm cân an toàn"],
            ["6", "diabetes_corpus.json (ADA 2024 & BYT 5481)", "12 tài liệu", "13,6 KB", "Ngưỡng chẩn đoán, quy tắc 15-15, chống chỉ định eGFR"],
            ["7", "diabetes_corpus_v2.json (Kho hợp nhất)", "233 chunks", "243,8 KB", "Chỉ mục hybrid cho BM25 + Dense Vector GraphRAG"],
        ],
        caption="Bảng 1.2. Nguồn tài liệu PDF và kho văn bản tri thức GraphRAG",
        col_widths=[0.45, 2.25, 0.85, 0.85, 2.1],
    )

    # ==========================================================================
    # CHƯƠNG 2. CƠ SỞ LÝ THUYẾT
    # ==========================================================================
    e.add_h1("CHƯƠNG 2. CƠ SỞ LÝ THUYẾT", page_break=True)
    e.add_p(
        "Chương này trình bày nền tảng lý thuyết của các công nghệ cốt lõi được hiện thực hóa trực tiếp trong dự án, "
        "từ mô hình tác tử và hệ đa tác tử điều phối bằng Học tăng cường sâu, đến truy xuất lai Hybrid GraphRAG, "
        "học sâu dữ liệu bảng đa phương thức FT-Transformer + Sparse MoE và rào cản luật an toàn lâm sàng."
    )

    e.add_h2("2.1. Khái niệm Agent và khung mô tả PEAS")
    e.add_p(
        "Theo định nghĩa kinh điển của Russell & Norvig, một tác tử (Agent) là thực thể nhận biết môi trường thông qua "
        "bộ cảm biến (Sensors) và tác động trở lại môi trường thông qua cơ cấu chấp hành (Actuators) nhằm tối đa hóa "
        "độ đo hiệu năng (Performance Measure). Khung PEAS (Performance - Environment - Actuators - Sensors) của hệ đa tác tử "
        "chẩn đoán và tư vấn tiểu đường được đặc tả tại Bảng 2.1."
    )
    e.add_table_data(
        ["Thành phần PEAS", "Đặc tả trong dự án Hệ Đa Tác Tử Bệnh Đái Tháo Đường"],
        [
            ["Performance (P)", "An toàn lâm sàng tuyệt đối (0% vi phạm luật cấp cứu & chống chỉ định), độ chính xác chẩn đoán (ROC-AUC 0.9305), độ trung thực tri thức (Faithfulness 0.9375), tối ưu độ trễ qua bỏ qua agent không cần thiết."],
            ["Environment (E)", "Phiên hội thoại bệnh nhân đa lượt trên Streamlit Web App, hồ sơ sinh hóa 14 chiều (có thể khuyết dữ liệu), đồ thị tri thức Neo4j Aura và kho văn bản CDC/ADA 2024."],
            ["Actuators (A)", "Cảnh báo đỏ cấp cứu 15-15, kết quả chẩn đoán MoE V2 + XAI, trích dẫn GraphRAG, thực đơn calo/GI, câu hỏi bổ sung chỉ số còn thiếu, cập nhật trọng số RL từ nút phản hồi."],
            ["Sensors (S)", "Chuỗi truy vấn tiếng Việt/Anh của người dùng, vector chỉ số sinh hóa (Glucose, HbA1c, BMI, Age, BP, eGFR, Ketone, NYHA), phản hồi Like/Dislike (+1.0 / -1.0)."],
        ],
        caption="Bảng 2.1. Mô hình PEAS của hệ thống đa tác tử tư vấn tiểu đường",
        col_widths=[1.5, 5.0],
    )

    e.add_h2("2.2. Hệ đa tác tử (Multi-Agent System)")
    e.add_p(
        "Hệ đa tác tử (MAS) chia nhỏ một bài toán y khoa phức tạp thành nhiều tác tử chuyên biệt, mỗi tác tử nắm giữ một năng lực "
        "tính toán riêng (kiểm luật, học sâu bảng, đồ thị tri thức, tính dinh dưỡng, chính sách RL) và giao tiếp thông qua bộ điều phối. "
        "Cách tiếp cận này giải quyết triệt để sự mong manh của kiến trúc đơn khối: một lỗi ở kết nối Neo4j không làm sập bước đánh giá "
        "sinh hóa của DiagnosticAgent hay lớp chặn cấp cứu của TriageSafetyAgent."
    )

    e.add_h2("2.3. Các mô hình điều phối Agent")
    e.add_p(
        "Trong thực tế triển khai MAS có ba mô hình điều phối chính: (1) Chuỗi tuần tự cố định (Pipeline) luôn gọi mọi tác tử "
        "bất kể câu hỏi đơn giản hay nguy kịch; (2) Điều phối phân cấp dùng LLM Planner (tốn chi phí token và độ trễ cao); và "
        "(3) Điều phối điều kiện dựa trên Học tăng cường an toàn kết hợp Guardrail ưu tiên — chính là mô hình dự án lựa chọn. "
        "Ở đây, TriageSafetyAgent luôn chạy đầu tiên; nếu không có cấp cứu đỏ, DiabetesRLAgent lượng hóa trạng thái 17 chiều để chọn "
        "đúng tập con tác tử cần kích hoạt."
    )

    e.add_h2("2.4. Trạng thái dùng chung (Shared State / Blackboard)")
    e.add_p(
        "Kiến trúc Blackboard cho phép các tác tử đọc và ghi vào một cấu trúc dữ liệu tập trung mà không cần gọi chéo hỗn loạn. "
        "Trong DiabetesMultiAgentCoordinator, bảng đen phiên làm việc chứa patient_data, triage_out, diag_out, kg_out, nutrition_out, "
        "rl_expl (trạng thái và Q-values của Orchestrator), treatment_rl (chính sách điều trị) và self.last_state phục vụ cập nhật RL trực tuyến."
    )

    e.add_h2("2.5. Công cụ (Tool Use)")
    e.add_p(
        "Mỗi tác tử chỉ phát huy hiệu quả khi được trang bị công cụ xác định (deterministic & neural tools) thay vì suy đoán thuần chữ: "
        "TriageSafetyAgent sử dụng DiabetesRuleEngine (7 luật ADA/BYT); DiagnosticAgent sử dụng mô hình PyTorch Sparse MoE V2 / DeepDiabetesMLP; "
        "ClinicalKnowledgeAgent sử dụng Neo4jKGEngine (Cypher) và GraphRAGSystem; LifestyleNutritionAgent sử dụng công thức chuyển hóa BMR/TDEE "
        "Mifflin-St Jeor và bảng chỉ số đường huyết (GI); DiabetesRLAgent sử dụng hai mạng SafeDuelingDQN."
    )

    e.add_h2("2.6. Retrieval-Augmented Generation (RAG) & Hybrid RRF")
    e.add_h3("2.6.1. Chỉ mục từ khóa Okapi BM25")
    e.add_p(
        "Thay vì chỉ dựa vào vector thưa TF-IDF truyền thống, module rag_engine.py cài đặt trực tiếp thuật toán xếp hạng xác suất "
        "Okapi BM25 với siêu tham số chuẩn k1 = 1.5 và b = 0.75 nhằm chống thiên lệch độ dài văn bản (dài nhưng loãng từ khóa):"
    )
    e.add_math_block(
        r"\mathrm{BM25}(q, d) = \sum_{t \in q} \mathrm{IDF}(t) \cdot \frac{f(t, d) \cdot (k_1 + 1)}{f(t, d) + k_1 \cdot \left(1 - b + b \cdot \frac{|d|}{\mathrm{avgdl}}\right)}",
        eq_num="2.1",
    )
    e.add_h3("2.6.2. Biểu diễn Dense n-gram Cosine và Reciprocal Rank Fusion (RRF)")
    e.add_p(
        "Song song với BM25, lớp DenseVectorRetriever ánh xạ câu truy vấn tiếng Việt/Anh không phụ thuộc tải trọng số mạng ngoài "
        "bằng băm đặc trưng 1-gram và 2-gram (dimension = 768) chuẩn hóa L2, đo độ tương đồng Cosine. Thứ hạng từ BM25 và Dense Vector "
        "được trộn bền vững qua công thức Reciprocal Rank Fusion (RRF, k = 60):"
    )
    e.add_math_block(
        r"\mathrm{RRF}(d) = \sum_{m \in \{\mathrm{BM25}, \mathrm{Dense}\}} \frac{1}{k + \mathrm{rank}_m(d)}",
        eq_num="2.2",
    )

    e.add_h2("2.7. Đồ thị tri thức (Knowledge Graph) và GraphRAG")
    e.add_p(
        "Đồ thị tri thức biểu diễn tri thức y khoa dưới dạng tập hợp các bộ ba có hướng G = (V, E) với mỗi cạnh là (head, relation, tail), "
        "ví dụ (Metformin, CONTRAINDICATED_IN, Severe_CKD_eGFR_Under_30). Trong graph_rag_hybrid.py, truy vấn đồ thị Neo4j trả về các nút lân cận "
        "1–2 bước (subgraph) và đường đi nhân quả giữa thực thể y khoa, sau đó hợp nhất ngữ cảnh với văn bản từ rag_engine.py "
        "để nâng độ phủ (Recall) và độ trung thực (Faithfulness)."
    )

    e.add_h2("2.8. Rào cản an toàn (Guardrails) và Safety Agent")
    e.add_p(
        "Trong y tế tự động hóa, hệ thống áp dụng nguyên tắc ==Safety-First (An toàn là tối thượng)==: tác tử kiểm soát an toàn chạy trước tiên với độ ưu tiên cao nhất "
        "(pre-emptive guardrail). Nếu đường huyết đo được ==< 54 mg/dL (Hạ đường huyết nặng độ 2)== hoặc có ==nhiễm toan ceton (DKA >= 250 mg/dL kèm triệu chứng)==, "
        "hoặc người dùng hỏi dùng thuốc chống chỉ định (==eGFR < 30 với Metformin==), luồng suy luận thông thường lập tức bị phong tỏa hoặc ghi đè."
    )

    e.add_h2("2.9. Tổng hợp phản hồi có kiểm chứng (Grounded Synthesis)")
    e.add_p(
        "Thay vì gọi API LLM đám mây bên ngoài có thể phát sinh ảo giác hoặc rò rỉ dữ liệu bệnh nhân, bộ điều phối tổng hợp câu trả lời "
        "theo kiến trúc Grounded Clinical Synthesis: ghép kết quả định lượng từ MoE V2, các đoạn văn bản y khoa truy xuất từ GraphRAG "
        "cùng phác đồ an toàn được Action Masking cho phép, đảm bảo 100% nhận định lâm sàng đều bám dữ liệu đầu vào."
    )

    e.set_red_mode(True)
    e.add_h2("2.10. Học sâu dữ liệu bảng đa phương thức (FT-Transformer + Sparse MoE)")
    e.add_p(
        "Các mô hình MLP cổ điển (như DeepDiabetesMLP 4 tầng với BatchNorm + Dropout của phiên bản V1) xử lý kém khi kết hợp nhiều nguồn "
        "dữ liệu khác schema hoặc bị khuyết nhiều cột xét nghiệm. Phiên bản V2 sử dụng kiến trúc Multimodal FT-Transformer kết hợp "
        "Noisy Top-2 Sparse Mixture-of-Experts: mỗi chỉ số bảng trong 14 đặc trưng và mặt nạ thiếu tương ứng (14 bit missing mask) "
        "cùng 2 token ngữ nghĩa văn bản ([SYM], [HIST] trích từ vector băm 48 chiều của câu mô tả lâm sàng) được chiếu thành chuỗi token "
        "không gian d = 64, qua Multi-Head Self-Attention (4 heads) để tính trọng số chú ý giải thích được (XAI). Sau đó, lớp Sparse MoE "
        "chọn Top-2 trong 4 Expert chuyên biệt kèm tổn thất cân bằng tải (Load Balancing Loss):"
    )
    e.add_math_block(
        r"G(x) = \mathrm{Softmax}\!\left(\mathrm{TopK}\!\left(x W_g + \epsilon \cdot \mathrm{Softplus}(x W_{\mathrm{noise}}),\, k=2\right)\right), \quad y = \sum_{i=1}^{4} G(x)_i E_i(x)",
        eq_num="2.3",
    )
    e.add_math_block(
        r"\mathcal{L}_{\mathrm{total}} = \mathrm{BCEWithLogits}(\hat{y}_{\mathrm{cls}}, y) + 0.08 \cdot \mathrm{MSE}(\hat{y}_{\mathrm{sev}}, y_{\mathrm{sev}}) + 0.02 \cdot N_{\mathrm{exp}} \sum_{i=1}^{N_{\mathrm{exp}}} f_i \cdot P_i",
        eq_num="2.4",
    )

    e.add_h2("2.11. Học tăng cường sâu an toàn (Safe Dueling Double DQN & Action Masking)")
    e.add_p(
        "Khác với Tabular Q-Learning rời rạc 16 trạng thái dễ bùng nổ chiều khi thêm chỉ số lâm sàng mới, mô hình Safe Dueling Double DQN "
        "tách hàm giá trị hành động thành giá trị trạng thái V(s) và lợi thế tương đối A(s, a), đồng thời dùng mạng Target Network đồng bộ "
        "định kỳ (120 bước) để chọn-và-đánh-giá tách rời (Double DQN), tối ưu bằng Smooth L1 Loss:"
    )
    e.add_math_block(
        r"Q_{\theta}(s, a) = V_{\theta}(s) + \left(A_{\theta}(s, a) - \frac{1}{|\mathcal{A}|}\sum_{a'} A_{\theta}(s, a')\right)",
        eq_num="2.5",
    )
    e.add_math_block(
        r"y_t = r_t + \gamma \max_{a' \in \mathcal{M}(s_{t+1})} Q_{\theta^-}\!\left(s_{t+1},\, \mathrm{argmax}_{a'' \in \mathcal{M}(s_{t+1})} Q_{\theta}(s_{t+1}, a'')\right)",
        eq_num="2.6",
    )
    e.add_p(
        "Điểm then chốt của Safe Deep RL là cơ chế Clinical Action Masking: trước khi lấy argmax, mọi hành động bị cấm lâm sàng "
        "(ví dụ cho Metformin khi eGFR < 30 hoặc không gọi cấp cứu khi có báo động đỏ) bị gán mặt nạ giá trị -10^9, "
        "bảo đảm tác tử không bao giờ chọn hành động nguy hiểm cả khi huấn luyện lẫn khi suy luận thực tế."
    )
    e.set_red_mode(False)

    e.add_h2("2.12. Hệ dựa trên luật (Rule-Based System)")
    e.add_p(
        "Hệ dựa trên luật gồm các mệnh đề điều kiện tất định IF (tiền đề sinh hóa / thuốc) THEN (kết luận / cảnh báo bắt buộc). "
        "Trong dự án, Rule Engine không tách rời mà đóng vai trò lá chắn tuyến đầu và là đầu vào tạo mặt nạ an toàn cho Safe Deep RL. "
        "Bảng 2.2 ánh xạ trực tiếp các khái niệm lý thuyết trên vào đúng các module mã nguồn của dự án."
    )
    e.add_table_data(
        ["Thành phần lý thuyết", "Hiện thực hóa trong dự án", "Tệp mã nguồn chính"],
        [
            ["Hệ luật an toàn (Rule Guardrail)", "7 luật lâm sàng (Hạ đường huyết <70/<54, DKA >=250, HHS >=600, eGFR <30, NYHA III-IV)", "scripts/diabetes_rule_engine.py"],
            ["FT-Transformer + Sparse MoE V2", "Multi-Head Self-Attention + Noisy Top-2 Gating (4 Experts) + Missing Mask", "scripts/diabetes_moe_transformer.py"],
            ["Safe Dueling Double DQN", "Mạng Orchestrator (17D -> 6 hành động) & Treatment (8D -> 5 phác đồ) + Masking", "scripts/diabetes_safe_dqn_rl.py"],
            ["Hybrid GraphRAG (BM25 + Dense + KG)", "Okapi BM25 + 1/2-gram Cosine + RRF + Neo4j Aura Cypher Subgraph", "scripts/rag_engine.py, graph_rag_hybrid.py"],
            ["Hệ 6 tác tử & Blackboard", "Triage, Diagnostic, Knowledge, Nutrition, RLAgent, Coordinator", "scripts/diabetes_multi_agent_system.py"],
            ["Giao diện Telehealth & Dashboard", "Streamlit 2 Tab chính & 4 Sub-tabs hiển thị trực quan", "deploy/app.py, diabetes_dashboard_tab.py"],
        ],
        caption="Bảng 2.2. Ánh xạ từ cơ sở lý thuyết sang mã nguồn thực tế của dự án",
        col_widths=[1.85, 2.75, 1.9],
    )

