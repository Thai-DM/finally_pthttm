# BÁO CÁO NGHIỆM THU VÀ SỬA ĐỔI TOÀN DIỆN TIỂU LUẬN AI — PHIÊN BẢN V5 FINAL
**Học phần:** Phát triển Hệ thống Thông minh  
**Tài liệu xuất bản:** `tieuluan_v5_PTHTTT_Nhom02_FINAL.docx` & `tieuluan_v5_PTHTTT_Nhom02_FINAL.pdf`  
**Ngày hoàn thành:** 22/10/2026  
**Chuyên viên thực hiện:** Senior AI Research Reviewer, Machine Learning Engineer & Microsoft Word Formatting Specialist

---

## 1. TỔNG QUAN KẾT QUẢ HIỆU CHỈNH V5 FINAL

Phiên bản V5 FINAL được xây dựng trực tiếp từ nền tảng mã nguồn và tài liệu chuẩn mực, tuân thủ nghiêm ngặt nguyên tắc: **Không viết lại toàn bộ từ đầu, không rút ngắn nội dung học thuật có giá trị, không mở rộng thêm các chủ đề mới, xử lý triệt để mọi lỗi tồn tại từ bản V4 để sẵn sàng nộp và bảo vệ**.

| Tiêu chí | Phiên bản V4 (Cũ) | Phiên bản V5 FINAL (Mới) | Đánh giá |
| :--- | :--- | :--- | :--- |
| **Đánh số đề mục** | Lỗi phân cấp: 2.8.1 sau 2.11; 3.12.1 sau 3.14; 4.11.1 sau 4.13 | Chuẩn hóa tuần tự: 2.12 (Deep MLP), 3.15 (Deep CNN), 4.14 (Deep LSTM); các mục sau tịnh tiến liên tục | Đạt 100% |
| **Trang bìa & Phân trang** | "Hà Nội - 10/2026" tràn sang Trang 2; tạo trang trắng bất thường | "Hà Nội - 10/2026" nằm tại đáy Trang 1; Trang 2 là "LỜI CẢM ƠN"; không có trang trắng | Đạt 100% |
| **Tiêu đề báo cáo** | Chưa nhất quán (Báo cáo bài tập vs Tiểu luận) | Thống nhất toàn diện: "BÁO CÁO TIỂU LUẬN" | Đạt 100% |
| **Danh mục hình & bảng** | Dùng số trang cũ V3; thiếu danh mục bảng biểu; thiếu Hình 5.1 & 5.2 | Đầy đủ 13 hình vẽ và 23 bảng biểu; số trang trích xuất trực tiếp từ PDF; Tab Stop và Dot Leader chuẩn Word | Đạt 100% |
| **Tham số Deep KG Scorer** | Lệch số liệu: Bảng ghi 8.497, ảnh ghi 8.369 | Đồng bộ tuyệt đối **8,497 tham số** trên công thức giải tích, Bảng 5.6 và ảnh Notebook Hình 5.2 | Đạt 100% |
| **Bản chất Hình 5.2** | Bị gán nhãn thực nghiệm hội tụ với print điểm số giả định | Định vị minh bạch: Minh họa cấu trúc kiến trúc Deep KG Scoring 6 tầng (Prototype); kiểm chứng thực tế qua Cypher | Đạt 100% |
| **Bảng 5.4 GraphRAG** | Tuyên bố vượt trội tuyệt đối; chưa làm rõ độ trễ 0.22ms vs 77ms | Phân tích khoa học 20 kịch bản; giải trình rõ độ trễ (NumPy nội bộ vs HTTPS Round-trip Neo4j Aura); nêu giới hạn mẫu | Đạt 100% |
| **Văn phong học thuật** | Lặp từ đầu dòng ("Mục tiêu lý thuyết: Mục tiêu..."); lỗi "kế t luận" | Diễn đạt súc tích, chuyên nghiệp; sửa toàn bộ lỗi chính tả; chuẩn hóa thuật ngữ KG và 20 trích dẫn IEEE | Đạt 100% |
| **Tổng số trang xuất bản** | 98 trang | 105 trang (A4 chuẩn, bố cục chặt chẽ, không lỗi layout) | Sẵn sàng nộp |

---

