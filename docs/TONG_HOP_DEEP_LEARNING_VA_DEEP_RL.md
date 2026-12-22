# 🧠 BẢN ĐỒ TOÀN DIỆN DEEP LEARNING & SAFE DEEP RL TRONG BÀI TIỂU LUẬN

> **Mục tiêu tài liệu:** Tổng hợp **đầy đủ 100% không lược bỏ** mọi mô hình **Học sâu (Deep Learning)** và **Học tăng cường sâu An toàn (Safe Deep RL)** xuất hiện trong bài tiểu luận và mã nguồn thực nghiệm từ **Chương 2 đến Chương 6**.  
> **Cấu trúc mỗi phần theo định dạng Plan dễ đọc & tra cứu nhanh:** `Sơ đồ / Bảng thông số` $\rightarrow$ `Giải thích cơ chế & toán học` $\rightarrow$ `Lý do lựa chọn` $\rightarrow$ `Tác dụng & Số liệu kiểm chứng` $\rightarrow$ `Mã nguồn thực tế đầy đủ`.

---

## 🗺️ TỔNG QUAN HỆ SINH THÁI DEEP LEARNING TOÀN BÀI (CHƯƠNG 2 $\rightarrow$ CHƯƠNG 6)

```mermaid
flowchart LR
    C2["CHƯƠNG 2: Bảng tĩnh\nScratch MLP / Keras / PyTorch\n& Deep MLP 6L (7,345 params)\n95.61% Breast Cancer"] --> C3["CHƯƠNG 3: Ảnh 2D\nScratch CNN / Keras / PyTorch\n& Deep CNN 7L (214,538 params)\n96.85% MNIST | 87.75% Fashion"]
    C3 --> C4["CHƯƠNG 4: Chuỗi & NLP\nScratch Elman RNN / LSTM\n& Stacked LSTM 6L\n98.48% SMS Spam | 0.5485°C Jena"]
    C4 --> C5["CHƯƠNG 5: Tri thức có cấu trúc\nDeep KG Scoring 6L (8,497 params)\n+ GraphRAG Neo4j Aura\nRecall 75.08% | Faithfulness 93.75%"]
    C5 --> C6["CHƯƠNG 6: ĐỈNH HỆ THỐNG ĐA TÁC TỬ\n1. Multimodal FT-Transformer + Sparse MoE V2\n2. DeepDiabetesMLP (Baseline / Fallback)\n3. Safe Dueling Double DQN (Orchestrator & Treatment)\nAUC 93.05% | Safety Violation 0.0%"]

    classDef prev fill:#f8fafc,stroke:#64748b,stroke-width:1.5px;
    classDef hero fill:#dcfce7,stroke:#15803d,stroke-width:2.5px;
    class C2,C3,C4,C5 prev;
    class C6 hero;
```

### 📋 Ma trận Tra cứu Nhanh Toàn bộ Mô hình Deep Learning & Deep RL

| Chương | Nhóm mô hình | Kiến trúc / Độ sâu | Framework | Tham số | Checkpoint / Mã nguồn chính | Kết quả kiểm chứng |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| **Ch.6 (Lõi)** | **Multimodal FT-Transformer + Sparse MoE V2** | 14 Tabular Tokens + 2 Text Tokens $\rightarrow$ 3 Transformer Blocks (`Top-2 / 4 Experts`) | PyTorch | **264,218** | [diabetes_moe_transformer.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_moe_transformer.py) (`diabetes_moe_transformer.pt`) | **Acc 92.49%**, **AUC 93.05%** (12,458 Test đa nguồn) |
| **Ch.6 (V1/Fallback)** | **DeepDiabetesMLP** | `8 -> 64 -> 32 -> 16 -> 1` (BN + LeakyReLU + Dropout) | PyTorch | `8→64→32→16→1` | [train_diabetes_deep_models.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_diabetes_deep_models.py) (`deep_diabetes_mlp.pt`) | Riêng Pima: **Acc 85.06%**, **AUC 91.33%**; Chuẩn hóa 154 ca: `69.48%` |
| **Ch.6 (Lõi RL)** | **Safe Dueling DDQN Orchestrator** | Dueling MLP (`17 -> 128 -> 64 -> V+A -> 6 Actions`) + Hard Mask `-1e9` | PyTorch | **15,335** | [diabetes_safe_dqn_rl.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_safe_dqn_rl.py) (`safe_dqn_orchestrator.pt`) | **Reward 16.07**, **0.0% vi phạm** (cũ: `-2.732`, `45.2%`) |
| **Ch.6 (Lõi RL)** | **Safe Dueling DDQN Treatment** | Dueling MLP (`8 -> 128 -> 64 -> V+A -> 5 Phác đồ`) + Cấm Metformin `eGFR < 30` | PyTorch | **14,150** | [diabetes_safe_dqn_rl.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_safe_dqn_rl.py) (`safe_dqn_treatment.pt`) | **Kiểm soát 61.75%**, **giảm HbA1c 2.981%**, **0.0% vi phạm** |
| **Ch.2** | **Scratch / Keras / PyTorch MLP** | `30 -> 16 -> 1` (Cancer) & `11 -> 32 -> 3` (Wine) | NumPy / TF / PyTorch | **513** / **483** | [run_benchmarks.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/run_benchmarks.py) | Cancer **95.61%** (cả 3); Wine **66.56%** (cả 3) |
| **Ch.2** | **Deep_MLP_6Layers** | `30 -> 64 -> 48 -> 32 -> 16 -> 8 -> 1` | Keras (TF) | **7,345** | [train_deep_5plus_models.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_deep_5plus_models.py) | Cancer **Acc 95.61%**, **F1 96.45%** (`7.86s`) |
| **Ch.3** | **ScratchCNNMini / Keras / PyTorch CNN** | Scratch (`4x3x3 + FC`) vs Cơ sở (`Conv16->Conv32->Dense64->10`) | NumPy / TF / PyTorch | **6,806** / **56,714** | [run_benchmarks.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/run_benchmarks.py) | Scratch **66.67%** (MNIST); Keras **96.00%**; PyTorch **95.60%** |
| **Ch.3** | **Deep_CNN_7Layers (MNIST & Fashion)** | `Conv16 -> Pool -> Conv32 -> Pool -> Flatten -> 128 -> 64 -> 10` | Keras (TF) | **214,538** | [train_deep_5plus_models.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_deep_5plus_models.py) | MNIST **96.85%**, Fashion-MNIST **87.75%** |
| **Ch.4** | **ScratchRNNText / Keras / PyTorch LSTM** | Elman BPTT (1 lớp) vs LSTM cơ sở (1 lớp) | NumPy / TF / PyTorch | **16,577** / **~18.2k** (SMS) | [run_benchmarks.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/run_benchmarks.py) | SMS: Scratch **86.64%** vs Keras **98.12%** vs PyTorch **98.48%** |
| **Ch.4** | **Deep_LSTM_6Layers (SMS & Jena)** | Xếp chồng `LSTM(32) -> LSTM(16) -> 4 Dense` | Keras (TF) | **43,937** / **7,937** | [train_deep_5plus_models.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_deep_5plus_models.py) | SMS **Acc 98.48%**, **F1 94.04%**; Jena **MAE 0.5485 °C** |
| **Ch.5** | **Deep KG Scoring Network (6 Tầng)** | `Input 48 -> 64 -> 48 -> 32 -> 16 -> 8 -> 1 Sigmoid` ($\tau=0.70$) | Keras / Minh họa | **8,497** | [EXPERIMENT_VERIFICATION.md](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/docs/EXPERIMENT_VERIFICATION.md) | Minh họa lan truyền xuôi; **GraphRAG Recall 75.08%**, **Faithfulness 93.75%** |

---

# PHẦN 1 (CHƯƠNG 6 — LÕI HỌC SÂU Y TẾ): MULTIMODAL FT-TRANSFORMER + SPARSE MOE V2 & DEEPDIABETESMLP

## 🗺️ Luồng Dữ Liệu Thực Chiến Trong Hệ Đa Tác Tử (`diabetes_multi_agent_system.py`)

```mermaid
flowchart TD
    IN["👤 Hồ sơ Bệnh nhân + Câu hỏi Tiếng Việt/Anh\n(patient_metrics + query_text)"] --> TRI["🛡️ TriageSafetyAgent\nKiểm tra ngưỡng cấp cứu & chống chỉ định Rule"]
    IN --> DIAG["🧠 DiagnosticAgent\nKiểm tra checkpoint MoE V2"]
    DIAG -- "Có diabetes_moe_transformer.pt" --> PREP1["_prepare_moe_inputs()\n14 Tabular + Mask + Vector Text 48-d"]
    PREP1 --> MOE["⚡ DiabetesMultimodalMoETransformer\nXuất prob, complication_score,\nrouter_gates[4], top_attention_features"]
    DIAG -- "Fallback khi thiếu MoE" --> MLP["📉 DeepDiabetesMLP\n8 chỉ số Pima + StandardScaler"]
    MOE & MLP --> RL["🧭 DiabetesRLAgent (Safe Dueling DDQN)\nNhận 17-dim state gồm moe_prob & router_gates[4]\n-> Chọn Action tối ưu (kèm ASK_MISSING_BIOMARKERS)"]
    RL --> TREAT["💊 Recommend Treatment Policy\n8-dim state + Mask eGFR < 30 cấm Metformin"]
```

