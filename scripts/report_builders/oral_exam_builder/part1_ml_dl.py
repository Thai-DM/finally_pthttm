# -*- coding: utf-8 -*-
"""
Part 1: Machine Learning and Deep Learning (Questions 1 - 10)
Phong cách: Định nghĩa trực quan dễ hiểu trước -> cơ chế & ví dụ minh họa -> công thức gọn (Unicode) -> văn nói 30s -> code thật.
"""

QUESTIONS_PART1 = [
    {
        "id": 1,
        "category": "1. Machine Learning and Deep Learning",
        "question_en": "Explain the concept of Machine Learning. Distinguish supervised learning, unsupervised learning, and reinforcement learning. Give a practical example of each approach.",
        "question_vi": "Giải thích khái niệm Học máy (Machine Learning). Phân biệt học có giám sát, học không giám sát và học tăng cường. Nêu ví dụ thực tế cho từng phương pháp.",
        "theory": {
            "points": [
                ("Định nghĩa Học máy (Machine Learning là gì?)",
                 "Trong lập trình truyền thống, con người phải tự nghĩ hết các câu lệnh `if-else` (ví dụ: *nếu đường huyết > 126 thì báo bệnh*). Ngược lại, **Học máy** là kỹ thuật cho máy tính **tự đọc hàng nghìn dữ liệu quá khứ để tự rút ra quy luật tổng quát**, từ đó dự đoán chính xác trên ca mới mà không cần con người viết luật thủ công cho mọi tình huống."),
                ("1. Học có giám sát (Supervised Learning) — Học có 'đáp án thầy chấm'",
                 "• **Bản chất:** Dữ liệu đưa vào học gồm cặp **(Đầu vào X, Đáp án đúng y)**. Máy tự đoán thử rồi so với đáp án `y`; sai ở đâu thì tự chỉnh để lần sau đoán sát `y` hơn.\n"
                 "• **Ví dụ thực tế:** Dự đoán bệnh tiểu đường (X = chỉ số Glucose, HbA1c, BMI, Tuổi; y = nhãn `0` Khỏe hoặc `1` Bệnh trong `DeepDiabetesMLP` / `MoE Transformer V2`), hoặc dự đoán giá nhà Việt Nam (y = giá nhà tính bằng tỷ VNĐ)."),
                ("2. Học không giám sát (Unsupervised Learning) — Tự gom nhóm không có đáp án",
                 "• **Bản chất:** Dữ liệu chỉ có đầu vào **X**, hoàn toàn **không có nhãn đáp án y**. Máy tự tìm điểm giống nhau, cấu trúc ẩn hoặc các cụm tự nhiên trong dữ liệu.\n"
                 "• **Ví dụ thực tế:** Thuật toán Louvain tự phân cụm cộng đồng các triệu chứng và biến chứng hay đi chung với nhau trên đồ thị Neo4j (`compute_graph_metrics()`), hoặc chia nhóm khách hàng có thói quen mua sắm giống nhau."),
                ("3. Học tăng cường (Reinforcement Learning - RL) — Học qua thử-sai & điểm thưởng",
                 "• **Bản chất:** Giống dạy một tác tử chơi game hoặc huấn luyện thú cưng: không có bảng đáp án cố định cho từng bước, tác tử tự thử chọn hành động trong môi trường — nếu làm tốt được **cộng điểm thưởng (+)**, làm nguy hiểm bị **phạt nặng (-)**, qua hàng nghìn ván chơi máy tự rút ra chiến lược tối ưu để tổng điểm cao nhất.\n"
                 "• **Ví dụ thực tế:** Tác tử `DiabetesRLAgent` (`Safe Dueling DDQN`) chọn hành động điều phối 6 tác tử trong dự án — được thưởng khi hỏi thêm xét nghiệm bị thiếu và bị phạt nặng (-35 điểm) nếu bỏ sót ca cấp cứu hạ đường huyết.")
            ],
            "oral_cheat_sheet": "Thưa thầy/cô, Học máy là cách để máy tự rút ra quy luật từ dữ liệu thay vì viết cứng lệnh if-else. Có 3 nhánh chính: Học có giám sát là học từ dữ liệu có sẵn nhãn đáp án (như chẩn đoán tiểu đường 0/1); Học không giám sát là tự tìm cụm khi không có nhãn (như phân cụm đồ thị y khoa); Học tăng cường là học qua thử-sai nhận thưởng/phạt (như Safe Dueling DDQN điều phối hệ đa tác tử của nhóm em)."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/train_diabetes_deep_models.py & scripts/diabetes_rl_agent.py",
            "component": "train_deep_mlp() (PyTorch Supervised) & DiabetesRLAgent (Safe Dueling DDQN RL)",
            "snippet": """# 1. Supervised Learning (train_diabetes_deep_models.py, dòng 164-175):
criterion = nn.BCELoss()
loss = criterion(outputs, yb)          # Đối chiếu dự đoán với nhãn thật yb (0 hoặc 1)
loss.backward(); optimizer.step()

# 2. Reinforcement Learning (diabetes_rl_agent.py, dòng 257-274):
def record_online_feedback(self, reward_feedback: float):
    q_pred = self.orch_net(s_t).gather(1, a_t.unsqueeze(1)).squeeze(1)
    loss = F.smooth_l1_loss(q_pred, target)  # Học từ điểm thưởng 👍/👎 của người dùng""",
            "demo_guide": "Mở scripts/train_diabetes_deep_models.py (dòng 149–180) chỉ vòng lặp học có nhãn `y_train`, sau đó mở scripts/diabetes_rl_agent.py (dòng 127–200 & 257–275) chỉ tác tử RL học từ reward."
        }
    },
    {
        "id": 2,
        "category": "1. Machine Learning and Deep Learning",
        "question_en": "Describe the complete workflow for developing a Machine Learning prediction model. Explain data collection, preprocessing, feature engineering, model training, validation, and testing.",
        "question_vi": "Mô tả quy trình hoàn chỉnh phát triển một mô hình dự đoán Học máy: thu thập dữ liệu, tiền xử lý, kỹ thuật đặc trưng, huấn luyện, kiểm định và kiểm thử.",
        "theory": {
            "points": [
                ("Tổng quan quy trình 6 bước chuẩn",
                 "Để xây dựng một mô hình AI đáng tin cậy, không thể ném thẳng file CSV thô vào huấn luyện mà phải đi lần lượt qua **6 bước khép kín** sau:"),
                ("Bước 1. Thu thập dữ liệu (Data Collection)",
                 "• **Ý nghĩa:** Gom dữ liệu thô đủ lớn và đúng đối tượng bài toán.\n"
                 "• **Trong dự án:** Bản V1 dùng tập `diabetes_pima.csv` (768 ca); bản V2 nâng cấp hợp nhất **62.288 hồ sơ** từ 5 nguồn lâm sàng (`Pima`, `Early Symptoms`, `Iraqi Lab HbA1c`, `US EHR 100k`, `CDC BRFSS 253k`)."),
                ("Bước 2. Tiền xử lý dữ liệu (Preprocessing) — 'Làm sạch rác & chống lộ đề'",
                 "• **Ý nghĩa:** Sửa dữ liệu lỗi, thiếu hoặc nhiễu. Ví dụ ngoài đời không thể có bệnh nhân sống mà Đường huyết = 0 hay BMI = 0 -> phải chuyển các số `0` phi lý sinh học đó thành giá trị thiếu (`NaN`) rồi điền bù bằng **trung vị (median)**.\n"
                 "• **Điểm mấu chốt Anti-Leakage:** Dự án chia tập Train/Test (80%/20%) **TRƯỚC KHI** tính trung vị và độ lệch chuẩn để thông tin tập Test không bị rò rỉ sang tập Train."),
                ("Bước 3. Kỹ thuật đặc trưng (Feature Engineering & Scaling)",
                 "• **Ý nghĩa:** Biến đổi dữ liệu sang dạng mạng nơ-ron học tốt nhất. Vì Đường huyết cỡ `100–300` còn Tuổi hay HbA1c cỡ `5–10`, nếu để nguyên thì số lớn sẽ át số nhỏ. Ta dùng `StandardScaler` đưa mọi cột về cùng thang đo (trung bình 0, độ lệch chuẩn 1).\n"
                 "• **Trong V2:** Đồng bộ 14 chỉ số số + 14 bit cờ đánh dấu thiếu xét nghiệm (`missing mask`) + 48 chiều từ khóa triệu chứng."),
                ("Bước 4. Huấn luyện mô hình (Model Training)",
                 "• **Ý nghĩa:** Đưa dữ liệu tập Train vào mạng nơ-ron (`DeepDiabetesMLP` hoặc `MoE Transformer V2`), để bộ tối ưu (`AdamW`) chỉnh dần trọng số qua nhiều vòng (`epoch`) nhằm giảm hàm mất mát."),
                ("Bước 5. Kiểm định (Validation)",
                 "• **Ý nghĩa:** Giống làm **bài thi thử** sau mỗi buổi ôn: dùng tập kiểm định để xem mô hình học thật hay học vẹt, chỉnh tốc độ học và lưu lại phiên bản tốt nhất (`Val ROC-AUC = 0,9300`, `F1 = 63,77%`)."),
                ("Bước 6. Kiểm thử (Testing) & Triển khai",
                 "• **Ý nghĩa:** Cho mô hình **thi thật 1 lần cuối** trên tập Test (`12.458` ca) hoàn toàn mới để chấm các chỉ số khách quan (`Accuracy`, `Recall`, `ROC-AUC`), sau đó lưu file trọng số (`.pt`, `.pkl`) đưa lên Web.")
            ],
            "oral_cheat_sheet": "Quy trình ML gồm 6 bước: (1) Thu thập dữ liệu (V2 gom 62.288 ca từ 5 nguồn); (2) Tiền xử lý làm sạch số 0 vô lý và tách Train/Test trước để chống rò rỉ dữ liệu; (3) Tạo đặc trưng và chuẩn hóa thang đo StandardScaler; (4) Huấn luyện chỉnh trọng số trên tập Train; (5) Thi thử Validation chọn checkpoint tốt nhất; (6) Thi thật Testing trên 12.458 ca rồi đóng gói lên Web."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/train_diabetes_deep_models.py & train_diabetes_moe_transformer.py",
            "component": "load_and_preprocess_data() (V1) & compute_masked_scaler() (V2 Anti-Leakage)",
            "snippet": """# Chống rò rỉ dữ liệu trong train_diabetes_moe_transformer.py (dòng 291-308):
def compute_masked_scaler(X: np.ndarray, M: np.ndarray):
    # Chỉ tính median, mean, std trên tập TRAIN tại các vị trí có chỉ số thật (M == 1)
    ...
def apply_masked_scaler(X: np.ndarray, M: np.ndarray, stats):
    # Lấy đúng thống kê của Train áp lên tập Test / bệnh nhân mới""",
            "demo_guide": "Mở scripts/train_diabetes_moe_transformer.py dòng 291–380 để chỉ cho giảng viên thấy bước `train_test_split` được đặt TRƯỚC `compute_masked_scaler`."
        }
    },
    {
        "id": 3,
        "category": "1. Machine Learning and Deep Learning",
        "question_en": "What is the difference between classification and regression? Explain their differences using diabetes prediction, stock prediction, and house price prediction.",
        "question_vi": "Sự khác biệt giữa phân loại (classification) và hồi quy (regression) là gì? Giải thích qua 3 bài toán: dự đoán tiểu đường, dự đoán giá cổ phiếu và dự đoán giá nhà.",
        "theory": {
            "points": [
                ("Định nghĩa Phân loại vs Hồi quy (Khác nhau ở câu hỏi 'Loại nào?' vs 'Bao nhiêu?')",
                 "• **Phân loại (Classification):** Trả lời câu hỏi **'Thuộc nhóm/loại nào?'**. Đầu ra là nhãn rời rạc (ví dụ: Có bệnh / Không bệnh, Thư rác / Thư thường, Chữ số từ 0 đến 9) hoặc xác suất nằm gọn trong `[0, 1]` qua hàm **Sigmoid / Softmax**.\n"
                 "• **Hồi quy (Regression):** Trả lời câu hỏi **'Bao nhiêu tiền / bao nhiêu độ / giá trị là bao nhiêu?'**. Đầu ra là một **con số thực liên tục** không bị giới hạn trong `[0, 1]` (ví dụ: `3,5 tỷ`, `92.400 đồng`, `26,4°C`)."),
                ("1. Dự đoán bệnh tiểu đường — Bài toán PHÂN LOẠI",
                 "• Đầu vào: 14 chỉ số khám bệnh tĩnh của một người.\n"
                 "• Đầu ra: Xác suất mắc bệnh `0% – 100%` qua hàm Sigmoid -> quy về nhóm `0` (Khỏe) hoặc `1` (Tiểu đường).\n"
                 "• Độ đo: `Accuracy`, `Recall`, `F1-Score`, `ROC-AUC`."),
                ("2. Dự đoán giá cổ phiếu / chuỗi thời gian — Bài toán HỒI QUY CHUỖI THỜI GIAN",
                 "• Đầu vào: Chuỗi giá quá khứ xếp đúng thứ tự thời gian (cửa sổ trượt `lookback` ngày/giờ).\n"
                 "• Đầu ra: Mức giá dự báo liên tục của phiên kế tiếp (`nn.Linear(h_dim, 1)`).\n"
                 "• Độ đo: Sai số lệch tiền/giá trị như `MSE`, `RMSE`, `MAE`."),
                ("3. Dự đoán giá nhà — Bài toán HỒI QUY DỮ LIỆU BẢNG",
                 "• Đầu vào: Bảng đặc điểm bất động sản (Diện tích, Mặt tiền, Đường rộng, Số tầng, Số phòng, Sổ đỏ, Nội thất).\n"
                 "• Đầu ra: Con số giá ước tính bằng **tỷ VNĐ** (ví dụ `4,8 tỷ` kèm đơn giá `triệu/m²`).\n"
                 "• Độ đo: `R²` (hệ số xác định), `MAE`, `RMSE`.")
            ],
            "oral_cheat_sheet": "Khác biệt cốt lõi là Phân loại đoán 'thuộc nhóm nào' (đầu ra nhãn rời rạc hay xác suất Sigmoid), còn Hồi quy đoán 'bao nhiêu' (đầu ra số thực liên tục). Cụ thể: Tiểu đường là Phân loại 0/1 đo bằng ROC-AUC và Recall; Cổ phiếu là Hồi quy chuỗi thời gian đo bằng MSE/MAE; Giá nhà là Hồi quy dữ liệu bảng ra tiền tỷ VNĐ đo bằng R² và MAE."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/train_diabetes_deep_models.py, run_benchmarks.py & backend/multi_domain_service.py",
            "component": "DeepDiabetesMLP (Phân loại) vs PyTorchTS (Hồi quy chuỗi) vs predict_housing() (Hồi quy giá nhà)",
            "snippet": """# 1. Phân loại Tiểu đường -> Sigmoid trả xác suất [0, 1]:
self.fc_out = nn.Linear(16, 1); self.sigmoid = nn.Sigmoid()

# 2. Hồi quy Chuỗi thời gian (run_benchmarks.py PyTorchTS) -> Linear trả số thực:
_, (hn, _) = self.lstm(x); return self.fc(hn[-1])

# 3. Hồi quy Giá nhà (multi_domain_service.py, dòng 155):
pred_ty = max(0.5, float(model.predict(vec)[0]))  # Giá nhà ước tính (tỷ VNĐ)""",
            "demo_guide": "Mở 3 đoạn code trên để chỉ thẳng tầng đầu ra: Sigmoid (Tiểu đường), Linear không hàm nén (Chuỗi thời gian), và RandomForestRegressor ra tỷ VNĐ (Giá nhà)."
        }
    },
    {
        "id": 4,
        "category": "1. Machine Learning and Deep Learning",
        "question_en": "Explain the architecture of an Artificial Neural Network. What are the roles of input layers, hidden layers, output layers, weights, and biases?",
        "question_vi": "Giải thích kiến trúc Mạng nơ-ron nhân tạo (ANN). Nêu vai trò của tầng đầu vào, các tầng ẩn, tầng đầu ra, trọng số (weights) và độ chệch (biases).",
        "theory": {
            "points": [
                ("Định nghĩa Mạng nơ-ron nhân tạo (ANN là gì?)",
                 "ANN là mô hình tính toán lấy cảm hứng từ tế bào thần kinh não người. Mỗi **nơ-ron nhân tạo** hoạt động như một 'người chấm điểm': nhận các con số đầu vào, nhân mỗi số với một mức độ quan trọng riêng (`Weight`), cộng thêm điểm nền (`Bias`), rồi đưa qua hàm kích hoạt phi tuyến (như ReLU/LeakyReLU) để quyết định phát tín hiệu mạnh hay yếu sang tầng sau."),
                ("Vai trò của 3 loại tầng (Layers)",
                 "• **Tầng đầu vào (Input Layer):** Là 'cửa ngõ' tiếp nhận dữ liệu đã chuẩn hóa (ví dụ `8` chỉ số sinh hóa Pima hoặc `14` chỉ số lâm sàng V2). Tầng này không tính toán học mà chỉ chuyển số liệu vào mạng.\n"
                 "• **Các tầng ẩn (Hidden Layers):** Nằm ở giữa để tự động **kết hợp các đặc trưng đơn lẻ thành khái niệm phức tạp hơn**. Ví dụ tầng ẩn kết hợp `Glucose cao + BMI cao + Tuổi lớn` để nhận ra mẫu hội chứng chuyển hóa (ở `DeepDiabetesMLP` là 3 tầng ẩn `64 -> 32 -> 16` nơ-ron).\n"
                 "• **Tầng đầu ra (Output Layer):** Tổng hợp toàn bộ kết quả tầng ẩn cuối để xuất đúng định dạng bài toán cần (1 nút Sigmoid ra xác suất bệnh `0..1`, hoặc nhiều nút Softmax nếu phân loại nhiều lớp)."),
                ("Vai trò Trọng số (Weights W) và Độ chệch (Biases b)",
                 "• **Trọng số (W):** Thể hiện **mức độ ảnh hưởng** của đầu vào tới nơ-ron. Ví dụ đường nối từ `Glucose` và `HbA1c` tới quyết định mắc tiểu đường sẽ được học với trọng số lớn hơn đường nối từ chỉ số ít liên quan.\n"
                 "• **Độ chệch (b):** Là **ngưỡng dịch chuyển** giúp nơ-ron linh hoạt bật/tắt đường biên quyết định (giống hệ số tự do `+ b` trong phương trình `y = W·x + b`), để hàm kích hoạt không bị ép luôn đi qua gốc tọa độ `(0, 0)`.")
            ],
            "oral_cheat_sheet": "Mạng nơ-ron nhân tạo gồm nhiều nút tính y = activation(W·x + b) xếp thành 3 lớp: Tầng vào chỉ nhận số liệu; các Tầng ẩn tự phối hợp đặc trưng để tìm quy luật phi tuyến bậc cao; Tầng ra xuất kết quả cuối cùng. Trọng số W quyết định đặc trưng nào quan trọng, còn Bias b dịch ngưỡng kích hoạt cho linh hoạt."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/train_diabetes_deep_models.py",
            "component": "class DeepDiabetesMLP(nn.Module) (dòng 116–146)",
            "snippet": """class DeepDiabetesMLP(nn.Module):
    def __init__(self, in_features=8):
        super().__init__()
        self.fc1 = nn.Linear(in_features, 64)   # Tầng ẩn 1: mỗi nút học W (8 chiều) + b
        self.bn1 = nn.BatchNorm1d(64); self.act1 = nn.LeakyReLU(0.1)
        self.fc2 = nn.Linear(64, 32)            # Tầng ẩn 2: tổng hợp đặc trưng bậc cao hơn
        self.fc3 = nn.Linear(32, 16)            # Tầng ẩn 3
        self.fc_out = nn.Linear(16, 1)          # Tầng ra 1 nút -> Sigmoid ra xác suất [0, 1]""",
            "demo_guide": "Mở scripts/train_diabetes_deep_models.py dòng 116–146 chỉ cấu trúc `8 -> 64 -> 32 -> 16 -> 1` và giải thích mỗi `nn.Linear(in, out)` là nơi PyTorch lưu ma trận trọng số `weight` và vector `bias`."
        }
    },
    {
        "id": 5,
        "category": "1. Machine Learning and Deep Learning",
        "question_en": "Explain forward propagation and backpropagation in a neural network. How are gradients calculated and used to update the network parameters?",
        "question_vi": "Giải thích lan truyền tiến (forward propagation) và lan truyền ngược (backpropagation) trong mạng nơ-ron. Gradient được tính toán và dùng để cập nhật tham số như thế nào?",
        "theory": {
            "points": [
                ("1. Lan truyền tiến (Forward Propagation) là gì? — 'Đưa dữ liệu đi xuôi để đoán thử'",
                 "Là quá trình dữ liệu đầu vào `X` chảy **theo một chiều từ trái sang phải** (từ Input → qua từng Hidden Layer → tới Output): ở mỗi tầng, máy tính tổng `Z = X·W + b` rồi cho qua hàm kích hoạt (`ReLU`, `Sigmoid`) để cuối cùng xuất ra dự đoán `y_pred` và tính độ sai lệch `Loss` so với đáp án thật `y`.\n"
                 "• *Ví dụ dễ hiểu:* Giống học sinh làm bài từ câu 1 đến cuối bài để ra đáp án `0.8` (80% mắc bệnh), trong khi đáp án thật là `1.0` -> đang lệch `0.2`."),
                ("2. Lan truyền ngược (Backpropagation) là gì? — 'Dò ngược từ sai số cuối về để quy trách nhiệm'",
                 "Là thuật toán tính xem **mỗi trọng số `W` và `b` trong hàng nghìn tham số đã góp phần gây ra bao nhiêu lỗi** ở đầu ra `Loss`. Máy bắt đầu từ sai số ở tầng cuối cùng, rồi truyền ngược tín hiệu sai số qua từng tầng trở về đầu mạng.\n"
                 "• **Cơ sở toán học — Quy tắc dây chuyền (Chain Rule):** Để biết `Loss` thay đổi thế nào khi chỉnh một trọng số `W₁` ở tầng sâu bên trong, ta nhân liên tiếp tốc độ thay đổi qua từng chặng: `∂Loss/∂W₁ = (∂Loss/∂y_pred) × (∂y_pred/∂A₁) × (∂A₁/∂Z₁) × (∂Z₁/∂W₁)`. Giá trị đạo hàm `∂Loss/∂W` thu được gọi là **Gradient**."),
                ("3. Cách dùng Gradient để cập nhật tham số",
                 "Gradient chỉ hướng làm `Loss` tăng lên; vì muốn sai số giảm xuống, máy luôn đi **ngược dấu Gradient**:\n"
                 "  `W_mới = W_cũ - learning_rate × (∂Loss / ∂W)`\n"
                 "  `b_mới = b_cũ - learning_rate × (∂Loss / ∂b)`\n"
                 "• *Ví dụ:* Nếu `∂Loss/∂W` dương (tăng W làm sai hơn) -> trừ đi sẽ giảm `W`; nếu `∂Loss/∂W` âm -> trừ số âm thành cộng giúp tăng `W`. Lặp lại hàng nghìn lần qua các batch, mạng tự hội tụ về đáp án đúng.")
            ],
            "oral_cheat_sheet": "Lan truyền tiến là quá trình cho dữ liệu đi xuôi từ tầng đầu qua các tầng ẩn tới tầng cuối để ra dự đoán và đo sai số Loss. Lan truyền ngược là quá trình đi ngược từ sai số Loss cuối mạng về từng lớp bằng Quy tắc dây chuyền Chain Rule để tính Gradient (mức độ gây lỗi của từng trọng số W, b). Cuối cùng máy cập nhật W_mới = W_cũ - learning_rate × Gradient để giảm dần sai số."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/run_benchmarks.py & notebooks/Chuong2_Machine_Learning.ipynb",
            "component": "ScratchMLPBinary.forward() & ScratchMLPBinary.backward() (dòng 68–106)",
            "snippet": """# Tự viết Forward & Backprop bằng NumPy thuần (run_benchmarks.py, dòng 68-106):
def forward(self, X):
    self.z1 = np.dot(X, self.W1) + self.b1; self.a1 = self.relu(self.z1)
    self.z2 = np.dot(self.a1, self.W2) + self.b2
    return self.sigmoid(self.z2)

def backward(self, X, y, y_pred):
    m = X.shape[0]
    dz2 = (y_pred - y) / m                  # Sai số tại tầng cuối
    dW2 = np.dot(self.a1.T, dz2)            # Gradient cho W2
    dz1 = np.dot(dz2, self.W2.T) * (self.z1 > 0)  # Truyền ngược qua W2 và ReLU về tầng 1
    self.W2 -= self.lr * dW2; self.W1 -= self.lr * np.dot(X.T, dz1)""",
            "demo_guide": "Mở scripts/run_benchmarks.py dòng 68–106 (hoặc Chuong2_Machine_Learning.ipynb Cell 5) chỉ trực tiếp 2 hàm `forward()` (đi xuôi) và `backward()` (truyền ngược `dz2 -> dz1` rồi trừ `lr * dW`)."
        }
    },
    {
        "id": 6,
        "category": "1. Machine Learning and Deep Learning",
        "question_en": "What is a loss function? Explain the differences between Mean Squared Error (MSE), Binary Cross-Entropy, and Categorical Cross-Entropy. Give an appropriate application for each.",
        "question_vi": "Hàm mất mát (loss function) là gì? Phân biệt Mean Squared Error (MSE), Binary Cross-Entropy và Categorical Cross-Entropy kèm ứng dụng phù hợp cho từng hàm.",
        "theory": {
            "points": [
                ("Định nghĩa Hàm mất mát (Loss Function là gì?)",
                 "Hàm mất mát là **'thước chấm điểm mức độ sai'** đo khoảng cách giữa kết quả AI dự đoán (`y_pred`) và đáp án đúng (`y_true`). Loss càng lớn nghĩa là AI đoán càng tệ; toàn bộ quá trình huấn luyện mạng nơ-ron chỉ có một mục tiêu duy nhất là tìm trọng số để **Loss nhỏ nhất có thể**."),
                ("1. Mean Squared Error (MSE) — Trung bình bình phương sai số",
                 "• **Bản chất:** Lấy `(Thật - Đoán)²` rồi tính trung bình trên `N` mẫu. Vì bình phương nên sai số lớn bị phạt nặng gấp bội và luôn cho giá trị không âm.\n"
                 "• **Dùng khi nào:** Bài toán **Hồi quy đoán số thực liên tục** (dự báo nhiệt độ/giá cổ phiếu theo chuỗi thời gian trong `PyTorchTS`, hoặc dự đoán giá nhà)."),
                ("2. Binary Cross-Entropy (BCE) — Mất mát cho 2 lựa chọn (Có / Không)",
                 "• **Bản chất:** `-[y·log(p) + (1-y)·log(1-p)]`. Hàm logarit khiến AI bị **phạt cực nặng (vọt lên vô cực)** nếu đoán chắc nịch sai (ví dụ bệnh nhân bị tiểu đường `y=1` mà máy tự tin đoán `p=0.01`).\n"
                 "• **Dùng khi nào:** Bài toán **Phân loại nhị phân 2 lớp** (dự đoán có/không mắc đái tháo đường trong `DeepDiabetesMLP` & `MoE V2`, lọc tin nhắn SMS Spam)."),
                ("3. Categorical Cross-Entropy (CCE) — Mất mát cho nhiều lớp chọn 1",
                 "• **Bản chất:** `-∑ y_c · log(p_c)` áp dụng sau tầng **Softmax** (biến điểm số C lớp thành xác suất cộng lại bằng 100%). Chỉ tính log xác suất tại đúng lớp đáp án thật.\n"
                 "• **Dùng khi nào:** Bài toán **Phân loại đa lớp loại trừ nhau** từ 3 lớp trở lên (nhận diện 10 chữ số `0–9` MNIST và 10 loại quần áo Fashion-MNIST ở Chương 3).")
            ],
            "oral_cheat_sheet": "Loss function là thước đo độ sai lệch giữa dự đoán của mô hình và đáp án đúng để máy biết đường sửa lỗi. MSE bình phương độ lệch cho bài toán hồi quy ra số thực (giá cổ phiếu, giá nhà); Binary Cross-Entropy phạt theo hàm log cho bài toán 2 lớp (có/không tiểu đường); Categorical Cross-Entropy đi với Softmax cho bài toán nhiều lớp chọn 1 (nhận diện ảnh 10 lớp MNIST)."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/run_benchmarks.py & train_diabetes_moe_transformer.py",
            "component": "BCEWithLogitsLoss vs nn.CrossEntropyLoss vs nn.MSELoss",
            "snippet": """# 1. Tiểu đường 2 lớp (train_diabetes_moe_transformer.py):
bce_fn = nn.BCEWithLogitsLoss(pos_weight=pos_weight)  # Binary Cross-Entropy (có cân bằng lớp)

# 2. Ảnh MNIST 10 lớp (run_benchmarks.py, dòng 472):
crit_cnn = nn.CrossEntropyLoss()                      # Categorical Cross-Entropy (kèm Softmax)

# 3. Chuỗi thời gian (run_benchmarks.py, dòng 755):
crit_ts = nn.MSELoss()                                # Mean Squared Error cho số liên tục""",
            "demo_guide": "Mở scripts/run_benchmarks.py chỉ 3 dòng khai báo Loss ứng với 3 bài toán khác nhau (dòng 148 BCE, dòng 472 CrossEntropy, dòng 755 MSE)."
        }
    },
    {
        "id": 7,
        "category": "1. Machine Learning and Deep Learning",
        "question_en": "Explain Gradient Descent and its variants: Batch Gradient Descent, Stochastic Gradient Descent, and Mini-Batch Gradient Descent. What is the role of the learning rate?",
        "question_vi": "Giải thích Gradient Descent và 3 biến thể: Batch, Stochastic và Mini-Batch Gradient Descent. Vai trò của tốc độ học (learning rate) là gì?",
        "theory": {
            "points": [
                ("Định nghĩa Gradient Descent (Hạ gradient) — 'Bước xuống thung lũng tìm đáy sai số'",
                 "Hãy tưởng tượng bạn đang bịt mắt đứng trên sườn núi (độ cao là sai số `Loss`) và cần tìm xuống đáy thung lũng thấp nhất. Bạn dùng chân cảm nhận độ dốc (`Gradient`) dưới mặt đất rồi **bước một bước ngược chiều dốc lên**. Gradient Descent chính là thuật toán lặp đi lặp lại bước chân đó (`θ_mới = θ_cũ - η × Gradient`) để đưa sai số xuống đáy."),
                ("Phân biệt 3 biến thể dựa trên lượng dữ liệu dùng cho 1 bước đi",
                 "• **Batch Gradient Descent:** Tính trung bình sai số trên **TOÀN BỘ tập dữ liệu** (ví dụ cả `49.830` bệnh nhân) mới bước 1 bước cập nhật trọng số. *Ưu:* đường đi cực êm, chuẩn hướng. *Nhược:* quá chậm và ngốn RAM khi dữ liệu lớn.\n"
                 "• **Stochastic Gradient Descent (SGD):** Cứ xem **ĐÚNG 1 MẪU** là sửa trọng số ngay lập tức. *Ưu:* bước rất nhanh và dễ lắc thoát khỏi 'hố cạn' cục bộ. *Nhược:* đường đi zích-zắc nhiễu mạnh, khó dừng êm ngay đáy.\n"
                 "• **Mini-Batch Gradient Descent (Chuẩn thực tế):** Chia dữ liệu thành từng bó nhỏ (`batch_size = 32, 64` hoặc `256` mẫu). Cứ hết 1 bó nhỏ là cập nhật 1 lần -> vừa tận dụng sức mạnh tính song song của GPU/CPU, vừa giữ đường hội tụ khá mượt."),
                ("Vai trò của Tốc độ học (Learning Rate η)",
                 "Learning rate chính là **độ dài mỗi bước chân**:\n"
                 "• Nếu `η` **quá nhỏ** (ví dụ `1e-7`): đi nhích từng milimet, train cả ngày không tới đáy.\n"
                 "• Nếu `η` **quá lớn** (ví dụ `1.0`): sải chân quá dài, bước vọt từ sườn bên này sang sườn bên kia khiến Loss nhảy loạn xạ hoặc nổ `NaN`.\n"
                 "Do đó dự án dùng `AdamW` (`lr = 2.5e-3`) kết hợp lịch giảm dần bước chân `CosineAnnealingLR` (lúc đầu bước nhanh, gần đáy thì bước nhỏ lại cho chính xác).")
            ],
            "oral_cheat_sheet": "Gradient Descent là thuật toán dò độ dốc để bước xuống đáy sai số thấp nhất. Batch dùng cả tập dữ liệu cho 1 bước nên êm nhưng rất chậm; SGD dùng từng 1 mẫu nên nhanh nhưng dao động mạnh; Mini-Batch dùng lô nhỏ 32–256 mẫu để vừa nhanh trên GPU vừa ổn định. Learning rate là độ dài bước đi: nhỏ quá học chậm, lớn quá bị bước hụt vọt qua đáy."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/train_diabetes_deep_models.py & train_diabetes_moe_transformer.py",
            "component": "DataLoader(batch_size=32 / 256) + AdamW + CosineAnnealingLR",
            "snippet": """# Mini-Batch & Adaptive Learning Rate (train_diabetes_moe_transformer.py):
train_loader = DataLoader(train_ds, batch_size=256, shuffle=True)   # Mini-Batch 256 mẫu
optimizer = torch.optim.AdamW(model.parameters(), lr=2.5e-3, weight_decay=1e-4)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=12)""",
            "demo_guide": "Mở scripts/train_diabetes_moe_transformer.py chỉ `batch_size=256` + `CosineAnnealingLR`, và scripts/run_benchmarks.py chỉ vòng `fit` của `ScratchMLPBinary` (Batch) để so sánh."
        }
    },
    {
        "id": 8,
        "category": "1. Machine Learning and Deep Learning",
        "question_en": "What are overfitting and underfitting? Explain the use of training, validation, and testing datasets. Discuss regularization, dropout, and early stopping.",
        "question_vi": "Overfitting và underfitting là gì? Giải thích vai trò 3 tập Train/Validation/Test cùng các kỹ thuật Regularization, Dropout và Early Stopping.",
        "theory": {
            "points": [
                ("Định nghĩa Underfitting và Overfitting bằng ví dụ học thi",
                 "• **Underfitting (Chưa khớp / Học chưa tới):** Giống học sinh lười ôn bài — mô hình quá đơn giản hoặc học quá ít vòng nên làm bài ở nhà (`Train`) lẫn đi thi thật (`Test`) điểm đều thấp.\n"
                 "• **Overfitting (Quá khớp / Học vẹt):** Giống học sinh **học tủ từng con số đáp án trong sách bài tập** — làm trên tập `Train` đúng 99–100%, nhưng gặp bệnh nhân mới trên tập `Test` có chỉ số hơi khác đi một chút là đoán sai hàng loạt vì mô hình đã học thuộc cả nhiễu ngẫu nhiên."),
                ("Vai trò bắt buộc của 3 tập dữ liệu",
                 "• **Training set (~70–80%):** 'Sách bài tập' để mạng cập nhật trọng số `W, b`.\n"
                 "• **Validation set (~10–15%):** 'Đề thi thử' chạy cuối mỗi epoch giúp ta chọn siêu tham số và phát hiện xem điểm thi thử có bắt đầu tụt không.\n"
                 "• **Testing set (~15–20%):** 'Đề thi thật' giữ kín tuyệt đối (`12.458` ca trong MoE V2) chỉ mang ra chấm điểm cuối cùng để đo khả năng tổng quát hóa thật sự."),
                ("3 kỹ thuật chống Overfitting triển khai trong dự án",
                 "• **L2 Regularization (`weight_decay = 1e-4`):** Cộng thêm hình phạt vào `Loss` nếu trọng số `W` quá lớn, ép mạng giữ quy luật đơn giản mượt mà thay vì uốn éo theo nhiễu.\n"
                 "• **Dropout (`0.25` ở MLP, `0.12` ở MoE):** Khi huấn luyện, mỗi lượt ngẫu nhiên 'bịt mắt' tắt `12–25%` nơ-ron, buộc các nơ-ron còn lại đều phải tự lực học đặc trưng chứ không được ỷ lại vào một vài đường dẫn tủ.\n"
                 "• **Early Stopping / Best Checkpointing:** Dừng huấn luyện (hoặc chỉ lưu lại trọng số) đúng tại epoch đạt điểm cân bằng tối ưu (`Val ROC-AUC = 0,9300`, `F1 = 63,77%`), không lấy phiên bản đã học vẹt ở các epoch sau.")
            ],
            "oral_cheat_sheet": "Underfitting là mạng quá yếu nên kém trên cả Train lẫn Test; Overfitting là mạng học vẹt cả nhiễu nên rất giỏi trên Train nhưng kém khi gặp ca mới trên Test. Vì vậy phải tách 3 tập Train (học), Val (thi thử chọn điểm dừng), Test (thi thật). Ta chống Overfitting bằng L2 weight_decay (phạt trọng số lớn), Dropout (tắt ngẫu nhiên nơ-ron) và Early Stopping/Best Checkpoint."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/train_diabetes_deep_models.py & train_diabetes_moe_transformer.py",
            "component": "Dropout, weight_decay=1e-4 & Best Val ROC-AUC Checkpointing",
            "snippet": """# Dropout + BatchNorm (train_diabetes_deep_models.py, dòng 121-130):
self.bn1 = nn.BatchNorm1d(64); self.drop1 = nn.Dropout(0.25)
self.bn2 = nn.BatchNorm1d(32); self.drop2 = nn.Dropout(0.20)

# L2 weight_decay & lưu Best Checkpoint theo Val ROC-AUC (MoE V2):
optimizer = optim.AdamW(model.parameters(), lr=2.5e-3, weight_decay=1e-4)
if val_metrics["ROC_AUC"] > best_auc:
    best_auc = val_metrics["ROC_AUC"]; torch.save(ckpt, BEST_MODEL_PATH)""",
            "demo_guide": "Mở train_diabetes_deep_models.py dòng 121–130 chỉ Dropout, và mở benchmark_results_moe_transformer.json phần `history` để chỉ `train_loss` giảm đều từ 0.2565 -> 0.1837 trong khi `val_auc` đạt 0.9300 (Best F1 = 63.77%)."
        }
    },
    {
        "id": 9,
        "category": "1. Machine Learning and Deep Learning",
        "question_en": "How do you evaluate a classification model? Explain accuracy, precision, recall, F1-score, and confusion matrix. Why can accuracy be misleading for imbalanced diabetes datasets?",
        "question_vi": "Cách đánh giá mô hình phân loại? Giải thích Accuracy, Precision, Recall, F1-score và Confusion Matrix. Tại sao Accuracy gây hiểu nhầm trên dữ liệu tiểu đường mất cân bằng?",
        "theory": {
            "points": [
                ("1. Ma trận nhầm lẫn (Confusion Matrix) — Bảng đối chiếu 4 tình huống thật vs đoán",
                 "• **TP (True Positive):** Người bệnh và máy đoán đúng Có bệnh.\n"
                 "• **TN (True Negative):** Người khỏe và máy đoán đúng Khỏe.\n"
                 "• **FP (False Positive - Báo động giả):** Người khỏe nhưng máy báo nhầm Có bệnh (lo lắng, tốn tiền xét nghiệm lại).\n"
                 "• **FN (False Negative - BỎ SÓT BỆNH):** Bệnh nhân mắc thật nhưng máy phán Khỏe -> **Nguy hiểm nhất trong y khoa** vì người bệnh chủ quan không chữa trị."),
                ("2. Ý nghĩa dễ hiểu của 4 chỉ số đánh giá",
                 "• **Accuracy = (TP + TN) / Tổng số ca:** Tỷ lệ đoán đúng chung trên cả 2 lớp.\n"
                 "• **Precision = TP / (TP + FP):** *Độ tin cậy khi máy báo bệnh* ('Trong 100 người máy hô bị bệnh, có bao nhiêu người mắc thật?').\n"
                 "• **Recall (Độ nhạy) = TP / (TP + FN):** *Khả năng bắt không sót bệnh* ('Trong 100 bệnh nhân mắc thật ngoài đời, máy tóm được bao nhiêu người?').\n"
                 "• **F1-Score = 2 × (Precision × Recall) / (Precision + Recall):** Điểm cân bằng giữa Precision và Recall (chỉ cao khi cả hai cùng cao).\n"
                 "• **ROC-AUC:** Đo khả năng tách biệt giữa bệnh nhân và người khỏe qua mọi ngưỡng cắt."),
                ("3. Tại sao Accuracy đánh lừa người xem trên dữ liệu tiểu đường mất cân bằng?",
                 "Giả sử khảo sát cộng đồng có **86% người khỏe** và chỉ **14% người mắc bệnh** (đúng như tập `CDC BRFSS 253k` trong dự án). Nếu một mô hình lười biếng cứ **đoán 100% mọi người đều khỏe** thì nó vẫn đạt `Accuracy = 86%` nghe rất cao, nhưng thực chất **Recall = 0%** (bỏ sót toàn bộ bệnh nhân!). Minh chứng thật trong `benchmark_results_moe_transformer.json`: trên tập `CDC_BRFSS_253k`, `Accuracy` là `85,74%` nhưng `Recall` ở ngưỡng 0.5 chỉ `25,11%` (dù đã tăng >5 lần so với mức 4,45% trước khi nâng cấp), trong khi `ROC-AUC` tổng thể 5 nguồn đạt `0,9300`. Vì vậy y tế phải xem `ROC-AUC`, `Recall`, `F1` và dùng `WeightedRandomSampler` cân bằng nguồn dữ liệu.")
            ],
            "oral_cheat_sheet": "Confusion Matrix tách rõ đúng/sai thành 4 ô TP, TN, FP, FN. Precision hỏi 'máy báo bệnh thì đúng bao nhiêu phần trăm', còn Recall hỏi 'trong tổng người bệnh thật thì máy bắt được bao nhiêu phần trăm' — trong y tế sợ nhất FN bỏ sót bệnh nên ưu tiên Recall và ROC-AUC. Accuracy rất dễ đánh lừa khi lệch lớp: ví dụ CDC BRFSS 86% khỏe, đoán bừa khỏe hết vẫn được 86% Accuracy mà chẳng phát hiện nổi ca bệnh nào."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/train_diabetes_moe_transformer.py & benchmark_results_moe_transformer.json",
            "component": "evaluate_predictions() (dòng 319–329) & bảng đo đa cohort",
            "snippet": """# Tính đủ 5 chỉ số đánh giá trong train_diabetes_moe_transformer.py (dòng 319-328):
def evaluate_predictions(y_true, probs, thr=0.5):
    preds = (probs >= thr).astype(int)
    return {
        "Accuracy": round(float(accuracy_score(y_true, preds)), 4),
        "Precision": round(float(precision_score(y_true, preds, zero_division=0)), 4),
        "Recall": round(float(recall_score(y_true, preds, zero_division=0)), 4),
        "F1": round(float(f1_score(y_true, preds, zero_division=0)), 4),
        "ROC_AUC": round(float(roc_auc_score(y_true, probs)), 4),
    }""",
            "demo_guide": "Mở benchmark_results_moe_transformer.json dòng 15–58 chỉ trực tiếp `Accuracy=0.9249, ROC_AUC=0.9305` chung và đối chiếu ngay hiện tượng lệch lớp `Accuracy=0.8608 vs Recall=0.0445` trên CDC BRFSS."
        }
    },
    {
        "id": 10,
        "category": "1. Machine Learning and Deep Learning",
        "question_en": "Compare classification and regression models in practical applications. Explain the main challenges of deploying a trained Deep Learning model as a real-world web application or API.",
        "question_vi": "So sánh mô hình phân loại và hồi quy trong ứng dụng thực tế. Phân tích những thách thức chính khi triển khai mô hình Deep Learning đã huấn luyện thành ứng dụng Web hoặc API thực tế.",
        "theory": {
            "points": [
                ("So sánh khi vận hành thực tế",
                 "• **Phân loại (ví dụ Sàng lọc Tiểu đường):** Trọng tâm là chọn ngưỡng ra quyết định phù hợp chi phí sai lầm (y tế thà cảnh báo sớm còn hơn bỏ sót cấp cứu) và bắt buộc có lớp luật an toàn bao bọc bên ngoài.\n"
                 "• **Hồi quy (ví dụ Giá nhà, Chuỗi thời gian):** Rất nhạy với giá trị ngoại lai (căn biệt thự siêu đắt kéo lệch dự báo) và dữ liệu trượt theo thời gian (lạm phát, lãi suất đổi liên tục), nên thực tế thường trả về một **khoảng dao động** (như `predict_housing` trả `±10%` giá trị)."),
                ("5 thách thức kỹ thuật khi đưa Deep Learning từ Notebook lên Web/API",
                 "1. **Tốc độ nạp mô hình (Cold Start & Latency):** Nếu mỗi lượt bấm nút lại load file `.pt` từ ổ cứng sẽ treo mất nhiều giây. -> *Giải pháp:* Nạp sẵn vào RAM 1 lần khi FastAPI khởi động (singleton `coordinator`) hoặc dùng `@st.cache_resource` ở Streamlit.\n"
                 "2. **Lệch chuẩn hóa giữa lúc Train và lúc Chạy Web (Train-Serving Skew):** Thứ tự cột, giá trị trung bình/độ lệch chuẩn của `StandardScaler` phải giống hệt lúc train. -> *Giải pháp:* Đóng gói kèm file `diabetes_moe_bundle.pkl`.\n"
                 "3. **Người dùng nhập thiếu hoặc gõ tự do (Noisy/Missing Inputs):** Bệnh nhân thường không biết chỉ số HbA1c hay gõ ngay vào ô chat. -> *Giải pháp:* Kiểm tra định dạng bằng Pydantic + `extract_metrics_from_chat()` + `missing mask`.\n"
                 "4. **An toàn y khoa & Chống nói sai:** Mô hình học sâu chỉ tính xác suất thống kê chứ không biết luật cấp cứu. -> *Giải pháp:* Chèn `DiabetesRuleEngine` và `SafeDuelingDQN` Action Masking.\n"
                 "5. **Lỗi lưu cache trình duyệt (Stale Frontend Cache):** Cập nhật JS/UI mới nhưng trình duyệt giữ bản cũ -> `backend/main.py` gắn middleware `Cache-Control: no-store`.")
            ],
            "oral_cheat_sheet": "Khi ra thực tế, Phân loại chú trọng chọn ngưỡng an toàn chống bỏ sót, còn Hồi quy dễ bị nhiễu bởi ngoại lai và thay đổi thị trường theo thời gian. Đưa model lên Web/API gặp 5 khó khăn: chậm khi nạp file (giải bằng cache trong RAM), lệch bộ chuẩn hóa (lưu scaler bundle), người dùng nhập thiếu/nhiễu (Pydantic + missing mask), thiếu rào cản an toàn y khoa (Rule Guardrail) và cache cũ trên trình duyệt."
        },
        "code": {
            "file_path": "baitaptieuluan/backend/main.py & deploy/diabetes_dashboard_tab.py",
            "component": "FastAPI run_consultation() (/api/consult) + Pydantic validation + RAM Singleton",
            "snippet": """# Serving API thực tế tại backend/main.py (dòng 271-322):
@app.post("/api/consult")
def run_consultation(req: ConsultRequest) -> Dict[str, Any]:
    p_dict = req.patient.model_dump()     # Validate schema bằng Pydantic
    auto_extracted = extract_metrics_from_chat(req.query, only_self_report=True)
    result = coordinator.consult(p_dict, req.query)   # Dùng model đã giữ sẵn trên RAM
    result["total_latency_ms"] = round((time.time() - t0) * 1000.0, 1)
    return result""",
            "demo_guide": "Mở backend/main.py dòng 55–135 & 271–322 chỉ cơ chế Pydantic validate + middleware `no-store` + đo độ trễ mili-giây trực tiếp trên FastAPI."
        }
    }
]
