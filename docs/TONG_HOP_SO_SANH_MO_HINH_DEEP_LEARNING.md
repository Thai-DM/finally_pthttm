# ⚖️ TỔNG HỢP & ĐỐI SÁNH TOÀN DIỆN CÁC MÔ HÌNH DEEP LEARNING TRONG DỰ ÁN

> **Mục tiêu tài liệu:** Tổng hợp **toàn bộ thí nghiệm đối sánh công bằng giữa 6 kiến trúc Deep Learning hiện đại cho dữ liệu bảng đa phương thức** trong đồ án (cùng tập chia chống rò rỉ **49.830 ca Train / 12.458 ca Test** từ 5 cohort lâm sàng), đối chiếu với Baseline cổ điển V1, phân tích điểm mạnh–yếu từng mô hình và lý giải khoa học vì sao **`Multimodal FT-Transformer + Shared/Routed SwiGLU Sparse MoE V2`** được chọn làm bộ não chính cho `DiagnosticAgent`.  
> **Cấu trúc đồng bộ theo chuẩn dễ tra cứu:** `Sơ đồ Tổng quan & Luồng Thực nghiệm` $\rightarrow$ `Bảng So sánh Đa chiều (Hiệu năng / Cohort / Kiến trúc)` $\rightarrow$ `Biểu đồ Pareto Trực quan` $\rightarrow$ `Phân tích Cơ chế & Toán học từng Mô hình` $\rightarrow$ `Lập luận Bảo vệ & Mã nguồn Thực tế`.

---

## 🗺️ SƠ ĐỒ TỔNG QUAN QUY TRÌNH ĐỐI SÁNH CÔNG BẰNG

```mermaid
flowchart LR
    DATA["5 Cohort Hợp nhất (62.288 ca)\nPima (768) + Symptoms (520) + Iraqi (1k)\n+ US EHR (35k) + CDC BRFSS (25k)"] --> SPLIT["Chia Stratified 80/20 Anti-Leakage\nTrain: 49.830 | Test: 12.458\n+ Masked StandardScaler + WeightedRandomSampler"]
    SPLIT --> M1["1. Deep MLP (4-Layer)\n20.673 params | 0,16 ms"]
    SPLIT --> M2["2. DCN-v2 (Cross+Deep)\n36.193 params | 0,29 ms"]
    SPLIT --> M3["3. Tabular ResNet (3 Blocks)\n110.849 params | 0,35 ms"]
    SPLIT --> M4["4. Gated SwiGLU Net\n175.585 params | 0,34 ms"]
    SPLIT --> M5["5. Dense FT-Transformer\n(Ablation không MoE)\n114.369 params | 1,53 ms"]
    SPLIT --> M6["6. FT-Transformer + Sparse MoE V2\nShared + Routed SwiGLU + Fusion\n413.110 params | 3,29 ms"]

    M1 & M2 & M3 & M4 & M5 --> EVAL["Đánh giá chung Test 12.458 ca\nAccuracy, Precision, Recall, F1, AUC, Brier"]
    M6 --> WIN["LỰA CHỌN CHÍNH THỨC\nOverall F1 Cao nhất: 63,77%\nOverall Recall Cao nhất: 53,51%\nBRFSS F1 Cao nhất: 32,93%\n+ XAI Token Attention + Severity RL"]
    WIN --> EVAL

    classDef base fill:#f8fafc,stroke:#64748b,stroke-width:1.5px;
    classDef runner fill:#ecfeff,stroke:#0891b2,stroke-width:1.5px;
    classDef hero fill:#dcfce7,stroke:#15803d,stroke-width:2.5px;
    class M1,M2,M3,M5 base;
    class M4 runner;
    class M6,WIN hero;
```

---

## 📊 PHẦN 1: BẢNG ĐỐI SÁNH ĐỊNH LƯỢNG TOÀN DIỆN (CHUẨN DỮ LIỆU THỰC NGHIỆM)

