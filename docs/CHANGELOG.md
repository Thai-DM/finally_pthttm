# NHẬT KÝ CHỈNH SỬA CHI TIẾT (CHANGELOG)

**Dự án:** Hoàn thiện và Chuẩn hóa Báo cáo Tiểu luận Học phần *Phát triển Hệ thống Thông minh*  
**Từ phiên bản:** `tieuluan_v3_PTHTTT_Nhom02_BaoCao.docx` (92 trang, bản thảo sơ bộ)  
**Đến phiên bản:** `tieuluan_v4_PTHTTT_Nhom02_FINAL.docx` & `tieuluan_v4_PTHTTT_Nhom02_FINAL.pdf` (104 trang, bản nghiệm thu chính thức)  
**Tác giả thực hiện:** Dương Minh Thái (B23DCCN742) — Lớp 06, Nhóm 02  
**Giảng viên hướng dẫn:** PGS.TS Trần Đình Quế  
**Ngày cập nhật:** 22/10/2026  

---

## 1. ACADEMIC CONTENT (NỘI DUNG HỌC THUẬT)

- **Viết lại toàn diện Phần Mở đầu (P30–P58):**
  - Đồng bộ hóa phạm vi nghiên cứu từ 4 chương (trong bản thảo cũ) thành 5 chương nghiên cứu hoàn chỉnh, bao quát trọn vẹn cả kiến trúc Đồ thị Tri thức (Knowledge Graph) và Mô hình Sinh Tăng cường Truy xuất (RAG / GraphRAG).
  - Cập nhật 3 nhóm mục tiêu nghiên cứu (Lý thuyết, Thực nghiệm đối sánh, Triển khai ứng dụng) bao gồm cả các thuật toán đồ thị (LPG, Laplacian, PageRank, TransE), RAG đa kênh (BM25, Cosine, RRF) và mạng nơ-ron chấm điểm sâu.
  - Xóa bỏ hoàn toàn tuyên bố cũ về việc "báo cáo có cấu trúc 7 chương" và "Chương 5, 6, 7 là hướng phát triển tiếp theo".
- **Bổ sung mới phần "KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN" (Trang 100–102):**
  - Thêm 3 trang nội dung học thuật chuyên sâu đúc kết toàn bộ công trình nghiên cứu sau Chương 5 và trước Tài liệu tham khảo.
  - Phân tích và so sánh ý nghĩa kiến trúc giữa 4 lớp mô hình: MLP (dữ liệu bảng, không gian đặc trưng phẳng), CNN (dữ liệu không gian 2D/3D, tính bất biến tịnh tiến và trường tiếp nhận cục bộ), RNN/LSTM (dữ liệu chuỗi tuần tự, kiểm soát cổng bộ nhớ dài hạn), và GraphRAG (kết hợp AI biểu tượng và AI kết nối, suy luận nhân quả đa chặng).
  - Nêu rõ 4 hạn chế nghiên cứu khách quan: Giới hạn tài nguyên tính toán cục bộ, CNN Scratch chưa cập nhật gradient bộ lọc tích chập, quy mô tập test GraphRAG hữu hạn (20 kịch bản), và chưa kiểm thử chịu tải phân tán.
  - Đề xuất 4 hướng phát triển khả thi: Hoàn thiện lan truyền ngược tích chập end-to-end, tích hợp Graph Neural Networks (GNN), mở rộng sang Hệ sinh thái Đa tác tử (Multi-Agent Systems), và triển khai cụm đám mây Kubernetes.
- **Hiệu đính nhận định y khoa và tài chính trong Chương 5:**
  - Sửa tuyên bố "triệt tiêu 100% rủi ro y tế" thành mô tả cơ chế can thiệp của ràng buộc an toàn lâm sàng cứng (`Metformin -[:CHONG_CHI_DINH_KHI]-> eGFR < 30`) trong truy vấn Cypher; khẳng định rõ hệ thống là nguyên mẫu hỗ trợ ra quyết định lâm sàng (CDSS prototype), không thay thế bác sĩ.
  - Sửa tuyên bố tương quan thành nguyên lý kinh tế: Hệ số Pearson $r = -0.74$ giữa lãi suất FED và vàng thể hiện tương quan thống kê lịch sử, không suy diễn thành quan hệ nhân quả tất định đơn yếu tố.
  - Bổ sung bối cảnh pháp lý chuẩn mực của Nghị định 24/2012/NĐ-CP của Chính phủ về quản lý hoạt động kinh doanh vàng miếng.
