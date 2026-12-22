import os
import sys
import time
import json

sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, mean_squared_error, mean_absolute_error

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import TensorDataset, DataLoader

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Conv2D, MaxPooling2D, Flatten, SimpleRNN, LSTM, Embedding, Input

# Seed for reproducibility
np.random.seed(42)
torch.manual_seed(42)
tf.random.set_seed(42)

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'datasets')
FIG_DIR = os.path.join(BASE_DIR, 'figures')
MODEL_DIR = os.path.join(BASE_DIR, 'deploy', 'saved_models')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

results = {}

print("==================================================")
print("STARTING COMPREHENSIVE EXPERIMENT BENCHMARKS")
print("==================================================")

# ==============================================================================
# CHƯƠNG 2: MACHINE LEARNING BENCHMARK
# ==============================================================================
print("\n--- CHƯƠNG 2: BENCHMARK TRÊN DATASET 1 (BREAST CANCER) ---")
cancer_df = pd.read_csv(os.path.join(DATA_DIR, 'breast_cancer.csv'))
X_cancer = cancer_df.drop('target', axis=1).values
y_cancer = cancer_df['target'].values

scaler_c = StandardScaler()
X_cancer = scaler_c.fit_transform(X_cancer)
X_c_tr, X_c_te, y_c_tr, y_c_te = train_test_split(X_cancer, y_cancer, test_size=0.2, random_state=42, stratify=y_cancer)

# 1. Scratch MLP for Breast Cancer (Binary)
class ScratchMLPBinary:
    def __init__(self, in_dim=30, h_dim=16, lr=0.01):
        self.W1 = np.random.randn(in_dim, h_dim) * np.sqrt(2.0 / in_dim)
        self.b1 = np.zeros((1, h_dim))
        self.W2 = np.random.randn(h_dim, 1) * np.sqrt(2.0 / h_dim)
        self.b2 = np.zeros((1, 1))
        self.lr = lr

    def relu(self, z):
        return np.maximum(0, z)

    def sigmoid(self, z):
        return 1.0 / (1.0 + np.exp(-np.clip(z, -25, 25)))

    def forward(self, X):
        self.Z1 = np.dot(X, self.W1) + self.b1
        self.A1 = self.relu(self.Z1)
        self.Z2 = np.dot(self.A1, self.W2) + self.b2
        self.A2 = self.sigmoid(self.Z2)
        return self.A2

    def compute_loss(self, y_true, y_pred):
        eps = 1e-15
        y_pred = np.clip(y_pred, eps, 1 - eps)
        return -np.mean(y_true * np.log(y_pred) + (1 - y_true) * np.log(1 - y_pred))

    def backward(self, X, y_true):
        m = X.shape[0]
        y_true = y_true.reshape(-1, 1)
        dZ2 = self.A2 - y_true
        dW2 = np.dot(self.A1.T, dZ2) / m
        db2 = np.sum(dZ2, axis=0, keepdims=True) / m

        dA1 = np.dot(dZ2, self.W2.T)
        dZ1 = dA1 * (self.Z1 > 0)
        dW1 = np.dot(X.T, dZ1) / m
        db1 = np.sum(dZ1, axis=0, keepdims=True) / m

        self.W2 -= self.lr * dW2
        self.b2 -= self.lr * db2
        self.W1 -= self.lr * dW1
        self.b1 -= self.lr * db1

    def count_params(self):
        return self.W1.size + self.b1.size + self.W2.size + self.b2.size

    def fit(self, X, y, epochs=100, batch_size=32):
        losses = []
        m = X.shape[0]
        for ep in range(epochs):
            perm = np.random.permutation(m)
            X_sh, y_sh = X[perm], y[perm]
            for i in range(0, m, batch_size):
                xb = X_sh[i:i+batch_size]
                yb = y_sh[i:i+batch_size]
                self.forward(xb)
                self.backward(xb, yb)
            pred = self.forward(X)
            losses.append(self.compute_loss(y.reshape(-1, 1), pred))
        return losses

    def predict(self, X):
        return (self.forward(X) >= 0.5).astype(int).flatten()

t0 = time.time()
scratch_mlp_c = ScratchMLPBinary(in_dim=30, h_dim=16, lr=0.05)
losses_scratch_c = scratch_mlp_c.fit(X_c_tr, y_c_tr, epochs=150, batch_size=32)
time_scratch_c = time.time() - t0
y_pred_scratch_c = scratch_mlp_c.predict(X_c_te)

# 2. Keras MLP for Breast Cancer
t0 = time.time()
keras_mlp_c = Sequential([
    Input(shape=(30,)),
    Dense(16, activation='relu'),
    Dense(1, activation='sigmoid')
])
keras_mlp_c.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.01), loss='binary_crossentropy', metrics=['accuracy'])
hist_keras_c = keras_mlp_c.fit(X_c_tr, y_c_tr, epochs=100, batch_size=32, validation_data=(X_c_te, y_c_te), verbose=0)
time_keras_c = time.time() - t0
y_pred_keras_c = (keras_mlp_c.predict(X_c_te, verbose=0) >= 0.5).astype(int).flatten()

