# scripts/report_parts/chapter1.py

def add_chapter_1(builder):
    add_h1 = builder['add_h1']
    add_h2 = builder['add_h2']
    add_h3 = builder['add_h3']
    add_p = builder['add_p']
    add_bullet = builder['add_bullet']

    add_h1("CHƯƠNG 1. LỊCH SỬ PHÁT TRIỂN CỦA TRÍ TUỆ NHÂN TẠO")

    add_h2("1.1. Khái niệm Trí tuệ Nhân tạo (AI)")
    add_p(
        "Trí tuệ Nhân tạo (Artificial Intelligence - AI) là một nhánh liên ngành của khoa học máy tính, toán học, "
        "khoa học nhận thức và triết học, hướng tới mục tiêu xây dựng các hệ thống tính toán có khả năng thực hiện "
        "các tác vụ mà thông thường đòi hỏi trí tuệ của con người. Những tác vụ này bao gồm nhưng không giới hạn ở: "
        "nhận thức thị giác, nhận dạng và hiểu ngôn ngữ tự nhiên, học hỏi từ kinh nghiệm, suy luận logic trong điều kiện thông tin "
        "không chắc chắn, và ra quyết định hành động tối ưu trong môi trường động."
    )
    add_p(
        "Để định nghĩa AI một cách khoa học và tránh những suy diễn cảm tính, Stuart Russell và Peter Norvig trong giáo trình kinh điển "
        "'Artificial Intelligence: A Modern Approach' (giáo trình được giảng dạy tại hơn 1.500 trường đại học trên toàn thế giới) "
        "đã phân loại các định nghĩa AI theo một ma trận 2 chiều gồm 4 góc nhìn chuẩn mực:",
        bold_prefix="Bốn góc nhìn chuẩn mực của Russell & Norvig:"
    )
    add_bullet(
        "Hướng tiếp cận mô hình hóa nhận thức (Cognitive Modeling). Mục tiêu là tìm hiểu xem não bộ con người hoạt động như thế nào "
        "thông qua hai con đường: nội quan (tự quan sát dòng suy nghĩ của bản thân) và thực nghiệm tâm lý học/khoa học thần kinh, "
        "sau đó chuyển dịch các quy luật nhận thức đó thành các thuật toán trên máy tính.",
        bold_prefix="1. Hệ thống suy nghĩ như con người (Thinking Humanly):"
    )
    add_bullet(
        "Hướng tiếp cận thực chứng hành vi. Tiêu biểu nhất là phép thử Turing (Turing Test) do nhà toán học Alan Turing đề xuất năm 1950. "
        "Một cỗ máy được coi là có trí thông minh nếu trong một cuộc giao tiếp bằng văn bản mù đôi (double-blind text interrogation), "
        "giám khảo con người không thể phân biệt được đối tượng trả lời là người hay máy. Để vượt qua phép thử này, cỗ máy cần hội tụ: "
        "Xử lý ngôn ngữ tự nhiên (NLP), Biểu diễn tri thức (Knowledge Representation), Suy luận tự động (Automated Reasoning), "
        "và Học máy (Machine Learning).",
        bold_prefix="2. Hệ thống hành động như con người (Acting Humanly):"
    )
    add_bullet(
        "Hướng tiếp cận dựa trên 'Quy luật của tư duy' (Laws of Thought) bắt nguồn từ tam đoạn luận của Aristotle. Hệ thống sử dụng "
        "logic hình thức (Formal Logic) để mô hình hóa các tiên đề và luật suy diễn nhằm đưa ra các kết luận luôn luôn đúng. "
        "Tuy nhiên, hạn chế của hướng tiếp cận này là rất khó biểu diễn các tri thức không chắc chắn (uncertain knowledge) "
        "và dễ bị bế tắc do bùng nổ tổ hợp trong không gian tìm kiếm.",
        bold_prefix="3. Hệ thống suy nghĩ hợp lý (Thinking Rationally):"
    )
    add_bullet(
        "Hướng tiếp cận Tác tử hợp lý (Rational Agent). Một tác tử (agent) là bất kỳ thực thể nào có thể tiếp nhận kích thích "
        "từ môi trường thông qua các cảm biến (sensors) và tác động trở lại môi trường thông qua các cơ cấu chấp hành (actuators). "
        "Một tác tử hợp lý là tác tử luôn hành động sao cho cực đại hóa giá trị kỳ vọng của một thước đo hiệu năng (Performance Measure) "
        "dựa trên các bằng chứng quan sát được và tri thức tích lũy sẵn có. Đây chính là định nghĩa bao quát và chi phối toàn bộ ngành AI hiện đại.",
        bold_prefix="4. Hệ thống hành động hợp lý (Acting Rationally):"
    )
    add_p(
        "Xét theo mức độ năng lực, giới học thuật phân chia AI thành ba cấp bậc: "
        "(1) AI Hẹp (Narrow AI / Weak AI) - các hệ thống được thiết kế và tối ưu để giải quyết một tác vụ chuyên biệt duy nhất "
        "(nhận diện khuôn mặt, chơi cờ vua, phân loại spam); toàn bộ các hệ thống AI hiện nay đều thuộc nhóm này; "
        "(2) AI Tổng quát (Artificial General Intelligence - AGI / Strong AI) - hệ thống giả định có trí tuệ tương đương con người, "
        "có khả năng học hỏi và tự chuyển giao tri thức qua nhiều miền tác vụ khác nhau một cách độc lập; "
        "(3) Siêu trí tuệ nhân tạo (Artificial Superintelligence - ASI) - trí tuệ máy móc vượt xa trí tuệ của toàn bộ nhân loại cộng lại "
        "trên mọi lĩnh vực sáng tạo khoa học và kỹ năng xã hội."
    )

    add_h2("1.2. Giai đoạn hình thành (Trước 1956)")
    add_p(
        "Những mầm mống đầu tiên của AI xuất hiện từ sự giao thoa giữa toán học logic, sinh lý học thần kinh và lý thuyết điều khiển học "
        "vào giữa thế kỷ 20 với ba mốc son mang tính nền móng:",
        bold_prefix="Các nền tảng tiền đề:"
    )
    add_p(
        "Năm 1943, nhà thần kinh học Warren McCulloch và nhà logic học Walter Pitts công bố công trình lịch sử "
        "'A Logical Calculus of the Ideas Immanent in Nervous Activity'. Họ đã xây dựng mô hình nơ-ron nhân tạo đầu tiên trong lịch sử, "
        "mô phỏng nơ-ron sinh học dưới dạng một đơn vị xử lý nhị phân: nhận các tín hiệu vào kích thích (excitatory) hoặc ức chế (inhibitory), "
        "tổng hợp tuyến tính và kích hoạt đầu ra (0 hoặc 1) dựa trên một ngưỡng ngưỡng cố định. McCulloch và Pitts đã chứng minh bằng toán học "
        "rằng một mạng lưới các nơ-ron nhị phân như vậy có khả năng tính toán bất kỳ hàm logic Boolean nào (AND, OR, NOT) và tương đương "
        "với một máy Turing phổ quát (Universal Turing Machine). Đây là điểm khởi đầu cho toàn bộ lĩnh vực Mạng nơ-ron nhân tạo (ANN).",
        bold_prefix="1. Mô hình nơ-ron McCulloch-Pitts (1943):"
    )
    add_p(
        "Năm 1949, nhà tâm lý học người Canada Donald Hebb xuất bản cuốn sách 'The Organization of Behavior', đề xuất quy tắc học tập Hebb "
        "(Hebbian Learning Rule). Hebb giả định rằng khi một nơ-ron liên tục tham gia vào việc kích hoạt một nơ-ron khác, liên kết synap "
        "giữa chúng sẽ được củng cố và tăng cường ('Neurons that fire together, wire together'). Đây chính là công thức toán học đầu tiên "
        "mô tả cơ chế thích nghi trọng số (weight adaptation), đặt tiền đề trực tiếp cho các thuật toán cập nhật trọng số trong học máy sau này.",
        bold_prefix="2. Quy tắc học tập thần kinh Hebb (1949):"
    )
    add_p(
        "Năm 1950, Alan Turing xuất bản bài báo kinh điển 'Computing Machinery and Intelligence' trên tạp chí triết học Mind, "
        "mở đầu bằng câu hỏi chấn động giới học thuật: 'Can machines think?' (Cỗ máy có thể tư duy được không?). Turing đã thiết kế "
        "Trò chơi bắt chước (The Imitation Game - tiền thân của Turing Test) và đặt ra những phán đoán thiên tài về việc cỗ máy có thể học "
        "từ dữ liệu thay vì con người phải lập trình sẵn mọi tri thức. Ông đề xuất ý tưởng xây dựng một 'cỗ máy trẻ con' (child machine) "
        "rồi dạy dỗ nó qua quá trình tương tác và thưởng/phạt—chính là phôi thai của Học có giám sát và Học tăng cường ngày nay.",
        bold_prefix="3. Alan Turing và Phép thử Turing (1950):"
    )

    add_h2("1.3. Hội nghị Dartmouth (1956) - Khởi nguồn ngành AI")
    add_p(
        "Mùa hè năm 1956, Hội nghị chuyên đề kéo dài 2 tháng tại Đại học Dartmouth (Hanover, New Hampshire, Mỹ) đã chính thức diễn ra, "
        "đánh dấu sự ra đời của Trí tuệ Nhân tạo với tư cách là một ngành khoa học độc lập. Bốn nhân vật khởi xướng chính bao gồm:",
        bold_prefix="Sự kiện lịch sử Dartmouth 1956:"
    )
    add_bullet("Trợ lý giáo sư toán tại Dartmouth, người đóng vai trò điều phối chính.", bold_prefix="John McCarthy:")
    add_bullet("Nghiên cứu sinh Harvard, chuyên gia hàng đầu về lý thuyết mạng nơ-ron.", bold_prefix="Marvin Minsky:")
    add_bullet("Trưởng nhóm nghiên cứu thông tin tại tập đoàn IBM.", bold_prefix="Nathaniel Rochester:")
    add_bullet("Nhà toán học tại Bell Labs, cha đẻ của Lý thuyết Thông tin.", bold_prefix="Claude Shannon:")
    add_p(
        "Trong bản đề xuất tài trợ gửi Quỹ Rockefeller năm 1955, John McCarthy đã lần đầu tiên đưa ra thuật ngữ 'Artificial Intelligence'. "
        "Mệnh đề cốt lõi của hội nghị khẳng định: 'Mọi khía cạnh của việc học tập hoặc bất kỳ đặc tính nào khác của trí thông minh về mặt nguyên tắc "
        "đều có thể được mô tả chính xác đến mức có thể chế tạo một cỗ máy mô phỏng nó'.",
        bold_prefix="Khẳng định lịch sử:"
    )
    add_p(
        "Tại hội nghị, Allen Newell và Herbert Simon (thuộc Viện Công nghệ Carnegie) đã công bố chương trình Logic Theorist. "
        "Chương trình này có khả năng tự động chứng minh 38 trong tổng số 52 định lý toán học trong chương 2 cuốn 'Principia Mathematica' "
        "của Bertrand Russell và Alfred North Whitehead, thậm chí tìm ra cách chứng minh một định lý ngắn gọn hơn cả nguyên bản của các tác giả. "
        "Logic Theorist đã chứng minh cho toàn thế giới thấy rằng máy tính không đơn thuần là cỗ máy tính toán số học khô khan mà hoàn toàn "
        "có thể xử lý các ký hiệu biểu tượng trừu tượng để thực hiện các thao tác suy luận trí tuệ đỉnh cao.",
        bold_prefix="Phần mềm Logic Theorist:"
    )

    add_h2("1.4. Giai đoạn phát triển ban đầu và Kỳ vọng (1956 - 1974)")
    add_p(
        "Sau hội nghị Dartmouth, AI bước vào thời kỳ hoàng kim ban đầu với sự lạc quan tột độ từ giới học thuật và các cơ quan tài trợ chính phủ. "
        "Các thành tựu đột phá liên tiếp xuất hiện:"
    )
    add_bullet(
        "Allen Newell và Herbert Simon phát triển hệ thống giải bài toán tổng quát, sử dụng kỹ thuật phân tích mục tiêu - phương tiện "
        "(Means-Ends Analysis) để thu hẹp khoảng cách giữa trạng thái hiện tại và trạng thái đích.",
        bold_prefix="1. General Problem Solver (GPS - 1959):"
    )
    add_bullet(
        "Năm 1958, Frank Rosenblatt tại Cornell Aeronautical Laboratory chế tạo cỗ máy phần cứng Mark I Perceptron. "
        "Không giống như mô hình tĩnh của McCulloch-Pitts, Perceptron của Rosenblatt có các trọng số liên tục và có một thuật toán học lặp "
        "(Perceptron Learning Algorithm) tự động điều chỉnh trọng số dựa trên sai số dự đoán. New York Times thời bấy giờ đã ca ngợi Perceptron "
        "là 'phôi thai của một cỗ máy điện tử có thể tự đi, tự nói, tự nhìn, tự viết và tự nhận thức sự tồn tại của chính mình'.",
        bold_prefix="2. Mô hình Perceptron của Frank Rosenblatt (1958):"
    )
    add_bullet(
        "Joseph Weizenbaum tại MIT phát triển ELIZA, một chương trình mô phỏng nhà trị liệu tâm lý Rogerian bằng cách trích xuất từ khóa "
        "và phản hồi theo khuôn mẫu định sẵn, mở đầu cho lĩnh vực Chatbot và tương tác người - máy.",
        bold_prefix="3. Xử lý ngôn ngữ tự nhiên sơ khai với ELIZA (1965):"
    )
    add_bullet(
        "Năm 1958, John McCarthy phát minh ra LISP, ngôn ngữ lập trình xử lý danh sách với cơ chế tự động thu gom rác (Garbage Collection), "
        "nhanh chóng trở thành ngôn ngữ tiêu chuẩn thống trị nghiên cứu AI trong hơn ba thập kỷ.",
        bold_prefix="4. Ngôn ngữ LISP (1958):"
    )

    add_h2("1.5. Các thời kỳ thoái trào (AI Winters)")
    add_p(
        "Sự lạc quan quá mức và những tuyên bố phóng đại vượt xa năng lực thực tế của phần cứng và thuật toán đã đẩy AI vào hai đợt khủng hoảng "
        "sâu sắc được gọi là các 'Mùa đông AI' (AI Winters), nơi các nguồn tài trợ bị cắt giảm gần như hoàn toàn và các nghiên cứu bị đình trệ:"
    )
    add_p(
        "Năm 1969, Marvin Minsky và Seymour Papert xuất bản cuốn sách toán học 'Perceptrons'. Cuốn sách đã chứng minh một cách chặt chẽ "
        "rằng mô hình Perceptron một tầng (Single-Layer Perceptron) về mặt cấu trúc không thể giải quyết được bài toán logic cơ bản XOR (Exclusive-OR) "
        "vì hàm XOR không khả phân tuyến tính (linearly separable). Mặc dù các tác giả thừa nhận mạng nhiều tầng (Multilayer Perceptrons) có thể giải quyết được, "
        "nhưng họ bi quan cho rằng việc tìm ra thuật toán huấn luyện mạng nhiều tầng là bất khả thi. Nhận định này đã dập tắt toàn bộ niềm tin "
        "và tài trợ cho mạng nơ-ron nhân tạo suốt hơn một thập kỷ.",
        bold_prefix="a. Mùa đông AI lần thứ nhất (1974 - 1980) - Cú đòn lý thuyết XOR:"
    )
    add_p(
        "Năm 1973, Giáo sư James Lighthill công bố bản báo cáo đánh giá nghiên cứu AI cho chính phủ Anh. Báo cáo kết luận rằng các giải thuật AI "
        "hoàn toàn thất bại khi mở rộng quy mô từ các 'thế giới đồ chơi' (toy worlds) ra các bài toán thực tế do hiện tượng 'Bùng nổ tổ hợp' "
        "(Combinatorial Explosion). Tại Mỹ, Đạo luật Mansfield buộc cơ quan DARPA phải cắt giảm tài trợ cho các nghiên cứu AI lý thuyết không mang tính ứng dụng quân sự ngay lập tức.",
        bold_prefix="Báo cáo Lighthill (1973) và sự cắt giảm tài trợ của DARPA:"
    )
    add_p(
        "Đầu thập niên 1980, AI phục hồi mạnh mẽ nhờ làn sóng Hệ chuyên gia (Expert Systems)—các hệ thống tri thức mã hóa luật chuyên gia "
        "dưới dạng IF-THEN (như R1/XCON của DEC giúp định hình cấu hình máy tính VAX, tiết kiệm 40 triệu USD/năm). Tuy nhiên, các hệ chuyên gia "
        "nhanh chóng bộc lộ điểm yếu chí tử: chi phí bảo trì và cập nhật tri thức quá tốn kém (Knowledge Acquisition Bottleneck), hệ thống cực kỳ 'giòn' (brittle) "
        "khi gặp trường hợp nằm ngoài tập luật, và sự sụp đổ của thị trường máy tính LISP chuyên dụng trước sự xuất hiện của các máy tính cá nhân "
        "dùng chip Intel 386/486 giá rẻ. Làn sóng tài trợ lại bị đóng băng lần thứ hai.",
        bold_prefix="b. Mùa đông AI lần thứ hai (1987 - 1993) - Sự sụp đổ của Hệ chuyên gia:"
    )

    add_h2("1.6. Sự trỗi dậy của Machine Learning (Thập niên 1990 - 2000)")
    add_p(
        "Rút kinh nghiệm từ sự sụp đổ của AI biểu tượng (Symbolic AI) dựa trên quy tắc cứng nhắc, cộng đồng khoa học đã chuyển dịch mạnh mẽ "
        "sang hướng tiếp cận Machine Learning thống kê (Statistical Machine Learning)—học quy luật xác suất trực tiếp từ dữ liệu mẫu:",
        bold_prefix="Bước ngoặt phương pháp luận dữ liệu:"
    )
    add_bullet(
        "Năm 1986, David Rumelhart, Geoffrey Hinton và Ronald Williams xuất bản bài báo kinh điển trên tạp chí Nature: "
        "'Learning representations by back-propagating errors'. Bài báo tái khám phá thuật toán Lan truyền ngược (Backpropagation), "
        "giải quyết triệt để rào cản XOR của Minsky và cho phép huấn luyện hiệu quả mạng nơ-ron nhiều tầng thông qua giải tích đạo hàm ma trận.",
        bold_prefix="1. Tái sinh thuật toán Backpropagation (1986):"
    )
    add_bullet(
        "Năm 1995, Vladimir Vapnik và Corinna Cortes đề xuất Support Vector Machines. Dựa trên lý thuyết học thống kê (Statistical Learning Theory), "
        "SVM tìm siêu phẳng phân cách tối đa hóa lề (Maximum Margin) và sử dụng cơ chế hàm nhân (Kernel Trick) để chiếu dữ liệu phi tuyến "
        "lên không gian chiều cao mà không bị bẫy cực tiểu cục bộ (local minima). SVM thống trị giới học máy suốt hơn 15 năm sau đó.",
        bold_prefix="2. Support Vector Machines (SVM - 1995):"
    )
    add_bullet(
        "Leo Breiman (2001) đề xuất mô hình Rừng ngẫu nhiên kết hợp kỹ thuật lấy mẫu tái lặp (Bagging) và chọn đặc trưng ngẫu nhiên, "
        "mang lại khả năng chống quá khớp và độ chính xác phân loại vượt bậc trên dữ liệu bảng.",
        bold_prefix="3. Random Forest và Ensemble Learning (2001):"
    )
    add_bullet(
        "Tháng 5 năm 1997, siêu máy tính Deep Blue của IBM đánh bại đại kiện tướng cờ vua thế giới Garry Kasparov, "
        "khẳng định sức mạnh vượt bậc của tính toán song song kết hợp hàm đánh giá trạng thái.",
        bold_prefix="4. Deep Blue đánh bại Garry Kasparov (1997):"
    )

    add_h2("1.7. Kỷ nguyên Học sâu (Deep Learning - 2012 đến nay)")
    add_p(
        "Mặc dù lý thuyết mạng nơ-ron sâu đã tồn tại từ lâu, nhưng chúng chỉ thực sự bùng nổ khi hội tụ đủ ba điều kiện lịch sử:",
        bold_prefix="Tam giác hội tụ của Deep Learning:"
    )
    add_bullet(
        "Sự bùng nổ của Internet tạo ra các tập dữ liệu khổng lồ có gán nhãn, tiêu biểu là ImageNet với hơn 14 triệu hình ảnh.",
        bold_prefix="1. Dữ liệu lớn (Big Data):"
    )
    add_bullet(
        "Các vi xử lý đồ họa (GPU NVIDIA) với hàng nghìn lõi tính toán song song thông qua CUDA đã giúp tăng tốc độ tính toán "
        "các phép nhân ma trận lên hàng trăm lần so với CPU truyền thống.",
        bold_prefix="2. Năng lực phần cứng đột phá (GPU Acceleration):"
    )
    add_bullet(
        "Hàm kích hoạt ReLU giải quyết triệt để hiện tượng triệt tiêu gradient, kết hợp kỹ thuật Dropout và Batch Normalization.",
        bold_prefix="3. Đột phá thuật toán:"
    )
    add_p(
        "Tháng 10 năm 2012, Alex Krizhevsky, Ilya Sutskever và Geoffrey Hinton giới thiệu mạng nơ-ron tích chập AlexNet tham gia cuộc thi "
        "ImageNet (ILSVRC 2012). AlexNet đã nghiền nát tất cả các phương pháp thị giác máy tính truyền thống dựa trên trích xuất đặc trưng thủ công "
        "(như SIFT, HOG kết hợp SVM) khi hạ tỷ lệ lỗi Top-5 từ 26.2% xuống còn 15.3%. Sự kiện này đã chính thức châm ngòi cho cuộc cách mạng Deep Learning toàn cầu.",
        bold_prefix="Bước ngoặt AlexNet (2012):"
    )
    add_p(
        "Năm 2016, hệ thống AlphaGo của Google DeepMind đã đánh bại huyền thoại cờ vây thế giới Lee Sedol với tỷ số 4-1. "
        "Bằng cách kết hợp mạng nơ-ron sâu, tìm kiếm cây Monte Carlo (MCTS) và Học tăng cường sâu (Deep Reinforcement Learning), "
        "AlphaGo đã chinh phục trò chơi có không gian trạng thái lớn hơn số nguyên tử trong vũ trụ quan sát được (10^170), "
        "tạo nên một cột mốc lịch sử tương đương cuộc đổ bộ lên mặt trăng của ngành AI.",
        bold_prefix="Kỳ tích AlphaGo (2016):"
    )

    add_h2("1.8. Generative AI, Foundation Models và Xu hướng Chuyển dịch sang Agentic AI (Cập nhật Tieuluan_03)", is_updated=True)
    add_p(
        "Từ năm 2017 đến nay, AI bước vào thời kỳ bùng nổ Trí tuệ Nhân tạo Tạo sinh (Generative AI) với kiến trúc Transformer "
        "do nhóm tác giả Google đề xuất trong bài báo 'Attention Is All You Need'. Bằng cách loại bỏ hoàn toàn cơ chế tuần tự của RNN "
        "và thay thế bằng cơ chế Tự chú ý (Self-Attention), Transformer cho phép huấn luyện song song hóa tối đa trên cụm GPU đồ sộ.",
        bold_prefix="Kiến trúc Transformer (2017):",
        is_updated=True
    )
    add_p(
        "Sự xuất hiện của dòng mô hình GPT (OpenAI), BERT (Google), LLaMA (Meta), Claude (Anthropic) và Gemini (Google) đã chứng minh Quy luật Tỷ lệ (Scaling Laws): "
        "khi mô hình đạt quy mô hàng trăm tỷ tham số và được huấn luyện trên hàng nghìn tỷ token văn bản, các 'Năng lực đột sinh' "
        "(Emergent Abilities) xuất hiện, mang lại khả năng lập luận logic đa bước (Chain-of-Thought), lập trình mã nguồn phức tạp, "
        "tóm tắt văn bản học thuật và thấu hiểu ngữ cảnh đa ngôn ngữ.",
        bold_prefix="Mô hình Ngôn ngữ Lớn (LLMs & Foundation Models):",
        is_updated=True
    )

    add_h3("1.8.1. Sự dịch chuyển mô hình tính toán: Từ Reactive AI sang Autonomous Agentic AI", is_updated=True)
    add_p(
        "Trong suốt giai đoạn 2020-2023, các mô hình ngôn ngữ lớn hoạt động chủ yếu dưới dạng 'Reactive AI' (AI phản ứng thụ động): "
        "người dùng cung cấp câu lệnh (prompt), mô hình suy diễn một lần (single-shot feedforward) và trả về văn bản hoàn chỉnh. "
        "Tuy nhiên, hạn chế cố hữu của cơ chế này là mô hình hoàn toàn thụ động, không có khả năng tự kiểm chứng sự thật, "
        "không có công cụ tương tác với thế giới thực bên ngoài và không thể thực thi các tác vụ nhiều bước phức tạp đòi hỏi lập kế hoạch.",
        bold_prefix="Hạn chế của AI phản ứng thụ động:",
        is_updated=True
    )
    add_p(
        "Bước sang năm 2024-2026, ngành Trí tuệ Nhân tạo chứng kiến một bước ngoặt mô hình (Paradigm Shift) căn bản: "
        "sự chuyển dịch từ Mô hình Ngôn ngữ Lớn đơn lẻ sang Hệ Thống Tác Tử Tự Chủ (Autonomous Agentic AI / AI Agents). "
        "Một AI Agent không chỉ đơn thuần là bộ sinh từ tiếp theo (next-token predictor), mà là một thực thể tính toán thông minh có đầy đủ 4 trụ cột:",
        bold_prefix="Bước ngoặt Agentic AI:",
        is_updated=True
    )
    add_bullet(
        "Khả năng phân rã mục tiêu lớn thành chuỗi các nhiệm vụ con (Task Decomposition), lập luận suy diễn từng bước và tự động điều chỉnh kế hoạch khi gặp trở ngại.",
        bold_prefix="1. Lập kế hoạch (Planning & Reasoning):",
        is_updated=True
    )
    add_bullet(
        "Khả năng gọi và tương tác với các công cụ ngoại vi (Tools / APIs), thực thi mã nguồn Python, truy vấn các cơ sở dữ liệu quan hệ SQL hoặc cơ sở dữ liệu đồ thị Neo4j.",
        bold_prefix="2. Sử dụng công cụ (Tool Use & Action Execution):",
        is_updated=True
    )
    add_bullet(
        "Tích hợp Bộ nhớ ngắn hạn (Short-term Working Memory qua context window) và Bộ nhớ dài hạn (Long-term Episodic & Semantic Memory qua Vector Database và Knowledge Graph).",
        bold_prefix="3. Quản trị bộ nhớ (Memory Architecture):",
        is_updated=True
    )
    add_bullet(
        "Khả năng tự soi chiếu kết quả thực thi (Self-Reflection), phát hiện lỗi sai trong mã nguồn hoặc suy luận, và tự kích hoạt vòng lặp hiệu chỉnh (Error-Correction Loop).",
        bold_prefix="4. Tự phản tư và sửa sai (Reflection & Self-Correction):",
        is_updated=True
    )

    add_h3("1.8.2. Chu trình ReAct và Tích hợp Đồ thị Tri thức trong Hệ Tác tử", is_updated=True)
    add_p(
        "Chu trình ReAct (Reasoning + Acting - Yao et al., ICLR 2023) đã trở thành xương sống vận hành của các tác tử thông minh. "
        "Thay vì lập luận tách rời hành động, tác tử duy trì một chu trình đan xen liên tục: "
        "[Suy nghĩ (Thought) -> Chọn hành động (Action) -> Quan sát phản hồi môi trường (Observation)] cho đến khi đạt được mục tiêu. "
        "Đặc biệt, sự kết hợp giữa AI Agent với Đồ thị Tri thức (Agentic GraphRAG) giải quyết triệt để vấn đề ảo giác (hallucination) "
        "và đứt gãy ngữ cảnh suy luận đa chặng, đưa AI từ trạng thái 'trợ lý đàm thoại' thành 'cộng sự giải quyết vấn đề tự chủ'.",
        bold_prefix="Chu trình ReAct (Reasoning + Acting):",
        is_updated=True
    )

    add_h2("1.9. Nhận xét và kết luận chương")
    add_p(
        "Điểm lại hơn 70 năm lịch sử phát triển của Trí tuệ Nhân tạo cho thấy một bài học phương pháp luận sâu sắc: các mô hình lý thuyết dù thông minh đến đâu cũng chỉ có thể "
        "thành công bền vững khi được gắn liền với ba trụ cột: Cơ sở toán học tối ưu hóa chặt chẽ, Dữ liệu thực nghiệm phong phú, và Năng lực "
        "tính toán phần cứng tương thích. Lộ trình phát triển tự nhiên của AI đi từ các nơ-ron đơn lẻ (McCulloch-Pitts, Perceptron), "
        "qua các mạng nhiều tầng phi tuyến (MLP), mạng tích chập thị giác (CNN), mạng tái diễn chuỗi thời gian (RNN/LSTM), "
        "đến Đồ thị tri thức (Knowledge Graph) và đỉnh cao hiện nay là Hệ thống Đa Tác tử (Multi-Agent Systems). "
        "Việc nắm vững lộ trình lịch sử này giúp chúng ta có tư duy hệ thống vững chắc trước khi bước vào nghiên cứu chi tiết và thực nghiệm "
        "các mô hình toán học từ gốc rễ trong các chương tiếp theo."
    )