- **Loại bỏ toàn bộ các dấu vết yêu cầu nội bộ:**
  - Xóa sạch các cụm từ: `tieuluan_03`, `tieuluan_v3`, `theo yêu cầu của tieuluan`, `yêu cầu nâng cấp`.
  - Thay thế các từ ngữ chủ quan: `ĐÚNG 6 TẦNG`, `ĐÚNG 8 TẦNG`, `triệt tiêu hoàn toàn`, `xuất sắc tuyệt đối` bằng văn phong nghiên cứu khoa học trung lập, chuẩn mực.

---

## 2. MATHEMATICS & ARCHITECTURE (TOÁN HỌC VÀ KIẾN TRÚC MÔ HÌNH)

- **Chuẩn hóa công thức Native Word OMML:**
  - Chuyển đổi toàn bộ 230 công thức toán học từ LaTeX sang Native Word OMML (`m:oMath`) qua bộ chuyển đổi chuẩn Microsoft Office MML2OMML.XSL.
  - Xử lý triệt để lỗi ô vuông chấm chấm `[::]` của toán tử tổng tích phân (`m:nary`).
  - Định dạng toàn bộ công thức khối trong bảng $1 \times 2$ ẩn viền: biểu thức toán học căn giữa, số thứ tự công thức (đánh số theo chương: 1.1, 2.14, 3.10, 4.9, 5.1 đến 5.8) căn sát lề phải.
- **Mô hình hóa Hợp các hàm (Composition of Functions) cho các mạng sâu:**
  - Chương 2: $F_{\mathrm{MLP}}(x) = (f_6 \circ f_5 \circ f_4 \circ f_3 \circ f_2 \circ f_1)(x)$ trên không gian đặc trưng sinh thiết 30 chiều.
  - Chương 3: $F_{\mathrm{CNN}}(x) = (f_8 \circ f_7 \circ \dots \circ f_1)(x)$ trên ma trận ảnh $28 \times 28 \times 1$.
  - Chương 4: $F_{\mathrm{LSTM}}(x) = (f_6 \circ f_5 \circ \dots \circ f_1)(x)$ trên chuỗi từ vựng tin nhắn độ dài $T=50$.
  - Chương 5: $F_{\mathrm{KG\_Score}}(h, r, t) = (f_6 \circ \dots \circ f_1)([\mathbf{e}_h; \mathbf{e}_r; \mathbf{e}_t])$ trên vector ghép nối bộ ba 48 chiều.
- **Hiệu đính số lượng tham số Deep KG Relational Scoring Network (Mục 5.6 & Bảng 5.6):**
  - Bản thảo cũ tính thiếu bias, ghi 8,369 tham số.
  - Bản Final chuẩn hóa chính xác: **Tổng số tham số có thể huấn luyện là 8,497 tham số**:
    + $f_1$ (Dense 64 ReLU): $(48 + 1) \times 64 = 3,136$ params.
    + $f_2$ (Dense 48 ReLU): $(64 + 1) \times 48 = 3,120$ params.
    + $f_3$ (Dense 32 ReLU): $(48 + 1) \times 32 = 1,568$ params.
    + $f_4$ (Dense 16 ReLU): $(32 + 1) \times 16 = 528$ params.
    + $f_5$ (Dense 8 ReLU): $(16 + 1) \times 8 = 136$ params.
    + $f_6$ (Dense 1 Sigmoid): $(8 + 1) \times 1 = 9$ params.
    + Tổng cộng: $3,136 + 3,120 + 1,568 + 528 + 136 + 9 = 8,497$ parameters.
- **Hệ thống hóa toán học đồ thị và RAG trong Chương 5:**
  - Ma trận kề $A$, ma trận bậc $D$, ma trận Laplacian $L = D - A$, và Laplacian chuẩn hóa đối xứng $L_{\mathrm{sym}} = I - D^{-1/2} A D^{-1/2}$.
  - Toán tử PageRank và Personalized PageRank (PPR) với hệ số suy giảm $\alpha = 0.85$.
  - Hàm khoảng cách TransE và hàm mất mát Margin Ranking Loss với lề biên $\gamma$.
  - Thuật toán Reciprocal Rank Fusion (RRF) kết hợp 3 kênh tìm kiếm với hằng số chuẩn hóa Cormack $k = 60$.

