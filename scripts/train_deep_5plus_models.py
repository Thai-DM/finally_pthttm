import os
import sys
import json
import time
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'datasets')
MODEL_DIR = os.path.join(BASE_DIR, 'deploy', 'saved_models')
os.makedirs(MODEL_DIR, exist_ok=True)

print("==============================================================================")
print("HUẤN LUYỆN VÀ ĐÓNG GÓI CÁC MÔ HÌNH HỌC SÂU TRÊN 5 LAYER (> 5 LAYERS) CHO TIEULUAN_V3")
print("==============================================================================")

benchmark_results = {}

# ==============================================================================
# 1. CHƯƠNG 2: MẠNG MLP 6 TẦNG (6-LAYER DEEP MLP) CHO BREAST CANCER
# ==============================================================================
print("\n[1/5] Huấn luyện Mô hình 6-Layer Deep MLP trên Breast Cancer...")
df_cancer = pd.read_csv(os.path.join(DATA_DIR, 'breast_cancer.csv'))
X_c = df_cancer.drop('target', axis=1).values
y_c_deploy = df_cancer['target'].values # 0 = Malignant (Ác tính), 1 = Benign (Lành tính) 

scaler_c = StandardScaler()
X_c_scaled = scaler_c.fit_transform(X_c)
X_c_tr, X_c_te, y_c_tr, y_c_te = train_test_split(X_c_scaled, y_c_deploy, test_size=0.2, random_state=42, stratify=y_c_deploy)

# Thiết kế Deep MLP 6 layer: 30 -> 64 -> 48 -> 32 -> 16 -> 8 -> 1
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
                   loss='binary_crossentropy',
                   metrics=['accuracy'])

t0 = time.time()
mlp_6layer.fit(X_c_tr, y_c_tr, epochs=80, batch_size=32, verbose=0)
t_train_mlp = time.time() - t0

y_pred_mlp = (mlp_6layer.predict(X_c_te, verbose=0) >= 0.5).astype(int).flatten()
acc_mlp = accuracy_score(y_c_te, y_pred_mlp)
f1_mlp = f1_score(y_c_te, y_pred_mlp)
print(f"-> 6-Layer Deep MLP Accuracy: {acc_mlp*100:.2f}% | F1: {f1_mlp*100:.2f}% | Thời gian: {t_train_mlp:.3f}s")
print(f"-> Tổng số layer trong mô hình: {len(mlp_6layer.layers)} layers (Thỏa mãn > 5 layer)")

mlp_path = os.path.join(MODEL_DIR, 'ch2_breast_cancer_keras.keras')
mlp_6layer.save(mlp_path)
np.save(os.path.join(MODEL_DIR, 'scaler_cancer_mean.npy'), scaler_c.mean_)
np.save(os.path.join(MODEL_DIR, 'scaler_cancer_scale.npy'), scaler_c.scale_)
print(f"-> Đã lưu mô hình 6 layer tại: {mlp_path}")

benchmark_results["Ch2_BreastCancer_6Layer"] = {
    "Layers": len(mlp_6layer.layers),
    "Architecture": "30 -> 64 -> 48 -> 32 -> 16 -> 8 -> 1",
    "Accuracy": round(float(acc_mlp), 4),
    "F1-Score": round(float(f1_mlp), 4),
    "Total_Params": int(mlp_6layer.count_params()),
    "Training_Time_s": round(t_train_mlp, 4)
}

# ==============================================================================
# 2. CHƯƠNG 3: MẠNG CNN 7 TẦNG (7-LAYER DEEP CNN) CHO MNIST
# ==============================================================================
print("\n[2/5] Huấn luyện Mô hình 7-Layer Deep CNN trên MNIST...")
mnist = np.load(os.path.join(DATA_DIR, 'mnist.npz'))
x_m_tr, y_m_tr = mnist['x_train'] / 255.0, mnist['y_train']
x_m_te, y_m_te = mnist['x_test'] / 255.0, mnist['y_test']

x_m_tr_sub = x_m_tr[:10000].reshape(-1, 28, 28, 1)
y_m_tr_sub = y_m_tr[:10000]
x_m_te_sub = x_m_te[:2000].reshape(-1, 28, 28, 1)
y_m_te_sub = y_m_te[:2000]

