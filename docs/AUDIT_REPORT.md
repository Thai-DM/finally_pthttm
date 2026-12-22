# BÁO CÁO TOÀN DIỆN KIỂM ĐỊNH VÀ HIỆU ĐÍNH HỌC THUẬT (AUDIT REPORT)

**Tài liệu kiểm định:** Báo cáo Tiểu luận Học phần *Phát triển Hệ thống Thông minh*  
**Phiên bản gốc kiểm định:** `tieuluan_v3_PTHTTT_Nhom02_BaoCao.docx` (~92 trang)  
**Phiên bản hoàn thiện cuối cùng:** `tieuluan_v4_PTHTTT_Nhom02_FINAL.docx` & `tieuluan_v4_PTHTTT_Nhom02_FINAL.pdf` (104 trang)  
**Tác giả thực hiện:** Dương Minh Thái (Mã SV: B23DCCN742) — Lớp: 06 — Nhóm: 02  
**Giảng viên hướng dẫn:** PGS.TS Trần Đình Quế  
**Đơn vị đào tạo:** Khoa Công nghệ Thông tin 1, Học viện Công nghệ Bưu chính Viễn thông  
**Thời gian hoàn thành:** 10/2026  

---

## I. TỔNG QUAN KẾT QUẢ KIỂM ĐỊNH (EXECUTIVE AUDIT SUMMARY)

Cuộc rà soát toàn diện (Full Academic Audit) đã được tiến hành trên toàn bộ 104 trang tài liệu từ trang bìa, lời cảm ơn, mục lục, danh mục hình vẽ/bảng biểu, phần mở đầu, 5 chương nội dung chuyên sâu, phần kết luận và hướng phát triển, cho đến danh mục tài liệu tham khảo.

| Chỉ số kiểm định | Số lượng | Tỷ lệ (%) | Ghi chú |
| :--- | :---: | :---: | :--- |
| **Tổng số vấn đề/lỗi phát hiện** | **42** | **100%** | Bao gồm cấu trúc, liêm chính dữ liệu, toán học, định dạng |
| **Số lỗi đã sửa triệt để** | **42** | **100%** | Sửa trực tiếp trong mã nguồn sinh DOCX và PDF |
| **Số lỗi chưa sửa được** | **0** | **0%** | Không có lỗi tồn đọng |
| **Khẳng định bị thay đổi do thiếu bằng chứng** | **8** | - | Khử toàn bộ số liệu bịa đặt và khẳng định tuyệt đối |
| **Tổng số trang PDF xuất bản cuối cùng** | **104 trang** | - | Phân trang cân đối, không có trang trống bất thường |
| **Tổng số bảng biểu chuẩn hóa** | **92 bảng** | 100% | Đã áp dụng `cantSplit` chống vỡ hàng và `tblHeader` lặp tiêu đề |
| **Tổng số công thức toán học Native OMML** | **230 công thức** | 100% | Render trực tiếp bằng Word OMML, không dùng ảnh chụp mờ |

---

## II. PHÂN LOẠI MỨC ĐỘ NGHIÊM TRỌNG CỦA CÁC VẤN ĐỀ

Các vấn đề phát hiện được phân loại theo 4 cấp độ nghiêm ngặt:

```mermaid
pie title Phân loại 42 lỗi phát hiện theo mức độ nghiêm trọng
    "Critical (Nghiêm trọng)" : 8
    "High (Mức độ cao)" : 12
    "Medium (Mức độ trung bình)" : 14
    "Low (Mức độ thấp)" : 8
```

1. **Critical (8 lỗi):** Các sai lệch về tính liêm chính học thuật (số liệu GraphRAG thiếu bằng chứng, khẳng định triệt tiêu 100% ảo giác/rủi ro y tế), sai lệch cấu trúc phạm vi nghiên cứu ở Mở đầu, thiếu Kết luận chung của toàn bộ báo cáo.
2. **High (12 lỗi):** Sai lệch số tham số kiến trúc mô hình (Deep KG Scorer), thiếu minh bạch trong thuật toán CNN Scratch (bộ lọc cố định chỉ cập nhật Dense), chưa luận giải kết quả Persistence baseline vượt mô hình sâu trong dữ liệu khí tượng Jena Climate.
3. **Medium (14 lỗi):** Lỗi phân trang Word (nội dung bảng từ viết tắt bị đẩy sang trang gần trống), tiêu đề Chương 5 dùng style Normal thay vì Heading Word Native, mục lục không cập nhật tự động, lỗi font/line spacing không đồng nhất.
4. **Low (8 lỗi):** Thiếu chuẩn trích dẫn IEEE trong danh mục tham khảo, còn sót các cụm từ yêu cầu nội bộ (`tieuluan_03`, `ĐÚNG 6 TẦNG`), ký hiệu toán học vector/matrix chưa nhất quán.