---

## 3. EXPERIMENTS & DATA PIPELINES (THỰC NGHIỆM VÀ ĐƯỜNG ỐNG DỮ LIỆU)

- **Thay thế Bảng 5.4 GraphRAG bằng số liệu đo đạc thực nghiệm thật (Zero Fabrication):**
  - Loại bỏ hoàn toàn tuyên bố giả "Ảo giác 0.0% - Triệt tiêu hoàn toàn" và các tỷ lệ không có căn cứ.
  - Cập nhật số liệu đo đạc thực tế từ `benchmark_results_kgrag.json` trên 20 kịch bản chuyên ngành:
    + **Naive Vector RAG:** Precision 20.0%, Recall 14.8%, Hit Rate 40.0%, Faithfulness 77.2%, Latency 0.22 ms.
    + **KG-Only RAG (Neo4j):** Precision 46.1%, Recall 68.3%, Hit Rate 75.0%, Faithfulness 91.5%, Latency 77.60 ms.
    + **Hybrid GraphRAG (RRF):** Precision 46.1%, Recall 75.1%, Hit Rate 75.0%, Faithfulness 93.8%, Latency 85.92 ms.
- **Công khai minh bạch thuật toán CNN Scratch (Mục 3.11 & 3.15):**
  - Ghi chú rõ ràng trong báo cáo: Mã nguồn CNN Scratch bằng NumPy sử dụng các bộ lọc tích chập cố định/ngẫu nhiên và chỉ huấn luyện tầng Dense phân loại.
  - Giải thích nguyên nhân kết quả Accuracy đạt 66.67% (trên 500 mẫu MNIST) là do giới hạn của mô hình prototype sư phạm, không phải lỗi của thuật toán.
- **Công khai kết quả Persistence Baseline trong Jena Climate (Mục 4.14):**
  - Ghi nhận trung thực Persistence Baseline đạt sai số thấp nhất (MSE = 0.0164, MAE = 0.0962), tốt hơn cả Keras LSTM (0.0331) và PyTorch LSTM (0.0189).
  - Luận giải khoa học dựa trên quán tính nhiệt vật lý của khí quyển trong bài toán dự báo 1 bước thời gian ngắn ($t+1$).
- **Bổ sung các tiểu mục giải thích dữ liệu chuyên sâu:**
  - Mục 2.7.1: Bản chất y sinh của 30 đặc trưng FNA Breast Cancer, phân bố nhãn 357 Lành tính / 212 Ác tính, chi phí sai lầm False Negative, chuẩn hóa Z-score trên tập Train chống rò rỉ dữ liệu; đặc tính hóa lý 11 thuộc tính Wine Quality Red.
  - Mục 3.10.1: Bản chất tensor ảnh 2D, đối sánh kỹ thuật giữa MNIST và Fashion-MNIST, chuẩn hóa Min-Max $[0, 1]$ và mở rộng chiều kênh $(N, 28, 28, 1)$.
  - Mục 4.9.1: Đường ống xử lý ngôn ngữ tự nhiên 5 bước của SMS Spam (5,572 tin nhắn, $V=1000$, cắt/đệm cố định $T=50$); đường ống tái mẫu theo giờ và cửa sổ trượt $W=24$ của 14 đại lượng khí tượng Jena Climate.

---

## 4. CODE & OUTPUT EVIDENCE (MÃ NGUỒN VÀ BẰNG CHỨNG THỰC NGHIỆM)

- **Tích hợp 4 ảnh chụp Jupyter Notebook authentic:**
  - Thay thế toàn bộ các khung mã nguồn text và hộp console output giả lập bằng ảnh chụp màn hình tương tác thực tế từ môi trường Jupyter Notebook:
    1. `Hình 2.4`: Ảnh chụp thực thi mô hình Deep MLP 6 tầng trên `Chuong2_Machine_Learning.ipynb`.
    2. `Hình 3.4`: Ảnh chụp thực thi mô hình Deep CNN 8 tầng trên `Chuong3_CNN.ipynb`.
    3. `Hình 4.3`: Ảnh chụp thực thi mô hình Deep LSTM 6 tầng trên `Chuong4_RNN.ipynb`.
    4. `Hình 5.2`: Ảnh chụp thực thi mô hình Deep KG Scoring Network trên `Chuong5_KnowledgeGraph_RAG_Neo4j.ipynb`.