Tất cả số liệu dưới đây được trích xuất trực tiếp từ hai tệp kết quả gốc [benchmark_results_dl_comparison.json](../benchmark_results_dl_comparison.json) và [benchmark_results_moe_transformer.json](../benchmark_results_moe_transformer.json) do [benchmark_dl_architectures.py](../scripts/benchmark_dl_architectures.py) và [train_diabetes_moe_transformer.py](../scripts/train_diabetes_moe_transformer.py) thực thi trên cùng tập chia `seed = 42`.

### 1.1. Bảng 1 — Hiệu năng Tổng hợp & Chi phí Suy luận CPU (`n = 12.458` ca Test đa nguồn)

| STT | Kiến trúc Deep Learning | Tham số | Train (s) | Trễ CPU (ms/ca) | Accuracy | Precision | Recall | F1-Score | ROC-AUC | Brier Score ($\downarrow$) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **Deep MLP (4-Layer)** | 20.673 | 26,3 | **0,16** | 92,35% | **92,07%** | 43,38% | 58,98% | 0,9303 | 0,0568 |
| 2 | **DCN-v2 (Cross+Deep)** | 36.193 | **20,6** | 0,29 | **92,57%** | 90,76% | 46,04% | 61,09% | 0,9292 | 0,0565 |
| 3 | **Tabular ResNet (3 khối)** | 110.849 | 30,4 | 0,35 | 92,54% | 91,67% | 45,28% | 60,62% | 0,9316 | 0,0562 |
| 4 | **Gated SwiGLU Net** | 175.585 | 33,3 | 0,34 | 92,56% | 90,35% | 46,23% | 61,16% | **0,9319** | **0,0558** |
| 5 | **Dense FT-Transformer (Ablation)** | 114.369 | 367,9 | 1,53 | 92,48% | 90,84% | 45,22% | 60,38% | 0,9296 | 0,0562 |
| **6** | **FT-Transformer + Sparse MoE V2 (Chọn dùng)** | **413.110** | 652,7 | **3,29** | 92,29% | 78,90% | **53,51%** | **63,77%** | 0,9300 | 0,0569 |

> [!TIP]
> **Điểm nổi bật về định lượng:**
> - **`FT-Transformer + Sparse MoE V2`** đạt **`Overall F1-Score = 63,77%`** (**cao nhất** cả 6 kiến trúc, hơn Á quân `Gated SwiGLU Net` `+2,61%`) và **`Overall Recall = 53,51%`** (**cao nhất**, hơn 5 mô hình còn lại từ `+7,28%` đến `+10,13%`), giúp giảm thiểu tối đa rủi ro bỏ sót người mắc bệnh đái tháo đường.
> - Sau khi vector hóa `SparseMoELayer` bằng phép nhân ma trận gộp (`torch.bmm`), độ trễ CPU giảm từ `6,90 ms` xuống chỉ còn **`3,29 ms/ca`** (nhanh gấp **2,1 lần**, `< 1%` độ trễ của toàn pipeline GraphRAG `150–400 ms`).

---

### 1.2. Bảng 2 — So sánh Chi tiết trên Từng Cohort Lâm sàng (`ROC-AUC / F1-Score`)

| Kiến trúc Deep Learning | Pima Biometric (`154` ca) | Early Symptoms (`104` ca) | Iraqi Lab HbA1c (`200` ca) | US EHR 100k (`7.000` ca) | CDC BRFSS 253k (`5.000` ca) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Deep MLP (4-Layer)** | **0,8278** / 55,91% | 0,9992 / 97,64% | 0,9996 / 99,12% | 0,9746 / 78,54% | 0,8081 / 10,34% |
| **2. DCN-v2 (Cross+Deep)** | 0,8167 / **63,27%** | 0,9977 / 97,64% | 0,9987 / 99,12% | 0,9719 / 80,44% | 0,8083 / 14,87% |
| **3. Tabular ResNet** | 0,8120 / 61,54% | 0,9922 / 97,64% | 0,9971 / 98,82% | 0,9761 / 80,71% | 0,8102 / 11,58% |
| **4. Gated SwiGLU Net** | 0,8254 / 62,00% | **1,0000 / 99,22%** | **0,9992 / 99,41%** | **0,9760 / 81,15%** | 0,8109 / 13,66% |
| **5. Dense FT-Transformer** | 0,8104 / 60,95% | 0,9816 / 97,64% | 0,9990 / 98,83% | 0,9740 / 80,71% | 0,8063 / 11,03% |
| **6. FT-Transformer + Sparse MoE V2** | 0,8065 / 58,00% | **0,9996** / 98,44% | 0,9979 / 98,83% | 0,9735 / 80,43% | **0,8104 / 32,93%** |

