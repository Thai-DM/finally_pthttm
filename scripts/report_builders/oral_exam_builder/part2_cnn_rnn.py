# -*- coding: utf-8 -*-
"""
Part 2: CNN, RNN and LSTM (Questions 11 - 18)
Phong cách: Giải thích trực quan từng khái niệm (CNN là gì, RNN/Hidden State, Vanishing, LSTM 3 cổng...)
kèm code thực tế từ scripts/run_benchmarks.py & notebooks/.
"""

QUESTIONS_PART2 = [
    {
        "id": 11,
        "category": "2. CNN, RNN and LSTM",
        "question_en": "Explain the architecture of a Convolutional Neural Network (CNN). What are convolutional layers, filters, feature maps, activation functions, and pooling layers?",
        "question_vi": "Giải thích kiến trúc Mạng nơ-ron tích chập (CNN). Nêu vai trò tầng tích chập, bộ lọc (filters), bản đồ đặc trưng (feature maps), hàm kích hoạt và tầng gộp (pooling).",
        "theory": {
            "points": [
                ("Định nghĩa CNN (Convolutional Neural Network là gì?)",
                 "CNN là loại mạng nơ-ron chuyên trị **dữ liệu dạng lưới không gian như hình ảnh 2D**. Nếu dùng mạng MLP thông thường duỗi thẳng một bức ảnh nhỏ `28×28` thành hàng ngang, mạng sẽ làm mất hết thông tin điểm nào cạnh điểm nào và phình to hàng triệu trọng số. Thay vào đó, CNN dùng các **khung cửa sổ nhỏ (như kính lúp) trượt khắp bức ảnh** để dò đường nét rồi mới tổng hợp lại để phân loại."),
                ("Vai trò từng thành phần trong kiến trúc CNN",
                 "• **Tầng tích chập (Convolutional Layer):** Là tầng chứa các bộ lọc nhỏ trượt trên ảnh, giúp giữ nguyên cấu trúc 2D trên-dưới-trái-phải và dùng chung trọng số nên rất nhẹ.\n"
                 "• **Bộ lọc (Filters / Kernels):** Là ma trận trọng số nhỏ (thường `3×3`) chuyên săn tìm một họa tiết riêng — ví dụ một bộ lọc chuyên tìm nét ngang, bộ lọc khác chuyên tìm đường cong.\n"
                 "• **Bản đồ đặc trưng (Feature Maps):** Là tấm bản đồ kết quả sau khi kéo một bộ lọc đi qua hết ảnh: chỗ nào trên ảnh khớp với nét mà bộ lọc tìm kiếm thì trên Feature Map sáng rực giá trị cao.\n"
                 "• **Hàm kích hoạt (Activation Function — ReLU = max(0, x)):** Giữ lại phần đặc trưng dương có ích, cắt bỏ tín hiệu âm (`= 0`) và giúp mạng học được các hình dạng phi tuyến phức tạp.\n"
                 "• **Tầng gộp (Pooling Layer — ví dụ MaxPooling 2×2):** Lấy con số lớn nhất trong mỗi ô `2×2` để thu gọn ảnh đi một nửa mỗi chiều (giảm 4 lần số điểm), vừa tính toán nhanh hơn vừa giúp ảnh dịch nhẹ 1–2 pixel máy vẫn nhận ra.")
            ],
            "oral_cheat_sheet": "CNN là mạng chuyên xử lý ảnh bằng cách trượt các bộ lọc nhỏ 3×3 khắp ảnh để giữ nguyên không gian 2D và tiết kiệm trọng số. Filter là khuôn mẫu dò nét; Feature Map là bản đồ kết quả sau khi dò; ReLU giữ tín hiệu dương tạo tính phi tuyến; MaxPooling 2×2 thu nhỏ kích thước giúp tính nhanh và bớt nhạy với xê dịch vị trí."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/run_benchmarks.py & notebooks/Chuong3_CNN.ipynb",
            "component": "class PyTorchCNN(nn.Module) (dòng 450–468) & ScratchCNNMini (dòng 349–423)",
            "snippet": """# PyTorch CNN phân loại ảnh 28x28 MNIST / Fashion-MNIST (run_benchmarks.py, dòng 450-468):
class PyTorchCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(1, 16, 3), nn.ReLU(), nn.MaxPool2d(2, 2),
            nn.Conv2d(16, 32, 3), nn.ReLU(), nn.MaxPool2d(2, 2)
        )
        self.fc = nn.Sequential(
            nn.Flatten(), nn.Linear(32 * 5 * 5, 64), nn.ReLU(), nn.Linear(64, 10)
        )""",
            "demo_guide": "Mở scripts/run_benchmarks.py dòng 450–468 (hoặc notebooks/Chuong3_CNN.ipynb Cell 5) chỉ 2 cụm Conv2d -> ReLU -> MaxPool2d thu ảnh 28×28 xuống 32 bản đồ đặc trưng 5×5 rồi Flatten phân loại 10 lớp."
        }
    },
    {
        "id": 12,
        "category": "2. CNN, RNN and LSTM",
        "question_en": "Explain how a convolution operation works. Describe the roles of kernel size, stride, padding, and the number of filters.",
        "question_vi": "Giải thích cách phép tích chập (convolution) hoạt động. Mô tả vai trò của kích thước nhân (kernel size), bước nhảy (stride), phần đệm (padding) và số lượng bộ lọc (number of filters).",
        "theory": {
            "points": [
                ("Định nghĩa & Cách phép tích chập (Convolution) hoạt động",
                 "Phép tích chập hoạt động như lấy một **khung mặt nạ nhỏ (Kernel)** đặt lên từng vùng vuông của bức ảnh: tại mỗi vị trí, ta **nhân từng cặp ô đè lên nhau rồi cộng tất cả kết quả lại thành 1 con số duy nhất**, sau đó trượt khung sang phải và xuống dưới cho tới hết ảnh."),
                ("Công thức tính kích thước Feature Map đầu ra",
                 "Với ảnh cạnh `W`, kích thước nhân `K`, phần đệm `P`, bước nhảy `S`:\n"
                 "  `W_ra = [(W - K + 2·P) / S] + 1` (lấy phần nguyên dưới).\n"
                 "• *Ví dụ trong code của nhóm:* Ảnh `28×28`, nhân `K = 3`, `P = 0`, `S = 1` -> ra đúng `(28 - 3 + 0)/1 + 1 = 26×26`."),
                ("Vai trò 4 tham số điều khiển phép tích chập",
                 "• **Kernel size (kích thước nhân, ví dụ 3×3):** Quyết định kích thước khung kính lúp. Nhân `3×3` nhỏ gọn, khi xếp chồng nhiều tầng sẽ bao quát được vùng rộng mà ít tham số hơn nhân to `7×7`.\n"
                 "• **Stride S (bước nhảy):** Số pixel mỗi lần trượt qua. `S = 1` quét kỹ từng pixel; `S = 2` nhảy cóc 2 pixel làm kích thước bản đồ đầu ra giảm một nửa.\n"
                 "• **Padding P (đệm viền số 0):** Nếu không đệm (`Valid`, P=0), các pixel ở góc/mép ảnh chỉ bị quét qua đúng 1 lần nên dễ mất thông tin viền và ảnh bị co nhỏ dần. Thêm viền số 0 quanh ảnh (`Same padding`) giúp giữ nguyên kích thước ảnh và dò kỹ cả vùng rìa.\n"
                 "• **Number of filters (Số bộ lọc):** Số lượng họa tiết khác nhau mà tầng đó tìm kiếm cùng lúc (ví dụ dùng 16 bộ lọc ở Conv1 và 32 bộ lọc ở Conv2 để thu được 16 rồi 32 bản đồ đặc trưng chồng lên nhau).")
            ],
            "oral_cheat_sheet": "Tích chập đặt khung kernel lên từng vùng ảnh, nhân từng ô tương ứng rồi cộng tổng thành một giá trị trên feature map, với cỡ ra bằng [(W - K + 2P)/S] + 1. Kernel size quy định độ rộng vùng quét; Stride là bước trượt; Padding đệm số 0 quanh rìa để bảo toàn viền và giữ kích thước; Number of filters là số bản đồ nét thu được."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/run_benchmarks.py",
            "component": "ScratchCNNMini.conv_forward() (dòng 360–369)",
            "snippet": """# Tự cài đặt phép trượt tích chập 2D (K=3, S=1, P=0) trong run_benchmarks.py:
def conv_forward(self, image):
    h, w = image.shape
    out_h, out_w = h - self.f_size + 1, w - self.f_size + 1   # 28 - 3 + 1 = 26
    output = np.zeros((self.num_filters, out_h, out_w))
    for f in range(self.num_filters):
        for i in range(out_h):
            for j in range(out_w):
                patch = image[i:i+self.f_size, j:j+self.f_size]
                output[f, i, j] = np.sum(patch * self.filters[f])  # Nhân từng ô rồi cộng tổng""",
            "demo_guide": "Mở scripts/run_benchmarks.py dòng 360–369 chỉ đúng 2 dòng `patch * self.filters[f]` và `np.sum(...)` để thầy cô thấy bản chất toán học của tích chập."
        }
    },
    {
        "id": 13,
        "category": "2. CNN, RNN and LSTM",
        "question_en": "Why are CNNs effective for image classification? Explain how a CNN learns features at different levels, from basic patterns to complex structures.",
        "question_vi": "Tại sao CNN hiệu quả cho phân loại ảnh? Giải thích cách CNN học đặc trưng phân cấp từ các mẫu cơ bản tới cấu trúc phức tạp.",
        "theory": {
            "points": [
                ("3 lý do giúp CNN vượt trội hoàn toàn so với MLP trên ảnh",
                 "1. **Nắm bắt lân cận tự nhiên (Local Connectivity):** Trong ảnh, các điểm ảnh đứng sát nhau mới tạo thành nét bút hay viền áo; CNN xử lý từng vùng lân cận `3×3` thay vì nối bừa pixel góc trên trái với góc dưới phải.\n"
                 "2. **Chia sẻ trọng số (Weight Sharing — cực kỳ tiết kiệm):** Một bộ lọc dò cạnh đứng chỉ tốn `9` trọng số nhưng phát hiện được cạnh đứng ở MỌI nơi trên ảnh -> giảm hàng trăm lần nguy cơ Overfitting.\n"
                 "3. **Bất biến dịch chuyển nhẹ (Translation Invariance):** Nhờ kết hợp Conv + MaxPooling, chữ số '5' hay chiếc giày nhích lệch vài pixel thì máy vẫn nhận diện đúng."),
                ("Cơ chế học phân cấp từ Thấp lên Cao (Hierarchical Feature Learning)",
                 "• **Tầng nông (Conv1):** Vùng nhìn nhỏ, mới học được **đặc trưng cơ bản thô sơ** như cạnh thẳng, đường chéo, ranh giới sáng – tối.\n"
                 "• **Tầng trung gian (Conv2 sau MaxPool):** Ghép nhiều đường nét cơ bản lại thành **chi tiết bộ phận** như góc bo, vòng tròn khép kín (đầu số `8`, `9`), cổ áo hoặc mũi giày.\n"
                 "• **Tầng sâu (Flatten -> Dense -> Softmax):** Kết nối các bộ phận lại để nhận diện **toàn bộ cấu trúc vật thể hoàn chỉnh** (ví dụ phân biệt số `3` với `8` trên MNIST, hay áo sơ mi với áo khoác trên Fashion-MNIST).")
            ],
            "oral_cheat_sheet": "CNN hiệu quả cho ảnh nhờ giữ được cấu trúc lân cận 2D, chia sẻ trọng số bộ lọc giúp nhẹ tham số chống học vẹt và ít bị ảnh hưởng khi vật thể xê dịch qua MaxPooling. Mạng học phân cấp từ thấp lên cao: tầng đầu bắt nét/cạnh đơn giản, tầng giữa ghép thành vòng cong/góc, tầng cuối nhận diện cả chữ số hoặc vật thể hoàn chỉnh."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/run_benchmarks.py & figures/chuong3_cnn_curves_cm.png",
            "component": "PyTorchCNN (16 -> 32 filters) trên MNIST & Fashion-MNIST (dòng 450–555)",
            "snippet": """# Tầng 1 học 16 nét cơ bản -> Pool giảm 2x -> Tầng 2 học 32 cấu trúc bộ phận:
nn.Conv2d(1, 16, 3), nn.ReLU(), nn.MaxPool2d(2, 2),    # 28x28 -> 26x26 -> 13x13
nn.Conv2d(16, 32, 3), nn.ReLU(), nn.MaxPool2d(2, 2),   # 13x13 -> 11x11 -> 5x5""",
            "demo_guide": "Mở scripts/run_benchmarks.py dòng 450–555 và mở hình `figures/chuong3_cnn_curves_cm.png` chỉ ma trận nhầm lẫn và biểu đồ Loss tập MNIST."
        }
    },
    {
        "id": 14,
        "category": "2. CNN, RNN and LSTM",
        "question_en": "Describe the process of developing a CNN-based image classification application. Explain image preprocessing, training, validation, inference, and deployment.",
        "question_vi": "Mô tả quy trình phát triển một ứng dụng phân loại ảnh bằng CNN gồm tiền xử lý ảnh, huấn luyện, kiểm định, suy luận và triển khai.",
        "theory": {
            "points": [
                ("Quy trình 5 giai đoạn từ ảnh thô đến ứng dụng thực tế",
                 "1. **Tiền xử lý ảnh (Image Preprocessing):** Chuẩn hóa mọi ảnh về đúng cùng kích thước (`28×28`), cùng số kênh màu (1 kênh ảnh xám), chia giá trị điểm ảnh cho `255.0` để đưa về `[0, 1]` và sắp xếp đúng chiều Tensor (`(N, C, H, W)` trong PyTorch).\n"
                 "2. **Huấn luyện (Training):** Nạp mini-batch ảnh qua mạng `PyTorchCNN` (hoặc Keras Sequential), tính `CrossEntropyLoss` và tối ưu Adam (`lr = 0.001`).\n"
                 "3. **Kiểm định (Validation):** Theo dõi `Validation Loss` và `Confusion Matrix` từng epoch để chỉnh siêu tham số và biết cặp lớp nào hay bị nhầm lẫn (ví dụ Áo thun vs Áo khoác trên Fashion-MNIST).\n"
                 "4. **Suy luận (Inference):** Chuyển mô hình sang chế độ đánh giá `model.eval()` + `torch.no_grad()` (tắt Dropout), đưa ảnh mới qua mạng và dùng `argmax` chọn lớp có xác suất cao nhất.\n"
                 "5. **Triển khai (Deployment):** Lưu file mô hình (như `ch3_cnn_mnist.keras`, `ch3_cnn_fashion.keras`), nạp sẵn 1 lần lên RAM máy chủ và ép mọi ảnh người dùng tải lên đều đi qua **cùng một hàm tiền xử lý** như lúc huấn luyện.")
            ],
            "oral_cheat_sheet": "Quy trình 5 bước làm ứng dụng CNN: (1) Tiền xử lý chuẩn hóa kích thước 28×28 và chia 255 về [0,1]; (2) Huấn luyện với Adam & CrossEntropy; (3) Kiểm định bằng Val Loss và Confusion Matrix; (4) Suy luận ở chế độ eval() lấy nhãn argmax; (5) Triển khai giữ mô hình sẵn trong RAM và đồng bộ đúng pipeline xử lý ảnh."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/run_benchmarks.py & notebooks/Chuong3_CNN.ipynb",
            "component": "Training -> Validation -> Eval -> Save Model (dòng 444–556)",
            "snippet": """# Huấn luyện & Suy luận PyTorchCNN trong scripts/run_benchmarks.py (dòng 474-488):
loader_cnn_m = DataLoader(TensorDataset(
    torch.tensor(x_m_tr_sub, dtype=torch.float32).unsqueeze(1),  # [N, 1, 28, 28]
    torch.tensor(y_m_tr_sub, dtype=torch.long)
), batch_size=64, shuffle=True)
torch_cnn_m.eval()
with torch.no_grad():
    y_pred = torch.argmax(torch_cnn_m(x_test_t), dim=1).numpy()""",
            "demo_guide": "Mở notebooks/Chuong3_CNN.ipynb và scripts/run_benchmarks.py dòng 444–556 minh họa trọn pipeline từ tensor ảnh -> train -> vẽ biểu đồ `chuong3_cnn_curves_cm.png` -> lưu `.keras`."
        }
    },
    {
        "id": 15,
        "category": "2. CNN, RNN and LSTM",
        "question_en": "What is a Recurrent Neural Network (RNN)? Explain its hidden state and how information is propagated through a sequence.",
        "question_vi": "Mạng nơ-ron hồi quy (RNN) là gì? Giải thích trạng thái ẩn (hidden state) và cách thông tin truyền qua một chuỗi tuần tự.",
        "theory": {
            "points": [
                ("Định nghĩa Mạng nơ-ron hồi quy (RNN là gì?)",
                 "Trong mạng nơ-ron thường (MLP/CNN), các đầu vào được xem độc lập nhau, không có khái niệm 'trước – sau'. Nhưng với **câu văn bản hay chuỗi giá theo ngày**, thứ tự từ/ngày cực kỳ quan trọng (ví dụ *'Không hề tăng'* khác hẳn *'Tăng chứ không'*). **RNN** là mạng có **vòng lặp hồi quy (bộ nhớ)**: khi đọc bước hiện tại, nó giữ lại ký ức của những bước trước đó để hiểu đúng ngữ cảnh cả chuỗi."),
                ("Trạng thái ẩn (Hidden State h_t) là gì?",
                 "**Hidden State (`h_t`)** đóng vai trò như **'cuốn sổ ghi chú tóm tắt'** của mạng tính đến thời điểm `t`: mỗi khi đọc một từ mới (hay ngày mới) `x_t`, mạng mở lại dòng ghi chú cũ `h_{t-1}`, trộn với thông tin mới `x_t` để viết thành dòng tóm tắt mới `h_t`."),
                ("Cách thông tin truyền qua chuỗi tuần tự",
                 "Tại mỗi bước `t = 0, 1, ..., T-1`, mạng dùng **cùng một cặp trọng số** `(W_xh, W_hh)` lặp đi lặp lại:\n"
                 "  `h_t = tanh(x_t · W_xh + h_{t-1} · W_hh + b_h)`\n"
                 "Ở bước cuối `T`, bản tóm tắt `h_T` chứa thông tin tích lũy của cả chuỗi sẽ được đưa vào tầng ra (`Sigmoid` để phân loại tin Spam hay `Linear` để đoán giá ngày mai).")
            ],
            "oral_cheat_sheet": "RNN là mạng chuyên xử lý dữ liệu có thứ tự trước-sau như câu chữ hoặc chuỗi thời gian bằng cách dùng chung trọng số qua vòng lặp thời gian. Trạng thái ẩn h_t giống cuốn sổ ghi chú tóm tắt: ở mỗi bước t, mạng kết hợp đầu vào mới x_t với trí nhớ cũ h_{t-1} qua hàm tanh để cập nhật h_t và truyền tiếp tới cuối chuỗi."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/run_benchmarks.py & notebooks/Chuong4_RNN.ipynb",
            "component": "class ScratchRNNText (dòng 586–609)",
            "snippet": """# Elman RNN tự viết bằng NumPy trong scripts/run_benchmarks.py (dòng 600-609):
def forward(self, seq):
    T = len(seq); hs = {-1: np.zeros((1, self.h_dim))}; xs = {}
    for t in range(T):
        xs[t] = self.E[seq[t]:seq[t]+1]  # Lấy vector của từ thứ t
        hs[t] = np.tanh(np.dot(xs[t], self.Wxh) + np.dot(hs[t-1], self.Whh) + self.bh)
    return self.sigmoid(np.dot(hs[T-1], self.Why) + self.by), hs, xs""",
            "demo_guide": "Mở scripts/run_benchmarks.py dòng 586–609 (hoặc Chuong4_RNN.ipynb Cell 3) chỉ rõ dòng `hs[t]` nhận lại `hs[t-1]` trong vòng `for t in range(T)`."
        }
    },
    {
        "id": 16,
        "category": "2. CNN, RNN and LSTM",
        "question_en": "What are the vanishing gradient and exploding gradient problems in RNNs? Why do these problems affect long-term dependency learning?",
        "question_vi": "Vấn đề triệt tiêu gradient (vanishing gradient) và bùng nổ gradient (exploding gradient) trong RNN là gì? Vì sao chúng ảnh hưởng việc học phụ thuộc dài hạn?",
        "theory": {
            "points": [
                ("Bản chất vấn đề khi lan truyền ngược theo thời gian (BPTT)",
                 "Khi một câu văn dài 30–50 từ hoặc chuỗi thời gian dài 72 bước, muốn truyền tín hiệu sửa lỗi (gradient) từ cuối chuỗi về đầu chuỗi, thuật toán BPTT phải **nhân liên tiếp ma trận `W_hh` cùng đạo hàm `tanh'(z) ≤ 1` lặp lại 30–72 lần**."),
                ("1. Triệt tiêu Gradient (Vanishing Gradient) — 'Tin nhắn truyền miệng bị tắt ngấm'",
                 "• **Định nghĩa:** Nếu mỗi chặng đạo hàm nhân với một số nhỏ hơn 1 (ví dụ `0.5` nhân lặp 30 lần thì `0.5³⁰ ≈ 0,000000001`), tín hiệu sửa lỗi truyền về tới đầu chuỗi gần như **bằng 0**.\n"
                 "• **Hậu quả với học phụ thuộc dài hạn (Long-term dependency):** Trọng số liên kết với các từ ở đầu câu hầu như không được sửa -> SimpleRNN bị **'mất trí nhớ ngắn hạn'**, chỉ nhớ được vài từ cuối gần nhất chứ quên mất chủ ngữ/bối cảnh xa ở đầu chuỗi."),
                ("2. Bùng nổ Gradient (Exploding Gradient) — 'Quả cầu tuyết lăn thành bão'",
                 "• **Định nghĩa:** Ngược lại, nếu thành phần ma trận > 1 (ví dụ `2.0³⁰ ≈ 1 tỷ`), tín hiệu sửa lỗi nhân lặp sẽ phình to khổng lồ -> trọng số nhảy vọt thành vô cực (`NaN`) làm hỏng quá trình huấn luyện."),
                ("Cách khắc phục chuẩn mực",
                 "• Chống Exploding: Cắt ngưỡng gradient (`Gradient Clipping` / `clip_grad_norm_`).\n"
                 "• Chống Vanishing & nhớ dài hạn: Dùng mạng cổng **LSTM** hoặc **GRU** thay cho SimpleRNN.")
            ],
            "oral_cheat_sheet": "Khi lan truyền ngược qua chuỗi dài T bước, BPTT phải nhân lặp lại ma trận trọng số và đạo hàm tanh nhiều lần. Nếu tích số nhỏ hơn 1, gradient tắt ngấm về 0 (Vanishing) làm các bước đầu không học được, mạng quên ngữ cảnh xa. Nếu tích số lớn hơn 1, gradient phình thành NaN (Exploding). Khắc phục Exploding bằng Gradient Clipping và khắc phục Vanishing bằng LSTM."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/run_benchmarks.py & notebooks/Chuong4_RNN.ipynb",
            "component": "ScratchRNNText.train_sample() (BPTT dòng 611–634) & chuyển sang PyTorchLSTM (dòng 672–683)",
            "snippet": """# Vòng lặp BPTT truyền sai số ngược qua thời gian (run_benchmarks.py, dòng 623-628):
for t in reversed(range(T)):
    dtanh = (1.0 - hs[t] ** 2) * dh         # Giá trị luôn <= 1 -> dễ tụt về 0
    dbh += dtanh
    dWxh += np.dot(xs[t].T, dtanh); dWhh += np.dot(hs[t-1].T, dtanh)
    dh = np.dot(dtanh, self.Whh.T)          # Nhân lặp Whh.T T lần -> Vanishing/Exploding!""",
            "demo_guide": "Mở scripts/run_benchmarks.py dòng 623–628 chỉ trực tiếp tích nhân lặp `dh = np.dot(dtanh, self.Whh.T)` trong vòng `reversed(range(T))`, rồi chỉ dòng 672 nơi dự án nâng cấp lên `nn.LSTM`."
        }
    },
    {
        "id": 17,
        "category": "2. CNN, RNN and LSTM",
        "question_en": "Explain the architecture of Long Short-Term Memory (LSTM). Describe the functions of the forget gate, input gate, output gate, cell state, and hidden state.",
        "question_vi": "Giải thích kiến trúc LSTM. Mô tả chức năng của cổng quên (forget gate), cổng vào (input gate), cổng ra (output gate), trạng thái ô nhớ (cell state) và trạng thái ẩn (hidden state).",
        "theory": {
            "points": [
                ("Định nghĩa LSTM là gì?",
                 "**LSTM (Long Short-Term Memory)** là phiên bản nâng cấp thông minh của RNN được tạo ra để giải quyết tật 'mau quên' (Vanishing Gradient). Thay vì chỉ có một bộ nhớ trộn lẫn `h_t` bị ghi đè liên tục, LSTM tách riêng một **đường ray trí nhớ dài hạn (`Cell State`)** chạy thẳng xuyên chuỗi kèm **3 cánh cổng đóng/mở bằng hàm Sigmoid (0% đến 100%)** để chọn lọc cái gì đáng nhớ, cái gì đáng vứt bỏ."),
                ("Vai trò 2 trạng thái & 3 cánh cổng",
                 "• **Cell State (`C_t` — Bộ nhớ dài hạn / Băng chuyền thông tin):** Chạy xuyên suốt từ đầu tới cuối chuỗi chủ yếu bằng phép cộng, giúp gradient chảy ngược cực thông suốt mà không bị triệt tiêu.\n"
                 "• **Hidden State (`h_t` — Trí nhớ ngắn hạn / Đầu ra bước `t`):** Phần thông tin được chọn lọc từ `C_t` để đưa ra sử dụng ngay tại bước hiện tại hoặc truyền sang tầng tiếp theo.\n"
                 "• **Forget Gate (Cổng quên `f_t`):** Đọc đầu vào mới `x_t` và `h_{t-1}` rồi xuất số từ `0` đến `1` quyết định **xóa bớt thông tin cũ không còn cần thiết** trong `C_{t-1}` (ví dụ gặp chủ ngữ mới thì xóa chủ ngữ cũ).\n"
                 "• **Input Gate (Cổng vào `i_t` & ứng viên `C~_t`):** Chọn xem thông tin mới nào đủ quan trọng để **ghi thêm vào băng chuyền `C_t`**: `C_t = f_t × C_{t-1} + i_t × C~_t`.\n"
                 "• **Output Gate (Cổng ra `o_t`):** Lọc xem trong kho `C_t` cần xuất phần nào ra ngoài làm `h_t = o_t × tanh(C_t)`.")
            ],
            "oral_cheat_sheet": "LSTM nâng cấp RNN để khắc phục tật quên xa bằng đường truyền Cell State C_t chạy xuyên chuỗi ít suy hao, bên cạnh Hidden State h_t ở từng bước. Có 3 cổng Sigmoid điều tiết: Forget Gate quyết định quên bớt gì trong trí nhớ cũ; Input Gate chọn ghi thêm thông tin mới đáng nhớ vào C_t; Output Gate lọc thông tin xuất ra làm h_t."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/run_benchmarks.py & notebooks/Chuong4_RNN.ipynb",
            "component": "PyTorchLSTM (SMS Spam) & PyTorchTS (Chuỗi thời gian) (dòng 672–683 & 744–752)",
            "snippet": """# PyTorch LSTM nhận trả cả Hidden State (hn) và Cell State (cn) (run_benchmarks.py):
class PyTorchLSTM(nn.Module):
    def __init__(self, vocab_size, emb_dim=16, h_dim=16):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, emb_dim, padding_idx=0)
        self.lstm = nn.LSTM(emb_dim, h_dim, batch_first=True)
        self.fc = nn.Linear(h_dim, 1); self.sig = nn.Sigmoid()
    def forward(self, x):
        out, (hn, cn) = self.lstm(self.embedding(x))   # Trả đủ hn (hidden) & cn (cell state)
        return self.sig(self.fc(hn[-1]))""",
            "demo_guide": "Mở scripts/run_benchmarks.py dòng 672–683 chỉ tuple `(hn, cn)` trả ra từ `nn.LSTM`, giải thích `hn` là Hidden State và `cn` là Cell State dài hạn."
        }
    },
    {
        "id": 18,
        "category": "2. CNN, RNN and LSTM",
        "question_en": "Compare RNN, LSTM, and CNN. Discuss their strengths, limitations, and suitable applications. Explain why RNN or LSTM may be appropriate for stock time-series prediction.",
        "question_vi": "So sánh RNN, LSTM và CNN (điểm mạnh, hạn chế, ứng dụng phù hợp). Giải thích vì sao RNN/LSTM phù hợp cho bài toán dự báo chuỗi thời gian giá cổ phiếu.",
        "theory": {
            "points": [
                ("So sánh 3 kiến trúc cốt lõi",
                 "• **CNN:** *Mạnh:* bắt đặc trưng không gian lân cận (ảnh 2D), chạy song song GPU cực nhanh. *Hạn chế:* không thiết kế tự nhiên cho phụ thuộc chuỗi dài có thứ tự xa. *Phù hợp:* nhận diện/phân loại ảnh (MNIST, Fashion-MNIST).\n"
                 "• **Simple RNN:** *Mạnh:* xử lý chuỗi độ dài linh hoạt, ít tham số. *Hạn chế:* tính tuần tự chậm và bị triệt tiêu gradient nên mau quên đầu chuỗi. *Phù hợp:* chuỗi rất ngắn.\n"
                 "• **LSTM:** *Mạnh:* nhờ Cell State + 3 cổng nên nhớ được phụ thuộc xa hàng chục–trăm bước thời gian. *Hạn chế:* nhiều tham số (~4× RNN) và vẫn phải xử lý tuần tự theo thời gian. *Phù hợp:* phân loại văn bản tuần tự (SMS Spam) và dự báo chuỗi thời gian."),
                ("Vì sao RNN / LSTM phù hợp dự báo chuỗi thời gian giá cổ phiếu?",
                 "1. **Thứ tự thời gian mang ý nghĩa nhân quả:** Chuỗi giá 72 phiên trước xếp theo đúng ngày `t-72 ... t-1 -> t` phản ánh động lượng (momentum) tăng/giảm; nếu xáo trộn thứ tự thì vô nghĩa.\n"
                 "2. **Phụ thuộc nhiều tầm thời gian:** Giá hôm nay không chỉ phụ thuộc phiên hôm qua mà còn chịu dư chấn từ tin vĩ mô, vùng kháng cự cách đó vài tuần -> đường truyền `Cell State` của LSTM ghi nhớ tốt xu hướng dài hạn.\n"
                 "3. **Gom được nhiều chỉ báo theo từng bước `t`:** Mỗi bước thời gian có thể đưa đồng thời Giá đóng cửa, Khối lượng, Chênh lệch phiên vào vector `x_t`.")
            ],
            "oral_cheat_sheet": "CNN mạnh trích xuất không gian ảnh và chạy song song rất nhanh; SimpleRNN gọn cho chuỗi ngắn nhưng mau quên; LSTM nhớ dài hạn tốt nhất dù nhiều tham số và chạy tuần tự. Với giá cổ phiếu, thứ tự ngày tháng và xu hướng tích lũy nhiều tuần là yếu tố sống còn nên LSTM dùng cửa sổ trượt quá khứ rất phù hợp."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/run_benchmarks.py & backend/multi_domain_service.py",
            "component": "PyTorchTS (LSTM Hồi quy chuỗi thời gian) & Live VN30 Quotes",
            "snippet": """# LSTM dự báo chuỗi thời gian (run_benchmarks.py, dòng 744-766):
class PyTorchTS(nn.Module):
    def __init__(self, h_dim=16):
        super().__init__()
        self.lstm = nn.LSTM(1, h_dim, batch_first=True)
        self.fc = nn.Linear(h_dim, 1)
    def forward(self, x):
        _, (hn, _) = self.lstm(x); return self.fc(hn[-1])""",
            "demo_guide": "Mở scripts/run_benchmarks.py dòng 744–808 + hình `figures/chuong4_rnn_spam_climate.png` chỉ đường dự báo chuỗi thời gian bằng LSTM, và mở backend/multi_domain_service.py dòng 78–115 chỉ cách hệ thống lấy giá cổ phiếu VN30 (`FPT.VN, HPG.VN, VCB.VN`)."
        }
    }
]