# Kiến trúc 7 Layer CNN:
# f1: Conv2D(16, 3x3) -> (28, 28, 16)
# f2: MaxPool2D(2x2) -> (14, 14, 16)
# f3: Conv2D(32, 3x3) -> (14, 14, 32)
# f4: MaxPool2D(2x2) -> (7, 7, 32)
# f5: Flatten + Dense(128)
# f6: Dense(64)
# f7: Dense(10, Softmax)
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

cnn_7layer_mnist.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])

t0 = time.time()
cnn_7layer_mnist.fit(x_m_tr_sub, y_m_tr_sub, epochs=8, batch_size=64, verbose=0)
t_train_cnn_m = time.time() - t0

y_pred_m = np.argmax(cnn_7layer_mnist.predict(x_m_te_sub, verbose=0), axis=1)
acc_cnn_m = accuracy_score(y_m_te_sub, y_pred_m)
print(f"-> 7-Layer Deep CNN MNIST Accuracy: {acc_cnn_m*100:.2f}% | Thời gian: {t_train_cnn_m:.3f}s")
print(f"-> Tổng số layer trong mô hình: {len(cnn_7layer_mnist.layers)} layers (Thỏa mãn > 5 layer)")

cnn_m_path = os.path.join(MODEL_DIR, 'ch3_cnn_mnist.keras')
cnn_7layer_mnist.save(cnn_m_path)
print(f"-> Đã lưu mô hình 7 layer MNIST tại: {cnn_m_path}")

benchmark_results["Ch3_CNN_MNIST_7Layer"] = {
    "Layers": len(cnn_7layer_mnist.layers),
    "Architecture": "Conv(16) -> Pool -> Conv(32) -> Pool -> Dense(128) -> Dense(64) -> Dense(10)",
    "Accuracy": round(float(acc_cnn_m), 4),
    "Total_Params": int(cnn_7layer_mnist.count_params()),
    "Training_Time_s": round(t_train_cnn_m, 4)
}

# ==============================================================================
# 3. CHƯƠNG 3: MẠNG CNN 7 TẦNG (7-LAYER DEEP CNN) CHO FASHION-MNIST
# ==============================================================================
print("\n[3/5] Huấn luyện Mô hình 7-Layer Deep CNN trên Fashion-MNIST...")
fmnist = np.load(os.path.join(DATA_DIR, 'fashion_mnist.npz'))
x_f_tr, y_f_tr = fmnist['x_train'] / 255.0, fmnist['y_train']
x_f_te, y_f_te = fmnist['x_test'] / 255.0, fmnist['y_test']

x_f_tr_sub = x_f_tr[:10000].reshape(-1, 28, 28, 1)
y_f_tr_sub = y_f_tr[:10000]
x_f_te_sub = x_f_te[:2000].reshape(-1, 28, 28, 1)
y_f_te_sub = y_f_te[:2000]

cnn_7layer_fashion = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(28, 28, 1), name="f1_input"),
    tf.keras.layers.Conv2D(16, (3, 3), padding='same', activation='relu', name="f1_conv_16"),
    tf.keras.layers.MaxPooling2D((2, 2), name="f2_pool_1"),
    tf.keras.layers.Conv2D(32, (3, 3), padding='same', activation='relu', name="f3_conv_32"),
    tf.keras.layers.MaxPooling2D((2, 2), name="f4_pool_2"),
    tf.keras.layers.Flatten(name="flatten"),
    tf.keras.layers.Dense(128, activation='relu', name="f5_dense_128"),
    tf.keras.layers.Dense(64, activation='relu', name="f6_dense_64"),
    tf.keras.layers.Dense(10, activation='softmax', name="f7_dense_10")
], name="Deep_CNN_7Layers_Fashion")

cnn_7layer_fashion.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])

t0 = time.time()
cnn_7layer_fashion.fit(x_f_tr_sub, y_f_tr_sub, epochs=8, batch_size=64, verbose=0)
t_train_cnn_f = time.time() - t0

y_pred_f = np.argmax(cnn_7layer_fashion.predict(x_f_te_sub, verbose=0), axis=1)
acc_cnn_f = accuracy_score(y_f_te_sub, y_pred_f)
print(f"-> 7-Layer Deep CNN Fashion-MNIST Accuracy: {acc_cnn_f*100:.2f}% | Thời gian: {t_train_cnn_f:.3f}s")

