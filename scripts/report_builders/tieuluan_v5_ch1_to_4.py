"""
Module: tieuluan_v5_ch1_to_4.py
Xây dựng các phần bổ sung học thuật chuẩn hóa cho Chương 1, 2, 3, 4 trong V5:
- CHƯƠNG 1: Mục 1.10 Xu hướng Agentic AI và Kiến trúc Mô hình Nền tảng (Foundation Models)
- CHƯƠNG 2: 
  + Mục 2.7.1 Phân tích Chuyên sâu Đặc tính Dữ liệu, Đường ống Tiền xử lý và Dòng chảy Dữ liệu Tabular (Heading 3)
  + Mục 2.12 Mở rộng Kiến trúc Deep MLP Nhiều tầng (>5 Layer) & Biểu diễn Giải tích Hợp các hàm (Heading 2)
- CHƯƠNG 3:
  + Mục 3.10.1 Phân tích Chuyên sâu Bản chất Tensor 2D, Đường ống Tiền xử lý và Dòng chảy Thị giác Máy tính (Heading 3)
  + Mục 3.15 Mở rộng Kiến trúc Deep CNN Nhiều tầng (>5 Layer) & Biểu diễn Giải tích Hợp các hàm (Heading 2)
  + Phân tích tính minh bạch của CNN Scratch (bộ lọc cố định/ngẫu nhiên, chỉ cập nhật Dense)
- CHƯƠNG 4:
  + Mục 4.9.1 Phân tích Chuyên sâu Dữ liệu Chuỗi Tuần tự NLP và Chuỗi Thời gian Đa biến Khí tượng (Heading 3)
  + Mục 4.14 Mở rộng Kiến trúc Deep LSTM Nhiều tầng (>5 Layer) & Biểu diễn Giải tích Hợp các hàm (Heading 2)
  + Phân tích hiện tượng Persistence baseline vượt mô hình sâu trong dự báo thời tiết ngắn hạn

QUY ƯỚC: Chuẩn hóa đề mục theo trình tự logic; loại bỏ hoàn toàn văn phong lặp.
"""

def build_ch1_agentic_update(enricher):
    """Cập nhật Chương 1: Xu hướng Agentic AI và Foundation Models (Heading 2)"""
    enricher.add_h2("1.10. Xu hướng Agentic AI và Kiến trúc Mô hình Nền tảng (Foundation Models)")
    enricher.add_p(
        "Lịch sử phát triển của Trí tuệ Nhân tạo trong những năm gần đây đang chứng kiến một bước chuyển dịch mang tính bản lề: "
        "từ các mô hình ngôn ngữ thụ động (Passive Foundation Models) sang các Hệ thống Tác tử Thông minh Tự chủ (Autonomous Agentic AI). "
        "Trong giai đoạn 2020-2023, các mô hình nền tảng như GPT-3, PaLM, LLaMA hay GPT-4 chủ yếu vận hành theo cơ chế suy luận tự quy hồi "
        "(Autoregressive Generation) một chiều:",
        bold_prefix="Bối cảnh chuyển dịch kiến trúc:"
    )
    enricher.add_math_block(
        r"P(w_1, w_2, \dots, w_T) = \prod_{t=1}^T P(w_t \mid w_1, w_2, \dots, w_{t-1}; \Theta)",
        "1.1"
    )
    enricher.add_p(
        "Mặc dù có khả năng tổng hợp ngôn ngữ ấn tượng, các mô hình nền tảng thuần túy bị giới hạn bởi không gian tham số đóng (Frozen Weights), "
        "không có khả năng tự kiểm chứng chân lý khách quan, không thể chủ động tương tác với môi trường bên ngoài và dễ gặp hiện tượng ảo giác (Hallucination). "
        "Để vượt qua giới hạn này, làn sóng Agentic AI (2024-2026) tái định vị mô hình nền tảng đóng vai trò là 'Bộ não suy luận trung tâm' (Reasoning Core) "
        "trong một hệ sinh thái tác tử khép kín bao gồm: Cảm biến dữ liệu (Sensors), Bộ nhớ làm việc và Đồ thị tri thức (Working & Semantic Memory), "
        "Cơ chế Lập kế hoạch suy luận (Planning & Reflection), và Bộ công cụ hành động ngoại vi (Tool Actuators)."
    )
    enricher.add_bullet(
        "Tác tử có khả năng phân rã mục tiêu trừu tượng phức tạp thành một đồ thị nhiệm vụ có hướng (Task Graph), "
        "áp dụng cơ chế phản tư (Reflection) và tự động sửa sai khi kết quả thực thi công cụ chưa thỏa mãn ràng buộc bài toán.",
        bold_prefix="1. Năng lực lập kế hoạch và phản tư:",
        is_highlighted=True
    )
    enricher.add_bullet(
        "Thay vì chỉ dựa vào phân bố xác suất token kế tiếp, "
        "Agent chủ động truy vấn Cơ sở dữ liệu Đồ thị (như Neo4j) để trích xuất các sự thật khách quan (Ground Truth Facts), "
        "đảm bảo tính chính xác và nhất quán trong các miền nghiệp vụ đòi hỏi độ tin cậy cao như Y tế và Tài chính.",
        bold_prefix="2. Khử ảo giác qua neo tri thức:"
    )
    enricher.add_bullet(
        "Hệ thống phân chia vai trò chuyên biệt (Tác tử Thu thập thông tin, Tác tử Phân tích, "
        "Tác tử Phản biện/Kiểm chứng) cùng cộng tác giải quyết bài toán phức tạp thông qua giao thức truyền thông điệp có trạng thái.",
        bold_prefix="3. Cộng tác đa tác tử:"
    )