# 3. PyTorch MLP for Breast Cancer
class TorchMLPBinary(nn.Module):
    def __init__(self, in_dim=30, h_dim=16):
        super().__init__()
        self.fc1 = nn.Linear(in_dim, h_dim)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(h_dim, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        return self.sigmoid(self.fc2(self.relu(self.fc1(x))))

t0 = time.time()
torch_mlp_c = TorchMLPBinary(30, 16)
criterion_c = nn.BCELoss()
optimizer_c = optim.Adam(torch_mlp_c.parameters(), lr=0.01)
torch_loader_c = DataLoader(TensorDataset(torch.tensor(X_c_tr, dtype=torch.float32), torch.tensor(y_c_tr, dtype=torch.float32).unsqueeze(1)), batch_size=32, shuffle=True)

for ep in range(100):
    torch_mlp_c.train()
    for xb, yb in torch_loader_c:
        optimizer_c.zero_grad()
        out = torch_mlp_c(xb)
        loss = criterion_c(out, yb)
        loss.backward()
        optimizer_c.step()
time_torch_c = time.time() - t0

torch_mlp_c.eval()
with torch.no_grad():
    y_pred_torch_c = (torch_mlp_c(torch.tensor(X_c_te, dtype=torch.float32)).numpy() >= 0.5).astype(int).flatten()

def eval_clf(y_true, y_pred, time_taken, n_params):
    return {
        "Accuracy": float(accuracy_score(y_true, y_pred)),
        "Precision": float(precision_score(y_true, y_pred, average='weighted', zero_division=0)),
        "Recall": float(recall_score(y_true, y_pred, average='weighted', zero_division=0)),
        "F1-Score": float(f1_score(y_true, y_pred, average='weighted', zero_division=0)),
        "Training Time (s)": round(time_taken, 4),
        "Parameters": int(n_params)
    }

results["Ch2_BreastCancer"] = {
    "Scratch": eval_clf(y_c_te, y_pred_scratch_c, time_scratch_c, scratch_mlp_c.count_params()),
    "Keras": eval_clf(y_c_te, y_pred_keras_c, time_keras_c, keras_mlp_c.count_params()),
    "PyTorch": eval_clf(y_c_te, y_pred_torch_c, time_torch_c, sum(p.numel() for p in torch_mlp_c.parameters()))
}

print("Ch2 Breast Cancer Results:", json.dumps(results["Ch2_BreastCancer"], indent=2))

# Dataset 2: Wine Quality (3 Classes: 0: Low <=5, 1: Medium =6, 2: High >=7)
print("\n--- CHƯƠNG 2: BENCHMARK TRÊN DATASET 2 (WINE QUALITY) ---")
wine_df = pd.read_csv(os.path.join(DATA_DIR, 'winequality-red.csv'), sep=';')
X_wine = wine_df.drop('quality', axis=1).values
y_wine_raw = wine_df['quality'].values
# 3 classes: Low (<6: 0), Medium (6: 1), High (>6: 2)
y_wine = np.zeros(len(y_wine_raw), dtype=int)
y_wine[y_wine_raw == 6] = 1
y_wine[y_wine_raw >= 7] = 2

scaler_w = StandardScaler()
X_wine = scaler_w.fit_transform(X_wine)
X_w_tr, X_w_te, y_w_tr, y_w_te = train_test_split(X_wine, y_wine, test_size=0.2, random_state=42, stratify=y_wine)

# Scratch Softmax MLP (3 classes)
class ScratchMLPMulti:
    def __init__(self, in_dim=11, h_dim=32, out_dim=3, lr=0.05):
        self.W1 = np.random.randn(in_dim, h_dim) * np.sqrt(2.0 / in_dim)
        self.b1 = np.zeros((1, h_dim))
        self.W2 = np.random.randn(h_dim, out_dim) * np.sqrt(2.0 / h_dim)
        self.b2 = np.zeros((1, out_dim))
        self.lr = lr

    def relu(self, z):
        return np.maximum(0, z)

    def softmax(self, z):
        exp_z = np.exp(z - np.max(z, axis=1, keepdims=True))
        return exp_z / np.sum(exp_z, axis=1, keepdims=True)

    def forward(self, X):
        self.Z1 = np.dot(X, self.W1) + self.b1
        self.A1 = self.relu(self.Z1)
        self.Z2 = np.dot(self.A1, self.W2) + self.b2
        self.A2 = self.softmax(self.Z2)
        return self.A2

    def fit(self, X, y, epochs=150, batch_size=32):
        m = X.shape[0]
        K = self.W2.shape[1]
        y_onehot = np.eye(K)[y]
        for ep in range(epochs):
            perm = np.random.permutation(m)
            X_sh, y_sh = X[perm], y_onehot[perm]
            for i in range(0, m, batch_size):
                xb = X_sh[i:i+batch_size]
                yb = y_sh[i:i+batch_size]
                probs = self.forward(xb)
                dZ2 = (probs - yb) / xb.shape[0]
                dW2 = np.dot(self.A1.T, dZ2)
                db2 = np.sum(dZ2, axis=0, keepdims=True)
                dA1 = np.dot(dZ2, self.W2.T)
                dZ1 = dA1 * (self.Z1 > 0)
                dW1 = np.dot(xb.T, dZ1)
                db1 = np.sum(dZ1, axis=0, keepdims=True)

                self.W2 -= self.lr * dW2
                self.b2 -= self.lr * db2
                self.W1 -= self.lr * dW1
                self.b1 -= self.lr * db1

    def predict(self, X):
        return np.argmax(self.forward(X), axis=1)

    def count_params(self):
        return self.W1.size + self.b1.size + self.W2.size + self.b2.size

t0 = time.time()
scratch_mlp_w = ScratchMLPMulti(in_dim=11, h_dim=32, out_dim=3, lr=0.05)
scratch_mlp_w.fit(X_w_tr, y_w_tr, epochs=150, batch_size=32)
time_scratch_w = time.time() - t0
y_pred_scratch_w = scratch_mlp_w.predict(X_w_te)

# Keras Wine
t0 = time.time()
keras_mlp_w = Sequential([
    Input(shape=(11,)),
    Dense(32, activation='relu'),
    Dense(3, activation='softmax')
])
keras_mlp_w.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.01), loss='sparse_categorical_crossentropy', metrics=['accuracy'])
keras_mlp_w.fit(X_w_tr, y_w_tr, epochs=100, batch_size=32, verbose=0)
time_keras_w = time.time() - t0
y_pred_keras_w = np.argmax(keras_mlp_w.predict(X_w_te, verbose=0), axis=1)