cnn_f_path = os.path.join(MODEL_DIR, 'ch3_cnn_fashion.keras')
cnn_7layer_fashion.save(cnn_f_path)
print(f"-> Đã lưu mô hình 7 layer Fashion-MNIST tại: {cnn_f_path}")

benchmark_results["Ch3_CNN_Fashion_7Layer"] = {
    "Layers": len(cnn_7layer_fashion.layers),
    "Accuracy": round(float(acc_cnn_f), 4),
    "Total_Params": int(cnn_7layer_fashion.count_params()),
    "Training_Time_s": round(t_train_cnn_f, 4)
}

# ==============================================================================
# 4. CHƯƠNG 4: MẠNG TUẦN TỰ 6 TẦNG (6-LAYER DEEP LSTM) CHO SMS SPAM
# ==============================================================================
print("\n[4/5] Huấn luyện Mô hình 6-Layer Deep LSTM trên SMS Spam...")
df_spam = pd.read_csv(os.path.join(DATA_DIR, 'spam.csv'), encoding='latin-1')
# Chuẩn hóa cột
if 'v1' in df_spam.columns and 'v2' in df_spam.columns:
    texts = df_spam['v2'].values
    labels = (df_spam['v1'].values == 'spam').astype(int)
else:
    texts = df_spam.iloc[:, 1].values
    labels = (df_spam.iloc[:, 0].values == 'spam').astype(int)

# Load existing vocab or build vocab
with open(os.path.join(MODEL_DIR, 'spam_vocab.json'), 'r', encoding='utf-8') as f:
    vocab = json.load(f)

def text_to_seq(t, v, max_len=30):
    words = str(t).lower().split()
    seq = [v.get(w, 1) for w in words[:max_len]]
    if len(seq) < max_len:
        seq = seq + [0] * (max_len - len(seq))
    return seq

X_seq = np.array([text_to_seq(t, vocab) for t in texts])
X_s_tr, X_s_te, y_s_tr, y_s_te = train_test_split(X_seq, labels, test_size=0.2, random_state=42, stratify=labels)

# 6 Layer Sequential:
# f1: Embedding(1002, 32)
# f2: LSTM(32, return_sequences=True)
# f3: LSTM(16, return_sequences=False)
# f4: Dense(16)
# f5: Dense(8)
# f6: Dense(1, Sigmoid)
lstm_6layer = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(30,), name="f1_input"),
    tf.keras.layers.Embedding(input_dim=1002, output_dim=32, name="f1_embedding"),
    tf.keras.layers.LSTM(32, return_sequences=True, name="f2_lstm_1"),
    tf.keras.layers.LSTM(16, return_sequences=False, name="f3_lstm_2"),
    tf.keras.layers.Dense(16, activation='relu', name="f4_dense_16"),
    tf.keras.layers.Dense(8, activation='relu', name="f5_dense_8"),
    tf.keras.layers.Dense(1, activation='sigmoid', name="f6_dense_1")
], name="Deep_LSTM_6Layers_Spam")

lstm_6layer.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

t0 = time.time()
lstm_6layer.fit(X_s_tr, y_s_tr, epochs=6, batch_size=32, verbose=0)
t_train_lstm = time.time() - t0

y_pred_s = (lstm_6layer.predict(X_s_te, verbose=0) >= 0.5).astype(int).flatten()
acc_lstm = accuracy_score(y_s_te, y_pred_s)
f1_lstm = f1_score(y_s_te, y_pred_s)
print(f"-> 6-Layer Deep LSTM SMS Accuracy: {acc_lstm*100:.2f}% | F1: {f1_lstm*100:.2f}% | Thời gian: {t_train_lstm:.3f}s")
print(f"-> Tổng số layer trong mô hình: {len(lstm_6layer.layers)} layers (Thỏa mãn > 5 layer)")

lstm_path = os.path.join(MODEL_DIR, 'ch4_sms_lstm.keras')
lstm_6layer.save(lstm_path)
print(f"-> Đã lưu mô hình 6 layer SMS tại: {lstm_path}")

benchmark_results["Ch4_LSTM_SMS_6Layer"] = {
    "Layers": len(lstm_6layer.layers),
    "Architecture": "Embedding(32) -> LSTM(32) -> LSTM(16) -> Dense(16) -> Dense(8) -> Dense(1)",
    "Accuracy": round(float(acc_lstm), 4),
    "F1-Score": round(float(f1_lstm), 4),
    "Total_Params": int(lstm_6layer.count_params()),
    "Training_Time_s": round(t_train_lstm, 4)
}