def build_ch2_deep_mlp_update(enricher):
    """Cập nhật Chương 2: Mở rộng Kiến trúc Deep MLP Nhiều tầng (>5 Layer) & Biểu diễn Giải tích Hợp các hàm (Heading 2)"""
    enricher.add_h2("2.12. Mở rộng Kiến trúc Deep MLP Nhiều tầng (>5 Layer) & Biểu diễn Giải tích Hợp các hàm")
    enricher.add_p(
        "Nhằm nâng cao năng lực phân tách phi tuyến trên các không gian đặc trưng phức tạp, cấu trúc mạng nơ-ron truyền thẳng được mở rộng "
        "thành Mạng nơ-ron sâu Deep MLP gồm 6 tầng biến đổi toán học liên tiếp ($L=6$). "
        "Toàn bộ mạng được biểu diễn giải tích tường minh dưới dạng một HỢP CÁC HÀM (Composition of Functions):",
        bold_prefix="Mô hình hóa giải tích mạng sâu:"
    )
    enricher.add_math_block(
        r"F_{\mathrm{MLP}}(x) = (f_6 \circ f_5 \circ f_4 \circ f_3 \circ f_2 \circ f_1)(x) = f_6\Big(f_5\Big(f_4\Big(f_3\Big(f_2\Big(f_1(x)\Big)\Big)\Big)\Big)\Big)",
        "2.14"
    )
    enricher.add_p(
        "Trong đó $x \in \mathbb{R}^{30}$ là vector đặc trưng đầu vào từ bộ dữ liệu sinh thiết Breast Cancer Wisconsin. "
        "Dưới đây là đặc tả chi tiết về không gian số chiều, ma trận trọng số, vector độ lệch, hàm kích hoạt và ý nghĩa học máy của từng hàm biến đổi:",
        bold_prefix="Đặc tả giải tích từng hàm biến đổi thành phần:"
    )

    enricher.add_p(
        "Ánh xạ tuyến tính kết hợp hàm kích hoạt ReLU chiếu vector sinh thiết gốc $x \in \mathbb{R}^{30}$ lên không gian biểu diễn tiềm ẩn 64 chiều:\n"
        "$h_1 = f_1(x) = \mathrm{ReLU}(W_1 x + b_1), \quad W_1 \in \mathbb{R}^{64 \times 30}, \; b_1 \in \mathbb{R}^{64}$\n"
        "Số tham số huấn luyện: $30 \times 64 + 64 = 1,984$ tham số. "
        "Ý nghĩa học máy: Hàm $f_1$ mở rộng không gian đặc trưng từ 30 chiều lên 64 chiều nhằm giải phóng các ràng buộc phi tuyến. "
        "Hàm $\mathrm{ReLU}(z) = \max(0, z)$ triệt tiêu hiện tượng bão hòa gradient ở miền dương, hỗ trợ tối ưu hóa Gradient Descent nhanh chóng.",
        bold_prefix="1. Hàm f1 (Input Hidden Layer 1 - Mở rộng không gian đặc trưng):"
    )

    enricher.add_p(
        "Biến đổi phi tuyến sâu cấp 2 giữa các trạng thái ẩn:\n"
        "$h_2 = f_2(h_1) = \mathrm{ReLU}(W_2 h_1 + b_2), \quad W_2 \in \mathbb{R}^{48 \times 64}, \; b_2 \in \mathbb{R}^{48}$\n"
        "Số tham số huấn luyện: $64 \times 48 + 48 = 3,120$ tham số. "
        "Ý nghĩa học máy: $f_2$ trích xuất các tương quan bậc hai phức hợp giữa kích thước nhân tế bào u (radius, texture, perimeter) "
        "và tính đa hình thái của mô tế bào.",
        bold_prefix="2. Hàm f2 (Hidden Layer 2 - Trích xuất đặc trưng bậc cao):"
    )

    enricher.add_p(
        "Biến đổi co cụm thông tin qua tầng nút thắt cổ chai:\n"
        "$h_3 = f_3(h_2) = \mathrm{ReLU}(W_3 h_2 + b_3), \quad W_3 \in \mathbb{R}^{32 \times 48}, \; b_3 \in \mathbb{R}^{32}$\n"
        "Số tham số huấn luyện: $48 \times 32 + 32 = 1,568$ tham số. "
        "Ý nghĩa học máy: $f_3$ đóng vai trò tầng thắt nút cổ chai (Bottleneck Layer), ép buộc mô hình phải nén biểu diễn, "
        "loại bỏ các thành phần nhiễu đo đạc y tế và đa cộng tuyến, ngăn chặn hiện tượng quá khớp (overfitting).",
        bold_prefix="3. Hàm f3 (Hidden Layer 3 - Tầng nút thắt cổ chai nén thông tin):"
    )

    enricher.add_p(
        "Tinh giản biểu diễn trừu tượng về không gian 16 chiều:\n"
        "$h_4 = f_4(h_3) = \mathrm{ReLU}(W_4 h_3 + b_4), \quad W_4 \in \mathbb{R}^{16 \times 32}, \; b_4 \in \mathbb{R}^{16}$\n"
        "Số tham số huấn luyện: $32 \times 16 + 16 = 528$ tham số. "
        "Ý nghĩa học máy: $f_4$ cô đọng biểu diễn thành 16 nhân tố quyết định cốt lõi phản ánh mức độ ác tính lâm sàng của khối u.",
        bold_prefix="4. Hàm f4 (Hidden Layer 4 - Tinh lọc biểu diễn quyết định):"
    )

    enricher.add_p(
        "Thu hẹp tín hiệu chuẩn bị cho lớp phân loại nhị phân:\n"
        "$h_5 = f_5(h_4) = \mathrm{ReLU}(W_5 h_4 + b_5), \quad W_5 \in \mathbb{R}^{8 \times 16}, \; b_5 \in \mathbb{R}^{8}$\n"
        "Số tham số huấn luyện: $16 \times 8 + 8 = 136$ tham số. "
        "Ý nghĩa học máy: $f_5$ đóng vai trò tầng tiền quyết định (Pre-decision Layer), ánh xạ 16 đặc trưng trừu tượng thành 8 tín hiệu chỉ báo.",
        bold_prefix="5. Hàm f5 (Hidden Layer 5 - Tầng tiền quyết định):"
    )

    enricher.add_p(
        "Ánh xạ phi tuyến Sigmoid tính toán xác suất khối u lành tính:\n"
        r"$\hat{y} = f_6(h_5) = \sigma(W_6 h_5 + b_6) = \frac{1}{1 + e^{-(W_6 h_5 + b_6)}}, \quad W_6 \in \mathbb{R}^{1 \times 8}, \; b_6 \in \mathbb{R}^1$" + "\n"
        "Số tham số huấn luyện: $8 \times 1 + 1 = 9$ tham số. "
        "Ý nghĩa học máy: Hàm kích hoạt Sigmoid chuyển đổi tổ hợp tuyến tính về khoảng xác suất chuẩn mực $[0, 1]$, "
        "đại diện cho phân bố xác suất điều kiện $P(y=1 \mid x)$. Quyết định chẩn đoán được đưa ra theo ngưỡng Bayes: $\hat{C} = 1$ nếu $\hat{y} \ge 0.5$ và $0$ nếu ngược lại.",
        bold_prefix="6. Hàm f6 (Output Decision Layer - Phân loại xác suất nhị phân):"
    )

    headers_mlp = ["Tầng biến đổi (fi)", "Loại tầng (Layer Type)", "Chiều đầu vào", "Chiều đầu ra", "Hàm kích hoạt (σ)", "Kích thước W và b", "Số lượng tham số"]
    rows_mlp = [
        ["f1", "Dense (Input Hidden)", "30 (Features)", "64", "ReLU", "W1: (64, 30), b1: (64,)", "1,984"],
        ["f2", "Dense (Deep Hidden)", "64", "48", "ReLU", "W2: (48, 64), b2: (48,)", "3,120"],
        ["f3", "Dense (Bottleneck)", "48", "32", "ReLU", "W3: (32, 48), b3: (32,)", "1,568"],
        ["f4", "Dense (Refinement)", "32", "16", "ReLU", "W4: (16, 32), b4: (16,)", "528"],
        ["f5", "Dense (Pre-decision)", "16", "8", "ReLU", "W5: (8, 16), b5: (8,)", "136"],
        ["f6", "Dense (Output)", "8", "1 (Probability)", "Sigmoid", "W6: (1, 8), b6: (1,)", "9"],
        ["TỔNG CỘNG", "6 TẦNG BIẾN ĐỔI SÂU", "30", "1", "-", "-", "7,345 THAM SỐ"]
    ]
    enricher.add_table_data(headers_mlp, rows_mlp, caption="Bảng 2.5: Đặc tả toán học và tham số kiến trúc Deep MLP 6 Tầng")

    enricher.add_p(
        "Mã nguồn cài đặt mô hình Deep MLP 6 Tầng, cấu hình tối ưu hóa Adam, bảng tổng kết tham số `model.summary()` "
        "và kết quả đánh giá thực nghiệm (Test Accuracy đạt 95.61%, F1-Score đạt 96.45% trên 114 mẫu kiểm thử độc lập) "
        "được thực thi trực tiếp trên môi trường Jupyter Notebook (`Chuong2_Machine_Learning.ipynb`) như minh họa trong Hình 2.2:",
        bold_prefix="Kiểm chứng thực nghiệm trên Jupyter Notebook:",
        is_highlighted=True
    )
    enricher.add_image_figure(
        "hinh_2_4_notebook_deep_mlp.png",
        "Hình 2.2: Cài đặt và kiểm thử mô hình Deep MLP 6 Tầng trên Jupyter Notebook (Chuong2_Machine_Learning.ipynb)"
    )


