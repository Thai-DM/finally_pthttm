def build_section_4_3(ctx):
    # ==============================================================================
    # 4.3 RAG (RETRIEVAL-AUGMENTED GENERATION)
    # ==============================================================================
    ctx.add_h2("4.3. RAG")

    # 4.3.1 Bản chất toán học của LLM và Vấn đề Ảo giác tri thức (Hallucination)
    ctx.add_h3("4.3.1. Bản chất toán học của LLM và Vấn đề Ảo giác tri thức (Hallucination)")
    ctx.add_p(
        "Để hiểu rõ căn nguyên của hiện tượng ảo giác tri thức trong AI tạo sinh, ta cần xem xét bản chất toán học của các Mô hình Ngôn ngữ Lớn (LLM). "
        "Về mặt bản chất, một LLM tự hồi quy (Autoregressive Language Model) như GPT-4 hay LLaMA là một mô hình ước lượng phân bố xác suất có điều kiện "
        "của chuỗi các token tiếp theo trong từ vựng $\\mathcal{V}_{\\text{vocab}}$. Cho một chuỗi gồm $T$ từ $W = (w_1, w_2, \\dots, w_T)$, xác suất đồng thời "
        "của chuỗi văn bản được phân rã theo quy tắc nhân chuỗi xác suất (Chain Rule of Probability):"
    )
    ctx.add_math_block(r"P(w_1, w_2, \dots, w_T) = \prod_{t=1}^T P(w_t \mid w_1, \dots, w_{t-1}; \Theta)", "4.14")

    ctx.add_p(
        "Trong đó $\\Theta$ đại diện cho toàn bộ ma trận trọng số tham số tĩnh đã được tối ưu hóa trong quá trình huấn luyện tiền kỳ (Pre-training). "
        "Tại mỗi bước suy luận thời gian $t$, mạng nơ-ron Transformer ánh xạ ngữ cảnh quá khứ $w_{<t}$ thành một vector logits $\\mathbf{z} \\in \\mathbb{R}^{|\\mathcal{V}|}$, "
        "và xác suất chọn từ tiếp theo $w_t = v$ được tính thông qua hàm kích hoạt Softmax với nhiệt độ $\\tau > 0$:"
    )
    ctx.add_math_block(r"P(w_t = v \mid w_{<t}) = \frac{\exp(\mathbf{z}_v / \tau)}{\sum_{j=1}^{|V|} \exp(\mathbf{z}_j / \tau)}", "4.15")

    ctx.add_p(
        "Bản chất toán học này phơi bày nguyên nhân cốt lõi gây ra ảo giác tri thức: Hàm mục tiêu tối ưu hóa của LLM là **cực đại hóa tính hợp lý thống kê "
        "của chuỗi từ** (Maximum Likelihood Estimation - MLE) sao cho câu văn trôi chảy và tự nhiên nhất, chứ hoàn toàn không có bất kỳ cơ chế kiểm chứng "
        "tính chân thực khách quan (Objective Factual Verification). Khi tham số nội tại không chứa đủ dữ liệu hoặc gặp sự mâu thuẫn trong không gian tiềm ẩn, "
        "LLM sẽ tự động 'bịa đặt' ra các thông số, tên thuốc, số liệu tài chính sai lệch nhưng được diễn đạt với độ mạch lạc ngữ pháp hoàn hảo."
    )

    # 4.3.2 Kiến trúc Naive RAG và Các điểm nghẽn cố hữu
    ctx.add_h3("4.3.2. Kiến trúc Naive RAG và Các điểm nghẽn cố hữu")
    ctx.add_p(
        "Mô hình Naive RAG (RAG truyền thống) được đề xuất nhằm khắc phục ảo giác bằng cách bổ sung tri thức ngoại sinh trước khi LLM sinh câu trả lời. "
        "Quy trình tiêu chuẩn gồm 4 bước: (1) Phân đoạn tài liệu thành các khối nhỏ (Chunking - thường 256 đến 512 token); (2) Nhúng các khối văn bản vào không gian "
        "vector dày đặc bằng mô hình Embedding; (3) Khi nhận câu hỏi $Q$, mã hóa câu hỏi và tìm kiếm $K$ đoạn văn bản có độ tương đồng vector Cosine cao nhất; "
        "(4) Ghép các đoạn văn bản này vào Prompt ngữ cảnh và gửi cho LLM tổng hợp câu trả lời."
    )
    ctx.add_p(
        "Mặc dù dễ triển khai, Naive RAG vấp phải bốn điểm nghẽn cấu trúc nghiêm trọng khiến nó không thể ứng dụng trong các lĩnh vực có độ rủi ro cao:"
    )
    ctx.add_bullet(
        "Chặt đứt ngữ cảnh liên văn bản (Cross-chunk Disconnection): Quá trình chunking cơ học cắt vụn tài liệu thành các phân đoạn rời rạc. Một mối quan hệ "
        "nguyên nhân - kết quả trải dài qua nhiều trang sách hoặc giữa hai văn bản khác nhau sẽ bị phá vỡ hoàn toàn, khiến hệ thống mất khả năng hiểu biết toàn cục.",
        bold_prefix="1. Điểm nghẽn phân mảnh:"
    )
    ctx.add_bullet(
        "Ảo tưởng tương đồng bề mặt (Semantic Surface Fallacy): Điểm số Cosine của vector nhúng chỉ phản ánh sự trùng lặp về chủ đề hoặc phong cách hành văn, "
        "hoàn toàn không tương đương với tính đúng đắn logic. Hai đoạn văn bản có nội dung trái ngược nhau hoàn toàn về mặt logic (ví dụ: 'Thuốc A an toàn cho bệnh nhân' "
        "và 'Thuốc A bị cấm tuyệt đối vì gây tử vong') lại có thể sở hữu vector tương đồng gần như bằng 1 do cùng thảo luận về một loại dược chất.",
        bold_prefix="2. Lỗi tương đồng bề mặt:"
    )
    ctx.add_bullet(
        "Thất bại hoàn toàn trước suy luận đa chặng (Multi-hop Failure): Đối với câu hỏi yêu cầu kết nối từ thực thể A qua thực thể B để suy ra thực thể C "
        "(ví dụ: 'Doanh nghiệp nào cung cấp nguyên liệu chính cho dự án mở rộng Dung Quất 2 của Tập đoàn Hòa Phát?'), Naive RAG chỉ tìm kiếm các đoạn văn "
        "chứa từ khóa trực tiếp 'Hòa Phát Dung Quất 2', bỏ sót hoàn toàn tài liệu thứ hai chứa hợp đồng cung ứng giữa nhà thầu và Hòa Phát.",
        bold_prefix="3. Điểm nghẽn đa chặng:"
    )
    ctx.add_bullet(
        "Hiện tượng chìm nghỉm ở giữa (Lost in the Middle): Nghiên cứu của Liu et al. (Stanford, 2023) chứng minh khi nhồi nhét quá nhiều đoạn chunk văn bản "
        "vào Prompt, LLM chỉ tập trung vào các đoạn ở đầu và cuối Prompt, bỏ qua hoàn toàn các sự kiện mấu chốt nằm ở giữa.",
        bold_prefix="4. Lỗi vị trí ngữ cảnh:"
    )

    # 4.3.3 Thuật toán Truy xuất từ vựng thưa Okapi BM25 (Robertson-Spärck Jones IDF)
    ctx.add_h3("4.3.3. Thuật toán Truy xuất từ vựng thưa Okapi BM25 (Robertson-Spärck Jones IDF)")
    ctx.add_p(
        "Nhằm khắc phục nhược điểm mất mát từ khóa chính xác của vector nhúng, hệ thống truy xuất lai (Hybrid Retrieval) tích hợp thuật toán truy xuất từ vựng thưa "
        "**Okapi BM25** (Best Matching 25 - Robertson & Spärck Jones). BM25 là đỉnh cao của mô hình không gian túi từ (Bag-of-Words), đo lường mức độ liên quan "
        "giữa tài liệu $D$ và câu hỏi truy vấn $Q = (q_1, q_2, \\dots, q_n)$."
    )
    ctx.add_p("Trọng số nghịch đảo tần suất văn bản (Inverse Document Frequency - IDF) theo chuẩn Robertson-Spärck Jones:")
    ctx.add_math_block(r"\text{IDF}(q_i) = \ln \left( \frac{N - n(q_i) + 0.5}{n(q_i) + 0.5} + 1 \right)", "4.16")

    ctx.add_bullet("Tổng số tài liệu văn bản trong toàn bộ kho tri thức ngoại sinh.", bold_prefix="• Quy mô tài liệu N:")
    ctx.add_bullet("Số lượng tài liệu có chứa từ khóa truy vấn $q_i$. Số $+0.5$ đóng vai trò làm mượt Laplace chống chia cho 0.", bold_prefix="• Số tài liệu chứa từ n(q_i):")

    ctx.add_p("Hàm điểm tương đồng Okapi BM25 tổng hợp với hệ số bão hòa tần suất từ $k_1 = 1.5$ và hệ số chuẩn hóa độ dài văn bản $b = 0.75$:")
    ctx.add_math_block(r"\text{Score}_{\text{BM25}}(D, Q) = \sum_{i=1}^n \text{IDF}(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}", "4.17")

    ctx.add_bullet("Tần suất xuất hiện thực tế của từ khóa $q_i$ trong tài liệu $D$.", bold_prefix="• Tần suất từ f(q_i, D):")
    ctx.add_bullet("Độ dài (tổng số từ) của tài liệu hiện tại $|D|$ so với độ dài trung bình $\\text{avgdl}$ của toàn bộ kho văn bản.", bold_prefix="• Chuẩn hóa độ dài |D| / avgdl:")

    # 4.3.4 Thuật toán Truy xuất ngữ nghĩa vector dày đặc (Dense Vector Cosine Similarity)
    ctx.add_h3("4.3.4. Thuật toán Truy xuất ngữ nghĩa vector dày đặc (Dense Vector Cosine Similarity)")
    ctx.add_p(
        "Song song với từ vựng thưa, thuật toán truy xuất vector dày đặc (Dense Retrieval) sử dụng mạng nơ-ron Transformer Bi-Encoder để ánh xạ câu hỏi $Q$ "
        "và các đoạn văn bản $D$ vào cùng một không gian hình học đa chiều $\\mathbb{R}^D$ ($D = 384$). Các vector đặc trưng được chuẩn hóa độ dài đơn vị $L_2$:"
    )
    ctx.add_math_block(r"\mathbf{v} = \frac{\mathbf{x}}{\|\mathbf{x}\|_2} = \frac{\mathbf{x}}{\sqrt{\sum_{i=1}^D x_i^2}} \quad \Longrightarrow \quad \|\mathbf{v}\|_2 = 1", "4.18")

    ctx.add_p("Khi các vector đã được chuẩn hóa đơn vị, độ tương đồng Cosine giữa vector truy vấn $\\mathbf{q}$ và vector tài liệu $\\mathbf{d}$ quy về tích vô hướng (Dot Product):")
    ctx.add_math_block(r"\text{Sim}_{\text{Cosine}}(\mathbf{q}, \mathbf{d}) = \frac{\mathbf{q} \cdot \mathbf{d}}{\|\mathbf{q}\|_2 \|\mathbf{d}\|_2} = \sum_{k=1}^D q_k \cdot d_k", "4.19")

    ctx.add_p(
        "Ưu điểm vượt trội của Dense Retrieval là khả năng thấu hiểu từ đồng nghĩa, chuyển đổi cấu trúc ngữ pháp và nắm bắt ngữ cảnh tiềm ẩn mà không cần trùng khớp từ ngữ tuyệt đối."
    )

    # 4.3.5 Thuật toán Hợp nhất xếp hạng nghịch đảo (Reciprocal Rank Fusion - RRF)
    ctx.add_h3("4.3.5. Thuật toán Hợp nhất xếp hạng nghịch đảo (Reciprocal Rank Fusion - RRF)")
    ctx.add_p(
        "Một thách thức toán học lớn trong việc kết hợp BM25 (thang điểm logarit không chặn $[0, +\\infty)$) và Dense Cosine (thang điểm chuẩn hóa $[-1, 1]$) là sự không tương thích "
        "về mặt phân phối điểm số. Thuật toán **Reciprocal Rank Fusion (RRF)** (Cormack, Clarke & Buettcher, SIGIR 2009) giải quyết triệt để vấn đề này bằng cách "
        "chỉ quan tâm đến **thứ hạng vị trí** (Rank) thay vì giá trị điểm số thô."
    )
    ctx.add_p("Điểm số hợp nhất RRF của tài liệu $d$ trên tập hợp các phương pháp $\\mathcal{M} = \\{\\text{BM25}, \\text{Dense}\\}$:")
    ctx.add_math_block(r"\text{RRF}(d) = \sum_{m \in \mathcal{M}} \frac{1}{k + r_m(d)} \quad (k = 60)", "4.20")

    ctx.add_p(
        "Trong đó $r_m(d) \\in \\{1, 2, \\dots\\}$ là thứ hạng của tài liệu $d$ trong danh sách trả về của phương pháp $m$, và $k=60$ là hằng số làm mịn chuẩn quốc tế "
        "giúp cân bằng trọng số giữa các tài liệu đứng đầu và tài liệu đứng thứ hạng kế tiếp. RRF là thuật toán phi tham số, bất biến với thang đo (Scale-Invariant), "
        "đảm bảo tính vững chắc vượt bậc trong mọi kịch bản thực nghiệm."
    )

    # 4.3.6 Kiến trúc Graph RAG: Hợp nhất Đồ thị Tri thức và RAG
    ctx.add_h3("4.3.6. Kiến trúc Graph RAG: Hợp nhất Đồ thị Tri thức và RAG")
    ctx.add_p(
        "**Graph RAG** là kiến trúc đỉnh cao hợp nhất sức mạnh của hai thế giới: Tính chính xác logic, cấu trúc tường minh và khả năng suy luận đa chặng của Đồ thị Tri thức Neo4j, "
        "kết hợp với sự linh hoạt, bao quát ngôn ngữ tự nhiên phong phú của hệ thống Truy xuất Lai (BM25 + Dense Vector). Hệ thống xử lý truy vấn qua quy trình 5 pha hoàn chỉnh:"
    )
    ctx.add_bullet(
        "Pha 1: Nhận diện thực thể và Neo đồ thị (Named Entity Recognition & Linking): Phân tích câu hỏi của người dùng để trích xuất các thực thể chính "
        "(ví dụ: 'Metformin', 'Tiểu nhiều', 'Dung Quất 2', 'SJC') và ánh xạ chính xác vào các nút tương ứng trên Neo4j Aura Cloud.",
        bold_prefix="• Pha 1: Trích xuất thực thể:"
    )
    ctx.add_bullet(
        "Pha 2: Mở rộng đồ thị con và Suy luận đa chặng (Subgraph Traversal & Reasoning): Thực thi thuật toán duyệt đồ thị $k$-hop và tìm kiếm đường đi ngắn nhất "
        "(Shortest Path) để thu thập toàn bộ các liên kết nhân quả, chống chỉ định và bối cảnh vĩ mô.",
        bold_prefix="• Pha 2: Khai phá đồ thị con:"
    )
    ctx.add_bullet(
        "Pha 3: Truy xuất văn bản lai đồng thời (Hybrid Retrieval): Song song với đồ thị, bộ máy tính toán BM25 và Dense Cosine quét qua kho tài liệu ngữ cảnh "
        "để lấy ra các đoạn phân tích bổ trợ.",
        bold_prefix="• Pha 3: Truy xuất văn bản lai:"
    )
    ctx.add_bullet(
        "Pha 4: Hợp nhất ngữ cảnh có cấu trúc (RRF & Context Fusion): Sử dụng thuật toán RRF để xếp hạng lại tài liệu, sau đó xâu chuỗi thông tin đồ thị (dạng bảng bộ ba) "
        "và đoạn trích văn bản thành một khối ngữ cảnh có cấu trúc chặt chẽ.",
        bold_prefix="• Pha 4: Hợp nhất đa tầng:"
    )
    ctx.add_bullet(
        "Pha 5: Sinh câu trả lời có kiểm chứng (Fact-Grounded Generation): LLM nhận ngữ cảnh đã được neo tri thức vững chắc, tổng hợp câu trả lời kèm trích dẫn "
        "chứng cứ logic rõ ràng, triệt tiêu 100% các phỏng đoán vô căn cứ.",
        bold_prefix="• Pha 5: Sinh ngôn ngữ kiểm chứng:"
    )

    ctx.add_image_figure("chuong_kgrag_architecture.png", "Hình 4.1: Kiến trúc tổng thể Hệ thống Hybrid GraphRAG Fusion đa miền dữ liệu")