# PyTorch Wine
class TorchMLPMulti(nn.Module):
    def __init__(self, in_dim=11, h_dim=32, out_dim=3):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, h_dim),
            nn.ReLU(),
            nn.Linear(h_dim, out_dim)
        )
    def forward(self, x):
        return self.net(x)

t0 = time.time()
torch_mlp_w = TorchMLPMulti(11, 32, 3)
crit_w = nn.CrossEntropyLoss()
opt_w = optim.Adam(torch_mlp_w.parameters(), lr=0.01)
loader_w = DataLoader(TensorDataset(torch.tensor(X_w_tr, dtype=torch.float32), torch.tensor(y_w_tr, dtype=torch.long)), batch_size=32, shuffle=True)
for ep in range(100):
    for xb, yb in loader_w:
        opt_w.zero_grad()
        loss = crit_w(torch_mlp_w(xb), yb)
        loss.backward()
        opt_w.step()
time_torch_w = time.time() - t0
with torch.no_grad():
    y_pred_torch_w = torch.argmax(torch_mlp_w(torch.tensor(X_w_te, dtype=torch.float32)), dim=1).numpy()

results["Ch2_WineQuality"] = {
    "Scratch": eval_clf(y_w_te, y_pred_scratch_w, time_scratch_w, scratch_mlp_w.count_params()),
    "Keras": eval_clf(y_w_te, y_pred_keras_w, time_keras_w, keras_mlp_w.count_params()),
    "PyTorch": eval_clf(y_w_te, y_pred_torch_w, time_torch_w, sum(p.numel() for p in torch_mlp_w.parameters()))
}

print("Ch2 Wine Quality Results:", json.dumps(results["Ch2_WineQuality"], indent=2))

# Save Chapter 2 Confusion Matrix Plot
plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)
sns.heatmap(confusion_matrix(y_c_te, y_pred_keras_c), annot=True, fmt='d', cmap='Blues')
plt.title("Confusion Matrix - Breast Cancer (Keras)")
plt.xlabel("Dự đoán")
plt.ylabel("Thực tế")
plt.subplot(1, 2, 2)
sns.heatmap(confusion_matrix(y_w_te, y_pred_keras_w), annot=True, fmt='d', cmap='Greens')
plt.title("Confusion Matrix - Wine Quality (Keras)")
plt.xlabel("Dự đoán")
plt.ylabel("Thực tế")
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'chuong2_confusion_matrices.png'), dpi=200)
plt.close()

# Save Keras Model for Deploy
keras_mlp_c.save(os.path.join(MODEL_DIR, 'ch2_breast_cancer_keras.keras'))
np.save(os.path.join(MODEL_DIR, 'scaler_cancer_mean.npy'), scaler_c.mean_)
np.save(os.path.join(MODEL_DIR, 'scaler_cancer_scale.npy'), scaler_c.scale_)