#### Đối chiếu bổ sung trên lát cắt Pima 154 ca Test với các Baseline V1 ([benchmark_results_diabetes.json](../benchmark_results_diabetes.json))

| Mô hình (Cùng tập chia Pima 80/20 `154` ca Test trong luồng đa nguồn) | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `Legacy_DeepMLP_4Layer` (V1, 8 đặc trưng Pima thuần) | 69,48% | 58,97% | 42,59% | 49,46% | 0,7624 |
| `LogisticRegression` (Baseline tuyến tính) | 70,78% | 60,00% | 50,00% | 54,55% | 0,8130 |
| `RandomForest` (150 Trees, `max_depth=8`) | 73,38% | 65,85% | 50,00% | 56,84% | 0,8104 |
| **`MoE_Transformer_V2` (1 model cho cả 5 nguồn)** | **72,73%** | 63,04% | **53,70%** | **58,00%** | 0,8065 |

> [!NOTE]
> *Lưu ý thêm về benchmark V1 đơn nguồn thuần Pima (`benchmark_results_diabetes.json` khi chỉ train/test riêng trên 768 mẫu không gộp đa nguồn):* `Deep MLP PyTorch V1` đạt `Acc = 85,06%`, `F1 = 77,23%`, `AUC = 0,9133` và `Random Forest` đạt `Acc = 86,36%`, `F1 = 80,37%`, `AUC = 0,9441`. Nhưng nhược điểm lớn của V1 là **không đọc được HbA1c, thiếu chỉ số xét nghiệm hay triệu chứng tiếng Việt**, còn khi đưa sang bộ chuẩn hóa đa nguồn chung thì **`Legacy_DeepMLP_4Layer` tụt F1 xuống `49,46%`** trong khi **`MoE V2` đạt `58,00%`** và phục vụ đồng thời cả 5 cohort.

---

### 1.3. Biểu đồ Trực quan Hóa Kết quả Đối sánh

![Đối sánh 6 kiến trúc Deep Learning sau nâng cấp SwiGLU-Fused Sparse MoE V2](../figures/fig_dl_architectures_comparison.png)

![Đường cong huấn luyện và hiệu năng từng cohort của MoE V2](../figures/moe_transformer_benchmark.png)

![Bản đồ nhiệt phân bổ 4 chuyên gia Sparse MoE và Top-10 Attention XAI](../figures/moe_expert_routing_heatmap.png)

---

### 1.4. Bảng 3 — Ma trận So sánh Kiến trúc, Năng lực XAI & Độ phù hợp với Hệ Đa Tác Tử