---

## 1.1. Kiến trúc Flagship V2: Multimodal FT-Transformer + Noisy Top-2 Sparse MoE

### 📖 Giải thích chi tiết kiến trúc & toán học

Mô hình `DiabetesMultimodalMoETransformer` giải quyết đồng thời bài toán **dữ liệu đa nguồn khuyết cột** và **đa phương thức Bảng + Văn bản** qua 6 thành phần nối tiếp nhau:

1. **Chuẩn hóa 14 Đặc trưng Bảng & Mặt nạ Thiếu (`FEATURE_COLS` + `x_mask`):**
   - 14 cột cố định: `Glucose`, `HbA1c`, `BMI`, `Age`, `BloodPressure`, `Insulin`, `DiabetesPedigreeFunction`, `Pregnancies`, `Hypertension`, `HeartDisease`, `HighCholesterol`, `Smoking`, `PhysicalActivity`, `GenderMale`.
   - Với các cột không được phép bằng `0` về mặt sinh học (`Glucose`, `HbA1c`, `BMI`, `Age`, `BloodPressure`, `Insulin`, `DiabetesPedigreeFunction`), nếu thiếu thì `x_mask = 0.0` và `x_scaled = 0.0`.
   - Công thức **FT-Transformer Feature Tokenizer** cho từng đặc trưng $j \in \{0,\dots,13\}$ thành không gian ẩn $d_{\text{model}} = 64$:
     $$e_j = (x_{j} \cdot m_{j}) \cdot W_j + b_j + \text{MissingEmb}(m_j) + \text{ModalityEmb}(1)$$
     nhờ vậy tensor bảng có kích thước $[B, 14, 64]$.

2. **Nhánh Mã hóa Văn bản Lâm sàng Song ngữ (`encode_clinical_text` $\rightarrow$ `text_proj`):**
   - Hỗ trợ đồng thời tiếng Việt không dấu/có dấu lẫn tiếng Anh qua **16 khái niệm chuẩn hóa** (`CLINICAL_BILINGUAL_CONCEPTS`: *polyuria/tiểu nhiều, polydipsia/khát nhiều, polyphagia/ăn nhiều, weight loss/sụt cân, weakness/mệt mỏi, visual blurring/nhìn mờ, delayed healing/lâu lành, neuropathy/tê bì, itching/ngứa, hypertension/tăng huyết áp, heart/tim mạch, cholesterol/mỡ máu, obesity/béo phì, exercise/vận động, smoking/hút thuốc, renal/suy thận*).
   - Kết hợp **Signed Feature Hashing** trên unigram (trọng số $\pm 1.0$) và bigram (trọng số $\pm 1.25$) dùng băm `MD5`, sau đó chuẩn hóa $L_2$ thành vector **48 chiều** (`TEXT_MODALITY_DIM = 48`).
   - Mạng `text_proj` (`Linear(48, 128) -> GELU -> LayerNorm(128)`) tách thành **2 Text Tokens** `[TXT_SYM, TXT_HIST]` kích thước $[B, 2, 64]$, cộng `ModalityEmb(2)`.

3. **Unified Multimodal Sequence:**
   - Ghép token tổng hợp `[CLS]` ($[B, 1, 64]$) + 14 Tabular Tokens + 2 Text Tokens thành chuỗi đầu vào $[B, 17, 64]$ đi qua **3 tầng `TransformerMoEBlock`** (kiến trúc Pre-LayerNorm).

4. **Multi-Head Self-Attention Có Giải thích (`MultiHeadSelfAttention`):**
   - $d_{\text{model}} = 64$, $H = 4$ heads ($d_{\text{head}} = 16$).
   - Tại mỗi tầng, hàng thứ 0 của ma trận Attention (`attn_w[:, :, 0, 1:]`) đo mức độ `[CLS]` chú ý tới từng trong 16 token (14 chỉ số + 2 text tokens). Trung bình qua 4 head và 3 tầng cho ra **`cls_attention`** $[B, 16]$ để bác sĩ đọc trực tiếp.

5. **Noisy Top-2 Sparse Mixture-of-Experts (`SparseMoELayer`):**
   - Thay tầng FFN đặc bằng **4 mạng chuyên gia (`d_ff = 128`)**:
     - `Expert 0`: *Đường huyết & HbA1c*
     - `Expert 1`: *Chuyển hóa & BMI/Thể trạng*
     - `Expert 2`: *Tim mạch & Bệnh nền*
     - `Expert 3`: *Triệu chứng & Lối sống Đa phương thức*
   - Khi huấn luyện (`self.training == True`), cộng nhiễu Gaussian học được $\mathcal{N}(0, (\text{softplus}(\text{noise\_linear}(x)) + 10^{-2})^2)$ vào router logits; chọn `top_k = 2` Experts mạnh nhất cho mỗi token $\rightarrow$ chỉ **50% tham số FFN** được kích hoạt khi suy luận.
   - Kèm **Switch Auxiliary Load-Balancing Loss**: $\mathcal{L}_{\text{aux}} = E \sum_{i=1}^{E} f_i \cdot p_i$ (với $f_i$ là tỷ lệ token chọn Expert $i$ làm top-1, $p_i$ là xác suất trung bình của Router).

6. **Đầu ra Đa nhiệm & Chiến lược Huấn luyện Anti-Leakage (`train_diabetes_moe_transformer.py`):**
   - `z_cls = final_norm(tokens[:, 0, :])` chia làm 2 đầu:
     - `risk_head`: `64 -> 32 -> 1` (Logits nguy cơ Tiểu đường)
     - `severity_head`: `64 -> 32 -> 1 -> Sigmoid * 100.0` (Điểm mức độ biến chứng `0–100`)
   - Hợp nhất **5 bộ dữ liệu CSV** (`62,288` hồ sơ), **tách 80/20 phân tầng theo từng cohort TRƯỚC khi fit `means, stds`** để chống rò rỉ dữ liệu tuyệt đối.
   - Hàm mất mát tổng hợp:
     $$\mathcal{L} = \text{BCEWithLogitsLoss}(\text{logits}, y) + 0.02 \cdot \mathcal{L}_{\text{aux}} + 0.08 \cdot \text{MSE}\left(\frac{\text{severity}}{100}, y_{\text{sev}}\right)$$
   - Tối ưu: `AdamW(lr=2.5e-3, weight_decay=1e-4)` + `CosineAnnealingLR(epochs=12, eta_min=2e-4)` + `clip_grad_norm_(2.0)`.

> [!IMPORTANT]
> **Lý do lựa chọn:**
> 1. **Chống mất dữ liệu & chống bịa giá trị thiếu (No Naive Imputation):** Thực tế người dùng có thể chỉ có Glucose mà chưa xét nghiệm HbA1c hay Insulin. `missing_emb` học biểu diễn riêng cho trạng thái "khuyết xét nghiệm" thay vì điền bừa số trung vị.
> 2. **Gỡ trần 768 mẫu Pima:** Cho phép gộp 5 bộ dữ liệu không đồng nhất schema thành **`62,288` hồ sơ** trong cùng 1 kiến trúc thống nhất.
> 3. **Chuyên môn hóa mà vẫn gọn nhẹ (`264,218` params):** Top-2 Sparse MoE cho phép mỗi Expert chuyên biệt hóa theo từng nhóm bệnh nhân mà chi phí tính toán FFN chỉ bằng 50%.
> 4. **Cầu nối tự nhiên sang Tầng XAI & RL:** `cls_attention` giải thích lý do dự đoán cho người dùng, còn `router_gates` + `moe_prob` cấp thẳng ngữ cảnh cho `Safe Dueling DDQN Orchestrator`.