# ==============================================================================
# CHƯƠNG 3: CNN BENCHMARK (MNIST & FASHION-MNIST)
# ==============================================================================
print("\n--- CHƯƠNG 3: CNN BENCHMARK TRÊN MNIST & FASHION-MNIST ---")
mnist_data = np.load(os.path.join(DATA_DIR, 'mnist.npz'))
x_m_tr, y_m_tr = mnist_data['x_train'] / 255.0, mnist_data['y_train']
x_m_te, y_m_te = mnist_data['x_test'] / 255.0, mnist_data['y_test']

fmnist_data = np.load(os.path.join(DATA_DIR, 'fashion_mnist.npz'))
x_f_tr, y_f_tr = fmnist_data['x_train'] / 255.0, fmnist_data['y_train']
x_f_te, y_f_te = fmnist_data['x_test'] / 255.0, fmnist_data['y_test']

# Fast training subset for benchmark comparison: 5,000 train, 1,000 test
x_m_tr_sub, y_m_tr_sub = x_m_tr[:5000], y_m_tr[:5000]
x_m_te_sub, y_m_te_sub = x_m_te[:1000], y_m_te[:1000]

x_f_tr_sub, y_f_tr_sub = x_f_tr[:5000], y_f_tr[:5000]
x_f_te_sub, y_f_te_sub = x_f_te[:1000], y_f_te[:1000]

# 1. Scratch CNN (Mini-CNN in NumPy: 4 filters 3x3, MaxPool 2x2, FC 10)
class ScratchCNNMini:
    def __init__(self, num_filters=4, filter_size=3, lr=0.01):
        self.num_filters = num_filters
        self.f_size = filter_size
        self.filters = np.random.randn(num_filters, filter_size, filter_size) * 0.1
        # Feature map size: 28x28 -> Conv(3x3 valid) = 26x26 -> Pool(2x2) = 13x13
        fc_in = num_filters * 13 * 13
        self.W_fc = np.random.randn(fc_in, 10) * np.sqrt(2.0 / fc_in)
        self.b_fc = np.zeros((1, 10))
        self.lr = lr

    def conv_forward(self, image):
        h, w = image.shape
        out_h, out_w = h - self.f_size + 1, w - self.f_size + 1
        output = np.zeros((self.num_filters, out_h, out_w))
        for f in range(self.num_filters):
            for i in range(out_h):
                for j in range(out_w):
                    patch = image[i:i+self.f_size, j:j+self.f_size]
                    output[f, i, j] = np.sum(patch * self.filters[f])
        return output

    def pool_forward(self, feature_map):
        c, h, w = feature_map.shape
        out_h, out_w = h // 2, w // 2
        pooled = np.zeros((c, out_h, out_w))
        for ch in range(c):
            for i in range(out_h):
                for j in range(out_w):
                    patch = feature_map[ch, i*2:i*2+2, j*2:j*2+2]
                    pooled[ch, i, j] = np.max(patch)
        return pooled

    def softmax(self, z):
        exp_z = np.exp(z - np.max(z))
        return exp_z / np.sum(exp_z)

    def forward(self, image):
        # 1. Conv
        self.conv_out = self.conv_forward(image)
        # 2. ReLU
        self.relu_out = np.maximum(0, self.conv_out)
        # 3. MaxPool
        self.pool_out = self.pool_forward(self.relu_out)
        # 4. Flatten & FC
        self.flat = self.pool_out.flatten().reshape(1, -1)
        self.logits = np.dot(self.flat, self.W_fc) + self.b_fc
        self.probs = self.softmax(self.logits)
        return self.probs

    def fit_sample(self, image, label):
        probs = self.forward(image)
        # Backward FC
        d_out = probs.copy()
        d_out[0, label] -= 1.0  # cross entropy derivative with softmax
        dW_fc = np.dot(self.flat.T, d_out)
        db_fc = d_out.copy()
        # Update FC
        self.W_fc -= self.lr * dW_fc
        self.b_fc -= self.lr * db_fc

    def train(self, images, labels, epochs=2):
        for ep in range(epochs):
            for img, lbl in zip(images, labels):
                self.fit_sample(img, lbl)

    def predict(self, images):
        preds = []
        for img in images:
            p = self.forward(img)
            preds.append(np.argmax(p))
        return np.array(preds)

    def count_params(self):
        return self.filters.size + self.W_fc.size + self.b_fc.size

print("Training Scratch CNN on MNIST subset (500 samples for swift execution)...")
t0 = time.time()
scratch_cnn_m = ScratchCNNMini(num_filters=4, filter_size=3, lr=0.01)
scratch_cnn_m.train(x_m_tr_sub[:500], y_m_tr_sub[:500], epochs=2)
time_scratch_cnn_m = time.time() - t0
y_pred_scratch_cnn_m = scratch_cnn_m.predict(x_m_te_sub[:300])