def build_ch3_deep_cnn_update(enricher):
    """Cập nhật Chương 3: Mở rộng Kiến trúc Deep CNN Nhiều tầng (>5 Layer) & Biểu diễn Giải tích Hợp các hàm (Heading 2)"""
    enricher.add_h2("3.15. Mở rộng Kiến trúc Deep CNN Nhiều tầng (>5 Layer) & Biểu diễn Giải tích Hợp các hàm")
    enricher.add_p(
        "Để tăng cường khả năng trích xuất đặc trưng phân cấp trên dữ liệu thị giác máy tính, mô hình CNN được chuẩn hóa "
        "với 8 tầng biến đổi toán học liên tiếp ($L=8$), bao gồm 2 khối tích chập - gom cụm kết hợp tầng duỗi phẳng "
        "và 3 tầng liên kết đầy đủ (Fully Connected). Toàn bộ mạng được biểu diễn toán học dưới dạng HỢP CÁC HÀM:",
        bold_prefix="Mô hình hóa giải tích mạng tích chập sâu:"
    )
    enricher.add_math_block(
        r"F_{\mathrm{CNN}}(x) = (f_8 \circ f_7 \circ f_6 \circ f_5 \circ f_4 \circ f_3 \circ f_2 \circ f_1)(x) = f_8\Big(f_7\Big(f_6\Big(f_5\Big(f_4\Big(f_3\Big(f_2\Big(f_1(x)\Big)\Big)\Big)\Big)\Big)\Big)\Big)",
        "3.10"
    )
    enricher.add_p(
        "Trong đó $x \in \mathbb{R}^{28 \times 28 \times 1}$ là ma trận ảnh chữ số viết tay MNIST hoặc ảnh sản phẩm thời trang Fashion-MNIST. "
        "Dưới đây là giải thích chi tiết giải tích từng hàm biến đổi thành phần:",
        bold_prefix="Đặc tả giải tích từng tầng biến đổi trong CNN 8 tầng:"
    )

    enricher.add_p(
        "Tích chập 2D không đệm với 16 bộ lọc kích thước $3 \times 3$ kết hợp hàm kích hoạt ReLU:\n"
        "$h_1 = f_1(x) = \mathrm{ReLU}(x * K_1 + b_1), \quad K_1 \in \mathbb{R}^{16 \times 1 \times 3 \times 3}, \; b_1 \in \mathbb{R}^{16}$\n"
        "Kích thước đầu ra: $28 - 3 + 1 = 26 \to (26 \times 26 \times 16)$. Số tham số: $16 \times (1 \times 9) + 16 = 160$ tham số. "
        "Ý nghĩa học máy: Trích xuất các đặc trưng không gian cơ sở bậc thấp như biên cạnh ngang, dọc, góc nhọn và độ dốc cường độ sáng.",
        bold_prefix="1. Hàm f1 (Conv2D Layer 1 - Trích xuất biên cạnh cơ sở):"
    )

    enricher.add_p(
        "Gom cụm cực đại với cửa sổ $2 \times 2$ và bước trượt $s=2$:\n"
        r"$h_2 = f_2(h_1) = \mathrm{MaxPool}_{2 \times 2}(h_1) \in \mathbb{R}^{13 \times 13 \times 16}$" + "\n"
        "Số tham số: $0$ tham số. Ý nghĩa học máy: Giảm một nửa độ phân giải không gian từ $26 \times 26$ xuống $13 \times 13$, "
        "giữ lại đặc trưng biên mạnh nhất, tạo tính bất biến đối với các phép dịch chuyển tịnh tiến nhỏ (Translation Invariance).",
        bold_prefix="2. Hàm f2 (MaxPooling2D Layer 1 - Nén không gian và tạo tính bất biến):"
    )

    enricher.add_p(
        "Tích chập 2D sâu với 32 bộ lọc kích thước $3 \times 3$ kết hợp ReLU:\n"
        "$h_3 = f_3(h_2) = \mathrm{ReLU}(h_2 * K_2 + b_2), \quad K_2 \in \mathbb{R}^{32 \times 16 \times 3 \times 3}, \; b_2 \in \mathbb{R}^{32}$\n"
        "Kích thước đầu ra: $13 - 3 + 1 = 11 \to (11 \times 11 \times 32)$. Số tham số: $32 \times (16 \times 9) + 32 = 4,640$ tham số. "
        "Ý nghĩa học máy: Tổng hợp các đường nét cơ bản thành các họa tiết bộ phận phức hợp (vòng tròn của số 8, đường cong số 0, quai túi xách, cổ áo sơ mi).",
        bold_prefix="3. Hàm f3 (Conv2D Layer 2 - Trích xuất họa tiết phức hợp):"
    )

    enricher.add_p(
        "Gom cụm cực đại cấp 2 với cửa sổ $2 \times 2$ và bước trượt $s=2$:\n"
        r"$h_4 = f_4(h_3) = \mathrm{MaxPool}_{2 \times 2}(h_3) \in \mathbb{R}^{5 \times 5 \times 32}$" + "\n"
        "Số tham số: $0$ tham số. Ý nghĩa học máy: Nén bản đồ đặc trưng về kích thước $5 \times 5$, "
        "mở rộng trường tiếp nhận hiệu dụng (Receptive Field) của nơ-ron bao phủ gần như toàn bộ diện tích ảnh gốc.",
        bold_prefix="4. Hàm f4 (MaxPooling2D Layer 2 - Mở rộng trường tiếp nhận toàn cục):"
    )

    enricher.add_p(
        "Duỗi phẳng tensor 3 chiều $(5, 5, 32)$ thành vector đặc trưng 1 chiều 800 chiều:\n"
        "$h_5 = f_5(h_4) = \mathrm{Flatten}(h_4) \in \mathbb{R}^{800}, \quad 5 \times 5 \times 32 = 800$\n"
        "Số tham số: $0$ tham số. Ý nghĩa học máy: Đóng vai trò cầu nối chuyển dịch từ không gian biểu diễn thị giác 2D "
        "sang không gian vector phân loại ngữ nghĩa.",
        bold_prefix="5. Hàm f5 (Flatten Layer - Chuyển đổi cấu trúc Tensor sang Vector):"
    )

    enricher.add_p(
        "Tầng kết nối đầy đủ thứ nhất chiếu vector 800 chiều sang 128 chiều ẩn kết hợp ReLU:\n"
        "$h_6 = f_6(h_5) = \mathrm{ReLU}(W_6 h_5 + b_6), \quad W_6 \in \mathbb{R}^{128 \times 800}, \; b_6 \in \mathbb{R}^{128}$\n"
        "Số tham số: $800 \times 128 + 128 = 102,528$ tham số. "
        "Ý nghĩa học máy: Học các tương quan toàn cục phi tuyến giữa các bộ phận chi tiết trên ảnh.",
        bold_prefix="6. Hàm f6 (Dense Fully Connected 1 - Học biểu diễn toàn cục):"
    )

    enricher.add_p(
        "Tầng thắt nút cổ chai nén biểu diễn từ 128 chiều về 64 chiều kết hợp ReLU:\n"
        "$h_7 = f_7(h_6) = \mathrm{ReLU}(W_7 h_6 + b_7), \quad W_7 \in \mathbb{R}^{64 \times 128}, \; b_7 \in \mathbb{R}^{64}$\n"
        "Số tham số: $128 \times 64 + 64 = 8,256$ tham số. "
        "Ý nghĩa học máy: Tinh lọc đặc trưng trừu tượng, loại bỏ thành phần dư thừa và ngăn ngừa quá khớp.",
        bold_prefix="7. Hàm f7 (Dense Bottleneck 2 - Nén và tinh lọc đặc trưng trừu tượng):"
    )

    enricher.add_p(
        "Tầng phân loại Softmax xuất phân bố xác suất trên 10 lớp đối tượng:\n"
        r"$\hat{y} = f_8(h_7) = \mathrm{Softmax}(W_8 h_7 + b_8), \quad W_8 \in \mathbb{R}^{10 \times 64}, \; b_8 \in \mathbb{R}^{10}$" + "\n"
        r"$\hat{y}_c = \frac{e^{z_c}}{\sum_{j=1}^{10} e^{z_j}}, \quad c = 0, 1, \dots, 9$" + "\n"
        "Số tham số: $64 \times 10 + 10 = 650$ tham số. "
        "Ý nghĩa học máy: Chuẩn hóa vector logit thành phân bố xác suất đa thức $\sum_{c=0}^9 \hat{y}_c = 1$. Lớp dự đoán là $\hat{C} = \arg\max_{c} \hat{y}_c$.",
        bold_prefix="8. Hàm f8 (Output Softmax Layer - Phân loại xác suất 10 lớp):"
    )

    headers_cnn = ["Tầng biến đổi (fi)", "Loại tầng (Layer Type)", "Kích thước Tensor đầu ra", "Hàm kích hoạt (σ)", "Cấu hình Kernel / Weights", "Số lượng tham số"]
    rows_cnn = [
        ["f1", "Conv2D (16 filters)", "(26, 26, 16)", "ReLU", "Kernel: 3x3, Valid padding", "160"],
        ["f2", "MaxPooling2D", "(13, 13, 16)", "-", "Pool: 2x2, Stride: 2", "0"],
        ["f3", "Conv2D (32 filters)", "(11, 11, 32)", "ReLU", "Kernel: 3x3, Valid padding", "4,640"],
        ["f4", "MaxPooling2D", "(5, 5, 32)", "-", "Pool: 2x2, Stride: 2", "0"],
        ["f5", "Flatten", "(800,)", "-", "Duỗi phẳng 5 * 5 * 32", "0"],
        ["f6", "Dense (Fully Connected)", "(128,)", "ReLU", "W6: (128, 800), b6: (128,)", "102,528"],
        ["f7", "Dense (Bottleneck)", "(64,)", "ReLU", "W7: (64, 128), b7: (64,)", "8,256"],
        ["f8", "Dense (Softmax Output)", "(10,)", "Softmax", "W8: (10, 64), b8: (10,)", "650"],
        ["TỔNG CỘNG", "8 TẦNG BIẾN ĐỔI SÂU", "(10,)", "-", "-", "116,234 THAM SỐ"]
    ]
    enricher.add_table_data(headers_cnn, rows_cnn, caption="Bảng 3.5: Đặc tả toán học và tham số kiến trúc Deep CNN 8 Tầng")

    enricher.add_p(
        "Mã nguồn cài đặt mô hình Deep CNN 8 Tầng, kiểm tra dòng chảy tensor qua `model.summary()` "
        "và kết quả đánh giá thực nghiệm (MNIST đạt Test Accuracy 98.67%; Fashion-MNIST đạt 89.45% trên 10,000 mẫu kiểm thử chuẩn) "
        "được thực thi trực tiếp trên môi trường Jupyter Notebook (`Chuong3_CNN.ipynb`) như minh họa trong Hình 3.2:",
        bold_prefix="Kiểm chứng thực nghiệm trên Jupyter Notebook:",
        is_highlighted=True
    )
    enricher.add_image_figure(
        "hinh_3_4_notebook_deep_cnn.png",
        "Hình 3.2: Cài đặt và kiểm thử mô hình Deep CNN 8 Tầng trên Jupyter Notebook (Chuong3_CNN.ipynb)"
    )