| Kiến trúc | Cách biểu diễn đặc trưng & Kháng khuyết | Khả năng Giải thích (XAI) | Đa nhiệm & Cấp tín hiệu RL | Điểm mạnh nổi bật nhất | Vai trò phù hợp trong Dự án |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Deep MLP (4-Layer)** | Nối phẳng `[X, M, T] -> Linear`; phụ thuộc mạnh `StandardScaler` | Không (`Black-box`) | Không (1 logit) | Tốc độ nhanh nhất (`0,16 ms`), nhẹ nhất (`20,7k` params) | **Tầng Fallback dự phòng** trong `DiagnosticAgent` |
| **DCN-v2 (Cross+Deep)** | Tích chéo tường minh $x_0 (W x_l + b) + x_l$ song song Deep MLP | Thấp (chỉ ước lượng trên ma trận Cross) | Không (1 logit) | Tham số rất gọn (`36,2k`), Pima F1 cao nhất (`63,27%`) | Baseline bảng ít chiều mạnh |
| **Tabular ResNet** | 3 khối phần dư `LayerNorm -> SiLU -> Linear + Skip` | Không (`Black-box`) | Không (1 logit) | Ổn định, US EHR AUC cao (`0,9761`) | Baseline DL chuẩn hóa bảng |
| **Gated SwiGLU Net** | Cổng nhân $\text{SiLU}(xW_g) \odot (xW_v)$ triệt nhiễu cột 0/khuyết | Trung bình (ẩn trong vector cổng) | Không (1 logit) | ROC-AUC tổng thể (`0,9319`) & Brier (`0,0558`) tốt nhất | **Mạnh nhất phân loại đơn nhiệm thuần** |
| **Dense FT-Transformer** | `Feature Tokenizer` + `MissingEmb` + `Self-Attention` + FFN đặc | Có (`CLS Attention` từng token) | Không (1 logit) | Thử nghiệm Ablation chứng minh giá trị của Tokenizer | Đối chứng chứng minh ích lợi của MoE |
| **FT-Transformer + Sparse MoE V2** | **`Feature Tokenizer` + `MissingEmb` + Shared/Routed SwiGLU MoE + 3-Block SwiGLU Fusion** | **Cao nhất (`CLS Attention` từng chỉ số + Tỷ lệ 4 Experts)** | **Đa nhiệm: Risk % + Severity `[0–100]` + `router_gates` cho Safe RL** | **Overall F1 cao nhất (`63,77%`), Recall cao nhất (`53,51%`), BRFSS F1 cao nhất (`32,93%`), trễ `3,29 ms`** | **MẠNH & PHÙ HỢP NHẤT LÀM MÔ HÌNH LÕI HỆ ĐA TÁC TỬ** |

---

## 🔍 PHẦN 2: GIẢI THÍCH CƠ CHẾ, TOÁN HỌC & ĐÁNH GIÁ CHI TIẾT TỪNG MÔ HÌNH

### 2.1. Nhóm Mạng Vector Phẳng & Phép Nhân Chéo (`Deep MLP`, `DCN-v2`)

1. **Deep MLP 4 Tầng (`DeepMLPTabular` — `20.673` params):**
   - Ghép nối trực tiếp 3 thành phần thành 1 vector 76 chiều $z = [x_{\text{num}} \odot m;\; m;\; x_{\text{text}}]$ rồi truyền qua chuỗi `Linear -> BatchNorm1d -> ReLU -> Dropout`.
   - **Ưu điểm:** Nhanh nhất (`0,16 ms`), `Precision` cao (`92,07%`), ít tham số nên được giữ nguyên bản 8 chiều (`DeepDiabetesMLP`) làm **Fallback an toàn** khi triển khai.
   - **Nhược điểm:** Mọi đặc trưng bị trộn lẫn ngay tại tầng tuyến tính đầu tiên, không có mặt nạ nhúng riêng từng cột nên `F1` và `Recall` thấp nhất trong 6 mô hình (`58,98%` / `43,38%`).

2. **DCN-v2 (`DCNv2Tabular` — `36.193` params):**
   - Chạy song song 3 tầng Cross $x_{l+1} = x_0 \odot (W_l x_l + b_l) + x_l$ để học tường minh các tương tác đa thức bậc cao giữa cặp chỉ số (như `Glucose × HbA1c`, `BMI × Age`) cùng nhánh Deep GELU 2 tầng (`128 -> 64`).
   - **Ưu điểm:** Hội tụ cực nhanh (`20,6s` cho 12 epoch), dẫn đầu ở tập ít chiều `Pima_Biometric` (`F1 = 63,27%`).
   - **Nhược điểm:** Không tự giải thích từng triệu chứng rời rạc theo trọng số Attention cho bác sĩ.

### 2.2. Nhóm Mạng Phần dư & Cổng Phi tuyến (`Tabular ResNet`, `Gated SwiGLU Net`)