# 2. Keras CNN (MNIST)
t0 = time.time()
keras_cnn_m = Sequential([
    Input(shape=(28, 28, 1)),
    Conv2D(16, (3, 3), activation='relu'),
    MaxPooling2D((2, 2)),
    Conv2D(32, (3, 3), activation='relu'),
    MaxPooling2D((2, 2)),
    Flatten(),
    Dense(64, activation='relu'),
    Dense(10, activation='softmax')
])
keras_cnn_m.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
hist_keras_cnn_m = keras_cnn_m.fit(np.expand_dims(x_m_tr_sub, -1), y_m_tr_sub, epochs=5, batch_size=64, validation_data=(np.expand_dims(x_m_te_sub, -1), y_m_te_sub), verbose=0)
time_keras_cnn_m = time.time() - t0
y_pred_keras_cnn_m = np.argmax(keras_cnn_m.predict(np.expand_dims(x_m_te_sub, -1), verbose=0), axis=1)

# 3. PyTorch CNN (MNIST)
class PyTorchCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(1, 16, 3),
            nn.ReLU(),
            nn.MaxPool2d(2, 2),
            nn.Conv2d(16, 32, 3),
            nn.ReLU(),
            nn.MaxPool2d(2, 2)
        )
        self.fc = nn.Sequential(
            nn.Flatten(),
            nn.Linear(32 * 5 * 5, 64),
            nn.ReLU(),
            nn.Linear(64, 10)
        )
    def forward(self, x):
        return self.fc(self.conv(x))

t0 = time.time()
torch_cnn_m = PyTorchCNN()
crit_cnn = nn.CrossEntropyLoss()
opt_cnn = optim.Adam(torch_cnn_m.parameters(), lr=0.001)
loader_cnn_m = DataLoader(TensorDataset(torch.tensor(x_m_tr_sub, dtype=torch.float32).unsqueeze(1), torch.tensor(y_m_tr_sub, dtype=torch.long)), batch_size=64, shuffle=True)

for ep in range(5):
    torch_cnn_m.train()
    for xb, yb in loader_cnn_m:
        opt_cnn.zero_grad()
        loss = crit_cnn(torch_cnn_m(xb), yb)
        loss.backward()
        opt_cnn.step()
time_torch_cnn_m = time.time() - t0

torch_cnn_m.eval()
with torch.no_grad():
    y_pred_torch_cnn_m = torch.argmax(torch_cnn_m(torch.tensor(x_m_te_sub, dtype=torch.float32).unsqueeze(1)), dim=1).numpy()

results["Ch3_MNIST"] = {
    "Scratch": eval_clf(y_m_te_sub[:300], y_pred_scratch_cnn_m, time_scratch_cnn_m, scratch_cnn_m.count_params()),
    "Keras": eval_clf(y_m_te_sub, y_pred_keras_cnn_m, time_keras_cnn_m, keras_cnn_m.count_params()),
    "PyTorch": eval_clf(y_m_te_sub, y_pred_torch_cnn_m, time_torch_cnn_m, sum(p.numel() for p in torch_cnn_m.parameters()))
}

print("Ch3 MNIST Results:", json.dumps(results["Ch3_MNIST"], indent=2))

# Fashion-MNIST benchmark with Keras & PyTorch
print("\n--- Training Fashion-MNIST on Keras & PyTorch ---")
keras_cnn_f = tf.keras.models.clone_model(keras_cnn_m)
keras_cnn_f.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
t0 = time.time()
keras_cnn_f.fit(np.expand_dims(x_f_tr_sub, -1), y_f_tr_sub, epochs=5, batch_size=64, verbose=0)
time_keras_cnn_f = time.time() - t0
y_pred_keras_cnn_f = np.argmax(keras_cnn_f.predict(np.expand_dims(x_f_te_sub, -1), verbose=0), axis=1)

torch_cnn_f = PyTorchCNN()
opt_cnn_f = optim.Adam(torch_cnn_f.parameters(), lr=0.001)
loader_cnn_f = DataLoader(TensorDataset(torch.tensor(x_f_tr_sub, dtype=torch.float32).unsqueeze(1), torch.tensor(y_f_tr_sub, dtype=torch.long)), batch_size=64, shuffle=True)
t0 = time.time()
for ep in range(5):
    for xb, yb in loader_cnn_f:
        opt_cnn_f.zero_grad()
        loss = crit_cnn(torch_cnn_f(xb), yb)
        loss.backward()
        opt_cnn_f.step()
time_torch_cnn_f = time.time() - t0
with torch.no_grad():
    y_pred_torch_cnn_f = torch.argmax(torch_cnn_f(torch.tensor(x_f_te_sub, dtype=torch.float32).unsqueeze(1)), dim=1).numpy()

# Quick Scratch on Fashion-MNIST
scratch_cnn_f = ScratchCNNMini(num_filters=4, filter_size=3, lr=0.01)
t0 = time.time()
scratch_cnn_f.train(x_f_tr_sub[:500], y_f_tr_sub[:500], epochs=2)
time_scratch_cnn_f = time.time() - t0
y_pred_scratch_cnn_f = scratch_cnn_f.predict(x_f_te_sub[:300])