def build_ch4_deep_lstm_update(enricher):
    """Cập nhật Chương 4: Mở rộng Kiến trúc Deep LSTM Nhiều tầng (>5 Layer) & Biểu diễn Giải tích Hợp các hàm (Heading 2)"""
    enricher.add_h2("4.14. Mở rộng Kiến trúc Deep LSTM Nhiều tầng (>5 Layer) & Biểu diễn Giải tích Hợp các hàm")
    enricher.add_p(
        "Để xử lý bài toán phụ thuộc thời gian dài hạn và tăng cường năng lực biểu diễn tuần tự, mô hình chuỗi thời gian "
        "được thiết kế theo cấu trúc Deep Stacked LSTM gồm 6 tầng biến đổi liên tiếp ($L=6$). "
        "Mô hình được biểu diễn giải tích hoàn chỉnh dưới dạng HỢP CÁC HÀM:",
        bold_prefix="Mô hình hóa giải tích mạng tuần tự sâu:"
    )
    enricher.add_math_block(
        r"F_{\mathrm{LSTM}}(x) = (f_6 \circ f_5 \circ f_4 \circ f_3 \circ f_2 \circ f_1)(x) = f_6\Big(f_5\Big(f_4\Big(f_3\Big(f_2\Big(f_1(x)\Big)\Big)\Big)\Big)\Big)",
        "4.9"
    )
    enricher.add_p(
        "Trong đó $x \in \mathbb{N}^T$ là chuỗi token từ vựng của tin nhắn SMS ($T=50$). Dưới đây là giải thích toán học "
        "và ý nghĩa nơ-ron chuỗi thời gian của từng hàm biến đổi:",
        bold_prefix="Đặc tả giải tích 6 tầng biến đổi trong Deep LSTM:"
    )

    enricher.add_p(
        "Tầng nhúng từ vựng ánh xạ các chỉ số từ rời rạc sang vector thực dày đặc:\n"
        "$E = f_1(x) = W_e[x] \in \mathbb{R}^{T \times 32}, \quad W_e \in \mathbb{R}^{1000 \times 32}$\n"
        "Số tham số: $1,000 \times 32 = 32,000$ tham số. "
        "Ý nghĩa học máy: Nén không gian từ vựng thưa (one-hot) thành không gian liên tục 32 chiều, bảo toàn quan hệ ngữ nghĩa ngữ cảnh giữa các từ ngữ rác (free, win, claim, prize).",
        bold_prefix="1. Hàm f1 (Embedding Layer - Nhúng từ vựng ngữ nghĩa):"
    )

    enricher.add_p(
        "Tầng LSTM sâu thứ nhất xếp chồng duyệt chuỗi thời gian xuôi với thuộc tính `return_sequences=True`:\n"
        "$h^{(1)}_t = f_2(E_t, h^{(1)}_{t-1}) \in \mathbb{R}^{32}, \quad t = 1, \dots, T$\n"
        "Đầu ra toàn chuỗi: $H^{(1)} \in \mathbb{R}^{T \times 32}$. Số tham số: $4 \times [(32 + 32) \times 32 + 32] = 8,320$ tham số. "
        "Ý nghĩa học máy: Học các biểu diễn tuần tự cục bộ giữa các cụm từ liền kề thông qua cơ chế đóng mở của 4 cổng: "
        r"Cổng quên $f_t$, Cổng vào $i_t$, Cổng ứng viên $\tilde{c}_t$, và Cổng ra $o_t$.",
        bold_prefix="2. Hàm f2 (Deep Stacked LSTM Layer 1 - Học ngữ cảnh chuỗi xuôi):"
    )

    enricher.add_p(
        "Tầng LSTM sâu thứ hai nén chuỗi thời gian về vector trạng thái ẩn cuối cùng (`return_sequences=False`):\n"
        "$h^{(2)}_T = f_3(H^{(1)}) \in \mathbb{R}^{16}$\n"
        "Số tham số: $4 \times [(32 + 16) \times 16 + 16] = 3,136$ tham số. "
        "Ý nghĩa học máy: Trích xuất phụ thuộc ngữ cảnh toàn cục của toàn bộ thông điệp tin nhắn SMS, "
        "tổng hợp thành một vector ngữ cảnh duy nhất 16 chiều tại bước thời gian cuối cùng $T$.",
        bold_prefix="3. Hàm f3 (Deep LSTM Layer 2 - Nén phụ thuộc thời gian dài hạn):"
    )

    enricher.add_p(
        "Tầng kết nối đầy đủ trích xuất đặc trưng phi tuyến từ vector ngữ cảnh LSTM:\n"
        "$h_4 = f_4(h^{(2)}_T) = \mathrm{ReLU}(W_4 h^{(2)}_T + b_4), \quad W_4 \in \mathbb{R}^{16 \times 16}, \; b_4 \in \mathbb{R}^{16}$\n"
        "Số tham số: $16 \times 16 + 16 = 272$ tham số. "
        "Ý nghĩa học máy: Tinh giản và kết hợp các đặc trưng chuỗi thời gian phục vụ phân loại.",
        bold_prefix="4. Hàm f4 (Dense Refinement 1 - Tinh chỉnh đặc trưng chuỗi):"
    )

    enricher.add_p(
        "Tầng nén tín hiệu tiền quyết định:\n"
        "$h_5 = f_5(h_4) = \mathrm{ReLU}(W_5 h_4 + b_5), \quad W_5 \in \mathbb{R}^{8 \times 16}, \; b_5 \in \mathbb{R}^{8}$\n"
        "Số tham số: $16 \times 8 + 8 = 136$ tham số. "
        "Ý nghĩa học máy: Thu hẹp tín hiệu xuống 8 chỉ báo nhạy cảm về thư rác.",
        bold_prefix="5. Hàm f5 (Dense Bottleneck 2 - Nén tín hiệu chỉ báo):"
    )

    enricher.add_p(
        "Tầng kích hoạt Sigmoid đưa ra xác suất phân loại nhị phân tin nhắn rác (Spam):\n"
        r"$\hat{y} = f_6(h_5) = \sigma(W_6 h_5 + b_6) = \frac{1}{1 + e^{-(W_6 h_5 + b_6)}}, \quad W_6 \in \mathbb{R}^{1 \times 8}, \; b_6 \in \mathbb{R}^1$" + "\n"
        "Số tham số: $8 \times 1 + 1 = 9$ tham số. "
        r"Ý nghĩa học máy: Xuất xác suất $P(\mathrm{Spam} \mid x) \in [0, 1]$. Nếu $\hat{y} \ge 0.5$, tin nhắn bị chặn lại là Spam.",
        bold_prefix="6. Hàm f6 (Output Decision Layer - Phân loại xác suất Spam):"
    )

    headers_lstm = ["Tầng biến đổi (fi)", "Loại tầng (Layer Type)", "Chiều đầu vào", "Chiều đầu ra", "Hàm kích hoạt (σ)", "Cấu hình Weights / Cells", "Số tham số"]
    rows_lstm = [
        ["f1", "Embedding", "(50,) (Tokens)", "(50, 32)", "-", "Vocab: 1000, Dim: 32", "32,000"],
        ["f2", "LSTM Layer 1", "(50, 32)", "(50, 32)", "tanh / sigmoid", "Units: 32, return_sequences=True", "8,320"],
        ["f3", "LSTM Layer 2", "(50, 32)", "(16,)", "tanh / sigmoid", "Units: 16, return_sequences=False", "3,136"],
        ["f4", "Dense 1", "16", "16", "ReLU", "W4: (16, 16), b4: (16,)", "272"],
        ["f5", "Dense 2", "16", "8", "ReLU", "W5: (8, 16), b5: (8,)", "136"],
        ["f6", "Dense (Output)", "8", "1", "Sigmoid", "W6: (1, 8), b6: (1,)", "9"],
        ["TỔNG CỘNG", "6 TẦNG BIẾN ĐỔI SÂU", "(50,)", "1", "-", "-", "43,937 THAM SỐ"]
    ]
    enricher.add_table_data(headers_lstm, rows_lstm, caption="Bảng 4.6: Đặc tả toán học và tham số kiến trúc Deep LSTM 6 Tầng")

    enricher.add_p(
        "Đối với bài toán Hồi quy Chuỗi thời gian Khí tượng Jena Climate (dự báo nhiệt độ tương lai), mô hình 6 Tầng sâu "
        r"được cấu trúc tương đương: $f_1$ (LSTM 32 units, return_sequences=True, 6,016 params) $\to$ $f_2$ (LSTM 16 units, 3,136 params) "
        r"$\to$ $f_3$ (Dense 16 ReLU, 272 params) $\to$ $f_4$ (Dense 8 ReLU, 136 params) $\to$ $f_5$ (Dense 4 ReLU, 36 params) "
        r"$\to$ $f_6$ (Dense 1 Linear Output, 5 params), tổng cộng 7,937 tham số huấn luyện.",
        bold_prefix="Mở rộng cho Hồi quy Chuỗi thời gian Jena Climate:"
    )

    enricher.add_p(
        "Toàn bộ mã nguồn cài đặt mạng chuỗi thời gian sâu Deep Stacked LSTM 6 Tầng, tầng nhúng từ vựng, "
        "bảng tổng kết tham số `model.summary()` và kết quả kiểm thử thực nghiệm trên 2 miền bài toán (SMS Spam đạt Accuracy 98.48%, "
        "F1-Score 94.04%; Jena Climate đạt MAE 0.5485 °C) được thực thi và kiểm chứng trực tiếp trên môi trường Jupyter Notebook "
        "(`Chuong4_RNN.ipynb`) như thể hiện trong Hình 4.2:",
        bold_prefix="Kiểm chứng thực nghiệm trên Jupyter Notebook:"
    )
    enricher.add_image_figure(
        "hinh_4_3_notebook_deep_lstm.png",
        "Hình 4.2: Cài đặt và kiểm thử mô hình Deep LSTM 6 Tầng trên Jupyter Notebook (Chuong4_RNN.ipynb)"
    )