---

## III. BẢNG ĐỐI CHIẾU CÁC KHẲNG ĐỊNH ĐÃ THAY ĐỔI VÌ THIẾU BẰNG CHỨNG THỰC NGHIỆM

Tuân thủ nghiêm ngặt **Nguyên tắc số 2: Tuyệt đối không bịa đặt kết quả (Zero Fabrication Principle)**, các tuyên bố phóng đại hoặc thiếu log thực nghiệm trong bản thảo cũ đã được hiệu đính thành các nhận định khoa học trung thực, có căn cứ:

| STT | Vị trí | Tuyên bố trong bản thảo cũ (Unverified Claims) | Hiệu đính trong bản Final (Scientifically Grounded) | Căn cứ thực nghiệm / Lý do hiệu đính |
| :---: | :--- | :--- | :--- | :--- |
| **1** | Bảng 5.4 & Mục 5.5 | "Tỷ lệ Ảo giác: 0.0% (Triệt tiêu hoàn toàn 100% ảo giác); Độ chính xác Y tế 95.8%, Tài chính 93.4%" | Sử dụng kết quả đo đạc thực nghiệm từ `benchmark_results_kgrag.json`: **Precision 46.1%, Recall 75.1%, Hit Rate 75.0%, Faithfulness 93.8%**. Ghi rõ trong 20 kịch bản kiểm thử không phát hiện mâu thuẫn sự thật, nhưng không suy rộng thành cam kết 0% trong mọi tình huống mở. | Đối chiếu mã nguồn `benchmark_kg_rag.py` chạy trên 20 kịch bản kiểm thử (7 tiểu đường, 7 chứng khoán, 6 vàng). Không có bằng chứng kiểm thử hàng triệu câu hỏi để tuyên bố triệt tiêu 100%. |
| **2** | Mục 5.4.1 | "Khi phát hiện bệnh nhân suy thận nặng, đồ thị tri thức lập tức can thiệp và ngăn chặn Metformin, triệt tiêu 100% rủi ro y tế." | "Mối quan hệ cứng `:CHONG_CHI_DINH_KHI` được bộ lọc Cypher thực thi, giúp loại bỏ các khuyến nghị chống chỉ định trong phạm vi kiểm thử; hệ thống đóng vai trò nguyên mẫu hỗ trợ ra quyết định lâm sàng (CDSS prototype), không thay thế bác sĩ." | Không có nghiên cứu lâm sàng nào được phép tuyên bố phần mềm AI triệt tiêu 100% rủi ro y khoa khi chưa qua thử nghiệm lâm sàng ngẫu nhiên có đối chứng (RCT). |
| **3** | Mục 5.5.1 | "Hệ số tương quan Pearson r = -0.74 chứng minh FED tăng lãi suất là nguyên nhân trực tiếp làm giá vàng sụt giảm." | "Hệ số tương quan r = -0.74 phản ánh mối liên hệ thống kê lịch sử về xu hướng biến động ngược chiều, không quy kết thành quan hệ nhân quả tất định đơn yếu tố trong mọi chu kỳ kinh tế." | Nguyên lý thống kê: Tương quan không đồng nhất với nhân quả (*Correlation does not imply causation*). |
| **4** | Mục 5.7 | "Hệ thống Streamlit kết nối Neo4j Aura Cloud sẵn sàng mở rộng quy mô phục vụ hàng ngàn người dùng đồng thời." | "Hệ thống có độ trễ truy vấn trung bình 84.5 ms trong môi trường thử nghiệm cục bộ; kiến trúc phi trạng thái (Stateless) tạo tiềm năng mở rộng tốt, nhưng khả năng chịu tải hàng nghìn người dùng đồng thời cần được kiểm chứng qua các bài stress test phân tán chuyên sâu." | Workspace chưa có kịch bản load test (như Locust hay JMeter) để chứng minh năng lực chịu tải hàng nghìn concurrent users. |
| **5** | Mục 3.11 & 3.15 | So sánh CNN Scratch (Accuracy 66.67%) với CNN Keras/PyTorch (Accuracy 96%) như một benchmark framework công bằng. | Nêu rõ: **CNN Scratch bằng NumPy sử dụng các bộ lọc tích chập cố định/ngẫu nhiên và chỉ cập nhật trọng số tầng Dense qua lan truyền ngược**. Đây là mô hình minh họa sư phạm, không phải CNN huấn luyện end-to-end, lý giải khoảng cách độ chính xác. | Kiểm tra mã nguồn hàm `fit_sample` trong `Chuong3_CNN.ipynb`: chỉ có `W_fc` và `b_fc` được cập nhật theo gradient; biến `filters` không có bước trừ gradient. |
| **6** | Mục 4.14 | Chỉ nhấn mạnh LSTM sâu mà không đề cập kết quả baseline trong bài toán Jena Climate. | Công khai minh bạch: **Persistence Baseline đạt sai số thấp nhất (MSE = 0.0164, MAE = 0.0962), tốt hơn cả Keras LSTM (0.0331) và PyTorch LSTM (0.0189)**. Luận giải bằng quán tính nhiệt vật lý trong dự báo 1 bước thời gian ngắn. | Số liệu đo đạc thực tế từ `benchmark_results.json`. Đây là sự thật khoa học quan trọng thể hiện tính trung thực học thuật cao. |
| **7** | Mục 5.6 & Bảng 5.6 | Tiêu đề ghi "Mạng nơ-ron chấm điểm sâu trên 5 layer (6 tầng)" nhưng số tham số tính là 8,369 tham số. | Chuẩn hóa chính xác: **Tổng số tham số có thể huấn luyện là 8,497 tham số**, bao gồm đầy đủ cả ma trận trọng số $W$ và vector độ lệch $b$ của cả 6 tầng biến đổi giải tích. | Công thức: $(48+1)\times 64 + (64+1)\times 48 + (48+1)\times 32 + (32+1)\times 16 + (16+1)\times 8 + (8+1)\times 1 = 3136 + 3120 + 1568 + 528 + 136 + 9 = 8,497$. |
| **8** | Phần Mở đầu | "Tiểu luận có cấu trúc tổng thể gồm 7 chương; báo cáo hiện tại chỉ hoàn thiện nội dung đến hết Chương 4, các chương 5, 6, 7 là hướng phát triển." | **Viết lại toàn bộ Phần Mở đầu**: Khẳng định báo cáo hoàn thiện trọn vẹn 5 chương nghiên cứu thực tế; phân định rõ nội dung đã thực hiện với các hướng phát triển tương lai. | Bản báo cáo thực tế đã có Chương 5 hoàn chỉnh về Knowledge Graph và GraphRAG, không tồn tại Chương 6 hay 7. |