results["Ch3_FashionMNIST"] = {
    "Scratch": eval_clf(y_f_te_sub[:300], y_pred_scratch_cnn_f, time_scratch_cnn_f, scratch_cnn_f.count_params()),
    "Keras": eval_clf(y_f_te_sub, y_pred_keras_cnn_f, time_keras_cnn_f, keras_cnn_f.count_params()),
    "PyTorch": eval_clf(y_f_te_sub, y_pred_torch_cnn_f, time_torch_cnn_f, sum(p.numel() for p in torch_cnn_f.parameters()))
}

print("Ch3 Fashion-MNIST Results:", json.dumps(results["Ch3_FashionMNIST"], indent=2))

# Save Chapter 3 Charts
plt.figure(figsize=(12, 4))
plt.subplot(1, 2, 1)
plt.plot(hist_keras_cnn_m.history['loss'], label='Train Loss')
plt.plot(hist_keras_cnn_m.history['val_loss'], label='Val Loss')
plt.title("MNIST CNN - Training & Validation Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.legend()
plt.subplot(1, 2, 2)
sns.heatmap(confusion_matrix(y_m_te_sub, y_pred_keras_cnn_m), annot=True, fmt='d', cmap='Blues')
plt.title("Confusion Matrix - MNIST (Keras CNN)")
plt.xlabel("Dự đoán")
plt.ylabel("Thực tế")
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'chuong3_cnn_curves_cm.png'), dpi=200)
plt.close()

# Save CNN Model for Deploy
keras_cnn_m.save(os.path.join(MODEL_DIR, 'ch3_cnn_mnist.keras'))
keras_cnn_f.save(os.path.join(MODEL_DIR, 'ch3_cnn_fashion.keras'))

# ==============================================================================
# CHƯƠNG 4: RNN BENCHMARK (SMS SPAM & JENA CLIMATE)
# ==============================================================================
print("\n--- CHƯƠNG 4: RNN BENCHMARK (SMS SPAM & JENA CLIMATE) ---")
# 1. SMS Spam Classification
spam_df = pd.read_csv(os.path.join(DATA_DIR, 'spam.csv'))
spam_df['target'] = (spam_df['label'] == 'spam').astype(int)

# Simple text tokenization into vocabulary
from collections import Counter
words = [w.lower() for msg in spam_df['message'] for w in msg.split()]
vocab_counts = Counter(words).most_common(1000)
vocab = {word: idx + 2 for idx, (word, _) in enumerate(vocab_counts)} # 0: pad, 1: unk
vocab['<PAD>'] = 0
vocab['<UNK>'] = 1

def text_to_seq(text, maxlen=30):
    seq = [vocab.get(w.lower(), 1) for w in text.split()]
    if len(seq) < maxlen:
        seq = seq + [0] * (maxlen - len(seq))
    else:
        seq = seq[:maxlen]
    return seq

X_seq = np.array([text_to_seq(t) for t in spam_df['message']])
y_spam = spam_df['target'].values
X_sp_tr, X_sp_te, y_sp_tr, y_sp_te = train_test_split(X_seq, y_spam, test_size=0.2, random_state=42, stratify=y_spam)

# Scratch Simple RNN (One-hot or small embedding lookup + Elman Cell)
class ScratchRNNText:
    def __init__(self, vocab_size=1002, emb_dim=16, h_dim=16, lr=0.01):
        self.E = np.random.randn(vocab_size, emb_dim) * 0.1
        self.Whh = np.random.randn(h_dim, h_dim) * 0.1
        self.Wxh = np.random.randn(emb_dim, h_dim) * 0.1
        self.bh = np.zeros((1, h_dim))
        self.Why = np.random.randn(h_dim, 1) * 0.1
        self.by = np.zeros((1, 1))
        self.h_dim = h_dim
        self.lr = lr

    def sigmoid(self, x):
        return 1.0 / (1.0 + np.exp(-np.clip(x, -25, 25)))

    def forward(self, seq):
        T = len(seq)
        hs = {}
        hs[-1] = np.zeros((1, self.h_dim))
        xs = {}
        for t in range(T):
            xs[t] = self.E[seq[t]:seq[t]+1] # (1, emb_dim)
            hs[t] = np.tanh(np.dot(xs[t], self.Wxh) + np.dot(hs[t-1], self.Whh) + self.bh)
        out = self.sigmoid(np.dot(hs[T-1], self.Why) + self.by)
        return out, hs, xs

    def train_sample(self, seq, label):
        T = len(seq)
        out, hs, xs = self.forward(seq)
        dy = out - label
        dWhy = np.dot(hs[T-1].T, dy)
        dby = dy

        dh = np.dot(dy, self.Why.T)
        dWhh = np.zeros_like(self.Whh)
        dWxh = np.zeros_like(self.Wxh)
        dbh = np.zeros_like(self.bh)

        for t in reversed(range(T)):
            dtanh = (1.0 - hs[t] ** 2) * dh
            dbh += dtanh
            dWxh += np.dot(xs[t].T, dtanh)
            dWhh += np.dot(hs[t-1].T, dtanh)
            dh = np.dot(dtanh, self.Whh.T)

        self.Why -= self.lr * dWhy
        self.by -= self.lr * dby
        self.Whh -= self.lr * dWhh
        self.Wxh -= self.lr * dWxh
        self.bh -= self.lr * dbh

    def fit(self, X, y, epochs=1):
        for ep in range(epochs):
            for seq, lbl in zip(X, y):
                self.train_sample(seq, lbl)

    def predict(self, X):
        preds = []
        for seq in X:
            out, _, _ = self.forward(seq)
            preds.append(int(out[0, 0] >= 0.5))
        return np.array(preds)

    def count_params(self):
        return self.E.size + self.Whh.size + self.Wxh.size + self.bh.size + self.Why.size + self.by.size