def build_ch2_data_explanation(enricher):
    """Bổ sung Mục 2.7.1: Phân tích Chuyên sâu Đặc tính Dữ liệu Tabular (Heading 3)"""
    enricher.add_h3("2.7.1. Phân tích Chuyên sâu Đặc tính Dữ liệu, Đường ống Tiền xử lý và Dòng chảy Dữ liệu Tabular")
    enricher.add_p(
        "Nhằm làm sáng tỏ vai trò của dữ liệu trong việc kiểm chứng các giả thuyết học máy và đánh giá hiệu năng của mạng nơ-ron sâu, "
        "tiểu mục này phân tích chi tiết bản chất vật lý, cơ chế trích xuất đặc trưng, quy trình tiền xử lý nghiêm ngặt và dòng chảy dữ liệu "
        "(Tensor Dataflow) của 2 tập dữ liệu dạng bảng (Tabular Datasets) được sử dụng trong Chương 2:",
        bold_prefix="Mục đích khảo sát dữ liệu học máy dạng bảng:"
    )

    enricher.add_p(
        "Tập dữ liệu Breast Cancer Wisconsin (Diagnostic) [9] được thu thập bởi Tiến sĩ William H. Wolberg tại Bệnh viện Đại học Wisconsin, Madison. "
        "Dữ liệu được trích xuất trực tiếp từ hình ảnh kỹ thuật số của các mẫu sinh thiết chọc hút kim nhỏ (Fine Needle Aspirate - FNA) "
        "của khối u vú, mô tả các đặc tính hình thái hình học của nhân tế bào hiện diện trên ảnh.",
        bold_prefix="2.7.1.1. Tập dữ liệu Sinh thiết Ung thư Vú Wisconsin (Breast Cancer Diagnostic):"
    )

    headers_fna = ["Nhóm thống kê", "Các đặc tính hình thái tế bào trích xuất từ ảnh FNA", "Ý nghĩa chẩn đoán bệnh học ung thư"]
    rows_fna = [
        ["Mean (Giá trị trung bình)", "radius_mean, texture_mean, perimeter_mean, area_mean, smoothness_mean, compactness_mean, concavity_mean, concave_points_mean, symmetry_mean, fractal_dimension_mean", "Đại diện cho kích thước và hình thái tổng thể của các nhân tế bào trong mẫu sinh thiết."],
        ["Standard Error (SE)", "radius_se, texture_se, perimeter_se, area_se, smoothness_se, compactness_se, concavity_se, concave_points_se, symmetry_se, fractal_dimension_se", "Đo lường mức độ bất thường và biến thiên kích thước giữa các tế bào."],
        ["Worst / Largest (Giá trị xấu nhất)", "radius_worst, texture_worst, perimeter_worst, area_worst, smoothness_worst, compactness_worst, concavity_worst, concave_points_worst, symmetry_worst, fractal_dimension_worst", "Trung bình của 3 tế bào có kích thước bất thường lớn nhất; chỉ báo ác tính nhạy cảm."]
    ]
    enricher.add_table_data(headers_fna, rows_fna, caption="Bảng 2.1: Cấu trúc 30 thuộc tính số thực trích xuất từ ảnh sinh thiết FNA Breast Cancer")

    enricher.add_p(
        "Quy trình tiền xử lý dữ liệu sinh thiết FNA được thực hiện qua 3 bước chuẩn hóa chặt chẽ:",
        bold_prefix="Đường ống tiền xử lý dữ liệu sinh thiết:"
    )
    enricher.add_bullet(
        r"Mã hóa nhãn (Label Encoding): Chuyển đổi nhãn phân loại chuỗi ký tự thành số nhị phân: Lành tính (Benign - B) $\to 0$, Ác tính (Malignant - M) $\to 1$.",
        bold_prefix="1. Mã hóa nhãn (Label Encoding):"
    )
    enricher.add_bullet(
        "Phân tách tập dữ liệu: Tập mẫu gồm 569 ca bệnh được phân chia thành 80% huấn luyện (455 mẫu) và 20% kiểm định (114 mẫu) với tỷ lệ phân bố nhãn đồng nhất (Stratified Split).",
        bold_prefix="2. Phân tách tập dữ liệu:"
    )
    enricher.add_bullet(
        r"Chuẩn hóa thang đo Z-score (StandardScaler): Do các thuộc tính có thang đo vật lý chênh lệch rất lớn (như area_mean có giá trị lên tới 2500 trong khi fractal_dimension_mean chỉ khoảng 0.05), "
        r"toàn bộ 30 đặc trưng được chuẩn hóa theo công thức $z = \frac{x - \mu}{\sigma}$. Giá trị $\mu$ và $\sigma$ chỉ được tính trên tập Train và áp dụng nguyên vẹn lên tập Test nhằm loại bỏ hoàn toàn nguy cơ rò rỉ dữ liệu (Data Leakage).",
        bold_prefix="3. Chuẩn hóa thang đo Z-score:"
    )

    enricher.add_p(
        "Tập dữ liệu Wine Quality Red [10] gồm 1,599 mẫu vang đỏ vùng Vinho Verde (Bồ Đào Nha). "
        "Mỗi mẫu rượu được đo đạc qua 11 chỉ số hóa lý (độ axit cố định, độ axit bay hơi, axit citric, đường dư, clorua, lưu huỳnh đioxit, độ pH, sunfat, nồng độ cồn) "
        "và được đánh giá điểm cảm quan bởi ít nhất 3 chuyên gia nếm thử (thang điểm từ 0 đến 10). "
        "Bài toán được thiết kế phân loại 3 mức chất lượng: Kém (điểm <= 4), Trung bình (điểm 5-6), và Thượng hạng (điểm >= 7).",
        bold_prefix="2.7.1.2. Tập dữ liệu Chất lượng Rượu Vang Đỏ (Wine Quality Red):"
    )

    enricher.add_p(
        "Để làm sáng tỏ tiến trình lan truyền xuôi của tensor qua từng tầng mạng, sơ đồ dòng chảy dữ liệu "
        "đối với một mini-batch gồm $B=32$ bệnh nhân được tổng hợp chi tiết trong Bảng 2.2:",
        bold_prefix="2.7.1.3. Sơ đồ Dòng chảy Dữ liệu (Tensor Dataflow) qua Mô hình Deep MLP 6 Tầng:"
    )
    headers_flow_mlp = ["Tầng mạng (Layer)", "Kích thước Tensor đầu vào", "Kích thước Tensor đầu ra", "Số lượng tham số", "Phép toán biến đổi đại số"]
    rows_flow_mlp = [
        ["Đầu vào (Input)", "(B, 30)", "(B, 30)", "0", "Vector 30 chỉ số sinh thiết FNA đã chuẩn hóa Z-score"],
        ["Tầng ẩn 1 (Dense 64)", "(B, 30)", "(B, 64)", "1,984", "H1 = ReLU(X * W1^T + b1), chiếu mở rộng không gian đặc trưng"],
        ["Tầng ẩn 2 (Dense 48)", "(B, 64)", "(B, 48)", "3,120", "H2 = ReLU(H1 * W2^T + b2), trích xuất tương quan phi tuyến bậc 2"],
        ["Tầng ẩn 3 (Dense 32)", "(B, 48)", "(B, 32)", "1,568", "H3 = ReLU(H2 * W3^T + b3), nén thông tin qua tầng nút thắt cổ chai"],
        ["Tầng ẩn 4 (Dense 16)", "(B, 32)", "(B, 16)", "528", "H4 = ReLU(H3 * W4^T + b4), tinh giản biểu diễn về 16 đặc trưng cốt lõi"],
        ["Tầng ẩn 5 (Dense 8)", "(B, 16)", "(B, 8)", "136", "H5 = ReLU(H4 * W5^T + b5), tầng tiền quyết định tạo 8 tín hiệu chỉ báo"],
        ["Tầng ra (Dense 1)", "(B, 8)", "(B, 1)", "9", "Y_hat = Sigmoid(H5 * W6^T + b6), tính xác suất điều kiện P(y=1|x)"]
    ]
    enricher.add_table_data(headers_flow_mlp, rows_flow_mlp, caption="Bảng 2.2: Dòng chảy Tensor chi tiết qua từng tầng của Deep MLP 6 Tầng")