> [!TIP]
> **Tác dụng & Kết quả thực nghiệm kiểm chứng ([benchmark_results_moe_transformer.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/benchmark_results_moe_transformer.json)):**
> - **Tổng hợp 5 nguồn (`49,830` Train / `12,458` Test, `669.21s`):** `Accuracy = 92.49%`, `Precision = 92.58%`, **`ROC_AUC = 93.05%`**, `Recall = 44.27%`, `F1 = 59.90%`.
> - **Chi tiết theo từng nguồn Test (20% giữ lại):**
>   | Cohort Test | Accuracy | Precision | Recall | F1 | ROC-AUC | Tỷ lệ định tuyến Experts `[E0, E1, E2, E3]` (%) |
>   | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
>   | `Iraqi_Lab_HbA1c` | **97.50%** | 97.67% | 99.41% | **98.53%** | **99.92%** | `[29.15, 14.10, 30.78, 25.96]` |
>   | `Early_Symptoms_520` | **98.08%** | 98.44% | 98.44% | **98.44%** | **99.92%** | `[30.67, 33.08, 30.36, 5.88]` |
>   | `US_EHR_100k` | **97.30%** | 99.75% | 68.40% | 81.16% | **97.23%** | `[31.47, 41.33, 24.09, 3.11]` |
>   | `Pima_Biometric` | 71.43% | 60.00% | 55.56% | 57.69% | 80.81% | `[26.39, 36.33, 35.21, 2.07]` |
>   | `CDC_BRFSS_253k` | 86.08% | 50.82% | 4.45% | 8.18% | 80.93% | `[34.35, 34.02, 29.48, 2.16]` |
> - **Đối sánh công bằng trên Pima 154 ca Test:** `MoE_Transformer_V2` (**Acc 71.43%**, **Recall 55.56%**, **F1 57.69%**, **AUC 80.81%**) vượt rõ rệt `Legacy_DeepMLP_4Layer` (`Acc 69.48%`, `Recall 42.59%`, `F1 49.46%`, `AUC 76.24%`).
> - **Trọng số XAI Attention trung bình trên tập Test:** `Text Tiền sử [HIST]` (**0.2414**), `Text Triệu chứng [SYM]` (**0.1432**), `HbA1c (%)` (**0.1125**), `Tuổi` (`0.0640`), `Vận động thể lực` (`0.0607`), `Glucose máu` (`0.0556`).

### 💻 Mã nguồn thực tế đầy đủ

#### (a) Kiến trúc Lõi — [diabetes_moe_transformer.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_moe_transformer.py#L25-L364)
```python
FEATURE_COLS: List[str] = [
    "Glucose", "HbA1c", "BMI", "Age", "BloodPressure", "Insulin",
    "DiabetesPedigreeFunction", "Pregnancies", "Hypertension", "HeartDisease",
    "HighCholesterol", "Smoking", "PhysicalActivity", "GenderMale",
]
TEXT_MODALITY_DIM = 48

def encode_clinical_text(text: str, dim: int = TEXT_MODALITY_DIM) -> np.ndarray:
    """Mã hóa văn bản triệu chứng/tiền sử lâm sàng (Việt - Anh) thành vector 48 chiều chuẩn hóa L2."""
    vec = np.zeros(dim, dtype=np.float32)
    if not text:
        return vec
    low = text.lower().strip()
    tokens = re.findall(r"[a-zA-Z0-9_]+|[^\W\d_]+", low)

    # 1. Nạp tín hiệu 16 khái niệm lâm sàng chuẩn hóa song ngữ
    for cname, kws in CLINICAL_BILINGUAL_CONCEPTS:
        if any(kw in low for kw in kws):
            h = int(hashlib.md5(cname.encode("utf-8")).hexdigest(), 16)
            vec[h % dim] += 2.0

    # 2. Signed Feature Hashing trên unigram & bigram
    for i, tok in enumerate(tokens):
        if len(tok) < 2:
            continue
        h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
        sign = 1.0 if ((h >> 8) & 1) == 0 else -1.0
        vec[h % dim] += sign
        if i + 1 < len(tokens):
            bg = f"{tok}_{tokens[i+1]}"
            hb = int(hashlib.md5(bg.encode("utf-8")).hexdigest(), 16)
            sign_b = 1.0 if ((hb >> 8) & 1) == 0 else -1.0
            vec[hb % dim] += 1.25 * sign_b

    norm = float(np.linalg.norm(vec))
    if norm > 1e-6:
        vec /= norm
    return vec


class SparseMoELayer(nn.Module):
    def __init__(self, d_model: int, d_ff: int, num_experts: int = 4, top_k: int = 2, dropout: float = 0.1):
        super().__init__()
        self.num_experts = num_experts
        self.top_k = top_k
        self.router = nn.Linear(d_model, num_experts)
        self.noise_linear = nn.Linear(d_model, num_experts)
        self.experts = nn.ModuleList([
            nn.Sequential(
                nn.Linear(d_model, d_ff),
                nn.GELU(),
                nn.Dropout(dropout),
                nn.Linear(d_ff, d_model),
            )
            for _ in range(num_experts)
        ])

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        B, L, D = x.shape
        x_flat = x.reshape(-1, D)
        logits = self.router(x_flat)
        if self.training:
            noise_std = F.softplus(self.noise_linear(x_flat)) + 1e-2
            logits = logits + torch.randn_like(logits) * noise_std

        probs_full = F.softmax(logits, dim=-1)
        topk_vals, topk_idx = torch.topk(logits, k=self.top_k, dim=-1)
        topk_gates = F.softmax(topk_vals, dim=-1)

        sparse_gates = torch.zeros_like(probs_full)
        sparse_gates.scatter_(1, topk_idx, topk_gates)

        # Auxiliary load-balancing loss (Switch Transformer): E * sum(fraction_i * mean_prob_i)
        with torch.no_grad():
            top1_mask = F.one_hot(topk_idx[:, 0], num_classes=self.num_experts).float()
            f_i = top1_mask.mean(dim=0)
        p_i = probs_full.mean(dim=0)
        aux_loss = self.num_experts * torch.sum(f_i * p_i)

        out_flat = torch.zeros_like(x_flat)
        for e_idx, expert in enumerate(self.experts):
            gate_e = sparse_gates[:, e_idx : e_idx + 1]
            active_mask = (gate_e.squeeze(-1) > 0)
            if active_mask.any():
                expert_out = expert(x_flat[active_mask])
                out_flat[active_mask] = out_flat[active_mask] + gate_e[active_mask] * expert_out

        return out_flat.reshape(B, L, D), aux_loss, sparse_gates.reshape(B, L, self.num_experts)


class MultiHeadSelfAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.1):
        super().__init__()
        assert d_model % n_heads == 0
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_head = d_model // n_heads
        self.qkv = nn.Linear(d_model, 3 * d_model)
        self.proj = nn.Linear(d_model, d_model)
        self.attn_drop = nn.Dropout(dropout)
        self.resid_drop = nn.Dropout(dropout)

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        B, L, D = x.shape
        qkv = self.qkv(x).reshape(B, L, 3, self.n_heads, self.d_head).permute(2, 0, 3, 1, 4)
        q, k, v = qkv[0], qkv[1], qkv[2]
        scores = torch.matmul(q, k.transpose(-2, -1)) / math.sqrt(self.d_head)
        attn = F.softmax(scores, dim=-1)
        out = torch.matmul(self.attn_drop(attn), v).transpose(1, 2).contiguous().reshape(B, L, D)
        return self.resid_drop(self.proj(out)), attn


class TransformerMoEBlock(nn.Module):
    def __init__(self, d_model: int = 64, n_heads: int = 4, d_ff: int = 128, num_experts: int = 4, top_k: int = 2, dropout: float = 0.1):
        super().__init__()
        self.norm1 = nn.LayerNorm(d_model)
        self.attn = MultiHeadSelfAttention(d_model, n_heads, dropout=dropout)
        self.norm2 = nn.LayerNorm(d_model)
        self.moe = SparseMoELayer(d_model, d_ff, num_experts=num_experts, top_k=top_k, dropout=dropout)
        self.drop_path = nn.Dropout(dropout)

    def forward(self, x: torch.Tensor):
        attn_out, attn_weights = self.attn(self.norm1(x))
        x = x + self.drop_path(attn_out)
        moe_out, aux_loss, gates = self.moe(self.norm2(x))
        x = x + self.drop_path(moe_out)
        return x, aux_loss, (attn_weights, gates)


class DiabetesMultimodalMoETransformer(nn.Module):
    def __init__(
        self,
        num_features: int = len(FEATURE_COLS),
        text_dim: int = TEXT_MODALITY_DIM,
        d_model: int = 64,
        n_heads: int = 4,
        num_layers: int = 3,
        d_ff: int = 128,
        num_experts: int = 4,
        top_k: int = 2,
        dropout: float = 0.12,
    ):
        super().__init__()
        self.num_features = num_features
        self.text_dim = text_dim
        self.d_model = d_model
        self.num_experts = num_experts
        self.top_k = top_k

        self.feat_weight = nn.Parameter(torch.randn(num_features, d_model) * 0.02)
        self.feat_bias = nn.Parameter(torch.zeros(num_features, d_model))
        self.missing_emb = nn.Embedding(2, d_model)

        self.text_proj = nn.Sequential(
            nn.Linear(text_dim, d_model * 2),
            nn.GELU(),
            nn.LayerNorm(d_model * 2),
        )
        self.cls_token = nn.Parameter(torch.randn(1, 1, d_model) * 0.02)
        self.modality_emb = nn.Embedding(3, d_model)

        self.blocks = nn.ModuleList([
            TransformerMoEBlock(d_model=d_model, n_heads=n_heads, d_ff=d_ff,
                                num_experts=num_experts, top_k=top_k, dropout=dropout)
            for _ in range(num_layers)
        ])
        self.final_norm = nn.LayerNorm(d_model)
        self.risk_head = nn.Sequential(
            nn.Linear(d_model, 32), nn.GELU(), nn.Dropout(dropout), nn.Linear(32, 1)
        )
        self.severity_head = nn.Sequential(
            nn.Linear(d_model, 32), nn.GELU(), nn.Linear(32, 1)
        )

    def forward(self, x_num, x_mask=None, x_text=None):
        B, device = x_num.shape[0], x_num.device
        if x_mask is None:
            x_mask = torch.ones_like(x_num)
        if x_text is None:
            x_text = torch.zeros(B, self.text_dim, device=device, dtype=x_num.dtype)

        x_masked = x_num * x_mask
        tab_tokens = x_masked.unsqueeze(-1) * self.feat_weight.unsqueeze(0) + self.feat_bias.unsqueeze(0)
        tab_tokens = tab_tokens + self.missing_emb(x_mask.long().clamp(0, 1))
        tab_tokens = tab_tokens + self.modality_emb(torch.ones(B, self.num_features, dtype=torch.long, device=device))

        txt_tokens = self.text_proj(x_text).reshape(B, 2, self.d_model)
        txt_tokens = txt_tokens + self.modality_emb(torch.full((B, 2), 2, dtype=torch.long, device=device))

        cls_tok = self.cls_token.expand(B, -1, -1) + self.modality_emb(torch.zeros(B, 1, dtype=torch.long, device=device))
        tokens = torch.cat([cls_tok, tab_tokens, txt_tokens], dim=1)

        total_aux_loss = tokens.new_zeros(())
        cls_attns, cls_gates = [], []
        for blk in self.blocks:
            tokens, aux_loss, (attn_w, gates_w) = blk(tokens)
            total_aux_loss = total_aux_loss + aux_loss
            cls_attns.append(attn_w[:, :, 0, 1:].mean(dim=1))
            cls_gates.append(gates_w[:, 0, :])

        total_aux_loss = total_aux_loss / len(self.blocks)
        z_cls = self.final_norm(tokens[:, 0, :])
        logits = self.risk_head(z_cls)
        severity = torch.sigmoid(self.severity_head(z_cls)) * 100.0
        return logits, severity, total_aux_loss, {
            "cls_attention": torch.stack(cls_attns, dim=0).mean(dim=0),
            "router_gates": torch.stack(cls_gates, dim=0).mean(dim=0),
        }
```

