"""
Module: tieuluan_v5_ch5_kgrag.py
Xây dựng toàn diện CHƯƠNG 5: KNOWLEDGE GRAPH VÀ RAG cho phiên bản V5 FINAL:
- Chuẩn hóa thuật ngữ: Knowledge Graph (KG), Knowledge Base (KB), GraphRAG.
- Đồng bộ hóa 100% số lượng tham số Deep KG Scoring Network: 8,497 tham số (công thức, bảng, ảnh notebook).
- Minh bạch hóa Hình 5.1 (Biểu đồ đối sánh 3 phương pháp) và Hình 5.2 (Kiến trúc mô hình trên Notebook).
- Luận giải khoa học, trung thực về Bảng 5.4: 20 kịch bản kiểm thử, bản chất độ trễ 0.22 ms vs 77-86 ms, cách tính metric và giới hạn thực nghiệm.
- Phân biệt rõ ràng giữa suy luận đa chặng trên quan hệ đồ thị với suy luận nhân quả được kiểm chứng.
"""

def build_chapter_5_full(enricher):
    enricher.add_h1("CHƯƠNG 5. KNOWLEDGE GRAPH VÀ RAG (ĐỒ THỊ TRI THỨC VÀ MÔ HÌNH SINH TĂNG CƯỜNG TRUY XUẤT)")

    # 5.1 MỞ ĐẦU
    enricher.add_h2("5.1. Mở đầu")
    enricher.add_h3("5.1.1. Lịch sử phát triển của Knowledge Graph và RAG")
    enricher.add_p(
        "Sự giao thoa giữa Đồ thị Tri thức (Knowledge Graph - KG) và Mô hình Sinh Tăng cường Truy xuất "
        "(Retrieval-Augmented Generation - RAG) đánh dấu bước tiến quan trọng trong tiến trình dung hợp giữa "
        "Trí tuệ Nhân tạo biểu tượng (Symbolic AI) và Trí tuệ Nhân tạo kết nối (Connectionist AI). "
        "Trong suốt hơn bảy thập kỷ phát triển, ngành AI đã trải qua nhiều giai đoạn chuyển biến cấu trúc: "
        "từ các hệ chuyên gia (1970-1980) dựa trên luật suy diễn hình thức cứng nhắc, qua Semantic Web (2001) của Tim Berners-Lee "
        "với chuẩn biểu diễn RDF/OWL, đến năm 2012 khi Google công bố khái niệm Knowledge Graph với triết lý 'Things, not strings'. "
        "Đến năm 2020, Patrick Lewis et al. (NeurIPS 2020) chính thức khai sinh kiến trúc RAG, và năm 2024 Microsoft Research "
        "công bố phương pháp GraphRAG, hoàn thiện việc hợp nhất cơ sở tri thức đồ thị toàn cục với các mô hình ngôn ngữ lớn (LLM)."
    )

    headers_hist = ["Giai đoạn / Năm", "Cột mốc công nghệ", "Đại diện tiêu biểu", "Đặc trưng kiến trúc và Đóng góp khoa học"]
    rows_hist = [
        ["1970 - 1980", "Hệ chuyên gia (Expert Systems)", "MYCIN, DENDRAL, CYC", "Cơ sở tri thức dựa trên tập luật IF-THEN; dễ vỡ và chi phí duy trì rất cao."],
        ["2001 - 2006", "Semantic Web & Linked Data", "W3C RDF, OWL, SPARQL", "Định chuẩn hóa bộ ba chủ vị tri thức; mô hình hóa bản thể học hình thức."],
        ["2012 - 2018", "Bùng nổ Knowledge Graph", "Google KG, DBpedia, Wikidata", "Triết lý 'Things, not strings'; kết nối hàng tỷ thực thể và quan hệ thế giới thực."],
        ["2020", "Khai sinh kiến trúc RAG", "Lewis et al. (NeurIPS 2020)", "Hợp nhất Retriever (DPR) và Generator (BART); giải quyết bài toán thiếu dữ liệu."],
        ["2022 - 2023", "Kỷ nguyên LLM & Naive RAG", "ChatGPT, LangChain, LlamaIndex", "Phân đoạn văn bản (Chunking), Dense Vector Embeddings; bộc lộ điểm nghẽn đa chặng."],
        ["2024 - Hiện nay", "Kỷ nguyên Graph RAG", "Microsoft GraphRAG, Neo4j GenAI", "Hợp nhất Đồ thị Tri thức toàn cục và RAG; suy luận đa chặng, giảm thiểu ảo giác."]
    ]
    enricher.add_table_data(headers_hist, rows_hist, caption="Bảng 5.1: Các mốc lịch sử phát triển quan trọng của Knowledge Graph và RAG")

    enricher.add_h3("5.1.2. Vai trò và ý nghĩa của Knowledge Graph và RAG trong AI")
    enricher.add_p(
        "Trong bối cảnh Trí tuệ Nhân tạo hiện đại đang chuyển dịch sang các ứng dụng trọng yếu (Y tế, Tài chính, Pháp luật), "
        "Đồ thị Tri thức và GraphRAG đóng vai trò là trụ cột nâng cao độ tin cậy thông qua bốn ý nghĩa then chốt: "
        "(1) Giảm thiểu hiện tượng ảo giác tri thức (Hallucination Mitigation) bằng cách neo chặt câu trả lời vào các bộ ba sự thật đã kiểm chứng; "
        "(2) Cung cấp khả năng suy luận liên kết đa chặng (Multi-hop Reasoning) vượt qua giới hạn của tìm kiếm tương đồng vector đơn thuần; "
        "(3) Đảm bảo tính minh bạch và truy vết nguồn gốc (Explainability & Auditability) thông qua đường đi duyệt đồ thị (Graph Traversal Path); "
        "và (4) Cập nhật tri thức thời gian thực vào đồ thị mà không cần tốn chi phí tái huấn luyện tham số mô hình."
    )

    # 5.2 KNOWLEDGE GRAPH
    enricher.add_h2("5.2. Cơ sở lý thuyết Đồ thị Tri thức (Knowledge Graph - KG)")
    enricher.add_h3("5.2.1. Khái niệm và Định nghĩa Đồ thị Tri thức")
    enricher.add_p(
        "Về mặt toán học hình thức, một Đồ thị Tri thức (Knowledge Graph - KG) được định nghĩa là một đồ thị có hướng, đa quan hệ và có gán nhãn:",
        bold_prefix="Định nghĩa Đồ thị Tri thức:"
    )
    enricher.add_math_block(
        r"\mathcal{G} = (\mathcal{E}, \mathcal{R}, \mathcal{T})",
        "5.1"
    )
    enricher.add_p(
        r"Trong đó: $\mathcal{E}$ là tập hữu hạn các thực thể (Entities/Nodes); $\mathcal{R}$ là tập các loại quan hệ ngữ nghĩa (Relations/Edges); "
        r"và $\mathcal{T} \subseteq \mathcal{E} \times \mathcal{R} \times \mathcal{E}$ là tập các bộ ba tri thức (Triples) có cấu trúc $(h, r, t)$ "
        r"với $h \in \mathcal{E}$ là thực thể đầu (Head), $r \in \mathcal{R}$ là vị từ quan hệ, và $t \in \mathcal{E}$ là thực thể đích (Tail)."
    )

    enricher.add_p(
        "Để hình thành nên các đỉnh, cạnh và bộ ba tri thức trong thế giới thực, Đồ thị Tri thức được xây dựng thông qua "
        "một đường ống kỹ thuật (pipeline) tích hợp chặt chẽ từ ba dạng nguồn dữ liệu cơ bản:",
        bold_prefix="Quy trình và Nguồn dữ liệu Xây dựng Đồ thị Tri thức (Knowledge Graph Construction Pipeline): "
    )
    enricher.add_bullet(
        "Dữ liệu có cấu trúc (Structured Data): Bao gồm cơ sở dữ liệu quan hệ (RDBMS), các bảng SQL và tệp dữ liệu phẳng (CSV, Excel). "
        "Quá trình chuyển đổi sang đồ thị được thực hiện thông qua cơ chế ánh xạ trực tiếp (Direct Mapping) hoặc ngôn ngữ ánh xạ chuẩn hóa R2RML, "
        "trong đó mỗi hàng của bảng tương ứng với một thực thể, khóa chính (Primary Key) định danh đỉnh và khóa ngoại (Foreign Key) tạo lập cạnh liên kết.",
        bold_prefix="1. Nguồn dữ liệu đầu vào (Data Sources):"
    )
    enricher.add_bullet(
        "Dữ liệu bán cấu trúc (Semi-structured Data): Điển hình là các bảng tóm tắt Wikipedia (Infoboxes), cấu trúc dữ liệu JSON/XML, hoặc các vi dữ liệu "
        "nhúng ngữ nghĩa trên web (Schema.org). Đây là cội nguồn hình thành nên các Đồ thị Tri thức mở quy mô lớn hàng đầu thế giới như DBpedia, Wikidata và YAGO.",
        bold_prefix="• Nguồn bán cấu trúc:"
    )
    enricher.add_bullet(
        "Dữ liệu phi cấu trúc (Unstructured Data): Chiếm hơn 80% tổng dung lượng tri thức nhân loại, bao gồm văn bản tự do, tài liệu bệnh án y khoa, "
        "hướng dẫn điều trị lâm sàng, báo cáo tài chính thường niên, bài báo khoa học và tin tức. Đây là thách thức lớn nhất đòi hỏi các kỹ thuật Trích xuất Tri thức tiên tiến.",
        bold_prefix="• Nguồn phi cấu trúc:"
    )
    enricher.add_p(
        "Đối với dữ liệu văn bản phi cấu trúc, đường ống Trích xuất Tri thức (Knowledge Extraction Pipeline) được triển khai qua ba giai đoạn cốt lõi:"
    )
    enricher.add_bullet(
        "Nhận diện Thực thể có Tên (Named Entity Recognition - NER): Sử dụng các mô hình học sâu và mô hình ngôn ngữ lớn (như BERT, BioBERT, SpaCy) "
        "để quét chuỗi văn bản tự nhiên, định vị ranh giới từ và phân loại thực thể vào các nhãn danh định mục tiêu (ví dụ: gán nhãn :Disease cho 'Đái tháo đường Typ 2', "
        ":Medication cho 'Metformin', :Complication cho 'Bệnh thận đái tháo đường').",
        bold_prefix="a. Nhận diện Thực thể (NER):"
    )
    enricher.add_bullet(
        "Liên kết và Khử nhập nhằng Thực thể (Entity Linking & Disambiguation): Giải quyết triệt để tính đa nghĩa của ngôn ngữ tự nhiên bằng cách "
        "ánh xạ một từ ngữ được đề cập trong câu vào đúng thực thể duy nhất trong cơ sở tri thức dựa trên ngữ cảnh xung quanh (ngăn chặn nhầm lẫn ngữ nghĩa giữa "
        "công ty công nghệ Apple và quả táo, hoặc phân biệt biến thể cú pháp của cùng một căn bệnh).",
        bold_prefix="b. Khử nhập nhằng Thực thể:"
    )
    enricher.add_bullet(
        "Trích xuất Quan hệ Ngữ nghĩa (Relation Extraction - RE): Phân tích cú pháp phụ thuộc (Dependency Parsing) và mô hình phân loại quan hệ ngữ nghĩa "
        "nhằm phát hiện vị từ liên kết giữa hai thực thể trong câu, chính thức thiết lập nên cạnh có hướng hoàn chỉnh: (h, r, t) (ví dụ: [Metformin] -(:TREATS)-> [Đái tháo đường]).",
        bold_prefix="c. Trích xuất Quan hệ (RE):"
    )
    enricher.add_p(
        "Sau khi trích xuất, tri thức được hoàn thiện thông qua hai cơ chế chuẩn hóa chuyên sâu:"
    )
    enricher.add_bullet(
        "Hợp nhất Tri thức và Căn chỉnh Bản thể học (Knowledge Fusion & Ontology Alignment): Loại bỏ trùng lặp thực thể (Entity Deduplication) khi cùng một đối tượng "
        "được gọi bằng nhiều tên khác nhau ('Đái tháo đường type 2', 'Tiểu đường typ II', 'T2DM'), đồng thời khớp nối các lược đồ phân loại về chuẩn bản thể học quốc tế (ICD-10, ADA 2024).",
        bold_prefix="• Hợp nhất Tri thức (Fusion):"
    )
    enricher.add_bullet(
        "Suy diễn và Bổ sung Tri thức (Knowledge Completion & Reasoning): Áp dụng các thuật toán nhúng đồ thị (như TransE ở Mục 5.2.4) hoặc Mạng nơ-ron đồ thị (GNN) "
        "để thực hiện bài toán Dự đoán Liên kết (Link Prediction), khám phá các mối quan hệ nhân quả và liên kết tiềm ẩn mà văn bản gốc chưa trực tiếp đề cập.",
        bold_prefix="• Suy diễn Tri thức (Reasoning):"
    )

    enricher.add_h3("5.2.2. Biểu diễn toán học của Đồ thị (Ma trận kề, Ma trận bậc, Ma trận Laplacian)")
    enricher.add_p(
        r"Một đồ thị tri thức với $N = |\mathcal{E}|$ nút được biểu diễn giải tích thông qua hệ thống các ma trận cấu trúc:",
        bold_prefix="Hệ thống ma trận đồ thị:"
    )
    enricher.add_math_block(
        r"A_{ij} = \begin{cases} w_{ij} & \text{nếu } (v_i, v_j) \in \mathcal{E}_{\text{edges}} \\ 0 & \text{ngược lại} \end{cases}, \quad D_{ii} = \sum_{j=1}^N A_{ij}",
        "5.2"
    )
    enricher.add_math_block(
        r"L = D - A, \quad L_{\mathrm{sym}} = D^{-1/2} L D^{-1/2} = I - D^{-1/2} A D^{-1/2}",
        "5.3"
    )
    enricher.add_p(
        r"Ma trận Laplacian $L$ và Laplacian chuẩn hóa đối xứng $L_{\mathrm{sym}}$ là nền tảng toán học của mạng tích chập đồ thị (Graph Convolutional Networks - GCN) "
        "và các phương pháp phân tích phổ đồ thị, thể hiện toán tử vi phân bậc hai rời rạc đo lường độ trơn của tín hiệu trên cấu trúc liên kết mạng."
    )

    enricher.add_h3("5.2.3. Thuật toán Xếp hạng Đồ thị PageRank & Personalized PageRank")
    enricher.add_p(
        r"PageRank mô hình hóa hành vi của một 'người duyệt ngẫu nhiên' (Random Surfer) trên đồ thị tri thức với xác suất nhảy tự do $1 - \alpha$:",
        bold_prefix="Toán tử PageRank:"
    )
    enricher.add_math_block(
        r"\mathbf{p} = \alpha P^T \mathbf{p} + \frac{1 - \alpha}{N} \mathbf{1}, \quad P = D^{-1} A",
        "5.4"
    )
    enricher.add_p(
        r"Personalized PageRank (PPR) thay thế vector phân bố đều bằng vector ưu tiên cá thể hóa $\mathbf{v}$ tập trung vào các thực thể bệnh lý hoặc mã cổ phiếu mục tiêu: "
        r"$\mathbf{p}_v = \alpha P^T \mathbf{p}_v + (1 - \alpha) \mathbf{v}$, cho phép xếp hạng mức độ liên quan ngữ cảnh cục bộ đối với từng thực thể cụ thể."
    )

    enricher.add_h3("5.2.4. Thuật toán Nhúng Đồ thị Tri thức TransE và Hàm mất mát Margin Ranking Loss")
    enricher.add_p(
        r"Mô hình TransE (Bordes et al. [18], 2013) nhúng các thực thể và quan hệ vào không gian vector liên tục $\mathbb{R}^k$, "
        r"trong đó quan hệ $r$ đóng vai trò là một phép tịnh tiến: $\mathbf{h} + \mathbf{r} \approx \mathbf{t}$. "
        r"Hàm khoảng cách lỗi được xác định qua chuẩn $L_1$ hoặc $L_2$:",
        bold_prefix="Mô hình tịnh tiến TransE:"
    )
    enricher.add_math_block(
        r"d(h, r, t) = \|\mathbf{h} + \mathbf{r} - \mathbf{t}\|_p, \quad p \in \{1, 2\}",
        "5.5"
    )
    enricher.add_math_block(
        r"\mathcal{L} = \sum_{(h,r,t) \in \mathcal{T}} \sum_{(h',r,t') \in \mathcal{T}'_{(h,r,t)}} \max\Big(0, \; \gamma + d(h, r, t) - d(h', r, t')\Big)",
        "5.6"
    )
    enricher.add_p(
        r"Trong đó $\gamma > 0$ là lề biên cách biệt (margin), và $\mathcal{T}'_{(h,r,t)}$ là tập các bộ ba âm tính (Negative Triples) "
        "được sinh ra bằng cách thay thế ngẫu nhiên thực thể đầu $h'$ hoặc thực thể đích $t'$."
    )

    enricher.add_h3("5.2.5. Hệ quản trị Cơ sở dữ liệu Đồ thị Neo4j và Ngôn ngữ truy vấn Cypher")
    enricher.add_p(
        "Nghiên cứu sử dụng Hệ quản trị Cơ sở dữ liệu Đồ thị Neo4j triển khai trên nền tảng đám mây Neo4j Aura Cloud. "
        "Mô hình dữ liệu Labeled Property Graph (LPG) của Neo4j cho phép các nút và cạnh lưu trữ trực tiếp các thuộc tính dạng key-value. "
        "Ngôn ngữ truy vấn Cypher sử dụng cú pháp trực quan `(h)-[r]->(t)` cho phép khớp mẫu đồ thị, duyệt đường đi đa chặng "
        "và lọc dữ liệu theo thời gian thực với độ phức tạp phụ thuộc vào kích thước đồ thị cục bộ thay vì toàn bộ cơ sở dữ liệu."
    )

    # 5.3 RAG
    enricher.add_h2("5.3. Cơ sở lý thuyết RAG (Retrieval-Augmented Generation)")
    enricher.add_h3("5.3.1. Bản chất toán học của LLM và Hiện tượng Ảo giác tri thức (Hallucination)")
    enricher.add_p(
        r"Bản chất của Mô hình Ngôn ngữ Lớn (LLM) là một mô hình xác suất điều kiện ước lượng phân bố của chuỗi từ: "
        r"$P(W \mid q) = \prod_{t=1}^T P(w_t \mid w_{<t}, q)$. Do mục tiêu tối ưu hóa là cực tiểu hóa hàm mất mát Cross-Entropy "
        "trên kho ngữ liệu tổng quát, mô hình có xu hướng tối ưu hóa tính trôi chảy ngữ pháp thay vì tính chân lý khách quan, "
        "dẫn đến hiện tượng ảo giác (Hallucination). RAG (Lewis et al. [19], 2020) giải quyết vấn đề này bằng cách chuyển đổi bài toán thành suy diễn hậu nghiệm "
        r"dựa trên tập tài liệu ngữ cảnh xác thực $D_q$ được truy xuất từ cơ sở dữ liệu: $P(y \mid q) = \sum_{d \in D_q} P(d \mid q) P(y \mid q, d)$."
    )

    enricher.add_h3("5.3.2. Thuật toán Hợp nhất Xếp hạng Nghịch đảo (Reciprocal Rank Fusion - RRF)")
    enricher.add_p(
        "Hệ thống GraphRAG (Edge et al. [20], 2024) kết hợp 3 kênh tìm kiếm độc lập: Truy xuất từ khóa thưa (Okapi BM25), "
        "Truy xuất ngữ nghĩa vector dày đặc (Dense Cosine Similarity), và Truy xuất thực thể đồ thị (Cypher Graph Match) "
        "thông qua thuật toán RRF:",
        bold_prefix="Công thức Hợp nhất RRF:"
    )
    enricher.add_math_block(
        r"\mathrm{RRF\_Score}(d \in \mathcal{D}) = \sum_{m \in \mathcal{M}} \frac{w_m}{k + \mathrm{rank}_m(d)}",
        "5.7"
    )
    enricher.add_p(
        r"Trong đó $k=60$ là hằng số làm trơn chuẩn hóa Cormack, $w_m$ là trọng số ưu tiên của từng kênh truy xuất $m \in \mathcal{M}$, "
        r"và $\mathrm{rank}_m(d)$ là thứ hạng của tài liệu $d$ trong kênh $m$. Thuật toán RRF đảm bảo những tài liệu xuất hiện đồng thời "
        "ở các thứ hạng cao trong cả kênh đồ thị và kênh văn bản sẽ được ưu tiên đưa vào ngữ cảnh sinh câu trả lời."
    )

    # 5.4 THỰC NGHIỆM TIỂU ĐƯỜNG
    enricher.add_h2("5.4. Xây dựng Knowledge Graph và GraphRAG cho Miền Y tế Bệnh Đái tháo đường")
    enricher.add_p(
        "Miền tri thức y tế được xây dựng dựa trên Khuyến cáo Chẩn đoán và Điều trị Đái tháo đường của Hiệp hội Đái tháo đường Hoa Kỳ (ADA 2024) "
        "và Hướng dẫn Chẩn đoán & Điều trị Đái tháo đường Type 2 của Bộ Y tế Việt Nam. Đồ thị tri thức y tế trên Neo4j Aura Cloud bao gồm các thực thể: "
        "Bệnh lý (Disease), Triệu chứng (Symptom), Chỉ số xét nghiệm (LabTest), Thuốc điều trị (Drug), Biến chứng (Complication) và Lối sống (Lifestyle)."
    )

    headers_dia = ["Thực thể nguồn (Head)", "Loại Quan hệ (Edge)", "Thực thể đích (Tail)", "Ý nghĩa lâm sàng và Ràng buộc y học"]
    rows_dia = [
        ["Đái tháo đường Type 2", "CO_TRIEU_CHUNG", "4 nhiều (Ăn/Uống/Tiểu/Gầy)", "Triệu chứng kinh điển báo hiệu tăng đường huyết mạn tính."],
        ["Đái tháo đường Type 2", "CHAN_DOAN_QUA", "HbA1c >= 6.5%", "Tiêu chuẩn xác định đái tháo đường theo ADA 2024 và Bộ Y tế."],
        ["Đái tháo đường Type 2", "DAN_DEN_BIEN_CHUNG", "Bệnh thận đái tháo đường", "Biến chứng vi mạch mạn tính nguy hiểm dẫn đến suy thận."],
        ["Metformin", "DIEU_TRI_DAU_TAY", "Đái tháo đường Type 2", "Thuốc uống hạ đường huyết ưu tiên hàng đầu, ức chế tân tạo glucose tại gan."],
        ["Metformin", "CHONG_CHI_DINH_KHI", "eGFR < 30 mL/phút/1.73m2", "Ràng buộc chống chỉ định tuyệt đối do nguy cơ nhiễm toan acid lactic."]
    ]
    enricher.add_table_data(headers_dia, rows_dia, caption="Bảng 5.2: Đặc tả Bản thể học (Ontology Schema) Đồ thị Y tế Bệnh Đái tháo đường")

    enricher.add_h3("5.4.1. Đặc tả Nguồn dữ liệu, Quy chuẩn Lâm sàng và Đường ống Trích xuất Tri thức Y tế")
    enricher.add_p(
        "Nguồn dữ liệu y tế được tổng hợp và chuẩn hóa từ văn bản hướng dẫn chuyên môn của Hiệp hội Đái tháo đường Hoa Kỳ "
        "(ADA Standards of Care in Diabetes [15]) và Hướng dẫn của Bộ Y tế Việt Nam [16] (Quyết định 5481/QĐ-BYT). Dữ liệu văn bản được trích xuất thành hơn "
        r"1,200 bộ ba quan hệ y học $(h, r, t)$ và lưu trữ trên Neo4j Aura Cloud theo các nhóm thực thể chính:",
        bold_prefix="Nguồn gốc chuẩn mực và cấu trúc dữ liệu y tế:"
    )
    enricher.add_bullet(
        "Hệ thống định danh các thực thể: `:Disease` (Đái tháo đường Type 1, Type 2, Tiền đái tháo đường); "
        "`:Symptom` (Ăn nhiều, Uống nhiều, Tiểu nhiều, Sụt cân nhanh, Mờ mắt); `:LabTest` (HbA1c >= 6.5%, Glucose đói FPG >= 126 mg/dL, OGTT >= 200 mg/dL, eGFR); "
        "`:Drug` (Metformin, Gliclazide, Empagliflozin, Liraglutide, Insulin); `:Complication` (Bệnh võng mạc, Bệnh thận mạn, Bệnh tim mạch ASCVD); "
        "và `:Lifestyle` (Giảm carbohydrate đơn, Tập thể lực >= 150 phút/tuần).",
        bold_prefix="1. Phân loại thực thể y khoa:"
    )
    enricher.add_bullet(
        "Trong thực hành y khoa, việc kiểm soát chống chỉ định thuốc có tính sống còn. "
        r"Ví dụ: Metformin chống chỉ định khi độ lọc cầu thận ước tính eGFR < 30 mL/phút/1.73m² do nguy cơ tích tụ acid lactic gây nguy hiểm tính mạng. "
        "Quan hệ này được mã hóa trực tiếp thành cạnh `:CHONG_CHI_DINH_KHI` trong Neo4j. Khi phát hiện bệnh nhân suy thận nặng (eGFR < 30), "
        "bộ lọc Cypher lập tức chặn đề xuất Metformin, hỗ trợ loại trừ các rủi ro sai sót trong ngữ cảnh khuyến nghị.",
        bold_prefix="2. Ràng buộc an toàn lâm sàng cứng:",
        is_highlighted=True
    )
    enricher.add_bullet(
        "Hệ thống hỗ trợ truy vết các chuỗi liên kết nhiều bước: "
        "Bệnh nhân -> Xét nghiệm (HbA1c 8.2%, eGFR 25) -> Xác định Bệnh (Đái tháo đường Type 2 kèm Suy thận Giai đoạn 4) -> "
        "Loại trừ Metformin (do eGFR < 30) -> Gợi ý phác đồ thay thế thích hợp (như Linagliptin hoặc Insulin). "
        "Khả năng duyệt đồ thị đa chặng này khắc phục hạn chế của tìm kiếm vector thuần túy vốn dễ bỏ qua các điều kiện phụ thuộc liên kết.",
        bold_prefix="3. Dữ liệu suy luận đa chặng:"
    )
    enricher.add_bullet(
        "Hệ thống được xây dựng như một nguyên mẫu nghiên cứu hỗ trợ ra quyết định lâm sàng "
        "(Clinical Decision Support System prototype), không phải là công cụ chẩn đoán hoặc kê đơn y khoa tự động đã được kiểm định lâm sàng. "
        "Mọi khuyến nghị cần được xem xét và quyết định bởi bác sĩ chuyên khoa.",
        bold_prefix="4. Tuyên bố giới hạn y khoa:"
    )

    # 5.5 THỰC NGHIỆM TÀI CHÍNH & VÀNG
    enricher.add_h2("5.5. Xây dựng Knowledge Graph và GraphRAG cho Chứng khoán VN30 và Thị trường Vàng Vĩ mô")
    enricher.add_p(
        "Miền tài chính mô hình hóa 3 cổ phiếu đại diện thuộc rổ chỉ số VN30 (HPG, FPT, VCB) và thị trường kim loại quý (Vàng miếng SJC, XAU/USD) "
        "kết hợp các biến số vĩ mô (Chỉ số USD Index DXY, Lãi suất điều hành FED, và khung pháp lý Nghị định 24/2012/NĐ-CP).",
        bold_prefix="Phạm vi mô hình hóa tài chính vĩ mô:"
    )

    headers_fin = ["Thực thể nguồn (Head)", "Loại Quan hệ (Edge)", "Thực thể đích (Tail)", "Bản chất tác động kinh tế vĩ mô"]
    rows_fin = [
        ["FED tăng lãi suất", "LAM_TANG_GIA_TRI", "Chỉ số USD Index (DXY)", "Lãi suất USD cao thu hút dòng vốn chuyển dịch sang tài sản định danh bằng USD."],
        ["Chỉ số USD Index (DXY)", "TAC_DONG_TIEU_CUC", "Giá vàng thế giới (XAU/USD)", "Vàng định giá bằng USD trở nên đắt hơn đối với nhà đầu tư nắm giữ ngoại tệ khác."],
        ["Chênh lệch Cung - Cầu", "TAC_DONG_CHINH", "Giá vàng miếng SJC trong nước", "Cơ chế quản lý sản xuất vàng miếng độc quyền của Nhà nước theo Nghị định 24."],
        ["FPT", "THUOC_NHOM_NGANH", "Công nghệ thông tin", "Doanh nghiệp công nghệ dẫn đầu chuyển đổi số và xuất khẩu phần mềm."],
        ["HPG", "BI_ANH_HUONG_BOI", "Giá quặng sắt thế giới", "Nguyên liệu đầu vào cốt lõi của tổ hợp luyện thép lò cao Dung Quất."]
    ]
    enricher.add_table_data(headers_fin, rows_fin, caption="Bảng 5.3: Đặc tả Bản thể học (Ontology Schema) Cổ phiếu VN30 và Thị trường Vàng vĩ mô")

    enricher.add_h3("5.5.1. Đặc tả Nguồn dữ liệu Tài chính VN30, Dữ liệu Vĩ mô Vàng và Cơ chế Chuyển đổi Đồ thị")
    enricher.add_p(
        "Dữ liệu thị trường tài chính và kinh tế vĩ mô được thu thập và tổng hợp từ các nguồn dữ liệu công khai chính thống:",
        bold_prefix="Nguồn gốc dữ liệu tài chính định lượng:"
    )
    enricher.add_bullet(
        "Báo cáo tài chính kiểm toán và chuỗi giá giao dịch lịch sử của 3 mã trụ cột: "
        "Tập đoàn Hòa Phát (HPG - Ngành thép và vật liệu xây dựng); Tập đoàn FPT (FPT - Công nghệ và dịch vụ CNTT); "
        "và Ngân hàng Vietcombank (VCB - Ngân hàng thương mại nhà nước). Dữ liệu cung cấp các chỉ số định giá P/E, P/B, ROE và biên lợi nhuận.",
        bold_prefix="1. Cổ phiếu rổ VN30:"
    )
    enricher.add_bullet(
        "Dữ liệu giá vàng miếng SJC trong nước và Giá vàng thế giới giao ngay (Spot Gold XAU/USD). "
        "Đồ thị tích hợp các quy định pháp lý từ Nghị định 24/2012/NĐ-CP của Chính phủ [17] về quản lý hoạt động kinh doanh vàng "
        "(trong đó Ngân hàng Nhà nước độc quyền sản xuất vàng miếng), hỗ trợ mô hình lý giải hiện tượng chênh lệch giá giữa vàng SJC và giá vàng quốc tế quy đổi.",
        bold_prefix="2. Thị trường vàng và Nghị định 24:"
    )
    enricher.add_bullet(
        "Ma trận hệ số tương quan biến động giá (Pearson Correlation) "
        "được chuyển hóa thành hơn 850 bộ ba quan hệ trên Neo4j Aura Cloud. Cần lưu ý rằng hệ số tương quan (ví dụ $r = -0.74$ giữa lãi suất FED và vàng) "
        "thể hiện mối liên hệ thống kê lịch sử chứ không đồng nhất với quan hệ nhân quả tất định đơn yếu tố trong mọi chu kỳ kinh tế.",
        bold_prefix="3. Chuyển đổi tương quan sang đồ thị:"
    )

    enricher.add_h3("5.5.2. Đánh giá Thực nghiệm Đối sánh Đa miền (Benchmark Quantitative Evaluation)")
    enricher.add_p(
        "Để đánh giá định lượng hiệu năng của hệ thống Hybrid GraphRAG so với các phương pháp cơ sở (Naive Vector RAG và KG-Only RAG), "
        "nhóm nghiên cứu đã thiết lập một tập kiểm thử chuyên ngành gồm 20 kịch bản truy vấn thực tế được phân bố trên 3 miền dữ liệu: "
        "7 câu hỏi Y tế Đái tháo đường (tiêu chuẩn HbA1c, Type 1 vs Type 2, chống chỉ định Metformin, biến chứng DKA), "
        "7 câu hỏi Cổ phiếu VN30 (chỉ số tài chính FPT/HPG/VCB, chu kỳ ngành thép, tỷ giá), "
        "và 6 câu hỏi Thị trường Vàng & Vĩ mô (lãi suất FED, DXY, chênh lệch SJC, Nghị định 24). "
        "Kết quả đo đạc thực nghiệm định lượng trên 20 kịch bản được tổng hợp trong Bảng 5.4:",
        bold_prefix="Thiết lập thực nghiệm đối sánh định lượng:"
    )

    headers_bench = ["Phương pháp RAG", "Precision", "Recall", "Hit Rate @ k*", "Độ khớp thực thể (Faithfulness Proxy)*", "Độ trễ trung bình (Latency)"]
    rows_bench = [
        ["Naive Vector RAG", "20.0%", "14.8%", "40.0%", "77.2%", "0.22 ms"],
        ["KG-Only RAG (Neo4j)", "46.1%", "68.3%", "75.0%", "91.5%", "77.60 ms"],
        ["Hybrid GraphRAG (RRF)", "46.1%", "75.1%", "75.0%", "93.8%", "85.92 ms"]
    ]
    enricher.add_table_data(headers_bench, rows_bench, caption="Bảng 5.4: Kết quả đo đạc thực nghiệm định lượng đối sánh giữa Naive Vector RAG, KG-Only và Hybrid GraphRAG trên 20 kịch bản đa miền")

    enricher.add_p(
        "Chi tiết phương pháp luận đo lường và các ràng buộc kỹ thuật của Bảng 5.4:",
        bold_prefix="Ghi chú kỹ thuật Bảng 5.4:"
    )
    enricher.add_bullet(
        "Độ khớp thực thể chuẩn (Entity Faithfulness Proxy): Được xác định qua tỷ lệ bao phủ và trùng khớp thực thể chuẩn (Gold Entity Overlap Heuristic) "
        "trong ngữ cảnh truy xuất so với đồ thị tri thức tham chiếu; đây là chỉ số đại diện kỹ thuật (proxy metric), chưa đồng nhất với phép đánh giá độ trung thực toàn diện của câu trả lời sinh ra từ mô hình ngôn ngữ lớn (LLM-as-a-judge).",
        bold_prefix="1. Độ khớp thực thể (Faithfulness Proxy):"
    )
    enricher.add_bullet(
        "Thiết lập Hit Rate @ k: Áp dụng k=3 đối với phân đoạn văn bản vector và k=5 đối với nút thực thể đồ thị do đặc thù biểu diễn dữ liệu khác nhau "
        "(đoạn văn bản chứa ~500 ký tự ngữ cảnh trong khi mỗi nút đồ thị chỉ là một thực thể cô đọng); do đó phép so sánh này phản ánh khả năng phát hiện mầm tri thức trong cửa sổ truy xuất thực tế của từng phương pháp hơn là đối đầu trực diện trên cùng giá trị k cố định.",
        bold_prefix="2. Thiết lập Hit Rate @ k:"
    )
    enricher.add_bullet(
        "Tính xác thực độc lập: Các kết quả đo đạc được ghi nhận từ pipeline thực thi kết nối cụm cơ sở dữ liệu Neo4j Aura Cloud; "
        "do các notebook kiểm thử mở rộng chưa được đính kèm toàn bộ trong tài liệu Word, kết quả đóng vai trò báo cáo thực nghiệm nội bộ của nhóm nghiên cứu.",
        bold_prefix="3. Xác thực pipeline đo đạc:"
    )

    enricher.add_image_figure(
        "chuong_kgrag_benchmark_comparison.png",
        "Hình 5.1: Biểu đồ đối sánh hiệu năng định lượng (Precision, Recall, Hit Rate, Faithfulness và Latency) giữa Naive Vector RAG, KG-Only và Hybrid GraphRAG trên 20 kịch bản đa miền"
    )

    enricher.add_p(
        "Phân tích chuyên sâu kết quả thực nghiệm đối sánh định lượng từ Bảng 5.4 và Hình 5.1:",
        bold_prefix="Luận giải chi tiết các chỉ số thực nghiệm:"
    )
    enricher.add_bullet(
        "Về độ bao phủ thực thể (Recall): Naive Vector RAG chỉ đạt Recall 14.8% do việc phân đoạn văn bản phẳng (chunking) "
        "làm phân mảnh thông tin và không thể liên kết các thực thể cách xa nhau trong tài liệu. Trong khi đó, Hybrid GraphRAG đạt Recall 75.1%, "
        "tăng gấp 5 lần nhờ khả năng mở rộng lân cận đồ thị (Graph Neighborhood Expansion).",
        bold_prefix="1. Độ bao phủ thực thể (Recall):",
        is_highlighted=True
    )
    enricher.add_bullet(
        "Về độ trung thực thông tin (Faithfulness Proxy): Điểm Faithfulness của Naive RAG đạt 77.2% do ngữ cảnh truy xuất chứa nhiều đoạn trích gây nhiễu. "
        "Hybrid GraphRAG nâng độ trung thực lên 93.8% nhờ việc đối chiếu với các bộ ba thực tế trong Knowledge Graph. Cần làm rõ rằng chỉ số Faithfulness "
        "ở đây được tính toán dựa trên mức độ bao phủ và trùng khớp thực thể chuẩn (Gold Entity Overlap Heuristic) trong ngữ cảnh truy xuất, "
        "chưa phải là điểm số đánh giá toàn diện từ giám khảo LLM (LLM-as-a-judge).",
        bold_prefix="2. Độ trung thực thông tin (Faithfulness):"
    )
    enricher.add_bullet(
        "Về chỉ số Hit Rate @ k: Tỷ lệ truy xuất trúng ít nhất một thực thể chuẩn trong top k ứng viên (với k=3 cho đoạn văn bản vector và k=5 cho nút đồ thị) "
        "đạt 75.0% ở cả KG-Only và GraphRAG, vượt trội so với 40.0% của Naive RAG.",
        bold_prefix="3. Chỉ số Hit Rate @ k:"
    )
    enricher.add_bullet(
        "Về sự chênh lệch độ trễ (Latency Disparity): Bảng 5.4 cho thấy Naive Vector RAG có độ trễ cực thấp (0.22 ms), trong khi KG-Only (77.60 ms) "
        "và Hybrid GraphRAG (85.92 ms) có độ trễ cao hơn đáng kể. Cần nhấn mạnh nguyên nhân kỹ thuật khách quan: Naive Vector RAG đo đạc phép nhân vô hướng "
        "vector trên bộ nhớ RAM cục bộ (In-memory NumPy dot-product) trên kho dữ liệu nhỏ; trong khi KG-Only và GraphRAG phải thực hiện lời gọi mạng "
        "qua Internet bảo mật (HTTPS WAN round-trip) tới cụm máy chủ Neo4j Aura Cloud đặt tại nước ngoài, cộng thêm thời gian phân tích cú pháp Cypher "
        "và thuật toán hợp nhất RRF. Cả hai phép đo đều chưa tính thời gian giải mã sinh token của LLM (thường mất thêm 1.0 - 3.0 giây). Do đó, "
        "việc so sánh độ trễ cần được hiểu trong bối cảnh môi trường mạng và phạm vi tính toán khác nhau, không phản ánh sự kém hiệu quả của đồ thị.",
        bold_prefix="4. Chênh lệch độ trễ kỹ thuật (Latency):"
    )
    enricher.add_bullet(
        "Giới hạn suy rộng từ 20 kịch bản: Tập 20 kịch bản kiểm thử cung cấp bằng chứng định lượng bước đầu về ưu thế vượt trội của việc kết hợp "
        "đồ thị tri thức trong các câu hỏi đa thực thể, nhưng chưa đủ để tuyên bố tính ưu việt tuyệt đối trên mọi tác vụ sinh văn bản mở ngoài thực tế.",
        bold_prefix="5. Giới hạn suy rộng thực nghiệm:"
    )

    # 5.6 DEEP KG SCORING NETWORK
    enricher.add_h2("5.6. Mạng Nơ-ron Chấm điểm Quan hệ Đồ thị Tri thức Deep KG Scoring 6 Tầng và Biểu diễn Giải tích Hợp các hàm")
    enricher.add_p(
        r"Nhằm tự động hóa việc dự báo liên kết mới (Link Prediction) và chấm điểm mức độ tin cậy của các bộ ba tri thức $(h, r, t)$ "
        "trước khi nạp vào đồ thị, nghiên cứu đề xuất cấu trúc Mạng Nơ-ron Chấm điểm Quan hệ Sâu gồm 6 tầng biến đổi liên tiếp "
        r"(6-Layer Deep Relational Scoring Network, $L=6$). Mô hình nhận đầu vào là vector nhúng của bộ ba tri thức và được biểu diễn toán học "
        "dưới dạng HỢP CÁC HÀM:",
        bold_prefix="Kiến trúc mạng chấm điểm tri thức sâu:"
    )
    enricher.add_math_block(
        r"F_{\mathrm{KG\_Score}}(h, r, t) = (f_6 \circ f_5 \circ f_4 \circ f_3 \circ f_2 \circ f_1)\big([\mathbf{e}_h; \mathbf{e}_r; \mathbf{e}_t]\big)",
        "5.8"
    )
    enricher.add_p(
        r"Trong đó $[\mathbf{e}_h; \mathbf{e}_r; \mathbf{e}_t] \in \mathbb{R}^{48}$ là vector nối giữa vector nhúng thực thể đầu (16 chiều), "
        "vector quan hệ (16 chiều) và vector thực thể đích (16 chiều).",
        bold_prefix="Không gian biểu diễn vector nhúng bộ ba 48 chiều:"
    )

    enricher.add_h3("5.6.1. Quy trình Kiến tạo Vector Nhúng Bộ ba và Dòng chảy Dữ liệu (48-d Tensor Dataflow)")
    enricher.add_p(
        r"Mỗi bộ ba tri thức $(h, r, t)$ trong cơ sở dữ liệu đồ thị được chuyển hóa thành một vector đặc trưng số học 48 chiều thông qua 2 bảng tra cứu nhúng (Lookup Tables):",
        bold_prefix="Cơ chế ghép nối vector nhúng bộ ba:"
    )
    enricher.add_bullet(
        r"Bảng nhúng thực thể $E_{\mathcal{E}} \in \mathbb{R}^{|\mathcal{E}| \times 16}$: Ánh xạ chỉ số của thực thể đầu $h$ và thực thể đích $t$ thành hai vector $\mathbf{e}_h, \mathbf{e}_t \in \mathbb{R}^{16}$.",
        bold_prefix="1. Bảng nhúng thực thể:"
    )
    enricher.add_bullet(
        r"Bảng nhúng quan hệ $E_{\mathcal{R}} \in \mathbb{R}^{|\mathcal{R}| \times 16}$: Ánh xạ chỉ số của vị từ quan hệ $r$ thành vector $\mathbf{e}_r \in \mathbb{R}^{16}$.",
        bold_prefix="2. Bảng nhúng quan hệ:"
    )
    enricher.add_bullet(
        r"Phép ghép nối vector (Concatenation): $x_{\mathrm{in}} = [\mathbf{e}_h; \mathbf{e}_r; \mathbf{e}_t] \in \mathbb{R}^{48}$.",
        bold_prefix="3. Phép ghép nối vector:"
    )

    headers_flow_kg = ["Tầng biến đổi", "Kích thước Tensor đầu ra", "Số tham số", "Phép toán xử lý logic đồ thị", "Ý nghĩa học máy chấm điểm tri thức"]
    rows_flow_kg = [
        ["Đầu vào Triple 48D", "(B, 48)", "0", "Ghép nối [eh; er; et]", "Vector 48 chiều đại diện cho bộ ba ứng viên (h, r, t)."],
        ["f1: Dense 64 ReLU", "(B, 64)", "3,136", "Chiếu mở rộng ReLU", "Mô hình hóa các tương tác chéo phi tuyến giữa thực thể và loại quan hệ."],
        ["f2: Dense 48 ReLU", "(B, 48)", "3,120", "Trích xuất liên kết sâu", "Học các quy luật bắc cầu, tam giác và đối xứng trên đồ thị."],
        ["f3: Dense 32 ReLU", "(B, 32)", "1,568", "Nén cổ chai Bottleneck", "Nén biểu diễn, loại bỏ nhiễu từ các liên kết ngẫu nhiên, chống quá khớp."],
        ["f4: Dense 16 ReLU", "(B, 16)", "528", "Tinh lọc đặc trưng logic", "Thu gọn không gian về 16 đặc trưng logic quyết định tính chân lý."],
        ["f5: Dense 8 ReLU", "(B, 8)", "136", "Tầng tiền quyết định", "Chuẩn bị 8 nhân tố đánh giá cuối cùng trước khi xuất điểm."],
        ["f6: Dense 1 Sigmoid", "(B, 1)", "9", "Kích hoạt xác suất Sigmoid", "Xuất điểm tin cậy Score ∈ [0, 1] cho bộ ba ứng viên."]
    ]
    enricher.add_table_data(headers_flow_kg, rows_flow_kg, caption="Bảng 5.5: Dòng chảy Tensor chi tiết qua 6 tầng của Mạng Deep KG Relational Scoring")

    enricher.add_p(
        r"Chi tiết giải tích 6 tầng biến đổi của Deep KG Scoring Network (tính toán số lượng tham số theo công thức $(d_{\mathrm{in}} + 1) \times d_{\mathrm{out}}$ khi có bias):",
        bold_prefix="Đặc tả giải tích và số lượng tham số từng tầng:"
    )
    enricher.add_bullet(
        r"Tầng $f_1$ (Input Projection): $h_1 = \mathrm{ReLU}(W_1 x + b_1)$, với $W_1 \in \mathbb{R}^{64 \times 48}, b_1 \in \mathbb{R}^{64}$. Số tham số: $(48 + 1) \times 64 = 3,136$ tham số.",
        bold_prefix="1. Tầng f1 (Input Projection):"
    )
    enricher.add_bullet(
        r"Tầng $f_2$ (Deep Hidden): $h_2 = \mathrm{ReLU}(W_2 h_1 + b_2)$, với $W_2 \in \mathbb{R}^{48 \times 64}, b_2 \in \mathbb{R}^{48}$. Số tham số: $(64 + 1) \times 48 = 3,120$ tham số.",
        bold_prefix="2. Tầng f2 (Deep Hidden):"
    )
    enricher.add_bullet(
        r"Tầng $f_3$ (Bottleneck): $h_3 = \mathrm{ReLU}(W_3 h_2 + b_3)$, với $W_3 \in \mathbb{R}^{32 \times 48}, b_3 \in \mathbb{R}^{32}$. Số tham số: $(48 + 1) \times 32 = 1,568$ tham số.",
        bold_prefix="3. Tầng f3 (Bottleneck):"
    )
    enricher.add_bullet(
        r"Tầng $f_4$ (Refinement): $h_4 = \mathrm{ReLU}(W_4 h_3 + b_4)$, với $W_4 \in \mathbb{R}^{16 \times 32}, b_4 \in \mathbb{R}^{16}$. Số tham số: $(32 + 1) \times 16 = 528$ tham số.",
        bold_prefix="4. Tầng f4 (Refinement):"
    )
    enricher.add_bullet(
        r"Tầng $f_5$ (Pre-decision): $h_5 = \mathrm{ReLU}(W_5 h_4 + b_5)$, với $W_5 \in \mathbb{R}^{8 \times 16}, b_5 \in \mathbb{R}^{8}$. Số tham số: $(16 + 1) \times 8 = 136$ tham số.",
        bold_prefix="5. Tầng f5 (Pre-decision):"
    )
    enricher.add_bullet(
        r"Tầng $f_6$ (Scoring Output): $\mathrm{Score} = \sigma(W_6 h_5 + b_6)$, với $W_6 \in \mathbb{R}^{1 \times 8}, b_6 \in \mathbb{R}^1$. Số tham số: $(8 + 1) \times 1 = 9$ tham số.",
        bold_prefix="6. Tầng f6 (Scoring Output):"
    )
    enricher.add_bullet(
        r"Tổng số tham số toàn mạng: $3,136 + 3,120 + 1,568 + 528 + 136 + 9 = 8,497$ tham số (hoàn toàn trùng khớp giữa công thức toán giải tích, Bảng 5.6 và minh chứng thực thi trên Jupyter Notebook).",
        bold_prefix="Khớp nối tham số toàn mạng:",
        is_highlighted=True
    )

    headers_kg = ["Tầng biến đổi (fi)", "Loại tầng (Layer Type)", "Chiều đầu vào", "Chiều đầu ra", "Hàm kích hoạt (σ)", "Kích thước W và b", "Số tham số"]
    rows_kg = [
        ["f1", "Dense (Projection)", "48 (eh+er+et)", "64", "ReLU", "W1: (64, 48), b1: (64,)", "3,136"],
        ["f2", "Dense (Deep Hidden)", "64", "48", "ReLU", "W2: (48, 64), b2: (48,)", "3,120"],
        ["f3", "Dense (Bottleneck)", "48", "32", "ReLU", "W3: (32, 48), b3: (32,)", "1,568"],
        ["f4", "Dense (Refinement)", "32", "16", "ReLU", "W4: (16, 32), b4: (16,)", "528"],
        ["f5", "Dense (Pre-decision)", "16", "8", "ReLU", "W5: (8, 16), b5: (8,)", "136"],
        ["f6", "Dense (Scoring)", "8", "1 (Score)", "Sigmoid", "W6: (1, 8), b6: (1,)", "9"],
        ["TỔNG CỘNG", "6 TẦNG BIẾN ĐỔI SÂU", "48", "1", "-", "-", "8,497 THAM SỐ"]
    ]
    enricher.add_table_data(headers_kg, rows_kg, caption="Bảng 5.6: Đặc tả toán học và tham số kiến trúc Deep KG Scoring Network 6 Tầng")

    enricher.add_h3("5.6.2. Cài đặt và Minh họa Cấu trúc Kiến trúc Deep KG Scoring trên Jupyter Notebook")
    enricher.add_p(
        "Mã nguồn cài đặt mạng nơ-ron Deep KG Scoring 6 Tầng, kiểm tra cấu trúc tensor qua `model.summary()` "
        "và mô phỏng dòng chảy tensor forward pass đối với các vector nhúng 48 chiều được thực thi trên môi trường Jupyter Notebook "
        "(`Chuong5_KnowledgeGraph_RAG_Neo4j.ipynb`) như thể hiện trong Hình 5.2. "
        "Mô hình được xây dựng như một đề xuất kiến trúc minh họa (Architectural Prototype) nhằm mô hình hóa bài toán chấm điểm quan hệ tri thức. "
        "Trong phạm vi thực nghiệm hiện tại của đề tài, việc kiểm chứng tính đúng đắn của dữ kiện trong hệ thống GraphRAG "
        "được thực thi trực tiếp thông qua truy vấn Cypher và so khớp thực thể trên cơ sở dữ liệu Neo4j Aura Cloud; "
        "mô hình Deep KG Scoring chưa thực hiện huấn luyện hội tụ quy mô lớn trên tập dữ liệu bộ ba âm bản (negative sampling).",
        bold_prefix="Mã nguồn và minh họa cấu trúc trên Jupyter Notebook:"
    )
    enricher.add_image_figure(
        "hinh_5_2_notebook_deep_kg_scorer.png",
        "Hình 5.2: Cài đặt và minh họa kiến trúc Mạng nơ-ron chấm điểm Deep KG Scoring 6 Tầng qua hàm model.summary() trên Jupyter Notebook (Chuong5_KnowledgeGraph_RAG_Neo4j.ipynb)"
    )

    # 5.7 DEPLOY
    enricher.add_h2("5.7. Triển khai Hệ thống và Đánh giá Thực tế")
    enricher.add_p(
        "Hệ thống GraphRAG đa miền được đóng gói hoàn chỉnh dưới dạng ứng dụng tương tác Web Streamlit (`deploy/app.py`). "
        "Hệ thống kết nối trực tiếp tới Cơ sở dữ liệu Neo4j Aura Cloud qua giao thức bảo mật `neo4j+s://`. "
        "Trong các phép đo thực nghiệm cục bộ, độ trễ truy vấn trung bình ghi nhận đạt khoảng 84.5 ms (bao gồm thời gian truy vấn "
        "đồ thị Cypher và tính toán điểm hợp nhất RRF). Về mặt kiến trúc, thiết kế phi trạng thái (Stateless Service) của ứng dụng "
        "tạo điều kiện thuận lợi để mở rộng quy mô khi triển khai trên cụm máy chủ hoặc nền tảng đám mây; tuy nhiên, năng lực phục vụ "
        "tải đồng thời lớn trong môi trường sản xuất thực tế cần được kiểm chứng thêm thông qua các bài kiểm tra chịu tải phân tán chuyên sâu (Load Testing).",
        bold_prefix="Đánh giá triển khai thực tế:"
    )
    enricher.add_image_figure(
        "deploy_tab4_ch5_kgrag.png",
        "Hình 5.3: Giao diện ứng dụng Web Streamlit Trợ lý tư vấn thông minh GraphRAG đa miền kết nối trực tiếp cơ sở dữ liệu đồ thị Neo4j Aura Cloud"
    )

    # 5.8 KẾT LUẬN CHƯƠNG 5
    enricher.add_h2("5.8. Nhận xét và kết luận chương")
    enricher.add_p(
        "Chương 5 đã nghiên cứu toàn diện cơ sở lý thuyết và phương pháp triển khai của Đồ thị Tri thức (Knowledge Graph) "
        "và Mô hình Sinh Tăng cường Truy xuất (RAG / GraphRAG). Các đóng góp khoa học chính của chương bao gồm: "
        "(1) Hệ thống hóa cơ sở đại số đồ thị (ma trận kề, Laplacian, PageRank, TransE) và lý thuyết RAG (BM25, Cosine Similarity, RRF); "
        "(2) Xây dựng bản thể học và đồ thị tri thức thực tế trên Neo4j Aura Cloud cho hai miền Y tế (Đái tháo đường ADA 2024) và Tài chính (VN30, Vàng SJC, FED, Nghị định 24); "
        "(3) Thiết kế và đặc tả giải tích Mạng nơ-ron chấm điểm quan hệ sâu Deep KG Scoring 6 tầng gồm đúng 8,497 tham số; "
        "(4) Thực hiện benchmark thực nghiệm định lượng trên 20 kịch bản, cho thấy tiềm năng vượt trội của GraphRAG về độ bao phủ thực thể (Recall đạt 75.1% so với 14.8% của Naive RAG) và độ trung thực thông tin (Faithfulness đạt 93.8% so với 77.2%) trên tập kịch bản khảo sát; "
        "và (5) Đóng gói ứng dụng Streamlit hoàn chỉnh, tạo tiền đề cho việc phát triển các hệ thống AI thông minh và đáng tin cậy."
    )