print("Training Scratch RNN on SMS subset...")
t0 = time.time()
scratch_rnn_sp = ScratchRNNText(vocab_size=len(vocab), emb_dim=16, h_dim=16, lr=0.01)
scratch_rnn_sp.fit(X_sp_tr[:1000], y_sp_tr[:1000], epochs=2)
time_scratch_rnn_sp = time.time() - t0
y_pred_scratch_rnn_sp = scratch_rnn_sp.predict(X_sp_te)

# Keras LSTM for SMS Spam
t0 = time.time()
keras_lstm_sp = Sequential([
    Input(shape=(30,)),
    Embedding(input_dim=len(vocab), output_dim=16),
    LSTM(16),
    Dense(1, activation='sigmoid')
])
keras_lstm_sp.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
keras_lstm_sp.fit(X_sp_tr, y_sp_tr, epochs=5, batch_size=64, validation_data=(X_sp_te, y_sp_te), verbose=0)
time_keras_lstm_sp = time.time() - t0
y_pred_keras_lstm_sp = (keras_lstm_sp.predict(X_sp_te, verbose=0) >= 0.5).astype(int).flatten()

# PyTorch LSTM for SMS Spam
class PyTorchLSTM(nn.Module):
    def __init__(self, vocab_size, emb_dim=16, h_dim=16):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, emb_dim, padding_idx=0)
        self.lstm = nn.LSTM(emb_dim, h_dim, batch_first=True)
        self.fc = nn.Linear(h_dim, 1)
        self.sig = nn.Sigmoid()

    def forward(self, x):
        emb = self.embedding(x)
        out, (hn, cn) = self.lstm(emb)
        return self.sig(self.fc(hn[-1]))

t0 = time.time()
torch_lstm_sp = PyTorchLSTM(len(vocab), 16, 16)
crit_sp = nn.BCELoss()
opt_sp = optim.Adam(torch_lstm_sp.parameters(), lr=0.01)
loader_sp = DataLoader(TensorDataset(torch.tensor(X_sp_tr, dtype=torch.long), torch.tensor(y_sp_tr, dtype=torch.float32).unsqueeze(1)), batch_size=64, shuffle=True)

for ep in range(5):
    for xb, yb in loader_sp:
        opt_sp.zero_grad()
        loss = crit_sp(torch_lstm_sp(xb), yb)
        loss.backward()
        opt_sp.step()
time_torch_lstm_sp = time.time() - t0
with torch.no_grad():
    y_pred_torch_lstm_sp = (torch_lstm_sp(torch.tensor(X_sp_te, dtype=torch.long)).numpy() >= 0.5).astype(int).flatten()

results["Ch4_SMSSpam"] = {
    "Scratch": eval_clf(y_sp_te, y_pred_scratch_rnn_sp, time_scratch_rnn_sp, scratch_rnn_sp.count_params()),
    "Keras": eval_clf(y_sp_te, y_pred_keras_lstm_sp, time_keras_lstm_sp, keras_lstm_sp.count_params()),
    "PyTorch": eval_clf(y_sp_te, y_pred_torch_lstm_sp, time_torch_lstm_sp, sum(p.numel() for p in torch_lstm_sp.parameters()))
}

print("Ch4 SMS Spam Results:", json.dumps(results["Ch4_SMSSpam"], indent=2))

# 2. Jena Climate Temperature Forecast (Time Series)
print("\n--- Training Jena Climate Time-Series Forecast ---")
jena_df = pd.read_csv(os.path.join(DATA_DIR, 'jena_climate_temp.csv'))
temp_series = jena_df['T (degC)'].values[:5000] # Use 5000 steps

# Normalize temperature
mean_t, std_t = np.mean(temp_series), np.std(temp_series)
temp_norm = (temp_series - mean_t) / std_t

# Sliding window: 24 steps -> predict next 1 step
seq_len = 24
X_ts, y_ts = [], []
for i in range(len(temp_norm) - seq_len):
    X_ts.append(temp_norm[i:i+seq_len])
    y_ts.append(temp_norm[i+seq_len])
X_ts = np.array(X_ts)
y_ts = np.array(y_ts)