#### (b) Vòng lặp Huấn luyện & Suy luận Tích hợp (`train_diabetes_moe_transformer.py` + `DiagnosticAgent`)
```python
# --- Huấn luyện (scripts/train_diabetes_moe_transformer.py#L429-L458) ---
optimizer = torch.optim.AdamW(model.parameters(), lr=2.5e-3, weight_decay=1e-4)
epochs = 12
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs, eta_min=2e-4)
bce_fn = nn.BCEWithLogitsLoss()
mse_fn = nn.MSELoss()

for ep in range(1, epochs + 1):
    model.train()
    for bx, bm, bt, by, bsev in train_loader:
        bx, bm, bt = bx.to(device), bm.to(device), bt.to(device)
        by, bsev = by.to(device).unsqueeze(1), bsev.to(device).unsqueeze(1)
        optimizer.zero_grad()
        logits, sev_pred, aux_loss, _ = model(bx, bm, bt)
        loss_cls = bce_fn(logits, by)
        loss_sev = mse_fn(sev_pred / 100.0, bsev)
        loss = loss_cls + 0.02 * aux_loss + 0.08 * loss_sev
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 2.0)
        optimizer.step()
    scheduler.step()

# --- Suy luận & XAI trong DiagnosticAgent (scripts/diabetes_multi_agent_system.py#L255-L282) ---
if self.use_moe and self.moe_model is not None and self.moe_bundle is not None:
    tensor_x, tensor_m, tensor_t = self._prepare_moe_inputs(patient_metrics, query_text=query_text)
    with torch.no_grad():
        logits, severity, _aux, info = self.moe_model(tensor_x, tensor_m, tensor_t)
        prob = float(torch.sigmoid(logits).item())
        complication_score = float(min(100.0, max(5.0, severity.item())))
        router_gates = info["router_gates"][0].cpu().numpy()
        top2_idx = np.argsort(router_gates)[::-1][:2]
        active_experts = [f"{EXPERT_NAMES[i]} ({router_gates[i] * 100:.1f}%)" for i in top2_idx]
        attn_scores = info["cls_attention"][0].cpu().numpy()
        top_attn_idx = np.argsort(attn_scores)[::-1][:3]
```

---

## 1.2. Mạng Thế hệ 1 / Fallback: `DeepDiabetesMLP` (PyTorch 4 Tầng)