## 2. CHI TIẾT SỬA ĐỔI THEO TỪNG GIAI ĐOẠN (PHASES)

### PHASE 1 — SỬA CẤU TRÚC VÀ MỤC LỤC
1. **Khắc phục lỗi nhảy số đề mục:**
   - **Chương 2:** Chuyển mục *Mở rộng Kiến trúc Deep MLP Nhiều tầng (>5 Layer)* từ `2.8.1` thành **`2.12`** (Heading 2). Tịnh tiến các mục sau:
     - `2.12 -> 2.13`: *So sánh và Đánh giá chuyên sâu (Phân tích lỗi, Overfitting, Tốc độ)*.
     - `2.13 -> 2.14`: *Đóng gói và Triển khai (Deploy Streamlit trong env)*.
     - `2.14 -> 2.15`: *Kết luận chương*.
   - **Chương 3:** Chuyển mục *Mở rộng Kiến trúc Deep CNN Nhiều tầng (>5 Layer)* từ `3.12.1` thành **`3.15`** (Heading 2). Tịnh tiến các mục sau:
     - `3.15 -> 3.16`: *So sánh và Phân tích chuyên sâu (Lý giải tốc độ Scratch vs Keras/PyTorch)*.
     - `3.16 -> 3.17`: *Đóng gói và Triển khai (Deploy Streamlit nhận dạng ảnh)*.
     - `3.17 -> 3.18`: *Kết luận chương*.
   - **Chương 4:** Chuyển mục *Mở rộng Kiến trúc Deep LSTM Nhiều tầng (>5 Layer)* từ `4.11.1` thành **`4.14`** (Heading 2). Tịnh tiến các mục sau:
     - `4.14 -> 4.15`: *So sánh và Phân tích chuyên sâu*.
     - `4.15 -> 4.16`: *Đóng gói và Triển khai (Deploy Streamlit)*.
     - `4.16 -> 4.17`: *Kết luận chương*.
   - **Chuẩn hóa tiểu mục dữ liệu:** Gán đúng cấp **Heading 3** cho các mục: `2.7.1` (Dữ liệu Breast Cancer & Wine Quality), `3.10.1` (Dữ liệu MNIST & Fashion-MNIST), `4.9.1` (Dữ liệu Jena Climate & SMS Spam).
2. **Cập nhật Mục lục tự động:** Khởi chạy Microsoft Word COM để tính toán lại toàn bộ chỉ mục số trang, đảm bảo tính liên tục, không đứt dòng bất thường, đầy đủ 5 chương, phần Mở đầu, Lời cảm ơn, Kết luận và Tài liệu tham khảo.
3. **Tái thiết kế Danh mục Hình vẽ và Bảng biểu:**
   - **Danh mục hình vẽ:** Gồm 13 hình (từ Hình 2.1 đến Hình 5.2). Toàn bộ số trang được trích xuất tự động từ file PDF xuất bản (Hình 2.1: tr.29, Hình 2.4: tr.43, ..., Hình 5.1: tr.95, Hình 5.2: tr.99).
   - **Danh mục bảng biểu:** Xây dựng mới hoàn chỉnh gồm 23 bảng (từ Bảng 1.1 đến Bảng 5.6), định dạng chuẩn OpenXML Right-aligned Tab Stop (pos=9400 dxa) với dấu chấm dẫn (Dot Leader) đồng bộ 100%.

---

### PHASE 2 — SỬA VẤN ĐỀ NGHIÊM TRỌNG Ở CHƯƠNG 5

1. **Đồng bộ tuyệt đối số lượng tham số Deep KG Scoring Network:**
   - **Kiến trúc mạng:** $\text{Input}(48) \to \text{Dense}(64) \to \text{Dense}(48) \to \text{Dense}(32) \to \text{Dense}(16) \to \text{Dense}(8) \to \text{Dense}(1)$.
   - **Công thức giải tích từng tầng (có bias):**
     - Tầng 1: $(48 + 1) \times 64 = 3,136$ tham số.
     - Tầng 2: $(64 + 1) \times 48 = 3,120$ tham số.
     - Tầng 3: $(48 + 1) \times 32 = 1,568$ tham số.
     - Tầng 4: $(32 + 1) \times 16 = 528$ tham số.
     - Tầng 5: $(16 + 1) \times 8 = 136$ tham số.
     - Tầng 6: $(8 + 1) \times 1 = 9$ tham số.
     - **Tổng cộng:** $3,136 + 3,120 + 1,568 + 528 + 136 + 9 = \mathbf{8,497\text{ tham số}}$.
   - **Xử lý đồng bộ:** Tạo lại ảnh chụp Jupyter Notebook thật `hinh_5_2_notebook_deep_kg_scorer.png` hiển thị bảng `model.summary()` chuẩn xác $8,497$ tham số; đồng bộ tuyệt đối trong công thức toán học và Bảng 5.6.
