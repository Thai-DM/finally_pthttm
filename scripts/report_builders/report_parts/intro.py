# scripts/report_parts/intro.py

def add_introduction(builder):
    add_h1 = builder['add_h1']
    add_h2 = builder['add_h2']
    add_h3 = builder['add_h3']
    add_p = builder['add_p']
    add_bullet = builder['add_bullet']

    add_h1("MỞ ĐẦU")

    # THÔNG BÁO QUY CÁCH CẬP NHẬT TIEULUAN_V3 (BÔI ĐỎ)
    add_p(
        "Theo yêu cầu cập nhật của Giảng viên hướng dẫn (PGS. TS. Trần Đình Quế) dành cho phiên bản nộp Tiểu luận v3 (tieuluan_03), "
        "báo cáo này đã được nâng cấp toàn diện với 5 nội dung học thuật trọng yếu: (1) Cập nhật và nâng cấp toàn bộ mã nguồn mô hình học sâu "
        "lên trên 5 layer (> 5 layers); (2) Bổ sung chứng minh và biểu diễn toán học mạng nơ-ron dưới dạng toán tử HỢP CÁC HÀM F(x) = (f_L ∘ ... ∘ f_1)(x); "
        "(3) Mổ xẻ và giải thích chi tiết ý nghĩa ngữ nghĩa học máy của TỪNG HÀM RIÊNG f_i; (4) Cập nhật toàn bộ các Chương 1, 2, 3, 4, 5 bám sát lý thuyết "
        "và thực nghiệm chuẩn mực từ file tham chiếu tieuluan01_05_02_thaidm.pdf; và (5) Bổ sung CHƯƠNG 6 về HỆ THỐNG AGENT THÔNG MINH (AI Agents & Multi-Agent "
        "Systems) làm tiền đề định hướng cho các Nhóm báo cáo tiếp theo từ ngày 23/10. TOÀN BỘ CÁC PHẦN CẬP NHẬT VÀ NÂNG CẤP MỚI ĐỀU ĐƯỢC BÔI ĐỎ TRONG BÁO CÁO NÀY.",
        bold_prefix="[LƯU Ý CẬP NHẬT TIEULUAN_V3]:",
        is_updated=True
    )

    add_h2("1. Lý do chọn đề tài")
    add_p(
        "Trí tuệ Nhân tạo (Artificial Intelligence - AI) và Học máy (Machine Learning - ML) đang định hình lại toàn bộ "
        "bộ mặt của nền văn minh nhân loại trong thế kỷ 21. Từ những tác vụ tự động hóa quy trình nghiệp vụ đơn giản "
        "đến các ứng dụng phức tạp như xe tự hành, hỗ trợ chẩn đoán hình ảnh y khoa, dự báo khí hậu toàn cầu, và gần đây "
        "nhất là sự bùng nổ của Trí tuệ Nhân tạo Tạo sinh (Generative AI) với các Mô hình Ngôn ngữ Lớn (LLMs), AI đã "
        "chuyển mình từ một lĩnh vực nghiên cứu lý thuyết trừu tượng thành động lực sản xuất cốt lõi của nền kinh tế số."
    )
    add_p(
        "Tuy nhiên, sự phát triển như vũ bão của các thư viện mã nguồn mở cấp cao như TensorFlow, Keras, PyTorch hay Scikit-Learn "
        "vô hình trung đã tạo ra một xu hướng tiêu cực trong giới sinh viên và kỹ sư phần mềm trẻ: xu hướng 'Black-box Engineering' "
        "(Kỹ thuật hộp đen). Nhiều người học tiếp cận học máy chỉ dừng lại ở việc gọi các hàm trừu tượng cấp cao như "
        "`model.fit()` hay `model.predict()` mà không thấu hiểu sâu sắc bản chất toán học tiềm ẩn bên dưới: từ các phép biến đổi ma trận "
        "trong đại số tuyến tính, giải tích đa biến (Multivariable Calculus), đạo hàm chuỗi (Chain Rule) trong lan truyền ngược "
        "(Backpropagation), cho đến cấu trúc không gian và động học thời gian của dữ liệu. Hệ quả là khi đối mặt với các vấn đề kỹ thuật "
        "phức tạp trong thực tế—chẳng hạn như hiện tượng triệt tiêu gradient (vanishing gradients), bùng nổ gradient (exploding gradients), "
        "hiện tượng quá khớp (overfitting), hoặc khi cần tối ưu hóa độ trễ tính toán trên phần cứng biên (Edge AI)—người phát triển thường "
        "rơi vào bế tắc do thiếu trực giác toán học và kiến trúc sâu sắc."
    )
    add_p(
        "Bên cạnh đó, việc hiểu rõ sự tiến hóa mang tính kế thừa giữa các thế hệ kiến trúc nơ-ron cốt lõi là điều kiện tiên quyết để nắm bắt "
        "các công nghệ tiên tiến nhất hiện nay:",
        bold_prefix="Tầm quan trọng của tính kế thừa kiến trúc:"
    )
    add_bullet(
        "Mạng nơ-ron truyền thẳng (Multilayer Perceptron - MLP): Đặt nền móng cho cơ chế tối ưu hóa đạo hàm ma trận và "
        "xử lý dữ liệu bảng (Tabular data) phi không gian.",
        bold_prefix="1. Machine Learning cơ bản & MLP:"
    )
    add_bullet(
        "Mạng nơ-ron tích chập (Convolutional Neural Network - CNN): Khai phá nguyên lý chia sẻ trọng số (Weight Sharing) "
        "và trường tiếp nhận cục bộ (Local Receptive Fields) để chinh phục dữ liệu dạng lưới 2 chiều (Lưới điểm ảnh - Image Grid).",
        bold_prefix="2. Thị giác máy tính với CNN:"
    )
    add_bullet(
        "Mạng nơ-ron tái diễn (Recurrent Neural Network - RNN) và LSTM: Thiết lập cơ chế bộ nhớ phản hồi theo thời gian "
        "để mô hình hóa các chuỗi tuần tự có độ dài biến thiên (Sequential & Time-series data).",
        bold_prefix="3. Dữ liệu tuần tự với RNN & LSTM:"
    )
    add_bullet(
        "Đồ thị Tri thức (Knowledge Graph - KG) và Mô hình Sinh Tăng cường Truy xuất (RAG): Khắc phục triệt để hiện tượng 'ảo giác tri thức' "
        "(hallucination) của LLM bằng cách neo giữ câu trả lời trên đồ thị thực thể xác thực (Neo4j Aura Cloud) và kho tài liệu chuyên ngành.",
        bold_prefix="4. Biểu diễn tri thức xác thực với Graph RAG:",
        is_updated=True
    )
    add_bullet(
        "Hệ thống Tác tử Thông minh (AI Agents & Multi-Agent Systems): Đỉnh cao của AI hiện đại, chuyển dịch từ mô hình phản hồi tĩnh (Passive Question-Answering) "
        "sang các hệ thống tự chủ có khả năng lập kế hoạch (Planning), sử dụng công cụ (Tool Use), tương tác môi trường và cộng tác đa tác tử.",
        bold_prefix="5. Kỷ nguyên Tác tử Tự chủ (Agentic AI):",
        is_updated=True
    )

    add_p(
        "Chính vì những lý do học thuật và thực tiễn cấp bách nêu trên, đề tài tiểu luận: 'Nghiên cứu lý thuyết và thực nghiệm "
        "đối sánh các kiến trúc mô hình Trí tuệ nhân tạo: Từ Machine Learning cơ bản, Convolutional Neural Network, Recurrent "
        "Neural Network, Knowledge Graph & RAG đến Hệ thống Agent thông minh' được thực hiện nhằm đặt lại nền tảng khoa học vững chắc, "
        "giải phẫu toán học và kiểm chứng thực nghiệm đối sánh toàn diện giữa ba phương pháp lập trình: Tự xây dựng từ con số không (Scratch bằng NumPy thuần), "
        "Xây dựng trên nền tảng Keras/TensorFlow, và Xây dựng trên nền tảng PyTorch."
    )

    add_h2("2. Mục tiêu của tiểu luận")
    add_p("Tiểu luận xác định và hoàn thành bốn nhóm mục tiêu trọng tâm sau:")
    add_bullet(
        "Hệ thống hóa toàn diện tiến trình lịch sử 70 năm của AI; mổ xẻ tường minh các công thức toán học dưới dạng HỢP CÁC HÀM "
        "của các kiến trúc mô hình sâu trên 5 layer; giải thích chi tiết cơ chế hoạt động của từng hàm riêng biệt.",
        bold_prefix="Mục tiêu nghiên cứu lý thuyết & Hợp các hàm:",
        is_updated=True
    )
    add_bullet(
        "Xây dựng ma trận thực nghiệm chuẩn hóa trên 6 bộ dữ liệu học sâu (Breast Cancer, Wine Quality, MNIST, Fashion-MNIST, "
        "SMS Spam, Jena Climate) và 3 miền dữ liệu Đồ thị tri thức (Tiểu đường, Cổ phiếu VN30, Thị trường Vàng). Trực tiếp lập trình mô hình "
        "theo 3 cách: Scratch (NumPy thuần), Keras, và PyTorch. Đo đạc định lượng các chỉ số học thuật: Accuracy, Precision, Recall, F1-Score, "
        "Loss/MSE, Thời gian huấn luyện (Training Time), và Số lượng tham số (Parameters).",
        bold_prefix="Mục tiêu thực nghiệm đối sánh đa nền tảng:"
    )
    add_bullet(
        "Kết nối trực tiếp hệ quản trị cơ sở dữ liệu đồ thị đám mây Neo4j Aura Cloud (77 nút, 62 quan hệ), cài đặt thuật toán nhúng TransE "
        "từ số không bằng PyTorch, tích hợp công cụ truy xuất hỗn hợp Okapi BM25 và Dense Vector Cosine Similarity thông qua giải thuật Reciprocal Rank Fusion (RRF).",
        bold_prefix="Mục tiêu tích hợp Graph RAG & Neo4j Cloud:",
        is_updated=True
    )
    add_bullet(
        "Đóng gói trọng số mô hình đã huấn luyện và triển khai (Deploy) thành công một ứng dụng Web Dashboard tương tác "
        "trên nền tảng Streamlit, chạy hoàn toàn trong môi trường ảo độc lập (env); đồng thời thiết lập kiến trúc Hệ thống Đa tác tử (Multi-Agent System) "
        "làm định hướng cho các nhóm báo cáo tiếp theo từ ngày 23/10.",
        bold_prefix="Mục tiêu triển khai & Định hướng Hệ Agent:",
        is_updated=True
    )

    add_h2("3. Đối tượng và phạm vi nghiên cứu")
    add_p(
        "Đối tượng nghiên cứu của tiểu luận bao gồm các mô hình toán học và thuật toán tối ưu hóa trong học máy, học sâu và hệ thống thông minh: "
        "mô hình Multilayer Perceptron sâu 6 tầng, Mạng tích chập sâu 7 tầng, Mạng bộ nhớ dài-ngắn hạn sâu 6 tầng (LSTM); các hàm kích hoạt (ReLU, Sigmoid, Tanh, Softmax); "
        "các hàm mất mát (Binary Cross-Entropy, Categorical Cross-Entropy, Mean Squared Error, Margin Ranking Loss); thuật toán nhúng TransE; "
        "hệ cơ sở dữ liệu đồ thị Neo4j Aura; giải thuật Okapi BM25 và RRF; cùng các nguyên lý thiết kế AI Agent (ReAct, Planning, Multi-Agent Collaboration).",
        bold_prefix="Đối tượng nghiên cứu:"
    )
    add_p(
        "Phạm vi nghiên cứu của báo cáo phiên bản v3 mở rộng toàn diện từ MỞ ĐẦU, CHƯƠNG 1 đến CHƯƠNG 6. Về mặt thực nghiệm, nghiên cứu kiểm chứng "
        "trên toàn bộ 6 bộ dữ liệu chuẩn mực kèm 3 tập tri thức chuyên biệt. Toàn bộ mã nguồn, dữ liệu và ứng dụng Web Deploy được đóng gói độc lập, "
        "sẵn sàng bàn giao và tái lập 100% trong môi trường env của đồ án.",
        bold_prefix="Phạm vi nghiên cứu:"
    )

    add_h2("4. Phương pháp nghiên cứu")
    add_p("Tiểu luận áp dụng phương pháp luận nghiên cứu kết hợp chặt chẽ giữa suy diễn toán học và thực nghiệm khoa học:")
    add_bullet(
        "Khảo cứu có hệ thống các giáo trình học thuật chuẩn quốc tế (Russell & Norvig, Ian Goodfellow, Christopher Bishop) "
        "và các bài báo gốc của Yann LeCun (1998), Hochreiter & Schmidhuber (1997), Bordes et al. (TransE, 2013), và Yao et al. (ReAct, 2022). "
        "Sử dụng giải tích ma trận để chứng minh từng bước quy tắc đạo hàm chuỗi, giải thích chi tiết ý nghĩa của từng hàm toán học cấu thành.",
        bold_prefix="1. Phương pháp nghiên cứu lý thuyết:"
    )
    add_bullet(
        "Thiết kế quy trình thực nghiệm đối chứng nghiêm ngặt. Mỗi bài toán được chạy độc lập trên 3 nền tảng cài đặt với cùng "
        "một siêu tham số kiến trúc (cùng số tầng > 5 layer, cùng hàm kích hoạt, cùng bộ chia dữ liệu seed ngẫu nhiên). Tất cả mã nguồn được viết trên "
        "các sổ tay Jupyter Notebook (.ipynb) và được thực thi hoàn toàn trong môi trường ảo env.",
        bold_prefix="2. Phương pháp thực nghiệm đối sánh:"
    )
    add_bullet(
        "Thu thập số liệu đo lường thực tế, trực quan hóa ma trận nhầm lẫn (Confusion Matrix), đồ thị hàm mất mát theo epoch, "
        "đồ thị dự báo chuỗi thời gian, đồ thị con tri thức (Visual Subgraph) và bảng so sánh Benchmark định lượng.",
        bold_prefix="3. Phương pháp phân tích dữ liệu thực nghiệm:"
    )

    add_h2("5. Cấu trúc tiểu luận")
    add_p(
        "Tiểu luận học phần 'Phát triển Hệ thống Thông minh' (Phiên bản v3 - tieuluan_03) có cấu trúc tổng thể gồm 6 chương nghiên cứu chuyên sâu:"
    )
    add_bullet(
        "Cung cấp bức tranh toàn cảnh 70 năm hình thành và phát triển của AI; phân tích các thời kỳ hoàng kim xen kẽ hai "
        "cuộc khủng hoảng 'Mùa đông AI' (AI Winters); luận giải nguyên nhân dẫn tới sự trỗi dậy của Machine Learning thống kê, bước ngoặt "
        "Deep Learning năm 2012, làn sóng Generative AI và bước chuyển dịch lịch sử sang Agentic AI hiện nay.",
        bold_prefix="Chương 1. Lịch sử phát triển của Trí tuệ Nhân tạo:"
    )
    add_bullet(
        "Trình bày cơ sở lý thuyết học có giám sát và không giám sát; quy trình tiền xử lý; giải phẫu toán học mạng Deep MLP 6 tầng "
        "dưới dạng HỢP CÁC HÀM; giải thích chi tiết từng hàm riêng; thực nghiệm đối sánh 3 phiên bản Scratch, Keras, PyTorch trên tập Breast Cancer và Wine Quality; "
        "bảng đối sánh chỉ số và hướng dẫn triển khai ứng dụng.",
        bold_prefix="Chương 2. Các kỹ thuật Machine Learning cơ bản (Mô hình 6 Layer & Hợp các hàm):",
        is_updated=True
    )
    add_bullet(
        "Nghiên cứu nguyên lý thị giác máy tính; phân tích toán học mạng Deep CNN 7 tầng dưới dạng HỢP CÁC HÀM (Conv, Pool, Dense); "
        "giải thích chi tiết ý nghĩa ngữ nghĩa học máy của từng hàm riêng; thực nghiệm đối sánh Scratch, Keras, PyTorch trên hai bộ dữ liệu ảnh MNIST và "
        "Fashion-MNIST; phân tích nghịch lý tốc độ thực thi giữa Scratch và Frameworks.",
        bold_prefix="Chương 3. Convolutional Neural Network (CNN - Mô hình 7 Layer & Hợp các hàm):",
        is_updated=True
    )
    add_bullet(
        "Phân tích đặc tính động học của dữ liệu tuần tự; cấu trúc Elman RNN và giải thuật BPTT; nguyên lý cấu trúc cổng của LSTM và GRU; "
        "thiết kế mạng Deep Sequential LSTM 6 tầng dưới dạng HỢP CÁC HÀM; giải thích chi tiết từng hàm riêng; thực nghiệm đối sánh trên bài toán phân loại văn bản SMS Spam "
        "và bài toán dự báo chuỗi thời gian khí tượng Jena Climate.",
        bold_prefix="Chương 4. Recurrent Neural Network (RNN & LSTM - Mô hình 6 Layer & Hợp các hàm):",
        is_updated=True
    )
    add_bullet(
        "Nghiên cứu bản chất toán học của Đồ thị tri thức (Ma trận kề, ma trận Laplacian, PageRank, thuật toán nhúng TransE với Margin Ranking Loss); "
        "cơ chế Naive RAG vs Graph RAG; truy xuất hỗn hợp Okapi BM25 + Dense Vector Cosine + RRF; thực nghiệm trực tiếp trên Neo4j Aura Cloud với 3 miền dữ liệu "
        "(Đái tháo đường, Cổ phiếu VN30, Thị trường Vàng); tích hợp mạng chấm điểm quan hệ tri thức 6 tầng; kiểm thử Benchmark định lượng và Chatbot tư vấn thông minh.",
        bold_prefix="Chương 5. Knowledge Graph và RAG (Neo4j Aura Cloud & Graph RAG Fusion):",
        is_updated=True
    )
    add_bullet(
        "Tổng kết kiến trúc cốt lõi của Tác tử AI (Perception, Planning, Tool Calling, Memory, Reflection); kiến trúc Đa tác tử (Multi-Agent Systems); "
        "sự kết hợp giữa Agent và Graph RAG (Agentic GraphRAG); và ĐỀ XUẤT DANH MỤC CHỦ ĐỀ BÁO CÁO NHÓM TIẾP THEO (thực hiện từ ngày 23/10) "
        "dựa trên chuỗi liên hoàn từ Chương 1 đến Chương 6.",
        bold_prefix="Chương 6. Hệ thống Agent thông minh (AI Agents & Multi-Agent Systems - Báo cáo từ 23/10):",
        is_updated=True
    )