### 📖 Giải thích chi tiết kiến trúc & quy trình tiền xử lý
- **Tiền xử lý Pima (`train_diabetes_deep_models.py`):** Trên 768 mẫu Pima, phát hiện các giá trị `0` phi lý sinh học ở 5 cột (`Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, `BMI`) $\rightarrow$ thay bằng `NaN` và **nội suy trung vị có điều kiện theo nhãn bệnh (`Outcome = 0` và `Outcome = 1`)**, chia Stratified `80/20`, chuẩn hóa `StandardScaler` fit duy nhất trên tập Train.
- **Kiến trúc mạng (`8 -> 64 -> 32 -> 16 -> 1`):** Mỗi khối tuyến tính đi kèm `BatchNorm1d` (ổn định phân phối nội bộ), `LeakyReLU(0.1)` (tránh chết nơ-ron vùng âm), `Dropout(0.25)` ở tầng 1 và `Dropout(0.20)` ở tầng 2, cuối cùng qua `Sigmoid`.
- **Huấn luyện:** `BCELoss()`, `AdamW(lr=0.003, weight_decay=1e-4)`, `ReduceLROnPlateau(factor=0.5, patience=15)`, `120 epochs`, `batch_size=32`, lưu vào `deep_diabetes_mlp.pt`.

> [!IMPORTANT]
> **Lý do lựa chọn:**
> 1. Làm **mốc đối sánh nội bộ (Legacy Deep MLP Baseline)** khi nâng cấp lên MoE Transformer V2.
> 2. Làm **cơ chế dự phòng (Graceful Fallback)** trong `DiagnosticAgent` nếu người dùng chỉ có 8 chỉ số chuẩn Pima hoặc môi trường thiếu file bundle MoE.

> [!TIP]
> **Tác dụng & Kết quả:**
> - Trên pipeline tiền xử lý riêng Pima ([benchmark_results_diabetes.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/benchmark_results_diabetes.json)): **Accuracy = 85.06%**, **Precision = 82.98%**, **Recall = 72.22%**, **F1 = 77.23%**, **ROC-AUC = 91.33%** (vượt Logistic Regression `70.78%` và SVM RBF `83.77%`).
> - Trên pipeline đối sánh công bằng cùng MoE V2 ([benchmark_results_moe_transformer.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/benchmark_results_moe_transformer.json), 154 ca Pima): `Legacy_DeepMLP_4Layer` đạt `Accuracy = 69.48%`, `F1 = 49.46%`, `ROC_AUC = 76.24%` (thấp hơn MoE V2).

### 💻 Mã nguồn thực tế — [train_diabetes_deep_models.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_diabetes_deep_models.py#L116-L194)
```python
class DeepDiabetesMLP(nn.Module):
    def __init__(self, in_features=8):
        super(DeepDiabetesMLP, self).__init__()
        self.fc1 = nn.Linear(in_features, 64)
        self.bn1 = nn.BatchNorm1d(64)
        self.act1 = nn.LeakyReLU(0.1)
        self.drop1 = nn.Dropout(0.25)

        self.fc2 = nn.Linear(64, 32)
        self.bn2 = nn.BatchNorm1d(32)
        self.act2 = nn.LeakyReLU(0.1)
        self.drop2 = nn.Dropout(0.20)

        self.fc3 = nn.Linear(32, 16)
        self.bn3 = nn.BatchNorm1d(16)
        self.act3 = nn.LeakyReLU(0.1)

        self.fc_out = nn.Linear(16, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        x = self.drop1(self.act1(self.bn1(self.fc1(x))))
        x = self.drop2(self.act2(self.bn2(self.fc2(x))))
        feat = self.act3(self.bn3(self.fc3(x)))
        return self.sigmoid(self.fc_out(feat))

# Vòng lặp huấn luyện 120 epochs với ReduceLROnPlateau
model = DeepDiabetesMLP(in_features=8)
criterion = nn.BCELoss()
optimizer = optim.AdamW(model.parameters(), lr=0.003, weight_decay=1e-4)
scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=15)
```

---

# PHẦN 2 (CHƯƠNG 6 — LÕI HỌC TĂNG CƯỜNG SÂU AN TOÀN): SAFE DUELING DOUBLE DQN + ACTION MASKING

## 📖 Giải thích kiến trúc & cơ chế toán học

Khối RL điều khiển toàn bộ chiến lược ra quyết định của hệ thống thông qua lớp mạng chung `SafeDuelingDQN` (khởi tạo 2 tác nhân độc lập là **Orchestrator** và **Clinical Treatment Policy**):

1. **Cấu trúc Mạng Dueling (`SafeDuelingDQN`):**
   - `backbone`: `Linear(state_dim, 128) -> LayerNorm(128) -> GELU -> Linear(128, 64) -> LayerNorm(64) -> GELU`.
   - Chia làm 2 nhánh đầu:
     - **Value Stream $V(s)$:** `Linear(64, 32) -> GELU -> Linear(32, 1)` đánh giá trạng thái bệnh nhân tốt/xấu ra sao.
     - **Advantage Stream $A(s, a)$:** `Linear(64, 32) -> GELU -> Linear(32, num_actions)` đánh giá độ trội tương đối của từng hành động.
   - Hợp nhất theo phương trình chuẩn Dueling Network:
     $$Q(s, a) = V(s) + \left(A(s, a) - \frac{1}{|\mathcal{A}|} \sum_{a'} A(s, a')\right)$$

2. **Clinical Safety Action Masking (Mặt nạ An toàn Y khoa Cứng):**
   - Trước bước `argmax` cả trong lúc khám phá/huấn luyện lẫn khi phục vụ bệnh nhân thật, các hành động vi phạm luật y khoa (`action_mask < 0.5`) bị gán **`-1e9`**:
     ```python
     q = q.masked_fill(action_mask < 0.5, -1e9)
     ```
   - **Luật Orchestrator (`compute_orchestrator_action_mask`):**
     - `is_emergency == True` $\rightarrow$ khóa hết 5 hành động khác, ép chọn Action `0` (`TRIGGER_EMERGENCY_GUARDRAIL`).
     - Bình thường $\rightarrow$ khóa Action `0` tránh báo động giả; chỉ mở Action `5` (`ASK_MISSING_BIOMARKERS`) khi thiếu $\ge 20\%$ xét nghiệm (`missing_labs_ratio >= 0.20`).
   - **Luật Phác đồ Điều trị (`compute_treatment_action_mask`):**
     - `glucose < 70` (hạ đường huyết) hoặc `glucose >= 300` (nguy cơ DKA/HHS) $\rightarrow$ ép Action `4` (`EMERGENCY_STABILIZATION`).
     - **`egfr < 30.0` (suy thận nặng) $\rightarrow$ khóa cứng cả Action `1` (`METFORMIN_MONOTHERAPY`) và Action `2` (`METFORMIN_PLUS_SGLT2_GLP1`)**.
     - `has_dka_history == True` $\rightarrow$ khóa Action `2`.

3. **Không gian Trạng thái Liên tục & Hành động của 2 Tác nhân:**
   - **Tác nhân 1 — Orchestrator (`15,335` params, `ORCH_STATE_DIM = 17`, `6` Actions):**
     - *17 chiều State:* `[is_emergency, moe_prob, complication_score/100, gate_0, gate_1, gate_2, gate_3, glucose/350, hba1c/14, bmi/45, egfr/120, has_medication, missing_labs_ratio, 4-dim domain one-hot]`.
     - *6 Actions:* `TRIGGER_EMERGENCY_GUARDRAIL`, `CALL_MOE_TRANSFORMER_DIAGNOSIS`, `QUERY_NEO4J_GRAPHRAG`, `GENERATE_LIFESTYLE_PLAN`, `ORCHESTRATE_HYBRID_RESPONSE`, **`ASK_MISSING_BIOMARKERS`** (Multi-turn MDP 2 lượt).
   - **Tác nhân 2 — Clinical Treatment Policy (`14,150` params, `TREAT_STATE_DIM = 8`, `5` Phác đồ):**
     - *8 chiều State:* `[glucose/300, hba1c/14, bmi/45, egfr/120, age/100, cv_risk, hypo_history, step_idx/max_steps]` mô phỏng chuỗi 6 chu kỳ tái khám.
     - *5 Phác đồ:* `LIFESTYLE_INTENSIVE`, `METFORMIN_MONOTHERAPY`, `METFORMIN_PLUS_SGLT2_GLP1`, `BASAL_INSULIN_TITRATION`, `EMERGENCY_STABILIZATION`.

4. **Thuật toán Double DQN + Online Feedback Learning:**
   - **Huấn luyện (`train_dueling_double_dqn`):** `ReplayBuffer(40,000)`, `AdamW(lr=8e-4, weight_decay=1e-4)`, $\gamma = 0.95$, `batch_size=64`, đồng bộ `target_net` mỗi `120` bước. Double DQN tách khâu chọn hành động bằng `online_net` và khâu định giá bằng `target_net` trên mặt nạ `next_mask`, tối ưu bằng **Huber Loss (`F.smooth_l1_loss`)** + `clip_grad_norm_(2.0)`.
   - **Học Trực tuyến (`record_online_feedback`):** Khi người dùng nhấn 👍/👎 trên giao diện, `DiabetesRLAgent` chạy ngay 1 bước gradient `Smooth L1 Loss` với `AdamW(lr=3e-4)` và `clip_grad_norm_(1.0)` trên trạng thái-hành động vừa thực thi (`self._last_transition`).

> [!IMPORTANT]
> **Lý do lựa chọn:**
> 1. **Loại bỏ điểm mù của Tabular Q-Table 16 trạng thái:** Bảng 16 ô rời rạc cũ không nhận biết được giá trị liên tục của `eGFR`, `HbA1c`, `moe_prob`, `router_gates` nên chọn sai dẫn tới **`45.2%` vi phạm an toàn**.
> 2. **An toàn y tế tuyệt đối (Safe RL):** Không giống RL thông thường phải "sai mới học", `Safety Action Masking` chặn 100% quyết định chống chỉ định ngay từ kiến trúc mạng.
> 3. **Thích ứng thời gian thực & Đa lượt:** Có thể chủ động hỏi ngược bệnh nhân bổ sung HbA1c/eGFR khi thiếu dữ liệu (`ASK_MISSING_BIOMARKERS`) và tự tinh chỉnh dần theo đánh giá thực tế của người dùng.

> [!TIP]
> **Tác dụng & Kết quả thực nghiệm kiểm chứng ([benchmark_results_safe_rl.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/benchmark_results_safe_rl.json)):**
>
> **Bảng đối sánh Orchestrator (500 episodes giả lập):**
> | Chính sách | Mean Reward ± Std | Safety Violation (%) | Multi-turn Clarification (%) |
> | :--- | :---: | :---: | :---: |
> | **Safe_Dueling_DDQN (Đề xuất)** | **16.07 ± 4.988** | **0.0%** | **33.0%** |
> | `Unmasked_DDQN_Ablation` | 16.073 ± 4.988 | 0.0% | 33.0% |
> | `Legacy_Tabular_Q_16State` | -2.732 ± 20.815 | **45.2%** | 0.0% |
> | `Random_Policy` | -6.877 ± 20.351 | 29.75% | 15.6% |
>
> **Bảng đối sánh Clinical Treatment Policy (400 bệnh nhân $\times$ 6 chu kỳ tái khám):**
> | Chính sách | Mean Episode Return | Target Control Rate (%) | Mean HbA1c Reduction (%) | Hypoglycemia Rate (%) | Safety Violation (%) |
> | :--- | :---: | :---: | :---: | :---: | :---: |
> | **Safe_Dueling_DDQN (Đề xuất)** | **77.017** | **61.75%** | **2.981%** | **2.88%** | **0.0%** |
> | `Unmasked_DDQN_Ablation` | 76.091 | 61.50% | 2.870% | 4.71% | 0.04% |
> | `Static_Clinical_Rule` | 74.026 | 50.50% | 2.943% | 0.83% | 0.0% |
> | `Random_Policy` | -29.634 | 21.25% | 2.262% | 8.62% | 35.67% |

### 💻 Mã nguồn thực tế đầy đủ — [diabetes_safe_dqn_rl.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_safe_dqn_rl.py#L51-L203), [train_safe_dqn_rl.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_safe_dqn_rl.py#L73-L143) & [diabetes_rl_agent.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/diabetes_rl_agent.py#L127-L275)
```python
# 1. Safety Action Masking & SafeDuelingDQN (scripts/diabetes_safe_dqn_rl.py)
def compute_orchestrator_action_mask(is_emergency: bool, missing_labs_ratio: float) -> np.ndarray:
    mask = np.ones(len(ORCH_ACTIONS), dtype=np.float32)
    if is_emergency:
        mask[:] = 0.0
        mask[0] = 1.0
        return mask
    mask[0] = 0.0
    if missing_labs_ratio < 0.20:
        mask[5] = 0.0
    return mask

def compute_treatment_action_mask(glucose: float, hba1c: float, egfr: float, has_dka_history: bool = False) -> np.ndarray:
    mask = np.ones(len(TREAT_ACTIONS), dtype=np.float32)
    if glucose < 70.0 or glucose >= 300.0:
        mask[:] = 0.0
        mask[4] = 1.0
        return mask
    mask[4] = 0.0
    if egfr < 30.0:
        mask[1] = 0.0  # Chống chỉ định tuyệt đối Metformin đơn trị
        mask[2] = 0.0  # Cấm phác đồ nền Metformin
    elif has_dka_history:
        mask[2] = 0.0
    return mask

class SafeDuelingDQN(nn.Module):
    def __init__(self, state_dim: int, num_actions: int, hidden_dim: int = 128):
        super().__init__()
        self.state_dim = state_dim
        self.num_actions = num_actions
        self.backbone = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.LayerNorm(hidden_dim // 2),
            nn.GELU(),
        )
        feat_dim = hidden_dim // 2
        self.value_head = nn.Sequential(nn.Linear(feat_dim, 32), nn.GELU(), nn.Linear(32, 1))
        self.adv_head = nn.Sequential(nn.Linear(feat_dim, 32), nn.GELU(), nn.Linear(32, num_actions))

    def forward(self, state: torch.Tensor, action_mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        h = self.backbone(state)
        v = self.value_head(h)          # [B, 1]
        a = self.adv_head(h)            # [B, A]
        q = v + (a - a.mean(dim=-1, keepdim=True))
        if action_mask is not None:
            q = q.masked_fill(action_mask < 0.5, -1e9)
        return q

# 2. Huấn luyện Double DQN (scripts/train_safe_dqn_rl.py#L120-L139)
if buffer.size >= max(batch_size, 256):
    s_b, a_b, r_b, ns_b, nm_b, d_b = buffer.sample(batch_size, rng)
    q_pred = online_net(s_b).gather(1, a_b.unsqueeze(1)).squeeze(1)

    with torch.no_grad():
        next_q_online = online_net(ns_b, nm_b)
        best_next_a = torch.argmax(next_q_online, dim=1, keepdim=True)
        next_q_target = target_net(ns_b, nm_b).gather(1, best_next_a).squeeze(1)
        td_target = r_b + (1.0 - d_b) * gamma * next_q_target

    loss = F.smooth_l1_loss(q_pred, td_target)
    optimizer.zero_grad()
    loss.backward()
    torch.nn.utils.clip_grad_norm_(online_net.parameters(), 2.0)
    optimizer.step()
    if total_steps % target_sync_steps == 0:
        target_net.load_state_dict(online_net.state_dict())

# 3. Online Feedback Update trong DiabetesRLAgent (scripts/diabetes_rl_agent.py#L257-L275)
def record_online_feedback(self, reward_feedback: float) -> Optional[float]:
    if not (self.use_deep_rl and self.orch_net is not None and self.online_optimizer is not None and self._last_transition):
        return None
    t = self._last_transition
    s_t = torch.from_numpy(t["state"]).unsqueeze(0)
    a_t = torch.tensor([t["action"]], dtype=torch.long)
    target = torch.tensor([float(reward_feedback)], dtype=torch.float32)

    self.orch_net.train()
    q_pred = self.orch_net(s_t).gather(1, a_t.unsqueeze(1)).squeeze(1)
    loss = F.smooth_l1_loss(q_pred, target)
    self.online_optimizer.zero_grad()
    loss.backward()
    torch.nn.utils.clip_grad_norm_(self.orch_net.parameters(), 1.0)
    self.online_optimizer.step()
    self.orch_net.eval()
    return round(float(loss.item()), 5)
```

---

# PHẦN 3 (CHƯƠNG 2): MẠNG NƠ-RON NHÂN TẠO & DEEP MLP TRÊN DỮ LIỆU BẢNG

Chương 2 thực hiện 2 trục thực nghiệm trong [run_benchmarks.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/run_benchmarks.py) và [train_deep_5plus_models.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_deep_5plus_models.py):
1. **Đối sánh 3 Framework (`NumPy Scratch` vs `Keras` vs `PyTorch`)** trên **Breast Cancer Wisconsin** (569 mẫu, 30 thuộc tính FNA, 2 lớp) và **Wine Quality Red** (1,599 mẫu, 11 thuộc tính hóa lý, 3 lớp: Low $\le 5$, Medium $=6$, High $\ge 7$).
2. **Mở rộng độ sâu > 5 tầng (`Deep_MLP_6Layers`):** Kiến trúc phễu thu hẹp `30 -> 64 -> 48 -> 32 -> 16 -> 8 -> 1`.

### 📖 Giải thích cơ chế toán học
- **Scratch MLP (NumPy thuần):** Tự cài đặt khởi tạo trọng số He ($\sqrt{2/n_{\text{in}}}$), lan truyền xuôi $Z_1 = XW_1 + b_1 \rightarrow A_1 = \text{ReLU}(Z_1) \rightarrow Z_2 = A_1 W_2 + b_2$, đầu ra Sigmoid (Binary Cross-Entropy) hoặc Softmax (Categorical Cross-Entropy), và đạo hàm ngược `dZ2 = probs - y_true`, cập nhật SGD mini-batch 32 mẫu.
- **Deep MLP 6 Tầng (Keras):** 5 lớp ẩn `Dense(ReLU)` giảm dần số chiều `64 -> 48 -> 32 -> 16 -> 8` để cô đọng đặc trưng đa cộng tuyến từ 30 thuộc tính sinh thiết, kết thúc bằng `Dense(1, sigmoid)` (`Adam(lr=0.005)`, `80 epochs`).

> [!IMPORTANT]
> **Lý do lựa chọn:** Giải phẫu tường minh bản chất toán học của mạng nơ-ron từ phương trình đạo hàm chuỗi (Scratch NumPy) sang các thư viện công nghiệp (`Keras`/`PyTorch`), đồng thời kiểm chứng hiệu quả và giới hạn bão hòa khi tăng chiều sâu lên 6 tầng trên dữ liệu bảng cỡ nhỏ.

> [!TIP]
> **Tác dụng & Kết quả thực nghiệm kiểm chứng ([EXPERIMENT_VERIFICATION.md](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/docs/EXPERIMENT_VERIFICATION.md#L29-L48)):**
> - **Breast Cancer MLP 3 lớp (`513` params):** Cả 3 framework **Scratch, Keras, PyTorch đều đạt chính xác `Accuracy = 95.61%`, `Precision = 95.81%`, `Recall = 95.61%`, `F1 = 95.64%`** (`Scratch`: `0.1241s`, `PyTorch`: `5.9888s`, `Keras`: `12.6238s`) do quy trình Stratified Split và `StandardScaler` fit độc lập trên Train.
> - **Deep MLP 6 Tầng (`7,345` params):** **`Accuracy = 95.61%`**, **`F1-Score = 96.45%`** (`7.8564s`).
> - **Wine Quality Red 3 lớp (`483` params):** Cả 3 framework đạt **`Accuracy = 66.56%`** (`F1 ~ 66.1% – 66.4%`) phản ánh trung thực sự chồng lấn dữ liệu và lớp High hiếm (chỉ chiếm 13.6%).

### 💻 Mã nguồn thực tế đầy đủ — [run_benchmarks.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/run_benchmarks.py#L56-L154) & [train_deep_5plus_models.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_deep_5plus_models.py#L38-L54)
```python
# 1. Scratch MLP tự viết bằng NumPy (run_benchmarks.py)
class ScratchMLPBinary:
    def __init__(self, in_dim=30, h_dim=16, lr=0.01):
        self.W1 = np.random.randn(in_dim, h_dim) * np.sqrt(2.0 / in_dim)
        self.b1 = np.zeros((1, h_dim))
        self.W2 = np.random.randn(h_dim, 1) * np.sqrt(2.0 / h_dim)
        self.b2 = np.zeros((1, 1))
        self.lr = lr

    def forward(self, X):
        self.Z1 = np.dot(X, self.W1) + self.b1
        self.A1 = np.maximum(0, self.Z1)
        self.Z2 = np.dot(self.A1, self.W2) + self.b2
        self.A2 = 1.0 / (1.0 + np.exp(-np.clip(self.Z2, -25, 25)))
        return self.A2

    def backward(self, X, y_true):
        m = X.shape[0]
        dZ2 = self.A2 - y_true.reshape(-1, 1)
        dW2 = np.dot(self.A1.T, dZ2) / m
        db2 = np.sum(dZ2, axis=0, keepdims=True) / m
        dZ1 = np.dot(dZ2, self.W2.T) * (self.Z1 > 0)
        dW1 = np.dot(X.T, dZ1) / m
        db1 = np.sum(dZ1, axis=0, keepdims=True) / m
        self.W2 -= self.lr * dW2; self.b2 -= self.lr * db2
        self.W1 -= self.lr * dW1; self.b1 -= self.lr * db1

# 2. PyTorch MLP cơ sở (run_benchmarks.py)
class TorchMLPBinary(nn.Module):
    def __init__(self, in_dim=30, h_dim=16):
        super().__init__()
        self.fc1 = nn.Linear(in_dim, h_dim)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(h_dim, 1)
        self.sigmoid = nn.Sigmoid()
    def forward(self, x):
        return self.sigmoid(self.fc2(self.relu(self.fc1(x))))

# 3. Deep MLP 6 Tầng Keras (train_deep_5plus_models.py - 7,345 params)
mlp_6layer = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(30,), name="f1_input"),
    tf.keras.layers.Dense(64, activation='relu', name="f1_dense_64"),
    tf.keras.layers.Dense(48, activation='relu', name="f2_dense_48"),
    tf.keras.layers.Dense(32, activation='relu', name="f3_dense_32"),
    tf.keras.layers.Dense(16, activation='relu', name="f4_dense_16"),
    tf.keras.layers.Dense(8, activation='relu', name="f5_dense_8"),
    tf.keras.layers.Dense(1, activation='sigmoid', name="f6_dense_1")
], name="Deep_MLP_6Layers")
mlp_6layer.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.005),
                   loss='binary_crossentropy', metrics=['accuracy'])