3. **Tabular ResNet (`TabularResNet` — `110.849` params):**
   - Chiếu vector 76 chiều lên $d = 128$ và đi qua 3 khối phần dư chuẩn Pre-Norm `LayerNorm -> SiLU -> Dropout -> Linear` ($h_{l+1} = h_l + \mathcal{F}(h_l)$), giúp gradient lan truyền ổn định.
   - Đạt `ROC-AUC = 0,9316` và `US_EHR AUC = 0,9761`, là baseline tabular DL rất chuẩn mực.

4. **Gated SwiGLU Net (`GatedSwiGLUNet` — `175.585` params):**
   - Sử dụng cơ chế cổng nhân hai nhánh độc lập trong mỗi khối:
     $$\text{SwiGLU}(h) = \left(\text{SiLU}(h W_g) \odot (h W_v)\right) W_o$$
     Trong đó $\text{SiLU}(h W_g)$ đóng vai trò bộ lọc cổng mềm (soft gate) cho phép triệt tiêu tín hiệu nhiễu ở những đặc trưng khuyết (`mask = 0`), còn $h W_v$ mang giá trị tuyến tính chuẩn hóa.
   - **Điểm mạnh nhất:** Đạt **`Overall ROC-AUC = 0,9319`** và **`Brier Score = 0,0558`** tốt nhất trên bài toán **phân loại đơn nhiệm tốc độ cao** (`0,34 ms/ca`).
   - **Hạn chế đối với Hệ Đa Tác Tử:** Là kiến trúc hộp đen đơn nhiệm — không xuất được `cls_attention` giải thích lý do từng chỉ số và không phân nhóm chuyên gia.

### 2.3. Nhóm Transformer Cho Dữ liệu Bảng (`Dense FT-Transformer` vs `FT-Transformer + Sparse MoE V2`)

5. **Dense FT-Transformer (`DenseFTTransformer` — `114.369` params — Mô hình Ablation):**
   - Dùng đúng `Feature Tokenizer` biến mỗi đặc trưng $j \in \{0,\dots,13\}$ thành 1 token độc lập kèm `Missingness Embedding(m_j)`, ghép cùng `[CLS]` và 2 token văn bản đi qua 3 khối `MultiheadAttention` + FFN đặc (`128` chiều).
   - **Vai trò khoa học (Ablation Study):** Cho thấy nếu chỉ dùng FT-Transformer với FFN đặc đơn nhiệm thì đạt `F1 = 60,38%`, `Recall = 45,22%`, `BRFSS F1 = 11,03%` — **thua toàn diện bản Sparse MoE V2 nâng cấp**.

6. **Multimodal FT-Transformer + Shared/Routed SwiGLU Sparse MoE V2 (`413.110` params — KIẾN TRÚC CHỌN DÙNG):**
   - **Cấu trúc hợp nhất 3 công nghệ mạnh nhất trên một mô hình duy nhất:**
     1. **FT-Transformer Feature Tokenizer + Missingness Embedding:** Mỗi chỉ số là một token $e_j = (x_j \cdot m_j) W_j + b_j + \text{MissingEmb}(m_j) + \text{ModalityEmb}(1)$ giúp cô lập hoàn toàn các xét nghiệm chưa đo, cùng `TextModalityEncoder` 48 chiều hỗ trợ 16 khái niệm lâm sàng Việt–Anh.
     2. **Vectorized Shared + Routed SwiGLU Sparse MoE (`SparseMoELayer`):** Mỗi khối Transformer vừa có **1 Shared SwiGLU Expert** xử lý quy luật sinh hóa nền chung, vừa có **4 Routed SwiGLU Experts** (mỗi token chỉ định tuyến `Top-2` chuyên gia qua Router có nhiễu khám phá và tính song song bằng `torch.bmm`).
     3. **Nhánh SwiGLU Residual Fusion 3 khối (`tab_dim = 96`):** Kế thừa trực tiếp sức mạnh ngưỡng cắt sắc nét của `Gated SwiGLU Net`, hòa trộn qua cổng `fusion_gate` cùng vector `[CLS]` trước khi đưa vào 2 đầu ra đa nhiệm `risk_head` và `severity_head`.

---