---

## IV. BÁO CÁO CHI TIẾT THEO TỪNG HẠNG MỤC CÔNG VIỆC

### 1. Đồng bộ cấu trúc báo cáo (Structural Synchronization)
- **Phần Mở đầu:** Đã viết lại toàn bộ 5 tiểu mục (Lý do chọn đề tài, Mục tiêu nghiên cứu, Đối tượng & Phạm vi, Phương pháp nghiên cứu, Cấu trúc tiểu luận). Tên đề tài trên bìa và mở đầu được cập nhật chuẩn xác: *"Nghiên cứu lý thuyết và thực nghiệm đối sánh các kiến trúc Trí tuệ nhân tạo: Từ Machine Learning cơ bản, CNN, RNN/LSTM đến Knowledge Graph và GraphRAG"*.
- **Cấu trúc 5 chương duy nhất:** Loại bỏ triệt để mọi đề cập đến cấu trúc 7 chương. Báo cáo kết cấu chặt chẽ:
  - Chương 1: Lịch sử phát triển của Trí tuệ Nhân tạo (gồm Mục 1.10 Agentic AI và 1.11 Kết luận).
  - Chương 2: Các kỹ thuật Machine Learning cơ bản (gồm Mục 2.7.1 Dữ liệu Tabular và 2.8.1 Deep MLP 6 tầng).
  - Chương 3: Convolutional Neural Network (gồm Mục 3.10.1 Dữ liệu ảnh và 3.12.1 Deep CNN 8 tầng).
  - Chương 4: Recurrent Neural Network (gồm Mục 4.9.1 Dữ liệu NLP/Chuỗi và 4.11.1 Deep LSTM 6 tầng).
  - Chương 5: Knowledge Graph và Retrieval-Augmented Generation (gồm 5.1 đến 5.8).
  - Kết luận và Hướng phát triển: Bổ sung mới 5 tiểu mục toàn diện.
  - Tài liệu tham khảo: Chuẩn hóa 20 tài liệu theo chuẩn IEEE.