- **Làm rõ bản chất thực thi Notebook trong Chương 5:**
  - Nêu rõ: Notebook `Chuong5_KnowledgeGraph_RAG_Neo4j.ipynb` thể hiện quá trình khởi tạo kiến trúc mạng sâu, kiểm tra lan truyền xuôi và cơ chế chấm điểm xác suất với ngưỡng $\tau = 0.70$ trên các bộ ba ứng viên, phân biệt rõ giữa định nghĩa kiến trúc mô phỏng với quá trình huấn luyện hội tụ quy mô lớn.

---

## 5. FIGURES & TABLES (HÌNH ẢNH VÀ BẢNG BIỂU)

- **Chuẩn hóa hệ thống đánh số và Caption:**
  - Toàn bộ hình ảnh và bảng biểu được đánh số thứ tự chuẩn mực theo cấu trúc chương (`Hình X.Y`, `Bảng X.Y`).
  - Thiết lập thuộc tính `keep_with_next = True` cho các dòng Caption, đảm bảo tiêu đề bảng/hình không bao giờ bị tách rời khỏi nội dung tương ứng.
- **Bổ sung và chuẩn hóa các bảng mới:**
  - `Bảng 2.4`: Đặc tả toán học và tham số kiến trúc Deep MLP 6 Tầng (7,345 params).
  - `Bảng 2.5`: Cấu trúc 30 thuộc tính số thực trích xuất từ ảnh sinh thiết FNA Breast Cancer.
  - `Bảng 2.6`: Dòng chảy Tensor chi tiết qua từng tầng của Deep MLP 6 Tầng.
  - `Bảng 3.3`: Đặc tả toán học và tham số kiến trúc Deep CNN 8 Tầng (214,538 params).
  - `Bảng 3.4`: Bảng đối sánh chuyên sâu đặc tính kỹ thuật giữa MNIST và Fashion-MNIST.
  - `Bảng 3.5`: Dòng chảy Tensor chi tiết qua 8 tầng của Deep CNN.
  - `Bảng 4.3`: Đặc tả toán học và tham số kiến trúc Deep LSTM 6 Tầng (43,937 params).
  - `Bảng 4.4`: Đặc tả 14 đại lượng vật lý khí tượng trong bộ dữ liệu Jena Climate.
  - `Bảng 4.5`: Dòng chảy Tensor tuần tự chi tiết qua 6 tầng của Deep LSTM.
  - `Bảng 5.1`: Các mốc lịch sử phát triển quan trọng của Knowledge Graph và RAG.
  - `Bảng 5.2`: Đặc tả Bản thể học (Ontology Schema) Đồ thị Y tế Bệnh Đái tháo đường.
  - `Bảng 5.3`: Đặc tả Bản thể học (Ontology Schema) Cổ phiếu VN30 và Thị trường Vàng vĩ mô.
  - `Bảng 5.4`: Kết quả đo đạc thực nghiệm định lượng đối sánh Naive RAG, KG-Only và Hybrid GraphRAG (20 kịch bản).
  - `Bảng 5.5`: Dòng chảy Tensor chi tiết qua 6 tầng của Deep KG Scoring Network.
  - `Bảng 5.6`: Đặc tả toán học và tham số kiến trúc Deep KG Scoring Network 6 Tầng (8,497 params).

---

## 6. REFERENCES (TÀI LIỆU THAM KHẢO)