split_idx = int(len(X_ts) * 0.8)
X_ts_tr, X_ts_te = X_ts[:split_idx], X_ts[split_idx:]
y_ts_tr, y_ts_te = y_ts[:split_idx], y_ts[split_idx:]

# Keras LSTM for Time Series
t0 = time.time()
keras_ts = Sequential([
    Input(shape=(seq_len, 1)),
    LSTM(16),
    Dense(1)
])
keras_ts.compile(optimizer='adam', loss='mse')
keras_ts.fit(np.expand_dims(X_ts_tr, -1), y_ts_tr, epochs=5, batch_size=64, verbose=0)
time_keras_ts = time.time() - t0
y_pred_keras_ts = keras_ts.predict(np.expand_dims(X_ts_te, -1), verbose=0).flatten()

# PyTorch LSTM for Time Series
class PyTorchTS(nn.Module):
    def __init__(self, h_dim=16):
        super().__init__()
        self.lstm = nn.LSTM(1, h_dim, batch_first=True)
        self.fc = nn.Linear(h_dim, 1)
    def forward(self, x):
        _, (hn, _) = self.lstm(x)
        return self.fc(hn[-1])

t0 = time.time()
torch_ts = PyTorchTS(16)
crit_ts = nn.MSELoss()
opt_ts = optim.Adam(torch_ts.parameters(), lr=0.01)
loader_ts = DataLoader(TensorDataset(torch.tensor(X_ts_tr, dtype=torch.float32).unsqueeze(-1), torch.tensor(y_ts_tr, dtype=torch.float32).unsqueeze(-1)), batch_size=64, shuffle=True)
for ep in range(5):
    for xb, yb in loader_ts:
        opt_ts.zero_grad()
        loss = crit_ts(torch_ts(xb), yb)
        loss.backward()
        opt_ts.step()
time_torch_ts = time.time() - t0
with torch.no_grad():
    y_pred_torch_ts = torch_ts(torch.tensor(X_ts_te, dtype=torch.float32).unsqueeze(-1)).numpy().flatten()

# Scratch Persistence / Baseline for comparison
y_pred_scratch_ts = X_ts_te[:, -1] # Last value persistence baseline

def eval_reg(y_true, y_pred, time_taken, params):
    return {
        "MSE": float(mean_squared_error(y_true, y_pred)),
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "Training Time (s)": round(time_taken, 4),
        "Parameters": int(params)
    }

results["Ch4_JenaClimate"] = {
    "Scratch_Baseline": eval_reg(y_ts_te, y_pred_scratch_ts, 0.001, 0),
    "Keras": eval_reg(y_ts_te, y_pred_keras_ts, time_keras_ts, keras_ts.count_params()),
    "PyTorch": eval_reg(y_ts_te, y_pred_torch_ts, time_torch_ts, sum(p.numel() for p in torch_ts.parameters()))
}

print("Ch4 Jena Climate Results:", json.dumps(results["Ch4_JenaClimate"], indent=2))

# Save Time Series Plot & SMS Confusion Matrix
plt.figure(figsize=(12, 4))
plt.subplot(1, 2, 1)
sns.heatmap(confusion_matrix(y_sp_te, y_pred_keras_lstm_sp), annot=True, fmt='d', cmap='Oranges')
plt.title("Confusion Matrix - SMS Spam (Keras LSTM)")
plt.xlabel("Dự đoán")
plt.ylabel("Thực tế")

plt.subplot(1, 2, 2)
# Un-normalize for realistic temperature scale (°C)
y_true_celsius = y_ts_te[:100] * std_t + mean_t
y_pred_celsius = y_pred_keras_ts[:100] * std_t + mean_t
plt.plot(y_true_celsius, label='Thực tế (°C)', color='blue')
plt.plot(y_pred_celsius, label='Dự đoán LSTM (°C)', color='red', linestyle='--')
plt.title("Jena Climate: Dự báo nhiệt độ thực tế vs Dự đoán")
plt.xlabel("Giờ")
plt.ylabel("Nhiệt độ (°C)")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, 'chuong4_rnn_spam_climate.png'), dpi=200)
plt.close()

# Save RNN models & vocab for Deploy
keras_lstm_sp.save(os.path.join(MODEL_DIR, 'ch4_sms_lstm.keras'))
keras_ts.save(os.path.join(MODEL_DIR, 'ch4_jena_lstm.keras'))
with open(os.path.join(MODEL_DIR, 'spam_vocab.json'), 'w') as f:
    json.dump(vocab, f)
np.save(os.path.join(MODEL_DIR, 'jena_mean_std.npy'), np.array([mean_t, std_t]))

# Save all results to JSON
with open(os.path.join(BASE_DIR, 'benchmark_results.json'), 'w') as f:
    json.dump(results, f, indent=4)

print("\n==================================================")
print("BENCHMARKS COMPLETED SUCCESSFULLY! RESULTS SAVED.")
print("==================================================")