# ==============================================================================
# 5. CHƯƠNG 4: MẠNG TUẦN TỰ 6 TẦNG (6-LAYER DEEP LSTM) CHO JENA CLIMATE
# ==============================================================================
print("\n[5/5] Huấn luyện Mô hình 6-Layer Deep LSTM trên Jena Climate...")
df_jena = pd.read_csv(os.path.join(DATA_DIR, 'jena_climate_temp.csv'))
temps = df_jena['T (degC)'].values

mean_t = np.mean(temps)
std_t = np.std(temps)
temps_norm = (temps - mean_t) / std_t

# Tạo cửa sổ trượt W = 24 -> 1
W = 24
X_j, y_j = [], []
step = 5 # Lấy bước mẫu để huấn luyện nhanh
for i in range(0, len(temps_norm) - W, step):
    X_j.append(temps_norm[i:i+W])
    y_j.append(temps_norm[i+W])

X_j = np.array(X_j).reshape(-1, W, 1)
y_j = np.array(y_j)

split_idx = int(len(X_j) * 0.8)
X_j_tr, X_j_te = X_j[:split_idx], X_j[split_idx:]
y_j_tr, y_j_te = y_j[:split_idx], y_j[split_idx:]

# 6 Layer Deep Recurrent Regressor:
# f1: LSTM(32, return_sequences=True)
# f2: LSTM(16, return_sequences=False)
# f3: Dense(16)
# f4: Dense(8)
# f5: Dense(4)
# f6: Dense(1, Linear)
jena_6layer = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(24, 1), name="f1_input"),
    tf.keras.layers.LSTM(32, return_sequences=True, name="f1_lstm_32"),
    tf.keras.layers.LSTM(16, return_sequences=False, name="f2_lstm_16"),
    tf.keras.layers.Dense(16, activation='relu', name="f3_dense_16"),
    tf.keras.layers.Dense(8, activation='relu', name="f4_dense_8"),
    tf.keras.layers.Dense(4, activation='relu', name="f5_dense_4"),
    tf.keras.layers.Dense(1, activation='linear', name="f6_dense_1")
], name="Deep_LSTM_6Layers_Jena")

jena_6layer.compile(optimizer='adam', loss='mse', metrics=['mae'])

t0 = time.time()
jena_6layer.fit(X_j_tr, y_j_tr, epochs=5, batch_size=64, verbose=0)
t_train_jena = time.time() - t0

y_pred_j = jena_6layer.predict(X_j_te, verbose=0).flatten()
mae_norm = np.mean(np.abs(y_pred_j - y_j_te))
mae_celsius = mae_norm * std_t
print(f"-> 6-Layer Deep LSTM Jena MAE: {mae_celsius:.3f} °C | Thời gian: {t_train_jena:.3f}s")
print(f"-> Tổng số layer trong mô hình: {len(jena_6layer.layers)} layers (Thỏa mãn > 5 layer)")

jena_path = os.path.join(MODEL_DIR, 'ch4_jena_lstm.keras')
jena_6layer.save(jena_path)
np.save(os.path.join(MODEL_DIR, 'jena_mean_std.npy'), np.array([mean_t, std_t]))
print(f"-> Đã lưu mô hình 6 layer Jena tại: {jena_path}")

benchmark_results["Ch4_LSTM_Jena_6Layer"] = {
    "Layers": len(jena_6layer.layers),
    "Architecture": "LSTM(32) -> LSTM(16) -> Dense(16) -> Dense(8) -> Dense(4) -> Dense(1)",
    "MAE_Celsius": round(float(mae_celsius), 4),
    "Total_Params": int(jena_6layer.count_params()),
    "Training_Time_s": round(t_train_jena, 4)
}

# Lưu bảng kết quả benchmark của các mô hình > 5 layer
with open(os.path.join(BASE_DIR, 'benchmark_results_deep_models.json'), 'w', encoding='utf-8') as f:
    json.dump(benchmark_results, f, indent=2, ensure_ascii=False)

print("\n==============================================================================")
print("HOÀN THÀNH HUẤN LUYỆN VÀ ĐÓNG GÓI TOÀN BỘ CÁC MÔ HÌNH TRÊN 5 LAYER (> 5 LAYERS)!")
print("==============================================================================")