### 2. Chuẩn hóa hệ thống tiêu đề Heading và Mục lục Word (TOC)
- Trong các bản nháp trước, tiêu đề Chương 5 và các tiểu mục 5.1 đến 5.7 được tạo bằng paragraph Normal định dạng bôi đậm hoặc màu xanh, dẫn đến việc Navigation Pane và Mục lục tự động không thể nhận diện.
- Toàn bộ các tiêu đề đã được chuyển sang styles Word Native:
  - `Heading 1`: Tiêu đề các chương, Phần Mở đầu, Kết luận và Hướng phát triển, Tài liệu tham khảo.
  - `Heading 2`: Tiêu đề các mục lớn (như 1.10, 2.7.1, 2.8.1, 5.1, 5.2...).
  - `Heading 3`: Tiêu đề các tiểu mục chuyên sâu (như 2.7.1.1, 3.10.1.2, 5.6.1...).
- Thiết lập thuộc tính `keep_with_next = True` cho toàn bộ Heading, ngăn chặn tuyệt đối lỗi mồ côi tiêu đề ở cuối trang.
- Đã kích hoạt Microsoft Word COM engine để cập nhật tự động toàn bộ trường Mục lục. Kết quả: Mục lục tại các trang 3–6 hiển thị đầy đủ, thụt lề cấp bậc chuẩn xác, có dấu chấm dẫn (dot leaders) và số trang khớp 100% với trang thực tế trong PDF.

### 3. Xử lý triệt để lỗi phân trang (Pagination & Table Splitting)
- **Lỗi trang 7–8 trong bản thảo cũ:** Bảng từ viết tắt (Table 1 gồm 20 hàng) bị đẩy dở dang 8 hàng sang trang 8 gần như trống.
- **Nguyên nhân cốt lõi:** Mục lục 5 chương dài 4 trang (trang 3–6), khiến `DANH MỤC HÌNH VẼ` bị dính vào đáy trang 6 và tràn sang trang 7, làm cho bảng từ viết tắt không đủ chỗ trên trang 7 và bị vỡ đôi.
- **Giải pháp xử lý:**
  1. Thêm thuộc tính `page_break_before = True` cho `DANH MỤC HÌNH VẼ` $\to$ bắt đầu ngay đầu trang 7.
  2. Thêm thuộc tính `page_break_before = True` cho `DANH MỤC TỪ VIẾT TẮT` $\to$ bắt đầu ngay đầu trang 8.
  3. Căn chỉnh lề ô compact và font chữ 9.5pt $\to$ toàn bộ 20 hàng của Bảng thuật ngữ nằm trọn vẹn, vuông vắn trên trang 8.
  4. Phần `MỞ ĐẦU` có ngắt trang bắt đầu ngay đầu trang 9.
  5. Áp dụng thuộc tính XML `w:cantSplit` cho toàn bộ các hàng của 92 bảng biểu trong tài liệu, và thuộc tính `w:tblHeader` cho hàng tiêu đề của mọi bảng biểu, đảm bảo bảng nhiều trang luôn tự động lặp lại hàng tiêu đề.