- **Chuẩn hóa danh mục 20 tài liệu tham khảo theo định dạng IEEE:**
  - Đặt phần `TÀI LIỆU THAM KHẢO` ở cuối tài liệu (Trang 103–104), ngay sau phần Kết luận chung, xóa bỏ vị trí cũ bị đặt sai giữa Chương 4 và Chương 5.
  - Định dạng thụt lề treo (Hanging Indent) chuẩn xác: Thụt lề trái 18pt, dòng đầu tiên -18pt.
  - Bổ sung đầy đủ tên tác giả, tên bài báo/sách, hội nghị/tạp chí, tập san, số trang, tháng và năm xuất bản cho toàn bộ 20 nguồn:
    + [1] Russell & Norvig (AI 4th ed., 2020)
    + [2] Goodfellow et al. (Deep Learning, 2016)
    + [3] Bishop (PRML, 2006)
    + [4] LeCun et al. (Gradient-based learning, 1998)
    + [5] Hochreiter & Schmidhuber (LSTM, 1997)
    + [6] Krizhevsky et al. (AlexNet NeurIPS 2012)
    + [7] Vaswani et al. (Transformer NeurIPS 2017)
    + [8] Rumelhart et al. (Backpropagation Nature 1986)
    + [9] Wolberg et al. (Breast Cancer UCI 1995)
    + [10] Cortez et al. (Wine Quality 2009)
    + [11] Xiao et al. (Fashion-MNIST 2017)
    + [12] Almeida et al. (SMS Spam DocEng 2011)
    + [13] Cho et al. (GRU EMNLP 2014)
    + [14] He et al. (ResNet CVPR 2016)
    + [15] American Diabetes Association (ADA Standards of Care 2024)
    + [16] Bộ Y tế Việt Nam (Hướng dẫn chẩn đoán ĐTĐ Type 2, Quyết định 5481/QĐ-BYT 2020)
    + [17] Chính phủ Việt Nam (Nghị định 24/2012/NĐ-CP về kinh doanh vàng)
    + [18] Bordes et al. (TransE NeurIPS 2013)
    + [19] Lewis et al. (RAG NeurIPS 2020)
    + [20] Edge et al. (GraphRAG Microsoft Research 2024)

---

## 7. WORD FORMATTING & PAGINATION (ĐỊNH DẠNG WORD VÀ PHÂN TRANG)

- **Bảo toàn nguyên vẹn 100% trang bìa và Bảng thông tin sinh viên (Table 0):**
  - Tên sinh viên: Dương Minh Thái
  - Mã sinh viên: B23DCCN742
  - Lớp: 06 | Nhóm: 02
  - Giảng viên hướng dẫn: PGS.TS Trần Đình Quế
  - Khung viền hoa văn trang bìa, logo học viện và các thông tin định danh được giữ nguyên vẹn tuyệt đối.
- **Xử lý triệt để lỗi phân trang trang 7–8 trong bản thảo cũ:**
  - Thêm thuộc tính `page_break_before = True` cho `DANH MỤC HÌNH VẼ` $\to$ bắt đầu độc lập tại trang 7.
  - Thêm thuộc tính `page_break_before = True` cho `DANH MỤC TỪ VIẾT TẮT` $\to$ bắt đầu độc lập tại trang 8.
  - Căn chỉnh lề ô compact và font chữ 9.5pt $\to$ toàn bộ 20 hàng của Bảng từ viết tắt nằm trọn vẹn, vuông vắn trên trang 8.
  - Thêm `page_break_before = True` cho `MỞ ĐẦU` $\to$ bắt đầu ngay đầu trang 9.
  - Không còn hiện tượng bảng bị vỡ đôi hay hàng bảng bị đẩy lẻ loi sang trang trống.
- **Chuẩn hóa thuộc tính chống vỡ hàng cho toàn bộ 92 bảng biểu:**
  - Áp dụng thuộc tính XML `w:cantSplit` cho 100% các hàng của mọi bảng trong tài liệu, ngăn chặn Word tự ý chia cắt một hàng văn bản qua hai trang.
  - Áp dụng thuộc tính XML `w:tblHeader` cho hàng tiêu đề của mọi bảng, đảm bảo nếu bảng kéo dài nhiều trang thì tiêu đề luôn được tự động lặp lại ở đầu trang tiếp theo.
- **Cập nhật Mục lục tự động qua Microsoft Word COM Engine:**
  - Chuyển toàn bộ tiêu đề trong Chương 5 và Kết luận chung sang chuẩn Word Native: `Heading 1`, `Heading 2`, `Heading 3`.
  - Sử dụng giao thức COM tự động hóa Word để cập nhật lại toàn bộ trường `doc.Fields.Update()` và `doc.TablesOfContents(1).Update()`.
  - Kết quả: Khối Mục lục `<w:sdt>` hiển thị đầy đủ cấu trúc 5 chương, có dấu chấm dẫn và số trang khớp 100% với file PDF xuất bản.
- **Xuất bản đồng thời 2 định dạng:**
  - File Word hoàn chỉnh: `tieuluan_v4_PTHTTT_Nhom02_FINAL.docx` (1,758,729 bytes).
  - File PDF chất lượng cao: `tieuluan_v4_PTHTTT_Nhom02_FINAL.pdf` (2,418,086 bytes, 104 trang).