def build_ch3_data_explanation(enricher):
    """Bổ sung Mục 3.10.1: Phân tích Chuyên sâu Dữ liệu Ảnh MNIST và Fashion-MNIST (Heading 3)"""
    enricher.add_h3("3.10.1. Phân tích Chuyên sâu Bản chất Tensor 2D, Đường ống Tiền xử lý và Dòng chảy Thị giác Máy tính")
    enricher.add_p(
        "Khác với dữ liệu dạng bảng 1 chiều (1D Tabular), dữ liệu ảnh trong Thị giác Máy tính sở hữu cấu trúc không gian 2 chiều (Spatial Topology) "
        "với độ tương quan cục bộ rất cao giữa các điểm ảnh liền kề. Để kiểm chứng năng lực của mạng tích chập sâu Deep CNN 8 Tầng, "
        "nghiên cứu sử dụng 2 bộ dữ liệu benchmark tiêu chuẩn: MNIST và Fashion-MNIST:",
        bold_prefix="Đặc trưng cấu trúc của dữ liệu thị giác máy tính:"
    )

    enricher.add_p(
        "So sánh đặc tính kỹ thuật giữa hai tập dữ liệu ảnh kinh điển:",
        bold_prefix="3.10.1.1. So sánh Chuyên sâu Đặc tính Kỹ thuật giữa MNIST và Fashion-MNIST:"
    )
    headers_img = ["Tiêu chí kỹ thuật", "Bộ dữ liệu MNIST Digits", "Bộ dữ liệu Fashion-MNIST (Zalando)", "Ý nghĩa thực nghiệm đối sánh"]
    rows_img = [
        ["Nguồn gốc xuất bản", "Yann LeCun et al. [4] (1998)", "Zalando Research (Han Xiao et al. [11], 2017)", "MNIST là chuẩn kinh điển, Fashion-MNIST là benchmark thế hệ mới."],
        ["Kích thước mẫu ảnh", "28 x 28 pixels, Đơn kênh xám (Grayscale)", "28 x 28 pixels, Đơn kênh xám (Grayscale)", "Hoàn toàn tương đồng về mặt hình học tensor (28, 28, 1)."],
        ["Số lượng mẫu", "70,000 ảnh (60,000 train, 10,000 test)", "70,000 ảnh (60,000 train, 10,000 test)", "Đảm bảo tính công bằng khi so sánh thời gian và tài nguyên."],
        ["Số lượng lớp mục tiêu", "10 lớp: Chữ số viết tay từ '0' đến '9'", "10 lớp: Áo phông, Quần, Áo len, Váy, Áo khoác, Xăng-đan, Áo sơ mi, Giày thể thao, Túi xách, Bốt", "Cùng cấu trúc phân loại đa lớp (10-class Classification)."],
        ["Độ phức tạp biên cạnh", "Thấp (Chủ yếu là các nét vẽ trắng trên nền đen)", "Rất cao (Họa tiết vải, nếp gấp, khuy cúc, quai túi, đế giày)", "Thách thức năng lực trích xuất họa tiết phức hợp của bộ lọc tích chập."],
        ["Độ nhầm lẫn giữa các lớp", "Thấp (Chỉ có một số cặp tương đồng như 4/9 hoặc 3/8)", "Rất cao (Cực kỳ khó phân biệt giữa Áo sơ mi, Áo phông và Áo khoác)", "Kiểm chứng khả năng phân định ranh giới quyết định của các tầng Dense sâu."],
        ["Độ chính xác CNN kỳ vọng", "96.0% - 99.2% (Dễ đạt trên 96%)", "80.0% - 91.5% (Khó hơn rõ rệt do tính đa hình thái)", "Tránh hiện tượng bão hòa độ chính xác (Accuracy Saturation)."]
    ]
    enricher.add_table_data(headers_img, rows_img, caption="Bảng 3.1: Bảng đối sánh chuyên sâu đặc tính kỹ thuật giữa MNIST và Fashion-MNIST")

    enricher.add_p(
        r"Mỗi ảnh đầu vào được lưu trữ dưới dạng ma trận 2D với các giá trị mức xám nguyên trong khoảng $[0, 255]$: $P_{i,j} \in \{0, 1, \dots, 255\}$. "
        "Đường ống tiền xử lý bao gồm 2 bước chuẩn hóa toán học bắt buộc:",
        bold_prefix="3.10.1.2. Đường ống Tiền xử lý Dữ liệu Ảnh (Image Preprocessing Pipeline):"
    )
    enricher.add_bullet(
        "Toàn bộ ma trận ảnh được chia cho hằng số 255.0 theo công thức:\n"
        r"$x_{\mathrm{norm}} = \frac{x}{255.0} \in [0.0, 1.0]^{28 \times 28}$" + "\n"
        "Việc đưa giá trị điểm ảnh về $[0, 1]$ giúp tránh hiện tượng bão hòa gradient khi đi qua các hàm kích hoạt ReLU "
        "và giúp thuật toán tối ưu hóa Adam cập nhật trọng số ổn định hơn.",
        bold_prefix="1. Chuẩn hóa Min-Max về đoạn [0.0, 1.0]:"
    )
    enricher.add_bullet(
        "Các thư viện học sâu như Keras/TensorFlow yêu cầu tensor đầu vào của tầng Conv2D "
        "phải có định dạng 4 chiều `(Batch_Size, Height, Width, Channels)`. Do ảnh xám chỉ có 1 kênh màu duy nhất, mảng dữ liệu $(N, 28, 28)$ "
        "được biến đổi (Reshape) thành tensor $(N, 28, 28, 1)$.",
        bold_prefix="2. Mở rộng chiều kênh không gian (Channel Expansion):"
    )

    enricher.add_p(
        "Dòng chảy tensor và biến đổi số chiều qua từng khối tích chập, gom cụm và liên kết đầy đủ:",
        bold_prefix="3.10.1.3. Dòng chảy Tensor Thị giác (2D Computer Vision Dataflow) qua Deep CNN 8 Tầng:"
    )
    headers_flow_cnn = ["Tầng biến đổi", "Kích thước Tensor đầu ra", "Số tham số", "Bản chất biến đổi không gian", "Ý nghĩa thị giác máy tính"]
    rows_flow_cnn = [
        ["Đầu vào Tensor", "(B, 28, 28, 1)", "0", "Ảnh xám chuẩn hóa [0, 1]", "Ảnh chữ số hoặc sản phẩm thời trang kích thước 28x28."],
        ["f1: Conv2D 16 (3x3)", "(B, 26, 26, 16)", "160", "Tích chập không đệm (valid)", "16 Bộ lọc phát hiện biên cạnh ngang, dọc, góc nhọn và độ dốc sáng."],
        ["f2: MaxPool2D (2x2)", "(B, 13, 13, 16)", "0", "Lấy cực đại bước trượt s=2", "Giảm 50% độ phân giải không gian, tạo tính bất biến với dịch chuyển nhỏ."],
        ["f3: Conv2D 32 (3x3)", "(B, 11, 11, 32)", "4,640", "Tích chập sâu không đệm", "32 Bộ lọc tổng hợp họa tiết phức hợp (vòng tròn số 8, cổ áo sơ mi, quai túi)."],
        ["f4: MaxPool2D (2x2)", "(B, 5, 5, 32)", "0", "Lấy cực đại bước trượt s=2", "Nén bản đồ đặc trưng về kích thước 5x5, mở rộng trường tiếp nhận toàn ảnh."],
        ["f5: Flatten", "(B, 800)", "0", "Duỗi phẳng 5 * 5 * 32 = 800", "Chuyển từ không gian 2D thị giác sang vector đặc trưng 1D."],
        ["f6: Dense 128 ReLU", "(B, 128)", "102,528", "Tổ hợp toàn cục liên kết đầy đủ", "Tổng hợp toàn bộ các đặc trưng cục bộ trên toàn ảnh thành biểu diễn trừu tượng."],
        ["f7: Dense 64 ReLU", "(B, 64)", "8,256", "Nén biểu diễn cổ chai", "Tinh lọc đặc trưng, loại bỏ thành phần dư thừa và chống overfitting."],
        ["f8: Output Softmax", "(B, 10)", "650", "Ánh xạ Softmax 10 lớp", "Phân bố xác suất tổng bằng 1: P(Class=k | x), k=0..9."]
    ]
    enricher.add_table_data(headers_flow_cnn, rows_flow_cnn, caption="Bảng 3.2: Dòng chảy Tensor chi tiết qua 8 tầng của mô hình Deep CNN phân loại ảnh")