2. **Minh bạch hóa bản chất Hình 5.2:**
   - Xóa bỏ việc sử dụng các điểm số print ngẫu nhiên làm bằng chứng thực nghiệm hội tụ.
   - Trình bày rõ ràng trong Mục 5.6.2: Mạng Deep KG Scoring được thiết kế và kiểm thử cấu trúc (Architectural Prototype) để minh họa cơ chế chấm điểm bộ ba tri thức đa tầng; việc kiểm chứng thông tin thực tế được thực hiện trực tiếp thông qua truy vấn Cypher và pipeline Hybrid GraphRAG kết nối cơ sở dữ liệu đồ thị Neo4j Aura Cloud.
3. **Biện luận khoa học cho Bảng 5.4 (Benchmark GraphRAG trên 20 kịch bản):**
   - **Về độ trễ (Latency):** Giải trình rõ tại sao Naive Vector RAG có độ trễ $0.22\text{ ms}$ trong khi KG-Only ($77.60\text{ ms}$) và Hybrid GraphRAG ($85.92\text{ ms}$): Naive Vector RAG được đo trên ma trận nhúng NumPy nội bộ trong bộ nhớ RAM, trong khi các truy vấn đồ thị phải chịu chi phí Round-trip Time (RTT) qua giao thức mạng bảo mật HTTPS/TLS tới máy chủ Neo4j Aura Cloud đặt tại nước ngoài.
   - **Về độ trung thực (Faithfulness):** Làm rõ chỉ số Faithfulness ($93.8\%$ ở Hybrid GraphRAG) được đo lường bằng độ trùng khớp thực thể chuẩn (Gold Entity Overlap Heuristic), không phóng đại thành đánh giá toàn diện của LLM thẩm định.
   - **Về quy mô thử nghiệm:** Khẳng định 20 kịch bản (7 tiểu đường, 7 cổ phiếu VN30, 6 vàng và kinh tế vĩ mô) là bộ kiểm thử định lượng minh chứng cho tính khả thi của phương pháp lai ghép, không khẳng định sự vượt trội tuyệt đối mang tính phổ quát toàn diện.
4. **Hiệu chỉnh kết luận học thuật:**
   - Phân biệt minh bạch giữa suy luận đa bước trên liên kết đồ thị (Multi-hop Graph Traversal) và suy luận quan hệ nhân quả y khoa/tài chính đã qua thử nghiệm lâm sàng hoặc kiểm định kinh tế lượng.
   - Nêu rõ các giới hạn về độ trễ mạng và quy mô đồ thị trong Mục 5.10.

---

### PHASE 3 — CHUẨN HÓA NỘI DUNG HỌC THUẬT

1. **Loại bỏ triệt để văn phong lặp và dư thừa:**
   - Sửa các mẫu câu trùng lặp:
     - *"Mục tiêu lý thuyết: Mục tiêu nghiên cứu lý thuyết..."* $\to$ *"Về mặt lý thuyết, tiểu luận tập trung làm sáng tỏ nền tảng toán học..."*
     - *"Mục tiêu thực nghiệm: Mục tiêu thực nghiệm đối sánh..."* $\to$ *"Về mặt thực nghiệm, nghiên cứu triển khai đối sánh đa chiều..."*
     - *"Hạn chế về tập kiểm thử: Hạn chế về..."* $\to$ *"Quy mô tập mẫu thử nghiệm còn khiêm tốn..."*
   - Xóa bỏ lỗi chính tả *"kế t luận"* thành *"kết luận"*.
