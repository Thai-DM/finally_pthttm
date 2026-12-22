"""
Module: tieuluan_v5_conclusion.py
Xây dựng phần KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN cho phiên bản V5 FINAL:
- 5 phần học thuật hoàn chỉnh:
  1. Tổng kết các kết quả nghiên cứu đạt được qua 6 chương.
  2. So sánh và Luận giải Ý nghĩa Kiến trúc (MLP, CNN, RNN/LSTM, GraphRAG).
  3. Đánh giá Tính trung thực và Khả năng Tái lập Thực nghiệm (Reproducibility & Honesty).
  4. Những hạn chế của đề tài.
  5. Hướng phát triển tiếp theo.
- Loại bỏ hoàn toàn các cấu trúc diễn đạt lặp từ, đảm bảo ngôn ngữ khoa học gãy gọn và trung thực.
"""

def build_general_conclusion_v5(enricher):
    enricher.add_h1("KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")

    # 1. TỔNG KẾT
    enricher.add_h2("1. Tổng kết các kết quả nghiên cứu đạt được")
    enricher.add_p(
        "Báo cáo tiểu luận học phần 'Phát triển Hệ thống Thông minh' đã hoàn thành trọn vẹn và toàn diện các mục tiêu nghiên cứu "
        "đã đề ra từ Phần Mở đầu, bao quát hệ thống kiến thức từ nền tảng lịch sử, các mô hình học máy kinh điển đến các kiến trúc học sâu "
        "chuyên sâu và công nghệ đồ thị tri thức hiện đại. Các kết quả cụ thể bao gồm:"
    )
    enricher.add_bullet(
        "Tái hiện bức tranh phát triển hơn 70 năm của AI; mổ xẻ toán học hình thức tường minh "
        "của ba lớp mô hình nơ-ron cơ bản (MLP, CNN, RNN/LSTM) và cơ chế biểu diễn tri thức đồ thị kết hợp sinh tăng cường truy xuất (GraphRAG). "
        "Tất cả các mô hình mở rộng đều được đặc tả dưới dạng hợp các hàm toán học giải tích F(x) = (f_L o ... o f_1)(x) kèm bảng phân tích tensor chi tiết.",
        bold_prefix="1. Về mặt lý thuyết hàn lâm:"
    )
    enricher.add_bullet(
        "Khảo sát trên 6 bộ dữ liệu học máy chuẩn mực và 3 miền dữ liệu đồ thị tri thức. "
        "Xây dựng và đối chiếu các phiên bản cài đặt Scratch bằng NumPy, Keras/TensorFlow và PyTorch. Đo đạc các chỉ số hiệu năng chuẩn mực, "
        "phân tích lỗi phân loại và lý giải nguyên nhân chênh lệch giữa các thư viện cũng như giữa các mô hình học sâu và mô hình baseline.",
        bold_prefix="2. Về mặt thực nghiệm đối sánh:"
    )
    enricher.add_bullet(
        "Xây dựng ứng dụng Web Dashboard tương tác trên nền tảng Streamlit, kết nối trực tiếp "
        "với Cơ sở dữ liệu Đồ thị Neo4j Aura Cloud, cho phép trực quan hóa dữ liệu, dự báo chuỗi thời gian, phân loại văn bản/hình ảnh "
        "và tra cứu tri thức y tế, tài chính thời gian thực.",
        bold_prefix="3. Về mặt triển khai ứng dụng:"
    )
    enricher.add_bullet(
        "Hiện thực hóa trọn vẹn đồ án thực tế Hệ đa Agent Thông minh cho Bệnh Tiểu đường (Chương 6): "
        "kết nối trực tiếp cơ sở dữ liệu đồ thị Neo4j Aura Cloud, mô hình học sâu Deep MLP PyTorch đạt Accuracy 85.06% và ROC-AUC 91.33%, "
        "tích hợp cơ chế kiểm soát kép giữa Rule Engine y tế (ngăn chặn hạ đường huyết cấp tính < 70 mg/dL và chống chỉ định thuốc) "
        "và Tác tử Học tăng cường Q-Learning tối ưu hóa chính sách lựa chọn công cụ, "
        "triển khai trực quan trên Web Streamlit với luồng suy luận Agent Reasoning Trace minh bạch."
    )

    # 2. SO SÁNH VÀ LUẬN GIẢI
    enricher.add_h2("2. So sánh và Luận giải Ý nghĩa Kiến trúc (MLP, CNN, RNN/LSTM, GraphRAG)")
    enricher.add_p(
        "Qua quá trình nghiên cứu và thực nghiệm đối sánh, mỗi lớp kiến trúc mô hình thể hiện những ưu thế vượt trội trong miền ứng dụng "
        "phù hợp với giả định cấu trúc dữ liệu của nó:",
        bold_prefix="Luận giải tính phù hợp của từng lớp kiến trúc:"
    )
    enricher.add_bullet(
        "Phù hợp nhất cho dữ liệu dạng bảng (Tabular Data) với các đặc trưng độc lập tĩnh. "
        "Mạng MLP phụ thuộc vào kỹ thuật tiền xử lý (chuẩn hóa Z-score, mã hóa nhãn) và dễ gặp hiện tượng bùng nổ tham số khi số chiều đầu vào tăng cao.",
        bold_prefix="1. Multilayer Perceptron (MLP):"
    )
    enricher.add_bullet(
        "Là kiến trúc tối ưu cho dữ liệu có cấu trúc không gian 2D/3D (như hình ảnh thị giác). "
        "Nhờ phép chia sẻ trọng số (Weight Sharing) của các bộ lọc và trường tiếp nhận cục bộ (Local Receptive Fields), CNN giảm số lượng tham số "
        "hàng chục lần so với Dense thuần túy, đồng thời mang lại tính bất biến đối với các phép tịnh tiến nhỏ.",
        bold_prefix="2. Convolutional Neural Network (CNN):"
    )
    enricher.add_bullet(
        "Là lựa chọn hàng đầu cho dữ liệu có tính thứ tự và phụ thuộc thời gian (Văn bản NLP, Chuỗi thời gian khí tượng). "
        "Cơ chế cổng của LSTM và GRU giải quyết hiệu quả hiện tượng triệt tiêu gradient, cho phép nắm bắt phụ thuộc ngữ cảnh dài hạn mà MLP hay CNN khó đạt được.",
        bold_prefix="3. Recurrent Neural Network & LSTM:"
    )
    enricher.add_bullet(
        "Đại diện cho bước tiến quan trọng trong việc kết hợp AI kết nối và AI biểu tượng. "
        "Trong khi các mô hình nơ-ron thuần túy chỉ học phân bố xác suất nội tại của dữ liệu, GraphRAG neo các suy luận vào đồ thị tri thức thực tế, "
        "cho phép suy luận liên kết đa chặng (Multi-hop Reasoning), truy vết nguồn gốc minh bạch và kiểm soát các ràng buộc an toàn nghiêm ngặt.",
        bold_prefix="4. Knowledge Graph và GraphRAG:"
    )

    # 3. ĐÁNH GIÁ TÍNH TRUNG THỰC VÀ KHẢ NĂNG TÁI LẬP
    enricher.add_h2("3. Đánh giá Tính trung thực và Khả năng Tái lập Thực nghiệm")
    enricher.add_p(
        "Báo cáo tuân thủ nghiêm ngặt chuẩn mực đạo đức nghiên cứu khoa học và tính liêm chính học thuật (Academic Integrity). "
        "Các kết quả định lượng (Accuracy, Precision, Recall, F1-Score, MSE, MAE, Hit Rate, Faithfulness và Latency) "
        "phản ánh số liệu ghi nhận từ các đợt chạy thực nghiệm trên hệ thống với cấu hình phần cứng, siêu tham số và hạt giống ngẫu nhiên (random seeds) xác định. "
        "Nhóm nghiên cứu không xem lời khẳng định trong văn bản báo cáo là chứng cứ độc lập duy nhất; thay vào đó, toàn bộ mã nguồn mô hình, pipeline tiền xử lý, "
        "các sổ tay Jupyter Notebooks (`Chuong2_Machine_Learning.ipynb`, `Chuong3_CNN.ipynb`, `Chuong4_RNN.ipynb`, `Chuong5_KnowledgeGraph_RAG_Neo4j.ipynb`) "
        "và ứng dụng triển khai tương tác (`deploy/app.py`) đều được đóng gói hoàn chỉnh trong mã nguồn dự án để người đọc và hội đồng phản biện "
        "có thể trực tiếp thực thi, kiểm chứng độc lập và đối chiếu tính nhất quán với số liệu công bố:",
        bold_prefix="Minh bạch thực nghiệm và kiểm chứng độc lập qua mã nguồn:"
    )
    enricher.add_bullet(
        "Báo cáo nêu rõ việc triển khai CNN Scratch bằng NumPy trong Chương 3 sử dụng các bộ lọc tích chập "
        "cố định/ngẫu nhiên và chỉ huấn luyện tầng Dense phân loại. Độ chính xác 66.67% trên MNIST được phản ánh đúng với bản chất của một nguyên mẫu sư phạm minh họa, "
        "không ngộ nhận là một mô hình CNN huấn luyện end-to-end hoàn chỉnh.",
        bold_prefix="1. Về mô hình CNN Scratch:"
    )
    enricher.add_bullet(
        "Trong bài toán dự báo nhiệt độ Jena Climate, nhóm nghiên cứu ghi nhận trung thực "
        "kết quả Persistence baseline (MSE = 0.0164, MAE = 0.0962) có sai số thấp hơn mô hình LSTM (MSE = 0.0331 với Keras, 0.0189 với PyTorch). "
        "Hiện tượng này được luận giải thỏa đáng bằng quán tính nhiệt vật lý trong dự báo 1 bước thời gian ngắn, không cố tình thay đổi số liệu để làm đẹp kết quả.",
        bold_prefix="2. Khách quan về Persistence Baseline:",
        is_highlighted=True
    )
    enricher.add_bullet(
        "Bảng đối sánh Bảng 5.4 sử dụng đúng các giá trị đo đạc trên 20 kịch bản kiểm thử đa miền thực tế. "
        "Báo cáo phân định rõ ràng giữa việc 'không ghi nhận mâu thuẫn sự thật trên 20 câu hỏi kiểm thử' với tuyên bố lý thuyết, "
        "không khẳng định việc sử dụng đồ thị tri thức sẽ triệt tiêu 100% hiện tượng ảo giác trong mọi tình huống thực tế không giới hạn.",
        bold_prefix="3. Chuẩn xác về hiệu năng GraphRAG:"
    )
    enricher.add_bullet(
        "Mọi kết quả trong báo cáo đều được khuyến nghị xác minh trực tiếp bằng việc chạy mã nguồn thực thi trong môi trường ảo của dự án. "
        "Do tính chất ngẫu nhiên của việc phân chia dữ liệu, khởi tạo trọng số và độ trễ mạng WAN tới Neo4j Aura Cloud, "
        "các lần thực thi độc lập có thể xuất hiện độ lệch phương sai nhỏ; tuy nhiên, cấu trúc thuật toán, logic hợp các hàm toán học "
        "và xu thế tương quan giữa các phương pháp đều được phản ánh trung thực và hoàn toàn có thể kiểm chứng độc lập từ mã nguồn.",
        bold_prefix="4. Xác minh qua mã nguồn và phương sai môi trường:",
        is_highlighted=True
    )

    # 4. HẠN CHẾ
    enricher.add_h2("4. Những hạn chế của đề tài")
    enricher.add_p(
        "Mặc dù đã đạt được nhiều kết quả tích cực về cả lý thuyết lẫn thực nghiệm, đề tài vẫn tồn tại một số hạn chế khách quan cần được ghi nhận:"
    )
    enricher.add_bullet(
        "Do điều kiện phần cứng máy tính cá nhân tiêu chuẩn, các thí nghiệm học máy Scratch "
        "được thực hiện trên tập mẫu rút gọn (như 500 mẫu cho CNN Scratch) để đảm bảo thời gian chạy trong ngưỡng khả thi; "
        "chưa thể mở rộng kiểm thử trên các tập dữ liệu ảnh độ phân giải cao quy mô hàng triệu mẫu (như ImageNet).",
        bold_prefix="1. Giới hạn tài nguyên tính toán:"
    )
    enricher.add_bullet(
        "Chưa hoàn thiện mã nguồn giải tích đạo hàm ngược qua tầng tích chập 2D "
        "bằng NumPy thuần để cập nhật đồng thời cả kernel tích chập lẫn trọng số Dense.",
        bold_prefix="2. Chưa huấn luyện end-to-end CNN Scratch:"
    )
    enricher.add_bullet(
        "Bộ đo định lượng hiệu năng GraphRAG được khảo sát trên 20 kịch bản chuyên ngành (Diabetes, VN30, Gold). "
        "Quy mô tập kiểm thử này cung cấp bằng chứng định lượng ban đầu nhưng cần được mở rộng lên hàng nghìn truy vấn để đánh giá toàn diện hơn.",
        bold_prefix="3. Quy mô tập kiểm thử đồ thị hữu hạn:"
    )
    enricher.add_bullet(
        "Việc đo đạc độ trễ 84.5 ms mới dừng lại ở các truy vấn đơn luồng qua API Neo4j Aura Cloud; "
        "chưa thực hiện các bài kiểm tra chịu tải đồng thời quy mô lớn (Stress/Load Testing) để đo throughput p95/p99 khi có hàng nghìn người dùng truy cập.",
        bold_prefix="4. Chưa kiểm thử chịu tải phân tán:"
    )

    # 5. HƯỚNG PHÁT TRIỂN
    enricher.add_h2("5. Hướng phát triển tiếp theo")
    enricher.add_p(
        "Từ các kết quả và hạn chế đã phân tích, nhóm nghiên cứu đề xuất các hướng mở rộng và hoàn thiện trong tương lai:"
    )
    enricher.add_bullet(
        "Xây dựng và kiểm chứng công thức đạo hàm ngược giải tích qua phép correlation/convolution "
        "bằng NumPy thuần, cho phép huấn luyện end-to-end trọn vẹn mô hình CNN Scratch trên toàn bộ tập dữ liệu.",
        bold_prefix="1. Hoàn thiện lan truyền ngược tích chập:"
    )
    enricher.add_bullet(
        "Kết hợp các kiến trúc GCN (Graph Convolutional Networks) "
        "hoặc GAT (Graph Attention Networks) trực tiếp vào Cơ sở dữ liệu Neo4j để học biểu diễn nút động và tự động phát hiện liên kết mới.",
        bold_prefix="2. Mở rộng Mạng Nơ-ron Đồ thị GNN:"
    )
    enricher.add_bullet(
        "Mở rộng kiến trúc GraphRAG hiện tại thành một hệ sinh thái Agentic AI hoàn chỉnh, "
        "trong đó các tác tử chuyên biệt (Tác tử Lập kế hoạch, Tác tử Truy vấn Đồ thị, Tác tử Phản biện) phối hợp thực thi theo khuôn khổ ReAct và Reflection.",
        bold_prefix="3. Phát triển Hệ sinh thái Đa tác tử:"
    )
    enricher.add_bullet(
        "Đóng gói hệ thống dưới dạng container Docker, triển khai trên cụm máy chủ Kubernetes, "
        "tối ưu hóa bộ nhớ đệm (Caching) và thực hiện các bài kiểm thử chịu tải để sẵn sàng phục vụ thực tế quy mô lớn.",
        bold_prefix="4. Mở rộng hạ tầng phân tán:"
    )