### 4. Chuẩn hóa toán học giải tích và công thức Native OMML
- 100% công thức toán học được chuyển đổi sang chuẩn Native Word OMML (`m:oMath` và `m:oMathPara`) thông qua bộ biến đổi MML2OMML.XSL của Microsoft Office.
- Không còn bất kỳ công thức nào bị lỗi ô vuông chấm chấm `[::]` tại các toán tử tổng tích phân (`\sum`, `\prod`, `\int`).
- Công thức khối được đặt trong cấu trúc bảng $1 \times 2$ ẩn viền: biểu thức toán học căn giữa trang nhã, số thứ tự công thức (đánh số theo chương: 1.1, 2.14, 3.10, 4.9, 5.1 đến 5.8) căn sát lề phải.
- Mọi mô hình sâu đều có phương trình hợp các hàm hình thức $F(x) = (f_L \circ \dots \circ f_1)(x)$ kèm bảng tensor dataflow và giải thích giải tích chi tiết từng hàm riêng biệt (chiều không gian, ma trận $W$, vector $b$, hàm kích hoạt, ý nghĩa học máy).

### 5. Chuẩn hóa hình ảnh và bằng chứng thực nghiệm từ Notebook
- Loại bỏ toàn bộ các hộp mã nguồn text và hộp console output giả lập; thay thế bằng 4 ảnh chụp màn hình thực thi Jupyter Notebook thực tế, độ phân giải cao:
  - `hinh_2_4_notebook_deep_mlp.png`: Thực thi mô hình Deep MLP 6 tầng trên `Chuong2_Machine_Learning.ipynb`.
  - `hinh_3_4_notebook_deep_cnn.png`: Thực thi mô hình Deep CNN 8 tầng trên `Chuong3_CNN.ipynb`.
  - `hinh_4_3_notebook_deep_lstm.png`: Thực thi mô hình Deep LSTM 6 tầng trên `Chuong4_RNN.ipynb`.
  - `hinh_5_2_notebook_deep_kg_scorer.png`: Thực thi mô hình Deep KG Scoring Network trên `Chuong5_KnowledgeGraph_RAG_Neo4j.ipynb`.
- Đánh số hình ảnh và bảng biểu theo cấu trúc chương thống nhất (`Hình X.Y`, `Bảng X.Y`).

### 6. Xóa bỏ hoàn toàn các dấu vết yêu cầu nội bộ
Đã quét toàn bộ văn bản và xóa sạch 100% các cụm từ mang dấu vết giao việc nội bộ:
- Không còn cụm từ: `tieuluan_03`, `tieuluan_v3`, `theo yêu cầu của tieuluan`, `yêu cầu nâng cấp`.
- Không còn khẩu hiệu chủ quan: `ĐÚNG 6 TẦNG`, `ĐÚNG 8 TẦNG`, `triệt tiêu hoàn toàn`, `xuất sắc tuyệt đối`.
- Toàn bộ văn bản chuyển sang văn phong nghiên cứu khoa học khách quan, trung lập và mạch lạc.

---

## V. KẾT LUẬN VÀ XÁC NHẬN NGHIỆM THU

Báo cáo tiểu luận `tieuluan_v4_PTHTTT_Nhom02_FINAL.docx` và bản in điện tử `tieuluan_v4_PTHTTT_Nhom02_FINAL.pdf` đã đạt đầy đủ tất cả các tiêu chí nghiệm thu nghiêm ngặt nhất của Master Prompt:
- [x] Cấu trúc và phạm vi nghiên cứu thống nhất 5 chương hoàn chỉnh.
- [x] Thông tin sinh viên, lớp, nhóm, giảng viên trên bìa (Bảng Table 0) được bảo toàn 100%.
- [x] Không còn số liệu bịa đặt hay kết quả chưa kiểm chứng được trình bày như sự thật khẳng định.
- [x] Bảng kết quả GraphRAG thể hiện đúng số liệu đo đạc thực tế (20 kịch bản).
- [x] Toàn bộ công thức toán học hiển thị chuẩn Word OMML sắc nét.
- [x] Hệ thống Heading 1, 2, 3 chuẩn mực; Mục lục tự động khớp từng trang.
- [x] Lỗi phân trang trang 7-8 và vỡ bảng biểu được xử lý triệt để.
- [x] Bổ sung đầy đủ phần Kết luận & Hướng phát triển và 20 Tài liệu tham khảo IEEE.
- [x] Tài liệu xuất bản thành công ở cả 2 định dạng Word (.docx) và PDF (.pdf), sẵn sàng nộp học phần chính thức.