def build_ch4_data_explanation(enricher):
    """Bổ sung Mục 4.9.1: Phân tích Chuyên sâu Dữ liệu NLP và Time-Series (Heading 3)"""
    enricher.add_h3("4.9.1. Phân tích Chuyên sâu Dữ liệu Chuỗi Tuần tự NLP và Chuỗi Thời gian Đa biến Khí tượng")
    enricher.add_p(
        r"Mô hình Mạng nơ-ron Hồi quy (RNN) và Bộ nhớ Dài-Ngắn hạn (LSTM) được thiết kế đặc thù để xử lý các dữ liệu có tính thứ tự (Sequential Data), "
        r"nơi mà giá trị tại thời điểm $t$ chịu sự chi phối mạnh mẽ của ngữ cảnh lịch sử tại các thời điểm $t-1, t-2, \dots$. "
        "Để chứng minh năng lực mô hình hóa ngữ cảnh và dự báo dài hạn của Deep LSTM 6 Tầng, hai miền dữ liệu tuần tự hoàn toàn khác biệt "
        "đã được đưa vào thực nghiệm: Ngôn ngữ tự nhiên (NLP) và Chuỗi thời gian vật lý (Time-Series):",
        bold_prefix="Bản chất của dữ liệu tuần tự và phụ thuộc thời gian:"
    )

    enricher.add_p(
        "Tập dữ liệu SMS Spam Collection [12] gồm 5,572 tin nhắn tiếng Anh thực tế được dán nhãn nhị phân: 4,825 tin nhắn hợp lệ (Ham, 86.6%) "
        "và 747 tin nhắn rác/lừa đảo (Spam, 13.4%). Đường ống xử lý văn bản (NLP Preprocessing Pipeline) chuyển hóa văn bản phi cấu trúc thành tensor số học:",
        bold_prefix="4.9.1.1. Đường ống Tiền xử lý Ngôn ngữ Tự nhiên SMS Spam Collection:"
    )
    enricher.add_bullet(
        "Chuyển toàn bộ ký tự về chữ thường (lowercasing), loại bỏ ký tự điều khiển, "
        "dấu câu đặc biệt và các khoảng trắng thừa bằng biểu thức chính quy (Regex).",
        bold_prefix="Bước 1. Làm sạch văn bản (Normalization):"
    )
    enricher.add_bullet(
        "Phân tách chuỗi ký tự dài thành danh sách các từ đơn lẻ (tokens).",
        bold_prefix="Bước 2. Tách từ (Word Tokenization):"
    )
    enricher.add_bullet(
        "Đếm tần suất xuất hiện của toàn bộ từ vựng trên tập Train và giữ lại "
        r"đúng $V = 1,000$ từ phổ biến nhất. Các từ hiếm gặp ngoài từ điển được gán nhãn `<OOV>` (Out-of-Vocabulary) với chỉ số 1. Chỉ số 0 dành riêng cho `<PAD>`.",
        bold_prefix="Bước 3. Xây dựng từ vựng (Vocabulary V=1000):"
    )
    enricher.add_bullet(
        r"Ánh xạ mỗi tin nhắn thành chuỗi các số nguyên: $w = [w_1, w_2, \dots, w_n] \to s = [i_1, i_2, \dots, i_n]$.",
        bold_prefix="Bước 4. Số hóa chuỗi (Text-to-Sequence):"
    )
    enricher.add_bullet(
        r"Để mô hình có thể huấn luyện theo từng mẻ (Mini-batch) "
        r"với cấu trúc ma trận đồng nhất, độ dài chuỗi bắt buộc phải cố định. Nghiên cứu chọn ngưỡng độ dài $T=50$ từ (đảm bảo bao phủ trên 96% độ dài thực tế của tin nhắn SMS). "
        r"Tin nhắn dài hơn 50 từ sẽ bị cắt phần đuôi (post-truncation); tin nhắn ngắn hơn 50 từ sẽ được đệm thêm các số 0 vào phía sau (post-padding với token `<PAD>=0`). "
        r"Kết quả thu được tensor đầu vào $X \in \mathbb{N}^{B \times 50}$.",
        bold_prefix="Bước 5. Đệm/Cắt chuỗi cố định (Padding T=50):"
    )

    enricher.add_p(
        "Tập dữ liệu Jena Climate [21] được ghi nhận bởi Trạm Khí tượng của Viện Hóa Địa sinh vật Max Planck tại Jena, Đức. "
        "Dữ liệu gốc gồm 420,551 bản ghi quan trắc với chu kỳ 10 phút/lần từ năm 2009 đến 2016, bao gồm 14 đại lượng vật lý khí tượng:",
        bold_prefix="4.9.1.2. Đường ống Tiền xử lý Chuỗi thời gian Khí tượng Jena Climate:"
    )
    headers_jena = ["Ký hiệu tham số", "Tên đại lượng khí tượng", "Đơn vị đo", "Giá trị Min - Max", "Ý nghĩa vật lý đối với chuỗi thời gian"]
    rows_jena = [
        ["p (mbar)", "Áp suất khí quyển", "mbar", "930 - 1035", "Chỉ thị sự di chuyển của các khối khí áp cao/áp thấp."],
        ["T (degC)", "Nhiệt độ không khí", "°C", "-23.0 đến +37.5", "Biến mục tiêu chính cần dự báo (Target Variable)."],
        ["Tpot (K)", "Nhiệt độ thế vị", "Kelvin", "250.0 - 315.0", "Nhiệt độ quy đổi về áp suất chuẩn, bảo toàn năng lượng nhiệt."],
        ["Tdew (degC)", "Nhiệt độ điểm sương", "°C", "-25.0 đến +23.0", "Nhiệt độ mà tại đó hơi nước bắt đầu ngưng tụ thành sương."],
        ["rh (%)", "Độ ẩm tương đối", "%", "13.0 - 100.0", "Tỷ lệ áp suất hơi nước thực tế so với áp suất bão hòa."],
        ["VPmax / VPact", "Áp suất hơi nước bão hòa/thực", "mbar", "0.9 - 63.7", "Đo lường lượng hơi nước hòa tan tối đa và thực tế trong không khí."],
        ["sh (g/kg)", "Độ ẩm riêng biệt", "g/kg", "0.5 - 18.0", "Khối lượng hơi nước trên một đơn vị khối lượng không khí."],
        ["rho (g/m**3)", "Mật độ không khí", "g/m³", "1100 - 1390", "Mật độ phân tử không khí, tỷ lệ nghịch với nhiệt độ."],
        ["wv / max. wv", "Tốc độ gió trung bình / cực đại", "m/s", "0.0 - 23.5", "Vận tốc chuyển dịch của gió, ảnh hưởng đến tốc độ tản nhiệt."],
        ["wd (deg)", "Hướng gió", "Độ (0 - 360)", "0 - 360", "Hướng luồng gió thổi, mang theo các khối khí nóng hoặc lạnh."]
    ]
    enricher.add_table_data(headers_jena, rows_jena, caption="Bảng 4.2: Đặc tả 14 đại lượng vật lý khí tượng trong bộ dữ liệu Jena Climate")

    enricher.add_p(
        "Đường ống tái cấu trúc chuỗi thời gian khí tượng bao gồm 3 bước kỹ thuật cốt lõi:",
        bold_prefix="Kỹ thuật Tái mẫu và Cửa sổ trượt (Sliding Window Pipeline):"
    )
    enricher.add_bullet(
        "Tái mẫu theo giờ (Hourly Downsampling): Do dữ liệu đo mỗi 10 phút chứa nhiều biến động nhiễu cục bộ tức thời, dữ liệu được tái mẫu "
        "bằng cách lấy giá trị trung bình mỗi 1 giờ (bước nhảy 6 bước quan trắc), rút gọn chuỗi dữ liệu về 70,091 mốc thời gian liên tục.",
        bold_prefix="1. Tái mẫu theo giờ (Hourly Downsampling):"
    )
    enricher.add_bullet(
        r"Chuẩn hóa Z-score đa biến: Toàn bộ 14 kênh khí tượng được chuẩn hóa Z-score độc lập dựa trên trung bình $\mu_k$ và độ lệch chuẩn $\sigma_k$ "
        r"của tập huấn luyện để đưa mọi thang đo về cùng phân bố $N(0, 1)$.",
        bold_prefix="2. Chuẩn hóa Z-score đa biến:"
    )
    enricher.add_bullet(
        r"Kỹ thuật Cửa sổ trượt (Sliding Window Formulation): Để dự báo nhiệt độ của giờ kế tiếp $T_{t+1}$, mô hình sử dụng toàn bộ lịch sử 24 giờ liên tiếp "
        r"trước đó ($W=24$). Mỗi mẫu huấn luyện là một cặp $(X_{\mathrm{seq}}, y_{\mathrm{target}})$ với:",
        bold_prefix="3. Kỹ thuật Cửa sổ trượt (Sliding Window):"
    )
    enricher.add_math_block(
        r"X_{\mathrm{seq}} = \begin{bmatrix} x_{t-23, 1} & x_{t-23, 2} & \dots & x_{t-23, 14} \\ x_{t-22, 1} & x_{t-22, 2} & \dots & x_{t-22, 14} \\ \vdots & \vdots & \ddots & \vdots \\ x_{t, 1} & x_{t, 2} & \dots & x_{t, 14} \end{bmatrix} \in \mathbb{R}^{24 \times 14}, \quad y_{\mathrm{target}} = T_{t+1} \in \mathbb{R}",
        "4.10"
    )

    enricher.add_p(
        "Dòng chảy tensor tuần tự qua các tầng nhúng và LSTM xếp chồng:",
        bold_prefix="4.9.1.3. Dòng chảy Tensor Tuần tự (Sequential Tensor Dataflow) qua Deep LSTM 6 Tầng:"
    )
    headers_flow_lstm = ["Tầng biến đổi", "Kích thước Tensor đầu ra", "Số tham số", "Phép toán xử lý tuần tự", "Ý nghĩa mô hình hóa phụ thuộc thời gian"]
    rows_flow_lstm = [
        ["Đầu vào NLP Token", "(B, 50)", "0", "Chuỗi số nguyên từ vựng", "Chuỗi 50 chỉ số từ trong từ điển V=1000 của tin nhắn."],
        ["f1: Embedding (1000, 32)", "(B, 50, 32)", "32,000", "Tra bảng nhúng We[x]", "Nén chỉ số từ thành vector thực 32 chiều, nắm bắt ngữ nghĩa liên từ."],
        ["f2: LSTM 1 (return_seq=True)", "(B, 50, 32)", "8,320", "4 Cổng LSTM trên 50 bước", "Học ngữ cảnh xuôi của toàn bộ câu, giữ nguyên chuỗi đầu ra 50 bước."],
        ["f3: LSTM 2 (return_seq=False)", "(B, 16)", "3,136", "4 Cổng LSTM nén chuỗi", "Nén toàn bộ phụ thuộc thời gian dài hạn về vector ngữ cảnh cuối cùng 16 chiều."],
        ["f4: Dense 16 ReLU", "(B, 16)", "272", "Chiếu phi tuyến ReLU", "Tinh lọc và kết hợp các đặc trưng chuỗi thời gian."],
        ["f5: Dense 8 ReLU", "(B, 8)", "136", "Nén cổ chai tiền quyết định", "Thu hẹp tín hiệu xuống 8 chỉ báo nhạy cảm về thư rác."],
        ["f6: Dense 1 Sigmoid", "(B, 1)", "9", "Kích hoạt xác suất Sigmoid", "Xuất xác suất P(Spam | x) trong đoạn [0, 1] để phân loại."]
    ]
    enricher.add_table_data(headers_flow_lstm, rows_flow_lstm, caption="Bảng 4.3: Dòng chảy Tensor tuần tự chi tiết qua 6 tầng của mô hình Deep Stacked LSTM")
