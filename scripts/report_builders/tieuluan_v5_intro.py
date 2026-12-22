"""
Module: tieuluan_v5_intro.py
Mục đích: Viết lại toàn bộ Phần Mở đầu cho phiên bản V5 FINAL:
- Đồng bộ hóa toàn diện phản ánh đúng cấu trúc 5 chương nghiên cứu + Kết luận và Hướng phát triển + Tài liệu tham khảo.
- Loại bỏ hoàn toàn các văn phong lặp (ví dụ: 'Mục tiêu lý thuyết: Mục tiêu nghiên cứu lý thuyết...', 'Mục tiêu thực nghiệm: Mục tiêu thực nghiệm đối sánh...').
- Văn phong học thuật, gãy gọn, chuẩn mực.
"""

import docx
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

COLOR_TEXT = RGBColor(0x1F, 0x29, 0x37)
COLOR_HEADING_1 = RGBColor(0x1E, 0x3A, 0x8A)
COLOR_HEADING_2 = RGBColor(0x1D, 0x4E, 0xD8)

def rewrite_introduction_v5(doc):
    """Xóa bỏ phần Mở đầu cũ và tái cấu trúc hoàn toàn Phần Mở đầu chuẩn mực V5"""
    print("   [Intro V5] Bắt đầu rà soát và cấu trúc lại Phần Mở đầu...")

    # 1. Tìm vị trí tiêu đề MỞ ĐẦU và vị trí kết thúc phần Mở đầu (trước CHƯƠNG 1)
    idx_intro = None
    idx_ch1_start = None

    for i, p in enumerate(doc.paragraphs):
        txt = p.text.strip()
        if txt == "MỞ ĐẦU" and idx_intro is None:
            idx_intro = i
        elif txt.startswith("CHƯƠNG 1.") and idx_ch1_start is None:
            idx_ch1_start = i

    assert idx_intro is not None, "Không tìm thấy tiêu đề 'MỞ ĐẦU' trong tài liệu!"
    assert idx_ch1_start is not None, "Không tìm thấy CHƯƠNG 1 trong tài liệu!"

    print(f"   [Intro V5] Vị trí MỞ ĐẦU: P{idx_intro}, Bắt đầu CHƯƠNG 1: P{idx_ch1_start}")

    # Xóa các đoạn văn cũ giữa Mở đầu và Chương 1
    p_intro = doc.paragraphs[idx_intro]
    for i in range(idx_ch1_start - 1, idx_intro, -1):
        p_del = doc.paragraphs[i]._p
        p_del.getparent().remove(p_del)

    # Chuẩn hóa định dạng tiêu đề MỞ ĐẦU
    p_intro.style = 'Heading 1'
    p_intro.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_intro.paragraph_format.space_before = Pt(18)
    p_intro.paragraph_format.space_after = Pt(8)
    p_intro.paragraph_format.keep_with_next = True
    p_intro.paragraph_format.page_break_before = True  # Đảm bảo MỞ ĐẦU luôn bắt đầu ở đầu trang mới!
    for r in p_intro.runs:
        r.font.name = 'Times New Roman'
        r.font.size = Pt(16)
        r.bold = True
        r.font.color.rgb = COLOR_HEADING_1

    # Tạo các đoạn văn mới ngay sau P_intro
    curr = p_intro._p

    def insert_p(text, bold_prefix="", style='Normal', space_before=2, space_after=4, is_bullet=False):
        nonlocal curr
        new_p = doc.add_paragraph(style='List Bullet' if is_bullet else style)
        new_p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if not is_bullet else WD_ALIGN_PARAGRAPH.LEFT
        new_p.paragraph_format.space_before = Pt(space_before)
        new_p.paragraph_format.space_after = Pt(space_after)
        new_p.paragraph_format.line_spacing = 1.3
        new_p.text = ""

        if bold_prefix:
            r_pre = new_p.add_run(bold_prefix + " ")
            r_pre.font.name = 'Times New Roman'
            r_pre.font.size = Pt(12)
            r_pre.bold = True
            r_pre.font.color.rgb = COLOR_TEXT

        r = new_p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)
        r.font.color.rgb = COLOR_TEXT

        curr.addnext(new_p._p)
        curr = new_p._p
        return new_p

    def insert_h2(text):
        nonlocal curr
        new_p = doc.add_paragraph(style='Heading 2')
        new_p.paragraph_format.space_before = Pt(14)
        new_p.paragraph_format.space_after = Pt(4)
        new_p.paragraph_format.keep_with_next = True
        new_p.text = ""
        r = new_p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(13.5)
        r.bold = True
        r.font.color.rgb = COLOR_HEADING_2
        curr.addnext(new_p._p)
        curr = new_p._p
        return new_p

    # --- 1. LÝ DO CHỌN ĐỀ TÀI ---
    insert_h2("1. Lý do chọn đề tài")
    insert_p(
        "Trí tuệ Nhân tạo (Artificial Intelligence - AI) và Học máy (Machine Learning - ML) hiện diện như những trụ cột công nghệ định hình "
        "toàn diện kỷ nguyên cách mạng công nghiệp lần thứ tư. Từ các thuật toán phân loại kinh điển trên dữ liệu dạng bảng, các mô hình học sâu "
        "thị giác máy tính (Computer Vision), mô hình xử lý chuỗi ngôn ngữ tự nhiên và chuỗi thời gian (NLP & Time-Series), cho đến làn sóng "
        "kết hợp giữa Đồ thị Tri thức (Knowledge Graph - KG) và Mô hình Sinh Tăng cường Truy xuất (Retrieval-Augmented Generation - RAG), "
        "AI đã tiến hóa vượt bậc từ các hệ thống chuyên gia rời rạc thành các kiến trúc thông minh có khả năng suy luận đa thể thức."
    )
    insert_p(
        "Tuy nhiên, sự phổ biến của các thư viện cấp cao như Scikit-Learn, TensorFlow, Keras hay PyTorch vô hình trung tạo ra một rào cản nhận thức: "
        "người học và kỹ sư phát triển thường xem các mô hình như những 'hộp đen' (Black Box), gọi hàm thực thi mà không thấu suốt bản chất giải tích "
        "của các phép biến đổi tensor, cơ chế lan truyền ngược (Backpropagation) hay đạo hàm ma trận. Bên cạnh đó, các mô hình ngôn ngữ lớn (LLM) hiện đại "
        "dù có năng lực sinh văn bản ấn tượng nhưng lại đối mặt với thách thức chí mạng về hiện tượng ảo giác (Hallucination) và thiếu khả năng suy luận "
        "nhân quả đa chặng khi áp dụng vào các miền nghiệp vụ trọng yếu như Y tế và Tài chính."
    )
    insert_p(
        "Để làm chủ toàn diện công nghệ, việc nắm vững tiến trình phát triển và mối liên hệ kế thừa giữa các lớp kiến trúc là yêu cầu tiên quyết:",
        bold_prefix="Tầm quan trọng của tính kế thừa kiến trúc:"
    )
    insert_p(
        "1. Machine Learning cơ bản & MLP: Mạng nơ-ron truyền thẳng (Multilayer Perceptron - MLP) đặt nền móng toán học cho việc xấp xỉ các hàm phi tuyến "
        "trên dữ liệu dạng bảng (Tabular Data) thông qua các phép chiếu đại số tuyến tính và hàm kích hoạt.",
        is_bullet=True
    )
    insert_p(
        "2. Thị giác máy tính với CNN: Mạng nơ-ron tích chập (Convolutional Neural Network - CNN) giải quyết bài toán bùng nổ tham số bằng cách khai thác "
        "tính tương quan không gian cục bộ (Spatial Locality) và tính bất biến tịnh tiến thông qua phép tích chập và gom cụm (Pooling).",
        is_bullet=True
    )
    insert_p(
        "3. Dữ liệu tuần tự với RNN & LSTM: Mạng nơ-ron tái diễn (Recurrent Neural Network - RNN) và Bộ nhớ Dài-Ngắn hạn (LSTM) thiết lập cơ chế "
        "bộ nhớ phản hồi theo thời gian, kiểm soát dòng thông tin qua hệ thống cổng nhằm mô hình hóa ngữ cảnh phụ thuộc dài hạn.",
        is_bullet=True
    )
    insert_p(
        "4. Đồ thị Tri thức & Retrieval-Augmented Generation (Knowledge Graph, RAG & GraphRAG): Kết hợp tri thức biểu tượng (Symbolic AI) có cấu trúc "
        "với AI kết nối (Connectionist AI), neo dữ kiện thực tế vào đồ thị trên Neo4j Aura Cloud, cung cấp khả năng truy xuất đa chặng, "
        "truy vết nguồn gốc và giảm thiểu tối đa hiện tượng ảo giác thông tin.",
        is_bullet=True
    )
    insert_p(
        "Xuất phát từ yêu cầu kết nối chặt chẽ giữa lý thuyết toán học hàn lâm và thực nghiệm công nghệ hiện đại, đề tài 'Nghiên cứu lý thuyết và thực nghiệm "
        "đối sánh các kiến trúc mô hình Trí tuệ Nhân tạo: Từ Machine Learning cơ bản, Convolutional Neural Network, Recurrent Neural Network "
        "đến Knowledge Graph và Retrieval-Augmented Generation' được thực hiện nhằm hệ thống hóa nền tảng toán học, xây dựng các mô hình minh họa từ đầu (Scratch), "
        "khảo sát các framework công nghiệp (Keras, PyTorch, Neo4j) và thiết kế hệ thống hỗ trợ ra quyết định thông minh đa miền."
    )

    # --- 2. MỤC TIÊU CỦA TIỂU LUẬN ---
    insert_h2("2. Mục tiêu của tiểu luận")
    insert_p("Tiểu luận xác định và hoàn thành ba nhóm mục tiêu trọng tâm sau:")
    insert_p(
        "Hệ thống hóa toàn diện tiến trình 70 năm lịch sử AI; mổ xẻ tường minh các công thức toán học "
        "(lan truyền xuôi, hàm mất mát, lan truyền ngược đạo hàm ma trận, cập nhật trọng số) của các kiến trúc MLP, CNN, RNN/LSTM; "
        "phân tích nền tảng đại số đồ thị (Ma trận kề, Ma trận Laplacian, PageRank, Personalized PageRank, thuật toán nhúng TransE) "
        "và cơ chế sinh tăng cường truy xuất kết hợp (Hybrid GraphRAG với thuật toán Reciprocal Rank Fusion - RRF).",
        bold_prefix="1. Mục tiêu lý thuyết:",
        is_bullet=True
    )
    insert_p(
        "Khảo sát và đối sánh định lượng trên 6 bộ dữ liệu học máy chuẩn mực (Breast Cancer, Wine Quality, MNIST, Fashion-MNIST, "
        "SMS Spam, Jena Climate) và 3 miền dữ liệu đồ thị tri thức (Y tế Đái tháo đường ADA 2024, Cổ phiếu VN30, Thị trường Vàng SJC & Vĩ mô). "
        "Xây dựng và đối sánh các phiên bản Scratch (NumPy thuần), Keras/TensorFlow và PyTorch; mở rộng các kiến trúc mạng nơ-ron sâu "
        "(Deep MLP 6 tầng, Deep CNN 8 tầng, Deep LSTM 6 tầng, và Mạng nơ-ron chấm điểm quan hệ đồ thị Deep KG Scoring 6 tầng gồm 8,497 tham số); "
        "đo đạc định lượng các chỉ số Accuracy, Precision, Recall, F1-Score, MSE/MAE/RMSE, Hit Rate, Faithfulness và Latency; "
        "diễn giải khách quan, trung thực mọi kết quả thực nghiệm.",
        bold_prefix="2. Mục tiêu thực nghiệm:",
        is_bullet=True
    )
    insert_p(
        "Đóng gói toàn bộ các mô hình học máy, học sâu và hệ thống GraphRAG kết nối Cơ sở dữ liệu Đồ thị Neo4j Aura Cloud "
        "thành ứng dụng Web Dashboard tương tác trên nền tảng Streamlit, phục vụ tra cứu tri thức y tế, phân tích tài chính và thử nghiệm suy luận thời gian thực.",
        bold_prefix="3. Mục tiêu triển khai:",
        is_bullet=True
    )

    # --- 3. ĐỐI TƯỢNG VÀ PHẠM VI NGHIÊN CỨU ---
    insert_h2("3. Đối tượng và phạm vi nghiên cứu")
    insert_p(
        "Các mô hình toán học và giải thuật trong học máy, học sâu và biểu diễn tri thức đồ thị: "
        "Mô hình hồi quy Logistic, Multilayer Perceptron (MLP); Mạng tích chập (CNN); Mạng tái diễn Elman (Simple RNN) và Bộ nhớ dài-ngắn hạn (LSTM); "
        "Mô hình Đồ thị Tri thức gán nhãn (Labeled Property Graph - LPG), ma trận Laplacian đồ thị, thuật toán PageRank, PPR, mô hình nhúng TransE; "
        "Hệ thống RAG đa kênh (Okapi BM25, Dense Vector Cosine Similarity, Cypher Graph Traversal, thuật toán RRF); "
        "và Mạng nơ-ron chấm điểm quan hệ sâu (Deep KG Relational Scoring Network).",
        bold_prefix="Đối tượng nghiên cứu:"
    )
    insert_p(
        "Báo cáo hoàn thiện trọn vẹn toàn bộ 5 chương nghiên cứu (từ Chương 1 đến hết Chương 5) kèm phần Kết luận chung và Tài liệu tham khảo. "
        "Về dữ liệu thực nghiệm, nghiên cứu giới hạn trên các bộ dữ liệu công chuẩn mực có quy mô phù hợp nhằm đảm bảo tính khả thi tính toán, "
        "đồng thời tích hợp dữ liệu hướng dẫn lâm sàng y tế (ADA 2024, Bộ Y tế Việt Nam) và dữ liệu tài chính vĩ mô Việt Nam (VN30, SJC, Nghị định 24). "
        "Mọi kết quả đo lường được đối chiếu minh bạch với mã nguồn và môi trường chạy thực tế.",
        bold_prefix="Phạm vi nghiên cứu:"
    )

    # --- 4. PHƯƠNG PHÁP NGHIÊN CỨU ---
    insert_h2("4. Phương pháp nghiên cứu")
    insert_p("Tiểu luận áp dụng phương pháp luận nghiên cứu kết hợp chặt chẽ giữa suy diễn toán học hình thức và thực nghiệm khoa học định lượng:")
    insert_p(
        "Tổng hợp và chuẩn hóa toán học từ các giáo trình và công trình kinh điển (Russell & Norvig [1], Goodfellow et al. [2], "
        "Bishop [3], LeCun et al. [4], Hochreiter & Schmidhuber [5], Bordes et al. [18], Lewis et al. [19], Edge et al. [20]). "
        "Mọi công thức đều được mổ xẻ tường minh về không gian vector, kích thước tensor, ma trận Jacobian và cơ chế gradient.",
        bold_prefix="1. Phương pháp nghiên cứu lý thuyết:",
        is_bullet=True
    )
    insert_p(
        "Thiết lập môi trường kiểm thử nhất quán, cố định seed ngẫu nhiên và bảo toàn quy tắc chống rò rỉ dữ liệu (Data Leakage Prevention). "
        "Đối sánh công bằng giữa các cài đặt Scratch (NumPy) và các thư viện chuẩn (Keras, PyTorch). Báo cáo phân biệt minh bạch giữa "
        "các mô hình huấn luyện end-to-end và các mô hình prototype minh họa giải thuật (như CNN Scratch dùng bộ lọc cố định).",
        bold_prefix="2. Phương pháp thực nghiệm đối sánh:",
        is_bullet=True
    )
    insert_p(
        "Thu thập và trực quan hóa các chỉ số đo lường hiệu năng (Accuracy, Precision, Recall, F1-Score, MSE, MAE), ma trận nhầm lẫn (Confusion Matrix), "
        "đường cong hội tụ hàm mất mát, và phân tích các trường hợp baseline đặc thù (như Persistence baseline trong chuỗi khí tượng).",
        bold_prefix="3. Phương pháp phân tích định lượng:",
        is_bullet=True
    )
    insert_p(
        "Xây dựng bản thể học hình thức (Ontology Schema), chuẩn hóa dữ liệu thực tế thành các bộ ba $(h, r, t)$ và lưu trữ trên Neo4j Aura Cloud. "
        "Thiết kế đường ống truy xuất kết hợp (Hybrid Retrieval) qua RRF và đánh giá định lượng độ trung thực (Faithfulness) trên tập kịch bản chuyên ngành.",
        bold_prefix="4. Phương pháp kỹ thuật đồ thị và RAG:",
        is_bullet=True
    )

    # --- 5. CẤU TRÚC TIỂU LUẬN ---
    insert_h2("5. Cấu trúc tiểu luận")
    insert_p(
        "Tiểu luận học phần 'Phát triển Hệ thống Thông minh' được kết cấu khoa học thành 6 chương nghiên cứu chính, "
        "kết thúc bằng phần Kết luận chung & Hướng phát triển và Danh mục Tài liệu tham khảo chuẩn mực:"
    )
    insert_p(
        "Chương 1. Lịch sử phát triển của Trí tuệ Nhân tạo: Trình bày bức tranh toàn cảnh hơn 70 năm lịch sử AI từ hội nghị Dartmouth 1956, "
        "hai cuộc khủng hoảng 'Mùa đông AI', sự trỗi dậy của Machine Learning thống kê, bước ngoặt Deep Learning 2012, cho đến làn sóng "
        "Mô hình nền tảng (Foundation Models) và Hệ thống Tác tử Tự chủ (Agentic AI).",
        is_bullet=True
    )
    insert_p(
        "Chương 2. Các kỹ thuật Machine Learning cơ bản: Nghiên cứu lý thuyết học có giám sát, tiền xử lý dữ liệu dạng bảng (Breast Cancer, Wine Quality); "
        "phân tích toán học giải tích mạng MLP; mở rộng kiến trúc Deep MLP 6 tầng và biểu diễn giải tích hợp các hàm; "
        "thực nghiệm đối sánh Scratch, Keras, PyTorch và phân tích lỗi phân loại.",
        is_bullet=True
    )
    insert_p(
        "Chương 3. Convolutional Neural Network (CNN): Trình bày nguyên lý thị giác máy tính, bản chất tensor ảnh 2D, các phép toán tích chập, "
        "đệm, bước trượt, pooling và lan truyền ngược; mở rộng kiến trúc Deep CNN 8 tầng và hợp các hàm; thực nghiệm đối sánh trên MNIST và Fashion-MNIST; "
        "phân tích tính minh bạch của CNN Scratch và lý giải khoảng cách hiệu năng giữa các framework.",
        is_bullet=True
    )
    insert_p(
        "Chương 4. Recurrent Neural Network (RNN / LSTM): Phân tích đặc tính động học của dữ liệu chuỗi tuần tự; giải thuật BPTT và chứng minh toán học "
        "triệt tiêu/bùng nổ gradient; cơ chế cổng của LSTM và GRU; tiền xử lý chuỗi văn bản NLP (SMS Spam) và chuỗi khí tượng (Jena Climate); "
        "mở rộng kiến trúc Deep LSTM 6 tầng và hợp các hàm; phân tích chuyên sâu hiện tượng Persistence baseline vượt qua mô hình sâu trong dự báo ngắn hạn.",
        is_bullet=True
    )
    insert_p(
        "Chương 5. Knowledge Graph và Retrieval-Augmented Generation (RAG / GraphRAG): Xây dựng cơ sở lý thuyết đồ thị tri thức (LPG, ma trận Laplacian, "
        "PageRank, PPR, TransE) và mô hình sinh tăng cường truy xuất (Okapi BM25, Cosine Similarity, RRF); thiết kế đồ thị tri thức thực tế trên Neo4j Aura Cloud "
        "cho hai miền Y tế (Đái tháo đường ADA 2024) và Tài chính (VN30, Vàng SJC, FED, Nghị định 24); thiết kế Mạng nơ-ron chấm điểm quan hệ sâu "
        "Deep KG Scoring 6 tầng gồm 8,497 tham số; thực nghiệm benchmark đối sánh định lượng trên 20 kịch bản; và đóng gói ứng dụng Streamlit.",
        is_bullet=True
    )
    insert_p(
        "Chương 6. Hệ đa Agent Thông minh cho Bệnh Tiểu đường: Hiện thực hóa trọn vẹn đồ án tổng thể theo sơ đồ kiến trúc 8 khối từ hình vẽ trên bảng của Giảng viên hướng dẫn; tích hợp dữ liệu lâm sàng Pima Diabetes (datasets/diabetes_pima.csv), mô hình học sâu Deep MLP phân loại & dự đoán rủi ro, cơ sở tri thức Neo4j Aura Cloud GraphRAG, cùng cơ chế điều khiển kép thông minh giữa Rule Engine (Guardrails khẩn cấp) và Reinforcement Learning (Q-Learning) điều phối 5 tác tử chuyên biệt, đo đạc thực nghiệm đối sánh đa mô hình và triển khai giao diện Web Streamlit minh bạch với luồng suy luận Agent Reasoning Trace.",
        is_bullet=True
    )
    insert_p(
        "Kết luận và Hướng phát triển: Tổng kết toàn diện các kết quả nghiên cứu và thực nghiệm qua 5 chương; luận giải ý nghĩa kế thừa kiến trúc; "
        "đánh giá tính trung thực, khách quan và khả năng tái lập; nêu rõ các hạn chế về tài nguyên, quy mô dữ liệu và môi trường thử nghiệm; "
        "đồng thời hoạch định các hướng phát triển khả thi trong tương lai.",
        is_bullet=True
    )
    insert_p(
        "Tài liệu tham khảo: Danh mục 21 công trình khoa học, giáo trình kinh điển và văn kiện tiêu chuẩn được trích dẫn theo chuẩn IEEE.",
        is_bullet=True
    )

    print("   [Intro V5] ✅ Đã hoàn thành Phần Mở đầu hoàn chỉnh 5 chương V5!")