## 🏆 PHẦN 3: KẾT LUẬN LỰA CHỌN MÔ HÌNH MẠNH & PHÙ HỢP NHẤT (HƯỚNG DẪN BẢO VỆ)

> [!IMPORTANT]
> **Tóm tắt câu trả lời sắc bén nếu giảng viên chất vấn:**
> 1. **Nếu xét thuần bài toán phân loại bảng đơn nhiệm nhẹ:** **`Gated SwiGLU Net`** đạt `ROC-AUC = 0,9319`, `Brier = 0,0558` (`0,34 ms`) và **`DCN-v2`** đạt `F1 Pima = 63,27%` với chỉ `36k` tham số.
> 2. **Xét toàn diện cho Hệ Đa Tác Tử Y khoa (`DiagnosticAgent`):** **`FT-Transformer + Shared/Routed SwiGLU Sparse MoE V2`** là kiến trúc **MẠNH VÀ PHÙ HỢP NHẤT** vì:
>    - **Thắng tuyệt đối về chỉ số sàng lọc bệnh nhân:** Đạt **`Overall F1 = 63,77%`** (#1/6), **`Overall Recall = 53,51%`** (#1/6) và **`CDC BRFSS F1 = 32,93%`** (#1/6 — gấp 2,2 lần đối thủ kế tiếp), trực tiếp giải quyết điểm yếu bỏ sót ca bệnh ở dữ liệu cộng đồng mất cân bằng.
>    - **Giải thích minh bạch XAI & Giao tiếp đa tác tử:** Là họ duy nhất xuất trực tiếp **`cls_attention`** cho bác sĩ xem đóng góp từng chỉ số (`Text [HIST] = 0,1187`, `Huyết áp = 0,0692`, `DPF = 0,0685`, `HbA1c = 0,0543`...), xuất **`router_gates`** phân bổ 4 chuyên gia và điểm **`severity [0–100]`** cấp trạng thái cho **`DiabetesRLAgent` (`Safe Dueling DDQN`)**.
>    - **Đánh đổi AUC `0,0019` và độ trễ `3,29 ms` là hoàn toàn xứng đáng:** `MoE V2` học đa nhiệm 3 hàm mất mát (`BCE + 0,015·Aux + 0,02·Severity MSE`) nên chênh `0,19%` ROC-AUC so với `SwiGLU` đơn nhiệm là bình thường, còn `3,29 ms` (~`0,003` giây) chỉ chiếm `< 1–2%` tổng thời gian phản hồi của một truy vấn Neo4j + Hybrid GraphRAG (`150–400 ms`). Hệ thống cũng đặt **`Deep MLP` (`0,16 ms`) làm tầng Fallback** để bảo đảm sẵn sàng 100%.

---

## 💻 PHẦN 4: MÃ NGUỒN THỰC TẾ ĐỐI SÁNH & NÂNG CẤP

- **Script chạy benchmark công bằng 6 kiến trúc DL:** [benchmark_dl_architectures.py](../scripts/benchmark_dl_architectures.py#L61-L426)
- **Kiến trúc `DiabetesMultimodalMoETransformer` sau nâng cấp (`Shared + Routed SwiGLU MoE + SwiGLU Fusion`):** [diabetes_moe_transformer.py](../scripts/diabetes_moe_transformer.py#L125-L402)
- **Script huấn luyện chống rò rỉ 5 cohort & xuất JSON/Hình:** [train_diabetes_moe_transformer.py](../scripts/train_diabetes_moe_transformer.py#L331-L684)
- **Script chèn mục `6.3.1` & 3 bảng so sánh vào Báo cáo Project:** [add_dl_comparison_to_project.py](../scripts/add_dl_comparison_to_project.py)
- **Tài liệu liên quan cùng định dạng:** [TONG_HOP_DEEP_LEARNING_VA_DEEP_RL.md](./TONG_HOP_DEEP_LEARNING_VA_DEEP_RL.md) và báo cáo Project [project01_v2_05_02_thai.dm.pdf](../reports/project01_v2_05_02_thai.dm.pdf)