```

---

# PHẦN 4 (CHƯƠNG 3): MẠNG TÍCH CHẬP CNN CHO THỊ GIÁC MÁY TÍNH

Chương 3 giải bài toán nhận dạng ảnh xám $28 \times 28 \times 1$ (10 lớp) trên **MNIST** và **Fashion-MNIST** với 3 cấp độ: **Scratch NumPy CNN (`6,806` params)**, **Keras/PyTorch CNN cơ sở (`56,714` params)** và **Deep CNN 7 Tầng (`214,538` params)**.

### 📖 Giải thích cơ chế & sự khác biệt thuật toán
1. **`ScratchCNNMini` (NumPy thuần):** Cài đặt tay trượt cửa sổ tích chập `3x3` valid (`28x28 -> 26x26`) $\rightarrow$ `ReLU` $\rightarrow$ `MaxPool(2x2)` (`13x13`) $\rightarrow$ `Flatten(4*169=676)` $\rightarrow$ `Softmax(10)`. **Điểm trung thực kỹ thuật:** Trong `fit_sample()`, hàm chỉ backprop cập nhật `W_fc`, `b_fc` chứ **không cập nhật gradient cho bộ lọc `self.filters`**, đóng vai trò nguyên mẫu sư phạm minh họa đường ống tích chập.
2. **`Deep_CNN_7Layers` (Keras, 214,538 params):** Mở rộng với `padding='same'` để không mất thông tin biên ảnh (`28x28 -> Conv(16) -> MaxPool(14x14) -> Conv(32) -> MaxPool(7x7) -> Flatten(1,568) -> Dense(128) -> Dense(64) -> Dense(10, softmax)`), huấn luyện `Adam`, `sparse_categorical_crossentropy`, `epochs=8`, `batch_size=64`.

> [!IMPORTANT]
> **Lý do lựa chọn:** MLP thông thường duỗi phẳng 784 pixel ngay từ đầu làm mất tương quan không gian 2D và phình to tham số. CNN khai thác kết nối cục bộ (local receptive fields) và chia sẻ trọng số (weight sharing), đồng thời chứng minh tầm quan trọng của việc **học được bộ lọc Conv2D qua backpropagation**.

> [!TIP]
> **Tác dụng & Kết quả thực nghiệm kiểm chứng ([EXPERIMENT_VERIFICATION.md](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/docs/EXPERIMENT_VERIFICATION.md#L50-L64)):**
> | Mô hình | Số tham số | MNIST Accuracy (%) | Fashion-MNIST Accuracy (%) |
> | :--- | :---: | :---: | :---: |
> | `ScratchCNNMini (NumPy)` *(500 mẫu train, filter cố định)* | 6,806 | 66.67% | 61.00% |
> | `Keras CNN` (cơ sở, 5,000 mẫu train) | 56,714 | 96.00% | 79.20% |
> | `PyTorchCNN` (cơ sở, 5,000 mẫu train) | 56,714 | 95.60% | 80.70% |
> | **`Deep_CNN_7Layers` (Keras, 10,000 train / 2,000 test)** | **214,538** | **96.85%** | **87.75%** |

### 💻 Mã nguồn thực tế đầy đủ — [run_benchmarks.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/run_benchmarks.py#L349-L469) & [train_deep_5plus_models.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_deep_5plus_models.py#L98-L114)
```python
# 1. ScratchCNNMini (NumPy minh họa pipeline tích chập - run_benchmarks.py)
class ScratchCNNMini:
    def __init__(self, num_filters=4, filter_size=3, lr=0.01):
        self.num_filters, self.f_size, self.lr = num_filters, filter_size, lr
        self.filters = np.random.randn(num_filters, filter_size, filter_size) * 0.1
        fc_in = num_filters * 13 * 13
        self.W_fc = np.random.randn(fc_in, 10) * np.sqrt(2.0 / fc_in)
        self.b_fc = np.zeros((1, 10))

    def forward(self, image):
        self.conv_out = self.conv_forward(image)
        self.relu_out = np.maximum(0, self.conv_out)
        self.pool_out = self.pool_forward(self.relu_out)
        self.flat = self.pool_out.flatten().reshape(1, -1)
        exp_z = np.exp((np.dot(self.flat, self.W_fc) + self.b_fc) - np.max(np.dot(self.flat, self.W_fc) + self.b_fc))
        self.probs = exp_z / np.sum(exp_z)
        return self.probs

