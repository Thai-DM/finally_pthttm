def build_section_4_1_and_4_2(ctx):
    # ==============================================================================
    # CHƯƠNG 4: KNOWLEDGE GRAPH VÀ RAG
    # ==============================================================================
    ctx.add_h1("CHƯƠNG 4. KNOWLEDGE GRAPH VÀ RAG")

    # 4.1 MỞ ĐẦU
    ctx.add_h2("4.1. Mở đầu")

    # 4.1.1 KG và RAG: Lịch sử phát triển
    ctx.add_h3("4.1.1. KG và RAG: Lịch sử phát triển")
    ctx.add_p(
        "Sự giao thoa giữa Đồ thị Tri thức (Knowledge Graph - KG) và Mô hình Sinh Tăng cường Truy xuất "
        "(Retrieval-Augmented Generation - RAG) đánh dấu bước ngoặt mang tính cách mạng trong lịch sử Trí tuệ Nhân tạo. "
        "Trong suốt hơn bảy thập kỷ phát triển của ngành khoa học máy tính, nhân loại đã chứng kiến hai trường phái tiếp cận "
        "đối lập nhưng mang tính bổ trợ sâu sắc: Trí tuệ nhân tạo biểu tượng (Symbolic AI - dựa trên logic hình thức, đồ thị và luật suy diễn) "
        "và Trí tuệ nhân tạo kết nối (Connectionist AI - dựa trên mạng nơ-ron học sâu và xác suất thống kê)."
    )
    ctx.add_p(
        "Khái niệm Cơ sở tri thức (Knowledge Base - KB) được nhen nhóm từ những năm 1970 - 1980 thông qua các hệ chuyên gia (Expert Systems) "
        "như MYCIN hay DENDRAL. Tuy nhiên, các hệ thống này phụ thuộc nặng nề vào tập luật cứng IF-THEN và dễ sụp đổ khi không gian dữ liệu mở rộng. "
        "Bước sang năm 2001, nhà phát minh World Wide Web - Tim Berners-Lee đề xuất tầm nhìn Semantic Web với các chuẩn biểu diễn hình thức như "
        "Resource Description Framework (RDF) và Web Ontology Language (OWL). Cột mốc lịch sử thực sự bùng nổ vào tháng 5/2012 khi Google chính thức "
        "giới thiệu thuật ngữ 'Knowledge Graph' với triết lý kinh điển: 'Things, not strings' (Thực thể, không phải chuỗi ký tự), chuyển đổi phương thức "
        "tìm kiếm toàn cầu từ khớp từ khóa sang hiểu biết ngữ nghĩa thực thể."
    )
    ctx.add_p(
        "Song song với đồ thị tri thức, sự phát triển vượt bậc của các Mô hình Ngôn ngữ Lớn (LLM) từ năm 2020 (khởi đầu từ kiến trúc Transformer "
        "của Vaswani et al. năm 2017) đã mang lại khả năng tổng hợp ngôn ngữ tự nhiên phi thường. Tuy nhiên, các mô hình tham số tĩnh đối mặt với "
        "hai nhược điểm chết người: thiếu hụt tri thức cập nhật thời gian thực và hiện tượng 'ảo giác tri thức' (hallucination) - bịa đặt thông tin "
        "sai sự thật với giọng văn đầy tự tin. Tháng 5/2020, nhóm nghiên cứu của Patrick Lewis tại Facebook AI Research (FAIR) đã công bố công trình "
        "tiên phong 'Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks' tại hội nghị NeurIPS 2020, chính thức khai sinh kiến trúc RAG."
    )
    ctx.add_p(
        "Mặc dù Naive RAG (RAG truyền thống dựa trên vector tương đồng cosine) nhanh chóng trở thành tiêu chuẩn công nghiệp, các hạn chế cố hữu "
        "về việc không thể kết nối các mảnh tri thức rời rạc và hoàn toàn thất bại trước các câu hỏi đòi hỏi suy luận logic đa chặng (multi-hop reasoning) "
        "đã thúc đẩy sự ra đời của **Graph RAG**. Năm 2024, Microsoft Research công bố dự án mã nguồn mở GraphRAG (Edge et al.), khẳng định việc "
        "kết hợp cấu trúc đồ thị liên kết thực thể toàn cục với năng lực sinh văn bản của LLM giúp triệt tiêu ảo giác và nâng cao độ chính xác truy xuất "
        "lên mức chưa từng có trong lịch sử AI."
    )

    headers_hist = ["Giai đoạn / Năm", "Cột mốc công nghệ", "Đại diện tiêu biểu", "Đặc trưng kiến trúc và Đóng góp khoa học"]
    rows_hist = [
        ["1970 - 1980", "Hệ chuyên gia (Expert Systems)", "MYCIN, DENDRAL, CYC", "Cơ sở tri thức dựa trên luật logic IF-THEN; dễ vỡ khi mở rộng."],
        ["2001 - 2006", "Semantic Web & Linked Data", "W3C RDF, OWL, SPARQL", "Định chuẩn hóa bộ ba chủ vị tri thức; mô hình hóa bản thể học hình thức."],
        ["2012 - 2018", "Bùng nổ Knowledge Graph", "Google KG, DBpedia, Wikidata", "Triết lý 'Things, not strings'; kết nối hàng tỷ thực thể thế giới thực."],
        ["2020", "Khai sinh kiến trúc RAG", "Lewis et al. (NeurIPS 2020)", "Hợp nhất Retriever (DPR) và Generator (BART); giải quyết bài toán thiếu dữ liệu."],
        ["2022 - 2023", "Kỷ nguyên LLM & Naive RAG", "ChatGPT, LangChain, LlamaIndex", "Phân đoạn văn bản (Chunking), Dense Vector Embeddings; bộc lộ điểm nghẽn đa chặng."],
        ["2024 - Hiện nay", "Kỷ nguyên Graph RAG", "Microsoft GraphRAG, Neo4j GenAI", "Hợp nhất Đồ thị Tri thức toàn cục và RAG; suy luận nhân quả đa chặng, triệt tiêu ảo giác."]
    ]
    ctx.add_table_data(headers_hist, rows_hist, caption="Bảng 4.1: Các mốc lịch sử phát triển quan trọng của Knowledge Graph và RAG")

    # 4.1.2 Vai trò, ý nghĩa trong AI
    ctx.add_h3("4.1.2. Vai trò, ý nghĩa trong AI")
    ctx.add_p(
        "Trong bối cảnh Trí tuệ Nhân tạo hiện đại đang chuyển dịch mạnh mẽ từ các mô hình tổng quát sang các hệ thống chuyên sâu phục vụ các lĩnh vực "
        "trọng yếu (như Y tế, Tài chính, Pháp luật), Đồ thị Tri thức và Graph RAG đóng vai trò là 'trụ cột độ tin cậy' thông qua bốn ý nghĩa then chốt:"
    )
    ctx.add_bullet(
        "Khử hiện tượng ảo giác tri thức (Hallucination Mitigation): Mô hình ngôn ngữ lớn bản chất chỉ là bộ dự đoán phân bố xác suất từ tiếp theo "
        "dựa trên trọng số tham số tĩnh. Bằng cách neo chặt (grounding) câu trả lời vào các bộ ba thực thể đã được xác minh trên Đồ thị Tri thức, "
        "hệ thống kiểm soát chặt chẽ tính chính xác của các mệnh đề, ngăn chặn triệt để việc LLM tự sinh các sự kiện y khoa hoặc tài chính sai lệch.",
        bold_prefix="1. Khử ảo giác thực tế:"
    )
    ctx.add_bullet(
        "Khả năng suy luận đa chặng (Multi-hop Relational Reasoning): Vector tương đồng bề mặt của Naive RAG chỉ tìm được các đoạn văn bản có từ ngữ "
        "tương đồng, hoàn toàn thất bại khi câu hỏi đòi hỏi kết nối chuỗi nguyên nhân - kết quả trải dài qua nhiều thực thể (ví dụ: Bệnh Đái tháo đường "
        "-> Biến chứng suy thận mạn -> Chống chỉ định dùng thuốc Metformin). Đồ thị tri thức cho phép duyệt tìm đường đi ngắn nhất ($k$-hop traversal) "
        "để thu thập trọn vẹn ngữ cảnh logic.",
        bold_prefix="2. Suy luận logic đa chặng:"
    )
    ctx.add_bullet(
        "Tính minh bạch và khả năng kiểm toán (Explainability & Auditing - XAI): Khác với mạng nơ-ron vector là 'hộp đen' phi cấu trúc, đồ thị tri thức "
        "cung cấp một sơ đồ suy luận hình học rõ ràng. Mọi thực thể và mối quan hệ được trích xuất đều có thể kiểm toán, vẽ lại dưới dạng đồ thị trực quan, "
        "giúp bác sĩ hoặc chuyên viên phân tích tài chính dễ dàng thẩm định độ tin cậy của câu trả lời trước khi đưa ra quyết định.",
        bold_prefix="3. Khả năng giải thích được (XAI):"
    )
    ctx.add_bullet(
        "Cập nhật tri thức thời gian thực với chi phí $\\mathcal{O}(1)$ (Real-time Knowledge Updating): Việc tái huấn luyện (re-training) hoặc tinh chỉnh "
        "(fine-tuning) một mô hình LLM hàng trăm tỷ tham số tiêu tốn hàng triệu USD và hàng tuần tính toán. Với Knowledge Graph, khi xuất hiện thông tin mới "
        "(một loại thuốc mới được phê duyệt, một chính sách lãi suất mới của ngân hàng trung ương), ta chỉ cần thực thi câu lệnh Cypher thêm nút và cạnh "
        "vào cơ sở dữ liệu đồ thị trong vài phần nghìn giây.",
        bold_prefix="4. Cập nhật động chi phí thấp:"
    )

    # 4.2 KNOWLEDGE GRAPH - KB
    ctx.add_h2("4.2. Knowledge Graph - KB")

    # 4.2.1 Khái niệm và Định nghĩa Đồ thị Tri thức
    ctx.add_h3("4.2.1. Khái niệm và Định nghĩa Đồ thị Tri thức")
    ctx.add_p(
        "Đồ thị Tri thức (Knowledge Graph - KG) là một cấu trúc dữ liệu đồ thị phi quan hệ lưu trữ mạng lưới thông tin có ngữ nghĩa. Mỗi đỉnh (node/vertex) "
        "đại diện cho một thực thể độc lập trong thế giới thực, và mỗi cạnh (edge) đại diện cho một mối quan hệ ngữ nghĩa có hướng kết nối giữa hai thực thể. "
        "Về bản chất, KG là sự tiến hóa vượt bậc của Cơ sở Tri thức (Knowledge Base - KB) từ dạng luật suy diễn logic cổ điển sang dạng mạng lưới đa chiều hiện đại."
    )
    ctx.add_p(
        "Sự khác biệt cốt lõi giữa Cơ sở dữ liệu quan hệ (RDBMS) và Đồ thị Tri thức nằm ở triết lý tổ chức dữ liệu: Trong khi RDBMS xem bảng (Table) là trung tâm "
        "và phụ thuộc vào các phép kết nối bảng (JOIN) vô cùng đắt đỏ về mặt tính toán khi dữ liệu liên kết sâu, Đồ thị Tri thức xem mối quan hệ (Relationship) "
        "là đối tượng loại một (First-Class Citizen), được lưu trữ vật lý dưới dạng con trỏ trực tiếp trong bộ nhớ (Index-Free Adjacency)."
    )

    # 4.2.2 Cấu trúc biểu diễn bộ ba tri thức (Triples) và Đồ thị thuộc tính gán nhãn (LPG)
    ctx.add_h3("4.2.2. Cấu trúc biểu diễn bộ ba tri thức (Triples) và Đồ thị thuộc tính gán nhãn (LPG)")
    ctx.add_p(
        "Về mặt toán học hình thức, một Đồ thị Tri thức $\\mathcal{G}$ được biểu diễn là một bộ ba cấu trúc bao gồm tập hợp các thực thể (đỉnh), tập hợp các "
        "mối quan hệ (loại cạnh), và tập hợp các sự kiện tri thức (bộ ba triples):"
    )
    ctx.add_math_block(r"\mathcal{G} = (\mathcal{V}, \mathcal{E}, \mathcal{R}), \quad \mathcal{T} = \{(h, r, t) \mid h, t \in \mathcal{V}, \; r \in \mathcal{R}\}", "4.1")

    ctx.add_p("Trong đó, mỗi sự kiện tri thức là một bộ ba (Triple) tuân thủ cấu trúc ngữ nghĩa:")
    ctx.add_bullet("Thực thể đầu (Head Entity / Subject) $h \\in \\mathcal{V}$ đại diện cho đối tượng khởi phát - ví dụ: 'Bệnh Đái tháo đường Typ 2'.", bold_prefix="• Thực thể đầu (Head):")
    ctx.add_bullet("Quan hệ ngữ nghĩa (Relation / Predicate) $r \\in \\mathcal{R}$ đại diện cho liên kết có hướng - ví dụ: 'DẪN_ĐẾN_BIẾN_CHỨNG'.", bold_prefix="• Quan hệ vị từ (Relation):")
    ctx.add_bullet("Thực thể đích (Tail Entity / Object) $t \\in \\mathcal{V}$ đại diện cho đối tượng chịu tác động - ví dụ: 'Bệnh Võng mạc Đái tháo đường'.", bold_prefix="• Thực thể cuối (Tail):")

    ctx.add_p(
        "Trong các hệ quản trị đồ thị hiện đại như Neo4j, mô hình **Đồ thị Thuộc tính gán Nhãn** (Labeled Property Graph - LPG) được sử dụng rộng rãi "
        "nhờ tính linh hoạt vượt trội so với mô hình RDF chuẩn. Mô hình LPG cho phép: (1) Gán một hoặc nhiều nhãn (Labels) cho mỗi nút để định danh miền thực thể "
        "(ví dụ: `:Disease`, `:Medication`, `:Company`); (2) Gán các thuộc tính (Properties) dưới dạng cặp khóa - giá trị (Key-Value) cho cả nút và cạnh "
        "(ví dụ: cạnh `:TREATS` có thể chứa thuộc tính `dosage_mg: 500`, `efficacy_rate: 0.88`)."
    )

    ctx.add_p(
        "Để hình thành nên các đỉnh, cạnh và bộ ba tri thức trong thế giới thực, Đồ thị Tri thức được xây dựng thông qua "
        "một đường ống kỹ thuật (pipeline) tích hợp chặt chẽ từ ba dạng nguồn dữ liệu cơ bản:",
        bold_prefix="Quy trình và Nguồn dữ liệu Xây dựng Đồ thị Tri thức (Knowledge Graph Construction Pipeline): "
    )
    ctx.add_bullet(
        "Dữ liệu có cấu trúc (Structured Data): Bao gồm cơ sở dữ liệu quan hệ (RDBMS), các bảng SQL và tệp dữ liệu phẳng (CSV, Excel). "
        "Quá trình chuyển đổi sang đồ thị được thực hiện thông qua cơ chế ánh xạ trực tiếp (Direct Mapping) hoặc ngôn ngữ ánh xạ chuẩn hóa R2RML, "
        "trong đó mỗi hàng của bảng tương ứng với một thực thể, khóa chính (Primary Key) định danh đỉnh và khóa ngoại (Foreign Key) tạo lập cạnh liên kết.",
        bold_prefix="1. Nguồn dữ liệu đầu vào (Data Sources):"
    )
    ctx.add_bullet(
        "Dữ liệu bán cấu trúc (Semi-structured Data): Điển hình là các bảng tóm tắt Wikipedia (Infoboxes), cấu trúc dữ liệu JSON/XML, hoặc các vi dữ liệu "
        "nhúng ngữ nghĩa trên web (Schema.org). Đây là cội nguồn hình thành nên các Đồ thị Tri thức mở quy mô lớn hàng đầu thế giới như DBpedia, Wikidata và YAGO.",
        bold_prefix="• Nguồn bán cấu trúc:"
    )
    ctx.add_bullet(
        "Dữ liệu phi cấu trúc (Unstructured Data): Chiếm hơn 80% tổng dung lượng tri thức nhân loại, bao gồm văn bản tự do, tài liệu bệnh án y khoa, "
        "hướng dẫn điều trị lâm sàng, báo cáo tài chính thường niên, bài báo khoa học và tin tức. Đây là thách thức lớn nhất đòi hỏi các kỹ thuật Trích xuất Tri thức tiên tiến.",
        bold_prefix="• Nguồn phi cấu trúc:"
    )
    ctx.add_p(
        "Đối với dữ liệu văn bản phi cấu trúc, đường ống Trích xuất Tri thức (Knowledge Extraction Pipeline) được triển khai qua ba giai đoạn cốt lõi:"
    )
    ctx.add_bullet(
        "Nhận diện Thực thể có Tên (Named Entity Recognition - NER): Sử dụng các mô hình học sâu và mô hình ngôn ngữ lớn (như BERT, BioBERT, SpaCy) "
        "để quét chuỗi văn bản tự nhiên, định vị ranh giới từ và phân loại thực thể vào các nhãn danh định mục tiêu (ví dụ: gán nhãn :Disease cho 'Đái tháo đường Typ 2', "
        ":Medication cho 'Metformin', :Complication cho 'Bệnh thận đái tháo đường').",
        bold_prefix="a. Nhận diện Thực thể (NER):"
    )
    ctx.add_bullet(
        "Liên kết và Khử nhập nhằng Thực thể (Entity Linking & Disambiguation): Giải quyết triệt để tính đa nghĩa của ngôn ngữ tự nhiên bằng cách "
        "ánh xạ một từ ngữ được đề cập trong câu vào đúng thực thể duy nhất trong cơ sở tri thức dựa trên ngữ cảnh xung quanh (ngăn chặn nhầm lẫn ngữ nghĩa giữa "
        "công ty công nghệ Apple và quả táo, hoặc phân biệt biến thể cú pháp của cùng một căn bệnh).",
        bold_prefix="b. Khử nhập nhằng Thực thể:"
    )
    ctx.add_bullet(
        "Trích xuất Quan hệ Ngữ nghĩa (Relation Extraction - RE): Phân tích cú pháp phụ thuộc (Dependency Parsing) và mô hình phân loại quan hệ ngữ nghĩa "
        "nhằm phát hiện vị từ liên kết giữa hai thực thể trong câu, chính thức thiết lập nên cạnh có hướng hoàn chỉnh: (h, r, t) (ví dụ: [Metformin] -(:TREATS)-> [Đái tháo đường]).",
        bold_prefix="c. Trích xuất Quan hệ (RE):"
    )
    ctx.add_p(
        "Sau khi trích xuất, tri thức được hoàn thiện thông qua hai cơ chế chuẩn hóa chuyên sâu:"
    )
    ctx.add_bullet(
        "Hợp nhất Tri thức và Căn chỉnh Bản thể học (Knowledge Fusion & Ontology Alignment): Loại bỏ trùng lặp thực thể (Entity Deduplication) khi cùng một đối tượng "
        "được gọi bằng nhiều tên khác nhau ('Đái tháo đường type 2', 'Tiểu đường typ II', 'T2DM'), đồng thời khớp nối các lược đồ phân loại về chuẩn bản thể học quốc tế (ICD-10, ADA 2024).",
        bold_prefix="• Hợp nhất Tri thức (Fusion):"
    )
    ctx.add_bullet(
        "Suy diễn và Bổ sung Tri thức (Knowledge Completion & Reasoning): Áp dụng các thuật toán nhúng đồ thị (như TransE ở Mục 4.2.5) hoặc Mạng nơ-ron đồ thị (GNN) "
        "để thực hiện bài toán Dự đoán Liên kết (Link Prediction), khám phá các mối quan hệ nhân quả và liên kết tiềm ẩn mà văn bản gốc chưa trực tiếp đề cập.",
        bold_prefix="• Suy diễn Tri thức (Reasoning):"
    )

    # 4.2.3 Biểu diễn toán học của Đồ thị (Ma trận kề, Ma trận bậc, Ma trận Laplacian)
    ctx.add_h3("4.2.3. Biểu diễn toán học của Đồ thị (Ma trận kề, Ma trận bậc, Ma trận Laplacian)")
    ctx.add_p(
        "Để thực hiện các thuật toán tính toán và học máy trên đồ thị, đồ thị tri thức $\\mathcal{G}$ với $N = |\\mathcal{V}|$ thực thể được mô hình hóa thành "
        "các cấu trúc ma trận đại số tuyến tính chuẩn tắc:"
    )
    ctx.add_p("1. **Ma trận kề trọng số $A$ (Weighted Adjacency Matrix)** kích thước $N \\times N$ định nghĩa liên kết giữa các đỉnh $v_i$ và $v_j$:")
    ctx.add_math_block(r"A_{ij} = \begin{cases} w(e_{ij}) > 0, & \text{if } (v_i, r, v_j) \in \mathcal{E} \\ 0, & \text{otherwise} \end{cases}", "4.2")

    ctx.add_p("2. **Ma trận bậc $D$ (Degree Matrix)** là ma trận đường chéo biểu diễn tổng trọng số các liên kết đi ra từ mỗi đỉnh $v_i$:")
    ctx.add_math_block(r"D_{ii} = \sum_{j=1}^N A_{ij}, \quad D_{ij} = 0 \quad (\forall i \neq j)", "4.3")

    ctx.add_p("3. **Ma trận Laplacian chưa chuẩn hóa (Unnormalized Graph Laplacian)** đóng vai trò là toán tử vi phân rời rạc trên không gian đồ thị:")
    ctx.add_math_block(r"\mathbf{L} = \mathbf{D} - \mathbf{A}", "4.4")

    ctx.add_p(
        "Ma trận Laplacian $\\mathbf{L}$ là ma trận đối xứng, bán xác định dương (Positive Semi-Definite - PSD), thỏa mãn $\\mathbf{x}^T \\mathbf{L} \\mathbf{x} = "
        "\\frac{1}{2} \\sum_{i,j=1}^N A_{ij} (x_i - x_j)^2 \\ge 0$ với mọi vector $\\mathbf{x} \\in \\mathbb{R}^N$. Toàn bộ các giá trị riêng của nó đều không âm: "
        "$0 = \\lambda_1 \\le \\lambda_2 \\le \\dots \\le \\lambda_N$."
    )

    ctx.add_p("4. **Ma trận Laplacian chuẩn hóa đối xứng (Normalized Symmetric Graph Laplacian)** loại bỏ ảnh hưởng thiên vị của các nút có bậc liên kết quá lớn:")
    ctx.add_math_block(r"\mathbf{L}_{\text{sym}} = \mathbf{D}^{-1/2} \mathbf{L} \mathbf{D}^{-1/2} = \mathbf{I} - \mathbf{D}^{-1/2} \mathbf{A} \mathbf{D}^{-1/2}", "4.5")

    ctx.add_p("5. **Ma trận Laplacian chuẩn hóa bước nhảy ngẫu nhiên (Random Walk Graph Laplacian)**:")
    ctx.add_math_block(r"\mathbf{L}_{\text{rw}} = \mathbf{D}^{-1} \mathbf{L} = \mathbf{I} - \mathbf{D}^{-1} \mathbf{A}", "4.6")

    ctx.add_p(
        "Trong lý thuyết phổ đồ thị (Spectral Graph Theory), ma trận Laplacian chuẩn hóa là nền tảng giải tích mô hình hóa quá trình khuếch tán thông tin "
        "(Information Diffusion) và lan truyền thông điệp (Message Passing) trong mạng nơ-ron đồ thị (GCN)."
    )

    # 4.2.4 Thuật toán Xếp hạng Đồ thị (PageRank & Personalized PageRank)
    ctx.add_h3("4.2.4. Thuật toán Xếp hạng Đồ thị (PageRank & Personalized PageRank)")
    ctx.add_p(
        "Để xác định tầm quan trọng cấu trúc của các thực thể trong mạng lưới tri thức, thuật toán PageRank kinh điển (Page et al., 1999) mô hình hóa "
        "quá trình một người lướt ngẫu nhiên (Random Surfer) di chuyển giữa các nút thông qua chuỗi Markov dừng với hệ số suy giảm (damping factor) $\\alpha = 0.85$:"
    )
    ctx.add_math_block(r"\mathbf{p} = \alpha \mathbf{M} \mathbf{p} + \frac{1 - \alpha}{N} \mathbf{e}", "4.7")

    ctx.add_bullet("Ma trận chuyển trạng thái $\\mathbf{M} = \\mathbf{A}^T \\mathbf{D}^{-1}$ lưu trữ xác suất chuyển tiếp giữa các nút lân cận.", bold_prefix="• Ma trận chuyển tiếp M:")
    ctx.add_bullet("Vector trọng số dừng $\\mathbf{p} \\in \\mathbb{R}^N$ thỏa mãn điều kiện chuẩn hóa $\\sum_{i=1}^N p_i = 1$.", bold_prefix="• Phân bố xác suất dừng:")
    ctx.add_bullet("Vector toàn phần tử một $\\mathbf{e} = [1, 1, \\dots, 1]^T$, đại diện cho xác suất dịch chuyển ngẫu nhiên (random teleportation).", bold_prefix="• Vector dịch chuyển ngẫu nhiên:")

    ctx.add_p(
        "Theo định lý Perron-Frobenius đối với ma trận ngẫu nhiên bất khả quy và phi tuần hoàn, phương trình (4.7) luôn tồn tại một nghiệm dừng duy nhất. "
        "Trong hệ thống Graph RAG, nhằm xác định tầm quan trọng của các nút xung quanh một tập các thực thể truy vấn của người dùng, ta sử dụng "
        "**Thuật toán Xếp hạng Trang Cá nhân hóa** (Personalized PageRank - PPR). Thay vì dịch chuyển ngẫu nhiên đều khắp toàn bộ $N$ đỉnh của đồ thị, "
        "người lướt ngẫu nhiên sẽ dịch chuyển có thiên vị quay trở lại tập thực thể neo (Seed Entities) $V_q \\subset \\mathcal{V}$ được trích xuất từ câu hỏi:"
    )
    ctx.add_math_block(r"\mathbf{p}_{\text{PPR}} = \alpha \mathbf{M} \mathbf{p}_{\text{PPR}} + (1 - \alpha) \mathbf{v}_q, \quad \text{with } \mathbf{v}_{q, i} = \begin{cases} 1/|V_q|, & \text{if } v_i \in V_q \\ 0, & \text{otherwise} \end{cases}", "4.8")

    ctx.add_p(
        "Giải thuật PPR giúp hệ thống Graph RAG mở rộng đồ thị con (Subgraph Expansion) một cách có mục tiêu, chỉ thu nạp các thực thể có điểm liên quan "
        "ngữ nghĩa cao nhất đến câu hỏi, triệt tiêu việc bùng nổ dữ liệu không liên quan."
    )

    # 4.2.5 Thuật toán Nhúng Đồ thị Tri thức TransE và Hàm mất mát Margin Ranking Loss
    ctx.add_h3("4.2.5. Thuật toán Nhúng Đồ thị Tri thức TransE và Hàm mất mát Margin Ranking Loss")
    ctx.add_p(
        "Nhúng đồ thị tri thức (Knowledge Graph Embedding - KGE) là kỹ thuật biểu diễn các thực thể và quan hệ rời rạc vào một không gian vector liên tục "
        "đa chiều $\\mathbb{R}^d$ ($d \\in [64, 512]$), nhằm bảo toàn cấu trúc topo và mối liên kết ngữ nghĩa giữa chúng. Thuật toán **TransE** "
        "(Translating Embeddings for Modeling Multi-relational Data - Bordes et al., NeurIPS 2013) là mô hình tịnh tiến vector kinh điển và hiệu quả nhất."
    )
    ctx.add_p(
        "Ý tưởng cốt lõi của TransE xuất phát từ giả thuyết tịnh tiến vector: Nếu một bộ ba sự kiện $(h, r, t) \\in \\mathcal{T}$ là đúng trong thực tế, "
        "thì vector nhúng của thực thể đích $\\mathbf{t}$ phải xấp xỉ bằng vector nhúng của thực thể đầu $\\mathbf{h}$ cộng với vector biểu diễn mối quan hệ $\\mathbf{r}$:"
    )
    ctx.add_math_block(r"\mathbf{h} + \mathbf{r} \approx \mathbf{t}", "4.9")

    ctx.add_p("Hàm đo khoảng cách sai lệch chuẩn $L_2$ giữa vector tịnh tiến dự đoán và vector thực tế được định nghĩa:")
    ctx.add_math_block(r"d(\mathbf{h} + \mathbf{r}, \mathbf{t}) = \|\mathbf{h} + \mathbf{r} - \mathbf{t}\|_2 = \sqrt{\sum_{k=1}^d (h_k + r_k - t_k)^2}", "4.10")

    ctx.add_p(
        "Để huấn luyện các vector nhúng, TransE tối ưu hóa **Hàm mất mát Xếp hạng Biên (Margin-based Ranking Loss)** $\\mathcal{L}$. "
        "Mục tiêu là cực tiểu hóa khoảng cách đối với các bộ ba đúng $(h, r, t) \\in \\mathcal{S}$, đồng thời đẩy xa khoảng cách đối với các bộ ba sai "
        "(bộ ba tiêu cực) $(h', r, t') \\in \\mathcal{S}'$ được tạo ra bằng phương pháp lấy mẫu tiêu cực (Negative Sampling) với khoảng cách phân cách tối thiểu $\\gamma > 0$:"
    )
    ctx.add_math_block(r"\mathcal{L} = \sum_{(h, r, t) \in \mathcal{S}} \sum_{(h', r, t') \in \mathcal{S}'} \max\big(0, \; \gamma + d(\mathbf{h}+\mathbf{r}, \mathbf{t}) - d(\mathbf{h}'+\mathbf{r}, \mathbf{t}')\big)", "4.11")

    ctx.add_p("Trong quá trình tối ưu hóa bằng thuật toán Stochastic Gradient Descent (SGD), đạo hàm riêng của khoảng cách đối với vector thực thể đầu $\\mathbf{h}$:")
    ctx.add_math_block(r"\frac{\partial d(\mathbf{h}+\mathbf{r}, \mathbf{t})}{\partial \mathbf{h}} = \frac{\mathbf{h} + \mathbf{r} - \mathbf{t}}{\|\mathbf{h} + \mathbf{r} - \mathbf{t}\|_2}", "4.12")

    ctx.add_p("Để ngăn chặn việc mô hình gian lận bằng cách liên tục tăng độ dài vector nhằm giảm hàm mất mát, TransE áp dụng ràng buộc chuẩn hóa vector nghiêm ngặt sau mỗi epoch huấn luyện:")
    ctx.add_math_block(r"\|\mathbf{h}\|_2 = 1, \quad \|\mathbf{t}\|_2 = 1, \quad \|\mathbf{r}\|_2 \le 1", "4.13")

    # 4.2.6 Hệ quản trị Cơ sở dữ liệu Đồ thị Neo4j và Ngôn ngữ truy vấn Cypher
    ctx.add_h3("4.2.6. Hệ quản trị Cơ sở dữ liệu Đồ thị Neo4j và Ngôn ngữ truy vấn Cypher")
    ctx.add_p(
        "Neo4j là hệ quản trị cơ sở dữ liệu đồ thị bản địa (Native Graph Database) hàng đầu thế giới, được thiết kế đặc thù để xử lý các liên kết mạng lưới "
        "phức tạp. Kiến trúc cốt lõi làm nên sức mạnh vượt trội của Neo4j là cơ chế **Index-Free Adjacency** (Kề cận không cần chỉ mục): Mỗi nút trong "
        "bộ nhớ vật lý lưu trữ trực tiếp con trỏ (pointer) trỏ tới các cạnh kề cận. Do đó, độ phức tạp của việc duyệt qua một liên kết đồ thị là $\\mathcal{O}(1)$, "
        "hoàn toàn độc lập với tổng kích thước dữ liệu hàng triệu nút của toàn hệ thống."
    )
    ctx.add_p(
        "Ngôn ngữ truy vấn **Cypher** là ngôn ngữ khai báo trực quan được thiết kế riêng cho Neo4j. Cypher sử dụng nghệ thuật ASCII-Art trực quan để biểu diễn "
        "mô hình đồ thị: `(nút)-[:QUAN_HỆ]->(nút)`. Dưới đây là các mẫu câu truy vấn Cypher cốt lõi được ứng dụng trong nghiên cứu này:"
    )

    cypher_example = """// 1. Tạo nút thực thể Y tế và quan hệ điều trị kèm thuộc tính
CREATE (d:Disease {name: 'Đái tháo đường Typ 2', icd10: 'E11'})
CREATE (m:Medication {name: 'Metformin', drug_class: 'Biguanide'})
CREATE (d)-[:TREATED_BY {efficacy: 0.85, line: 1}]->(m);

// 2. Truy vấn suy luận nhân quả: Tìm đường đi ngắn nhất giữa Triệu chứng và Thuốc
MATCH path = shortestPath((s:Symptom {name: 'Tiểu nhiều'})-[*1..3]-(m:Medication))
RETURN [n in nodes(path) | n.name] AS ReasoningChain, length(path) AS Hops;

// 3. Khai phá các biến chứng nguy hiểm của bệnh nhân đái tháo đường
MATCH (d:Disease {name: 'Đái tháo đường Typ 2'})-[:CAUSES_COMPLICATION]->(c:Complication)
OPTIONAL MATCH (c)-[:AFFECTS_ORGAN]->(o:Organ)
RETURN d.name, c.name, o.name ORDER BY c.severity DESC;"""
    ctx.add_code_box(cypher_example, title="CÚ PHÁP TRUY VẤN CYPHER TRÊN NEO4J AURA CLOUD")