2. **Chuẩn hóa thuật ngữ khoa học:**
   - Sử dụng nhất quán **Knowledge Graph (KG)** khi nói về đồ thị tri thức và **Knowledge Base (KB)** khi nói về cơ sở tri thức tổng quát.
   - Thống nhất các khái niệm: RAG, Hybrid GraphRAG, Reciprocal Rank Fusion (RRF), Trí tuệ Nhân tạo Tự chủ (Agentic AI).
3. **Rà soát công thức toán học:**
   - Giữ nguyên định dạng công thức Word Math (OMML) sắc nét, chuyên nghiệp.
   - Kiểm tra đầy đủ ký hiệu vector, ma trận, kích thước tensor và phép toán nhân ma trận của MLP, CNN, LSTM và Deep KG Scorer.
4. **Chuẩn hóa danh mục 20 Tài liệu tham khảo theo chuẩn IEEE:**
   - Rà soát đầy đủ 20 trích dẫn học thuật uy tín (LeCun, Vaswani, Goodfellow, Hochreiter, Bordes, Edge, ...).
   - Kiểm tra các liên kết trích dẫn trong văn bản đảm bảo tính chính xác và trung thực học thuật.

---

### PHASE 4 — HOÀN THIỆN ĐỊNH DẠNG MICROSOFT WORD

1. **Trang bìa hoàn hảo:**
   - Đưa dòng `Hà Nội - 10/2026` về đúng vị trí chân trang bìa (Trang 1) thông qua việc tinh chỉnh khoảng cách đoạn XML chính xác.
   - Tiêu đề được chuẩn hóa thành `BÁO CÁO TIỂU LUẬN`.
   - Bảo toàn 100% bảng thông tin sinh viên Table 0 (Dương Minh Thái, B23DCCN742, Lớp 06, Nhóm 02, GVHD: PGS.TS. Trần Đình Quế, Học kỳ: I.2026).
2. **Loại bỏ trang trắng bất thường:**
   - Xóa bỏ paragraph rỗng giữa dòng địa điểm và Lời cảm ơn, thiết lập ngắt trang chuẩn (`page_break_before = True`) để `LỜI CẢM ƠN` bắt đầu ngay đầu Trang 2.
   - Trang 3 là `MỤC LỤC`.
3. **Chuẩn hóa bảng biểu và hình ảnh:**
   - Thiết lập thuộc tính `cantSplit` và `tblHeader` trên toàn bộ 23 bảng trong báo cáo để bảng tự động lặp lại tiêu đề khi qua trang và không bị ngắt đôi dòng dữ liệu.
   - Căn lề ảnh chuẩn giữa, kích thước tỉ lệ phù hợp, không làm vỡ hoặc kéo giãn ảnh chụp notebook.

---

### PHASE 5 & 6 — ĐỒNG BỘ DOCX/PDF VÀ NGHIỆM THU CUỐI CÙNG

- File PDF được xuất trực tiếp từ Microsoft Word COM API sau khi cập nhật toàn bộ trường Table of Contents và Bookmarks.
- Kiểm tra chéo (Cross-verification) giữa file DOCX và PDF đảm bảo số trang và vị trí các chương, hình vẽ, bảng biểu hoàn toàn trùng khớp.

---

## 3. DANH MỤC TÀI LIỆU VÀ MÃ NGUỒN LIÊN QUAN

1. `tieuluan_v5_PTHTTT_Nhom02_FINAL.docx`: Bản báo cáo Word chính thức sẵn sàng chỉnh sửa hoặc in ấn.
2. `tieuluan_v5_PTHTTT_Nhom02_FINAL.pdf`: Bản PDF xuất bản chuẩn định dạng, chất lượng cao (105 trang).
3. `scripts/build_tieuluan_v5_master.py`: Kịch bản Python tự động hóa quy trình ráp nối, cập nhật TOC và xuất bản Word COM.
4. `scripts/generate_notebook_screenshots.py`: Kịch bản trích xuất ảnh chụp giao diện Jupyter Notebook xác thực.
5. `V5_FIX_REPORT.md`: Báo cáo chi tiết các danh mục sửa đổi và căn cứ khoa học.
6. `V5_VERIFICATION.md`: Biên bản kiểm chứng kỹ thuật và rà soát các giới hạn thực nghiệm.