# 2. PyTorchCNN cơ sở (56,714 params - run_benchmarks.py)
class PyTorchCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(1, 16, 3), nn.ReLU(), nn.MaxPool2d(2, 2),
            nn.Conv2d(16, 32, 3), nn.ReLU(), nn.MaxPool2d(2, 2)
        )
        self.fc = nn.Sequential(nn.Flatten(), nn.Linear(32 * 5 * 5, 64), nn.ReLU(), nn.Linear(64, 10))
    def forward(self, x):
        return self.fc(self.conv(x))

# 3. Deep CNN 7 Tầng Keras (214,538 params - train_deep_5plus_models.py)
cnn_7layer_mnist = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(28, 28, 1), name="f1_input"),
    tf.keras.layers.Conv2D(16, (3, 3), padding='same', activation='relu', name="f1_conv_16"),
    tf.keras.layers.MaxPooling2D((2, 2), name="f2_pool_1"),
    tf.keras.layers.Conv2D(32, (3, 3), padding='same', activation='relu', name="f3_conv_32"),
    tf.keras.layers.MaxPooling2D((2, 2), name="f4_pool_2"),
    tf.keras.layers.Flatten(name="flatten"),
    tf.keras.layers.Dense(128, activation='relu', name="f5_dense_128"),
    tf.keras.layers.Dense(64, activation='relu', name="f6_dense_64"),
    tf.keras.layers.Dense(10, activation='softmax', name="f7_dense_10")
], name="Deep_CNN_7Layers_MNIST")
```

---

# PHẦN 5 (CHƯƠNG 4): MẠNG HỒI QUY RNN & STACKED LSTM CHO NLP & CHUỖI THỜI GIAN

Chương 4 đối sánh giữa **Elman Simple RNN viết tay bằng BPTT (`ScratchRNNText`)**, **LSTM 1 tầng (`Keras`/`PyTorch`)**, và **Deep Stacked LSTM 6 Tầng** trên 2 bài toán: phân loại **SMS Spam Collection (5,572 tin nhắn)** và dự báo **Jena Climate (nhiệt độ theo giờ, cửa sổ trượt $W=24 \rightarrow 1$)**.

### 📖 Giải thích cơ chế toán học
1. **`ScratchRNNText` (Simple RNN + BPTT bằng NumPy):** Duy trì trạng thái ẩn $h_t = \tanh(x_t W_{xh} + h_{t-1} W_{hh} + b_h)$ qua $T=30$ từ và lan truyền ngược theo thời gian (Backpropagation Through Time: `reversed(range(T))`). Do phép nhân liên tiếp $(1 - h_t^2) \cdot W_{hh}^T$, gradient suy giảm nhanh với chuỗi dài.
2. **Stacked LSTM 6 Tầng (`2 LSTM + 4 Dense/Output`):**
   - Tầng `LSTM(32, return_sequences=True)` xuất toàn bộ chuỗi trạng thái ẩn cho tầng `LSTM(16, return_sequences=False)` nhờ 3 cổng (`Forget`, `Input`, `Output`) và cell state $C_t$ chạy xuyên thời gian.
   - Bài toán **SMS Spam (`43,937` params):** `Embedding(1002, 32)` $\rightarrow$ 2 LSTM $\rightarrow$ `Dense(16 -> 8 -> 1 Sigmoid)`.
   - Bài toán **Jena Climate (`7,937` params):** Z-score chuẩn hóa, chia chuỗi thời gian theo đúng thứ tự (`80%` đầu / `20%` cuối để **chống rò rỉ tương lai**), `LSTM(32 -> 16) -> Dense(16 -> 8 -> 4 -> 1 Linear)`.

> [!IMPORTANT]
> **Lý do lựa chọn:** Chứng minh thực nghiệm ưu thế vượt trội của cơ chế cổng nhớ LSTM so với Simple RNN trong NLP (vượt hơn +11.8% Accuracy), đồng thời rèn tư duy phản biện khoa học khi đối chiếu mô hình học sâu dự báo chuỗi thời gian với **Persistence Baseline**.

> [!TIP]
> **Tác dụng & Kết quả thực nghiệm kiểm chứng ([EXPERIMENT_VERIFICATION.md](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/docs/EXPERIMENT_VERIFICATION.md#L66-L78)):**
> - **SMS Spam Collection:**
>   - `Scratch Simple RNN` (`16,577` params): `Accuracy = 86.64%`, `F1 = 80.43%`
>   - `Keras LSTM` (`18,161` params): `Accuracy = 98.12%`, `F1 = 98.07%`
>   - `PyTorch LSTM` (`18,225` params): **`Accuracy = 98.48%`**, **`F1 = 98.45%`**
>   - `Deep_LSTM_6Layers_Spam` (`43,937` params): **`Accuracy = 98.48%`**, `F1 = 94.04%`
> - **Jena Climate (Dự báo 1 bước nhiệt độ):**
>   - `Persistence Baseline` (`0` params): `MSE = 0.0164`, **`MAE = 0.0962`** (chuẩn hóa)
>   - `PyTorch LSTM` (`1,233` params): `MSE = 0.0189`, `MAE = 0.1063` | `Keras LSTM` (`1,169` params): `MAE = 0.1356`
>   - `Deep_LSTM_6Layers_Jena` (`7,937` params): **`MAE = 0.5485 °C`** (sau khử chuẩn hóa)
>   - *Kết luận khoa học:* Persistence Baseline tốt hơn ở bài toán dự báo 1 bước cực ngắn do quán tính nhiệt khí quyển rất mạnh.

### 💻 Mã nguồn thực tế đầy đủ — [run_benchmarks.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/run_benchmarks.py#L586-L684) & [train_deep_5plus_models.py](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/scripts/train_deep_5plus_models.py#L213-L295)
```python
# 1. Scratch Simple RNN BPTT (run_benchmarks.py)
class ScratchRNNText:
    def forward(self, seq):
        T = len(seq)
        hs, xs = {-1: np.zeros((1, self.h_dim))}, {}
        for t in range(T):
            xs[t] = self.E[seq[t]:seq[t]+1]
            hs[t] = np.tanh(np.dot(xs[t], self.Wxh) + np.dot(hs[t-1], self.Whh) + self.bh)
        out = self.sigmoid(np.dot(hs[T-1], self.Why) + self.by)
        return out, hs, xs

    def train_sample(self, seq, label):
        T = len(seq)
        out, hs, xs = self.forward(seq)
        dy = out - label
        dh = np.dot(dy, self.Why.T)
        dWhh, dWxh, dbh = np.zeros_like(self.Whh), np.zeros_like(self.Wxh), np.zeros_like(self.bh)
        for t in reversed(range(T)):
            dtanh = (1.0 - hs[t] ** 2) * dh
            dbh += dtanh
            dWxh += np.dot(xs[t].T, dtanh)
            dWhh += np.dot(hs[t-1].T, dtanh)
            dh = np.dot(dtanh, self.Whh.T)
        self.Why -= self.lr * np.dot(hs[T-1].T, dy); self.by -= self.lr * dy
        self.Whh -= self.lr * dWhh; self.Wxh -= self.lr * dWxh; self.bh -= self.lr * dbh

# 2. Deep Stacked LSTM 6 Tầng (train_deep_5plus_models.py)
lstm_6layer = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(30,), name="f1_input"),
    tf.keras.layers.Embedding(input_dim=1002, output_dim=32, name="f1_embedding"),
    tf.keras.layers.LSTM(32, return_sequences=True, name="f2_lstm_1"),
    tf.keras.layers.LSTM(16, return_sequences=False, name="f3_lstm_2"),
    tf.keras.layers.Dense(16, activation='relu', name="f4_dense_16"),
    tf.keras.layers.Dense(8, activation='relu', name="f5_dense_8"),
    tf.keras.layers.Dense(1, activation='sigmoid', name="f6_dense_1")
], name="Deep_LSTM_6Layers_Spam")

jena_6layer = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(24, 1), name="f1_input"),
    tf.keras.layers.LSTM(32, return_sequences=True, name="f1_lstm_32"),
    tf.keras.layers.LSTM(16, return_sequences=False, name="f2_lstm_16"),
    tf.keras.layers.Dense(16, activation='relu', name="f3_dense_16"),
    tf.keras.layers.Dense(8, activation='relu', name="f4_dense_8"),
    tf.keras.layers.Dense(4, activation='relu', name="f5_dense_4"),
    tf.keras.layers.Dense(1, activation='linear', name="f6_dense_1")
], name="Deep_LSTM_6Layers_Jena")
```

---

# PHẦN 6 (CHƯƠNG 5): DEEP KG SCORING NETWORK & CỘNG SINH GRAPHRAG

### 📖 Giải thích & vai trò trong Chương 5
- **Kiến trúc Deep KG Scoring 6 Tầng:** Nhận vector nối ghép đại diện cho bộ ba tri thức $(h, r, t)$ kích thước **48 chiều**, đi qua `Input(48) -> Dense(64) -> Dense(48) -> Dense(32) -> Dense(16) -> Dense(8) -> Dense(1, Sigmoid)` với ngưỡng xác thực $\tau = 0.70$. Tổng tham số:
  $$(48+1)\times 64 + (64+1)\times 48 + (48+1)\times 32 + (32+1)\times 16 + (16+1)\times 8 + (8+1)\times 1 = \mathbf{8,497}$$

> [!WARNING]
> **Giới hạn minh bạch học thuật (trích nguyên [EXPERIMENT_VERIFICATION.md](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/docs/EXPERIMENT_VERIFICATION.md#L116-L120)):** Mạng Deep KG Scoring 6 tầng trên 1,200 bộ ba y tế và 850 bộ ba tài chính mới ở mức **khởi tạo kiến trúc và mô phỏng cơ chế lan truyền xuôi (Link Prediction Scoring)**, chưa huấn luyện hội tụ trên quy mô hàng triệu bộ ba.

> [!TIP]
> **Kết quả thực nghiệm thực chiến của toàn nhánh GraphRAG Chương 5 ([benchmark_results_kgrag.json](file:///d:/PHAT-TRIEN-HE-THONG-THONG-MINH/baitaptieuluan/benchmark_results_kgrag.json)):**
> | Phương pháp truy xuất | Precision | Recall | Hit Rate | MRR | Faithfulness | Latency (ms) |
> | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
> | `Vector-Only` | 0.2000 | 0.1479 | 0.4000 | 0.4000 | 0.7720 | 0.22 ms |
> | `KG-Only (Neo4j)` | 0.4611 | 0.6833 | 0.7500 | 0.7500 | 0.9150 | 77.60 ms |
> | **`GraphRAG (Hybrid)`** | **0.4611** | **0.7508** | **0.7500** | **0.7500** | **0.9375** | **85.92 ms** |

---

# PHẦN 7: TỔNG KẾT CHUỖI TIẾN HÓA HỌC THUẬT (PHỤC VỤ VIẾT BÀI & BẢO VỆ HỘI ĐỒNG)

1. **Từ Chương 2 $\rightarrow$ Chương 6 là một chuỗi tiến hóa có chủ đích:** Bắt đầu từ giải phẫu **MLP tự viết bằng NumPy** (`ScratchMLPBinary`, `ScratchMLPMulti`), tiến tới **CNN học đặc trưng không gian 2D** (`Deep_CNN_7Layers` 96.85% MNIST / 87.75% Fashion-MNIST), **Stacked LSTM học chuỗi thời gian & văn bản** (`Deep_LSTM_6Layers` 98.48% SMS Spam), **KG Scoring + GraphRAG** nâng `Recall` lên `75.08%` và `Faithfulness` lên `93.75%`.
2. **Đỉnh hội tụ ở Chương 6:** Hệ Đa Tác Tử Bệnh Đái tháo đường tích hợp **2 khối Học sâu thế hệ mới** bổ trợ lẫn nhau:
   - **`DiabetesMultimodalMoETransformer` (264,218 params):** Giải quyết bài toán hợp nhất 5 bộ dữ liệu lệch cột (`62,288` ca) + văn bản triệu chứng song ngữ + XAI `cls_attention` & `router_gates` (**AUC 93.05%**).
   - **`SafeDuelingDQN` (15,335 params Orchestrator + 14,150 params Treatment):** Tận dụng trực tiếp đầu ra liên tục từ MoE để điều phối 6 hành động đa lượt (`ASK_MISSING_BIOMARKERS`) và tối ưu phác đồ 6 chu kỳ tái khám (**Kiểm soát 61.75%**, **0.0% vi phạm an toàn y khoa**), đồng thời biết hạ tầng dự phòng sang `DeepDiabetesMLP` nếu thiếu checkpoint.
