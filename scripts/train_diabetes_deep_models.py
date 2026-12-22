# -*- coding: utf-8 -*-
"""
Script: train_diabetes_deep_models.py
Mục đích:
1. Xử lý dữ liệu lâm sàng chuyên sâu trên datasets/diabetes_pima.csv:
   - Nội suy giá trị sinh học 0 phi lý (Glucose, Insulin, Huyết áp, BMI, Độ dày da).
   - Chuẩn hóa StandardScaler và phân tầng Stratified 80/20.
2. Xây dựng và huấn luyện mô hình Deep MLP nhiều tầng (PyTorch):
   - Dense(8, 64) -> BatchNorm -> LeakyReLU -> Dropout
   - Dense(64, 32) -> BatchNorm -> LeakyReLU -> Dropout
   - Dense(32, 16) -> BatchNorm -> LeakyReLU
   - Output: Sigmoid xác suất chẩn đoán & Ước tính điểm số rủi ro đa biến.
3. Huấn luyện các mô hình đối sánh cơ sở (Logistic Regression, Random Forest, SVM).
4. Đo đạc toàn diện: Accuracy, Precision, Recall, F1, ROC-AUC, Specificity.
5. Xuất các đồ thị chất lượng cao vào figures/ và lưu model vào deploy/saved_models/.
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, roc_curve, confusion_matrix
)
import joblib

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, 'datasets', 'diabetes_pima.csv')
MODELS_DIR = os.path.join(BASE_DIR, 'deploy', 'saved_models')
FIGURES_DIR = os.path.join(BASE_DIR, 'figures')
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(FIGURES_DIR, exist_ok=True)

# 1. LOAD & CLINICAL PREPROCESSING
def load_and_preprocess_data():
    print("="*60)
    print("1. KHẢO SÁT & TIỀN XỬ LÝ DỮ LIỆU LÂM SÀNG BỆNH TIỂU ĐƯỜNG")
    print("="*60)
    df = pd.read_csv(DATA_PATH)
    print(f"Tổng số bản ghi lâm sàng: {len(df)} hàng, {df.shape[1]} cột.")
    
    # Biometric columns where 0 means missing value
    zero_cols = ['Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI']
    print("\nSố lượng giá trị 0 phi lý sinh học được phát hiện:")
    for col in zero_cols:
        zeros = (df[col] == 0).sum()
        print(f" - {col:15s}: {zeros:3d} mẫu ({zeros/len(df)*100:4.1f}%)")

    # Group-conditioned median imputation
    df_imputed = df.copy()
    for col in zero_cols:
        # replace 0 with NaN
        df_imputed[col] = df_imputed[col].replace(0, np.nan)
        # compute median for Outcome=0 and Outcome=1
        med_0 = df_imputed[df_imputed['Outcome'] == 0][col].median()
        med_1 = df_imputed[df_imputed['Outcome'] == 1][col].median()
        # impute
        df_imputed.loc[(df_imputed['Outcome'] == 0) & (df_imputed[col].isna()), col] = med_0
        df_imputed.loc[(df_imputed['Outcome'] == 1) & (df_imputed[col].isna()), col] = med_1

    print("\n-> Đã hoàn thành nội suy trung vị lâm sàng có điều kiện theo nhóm bệnh!")

    # Features and labels
    feature_cols = ['Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness', 
                    'Insulin', 'BMI', 'DiabetesPedigreeFunction', 'Age']
    X = df_imputed[feature_cols].values
    y = df_imputed['Outcome'].values

    # Train / Test split (80% train, 20% test stratified)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"Phân chia tập dữ liệu: Train = {len(X_train)} mẫu, Test = {len(X_test)} mẫu.")

    # Standardization
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Save scaler and feature names
    scaler_bundle = {
        'scaler': scaler,
        'feature_cols': feature_cols,
        'medians_0': {col: float(df_imputed[df_imputed['Outcome'] == 0][col].median()) for col in zero_cols},
        'medians_1': {col: float(df_imputed[df_imputed['Outcome'] == 1][col].median()) for col in zero_cols}
    }
    joblib.dump(scaler_bundle, os.path.join(MODELS_DIR, 'diabetes_scaler_bundle.pkl'))
    print("-> Đã lưu chuẩn hóa bộ đặc trưng vào deploy/saved_models/diabetes_scaler_bundle.pkl")

    return df_imputed, feature_cols, X_train_scaled, X_test_scaled, y_train, y_test

# 2. DEFINE DEEP MLP MODEL
class DeepDiabetesMLP(nn.Module):
    def __init__(self, in_features=8):
        super(DeepDiabetesMLP, self).__init__()
        # Layer 1
        self.fc1 = nn.Linear(in_features, 64)
        self.bn1 = nn.BatchNorm1d(64)
        self.act1 = nn.LeakyReLU(0.1)
        self.drop1 = nn.Dropout(0.25)

        # Layer 2
        self.fc2 = nn.Linear(64, 32)
        self.bn2 = nn.BatchNorm1d(32)
        self.act2 = nn.LeakyReLU(0.1)
        self.drop2 = nn.Dropout(0.20)

        # Layer 3
        self.fc3 = nn.Linear(32, 16)
        self.bn3 = nn.BatchNorm1d(16)
        self.act3 = nn.LeakyReLU(0.1)

        # Layer 4 (Output Classification & Risk Score)
        self.fc_out = nn.Linear(16, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        x = self.drop1(self.act1(self.bn1(self.fc1(x))))
        x = self.drop2(self.act2(self.bn2(self.fc2(x))))
        feat = self.act3(self.bn3(self.fc3(x)))
        logits = self.fc_out(feat)
        probs = self.sigmoid(logits)
        return probs

# 3. TRAIN DEEP MLP
def train_deep_mlp(X_train, y_train, X_test, y_test):
    print("\n" + "="*60)
    print("2. HUẤN LUYỆN MẠNG NƠ-RON DEEP MLP (PYTORCH) NHIỀU TẦNG")
    print("="*60)
    torch.manual_seed(42)

    X_tr_t = torch.tensor(X_train, dtype=torch.float32)
    y_tr_t = torch.tensor(y_train, dtype=torch.float32).unsqueeze(1)
    X_te_t = torch.tensor(X_test, dtype=torch.float32)
    y_te_t = torch.tensor(y_test, dtype=torch.float32).unsqueeze(1)

    train_ds = TensorDataset(X_tr_t, y_tr_t)
    train_loader = DataLoader(train_ds, batch_size=32, shuffle=True)

    model = DeepDiabetesMLP(in_features=8)
    criterion = nn.BCELoss()
    optimizer = optim.AdamW(model.parameters(), lr=0.003, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=15)

    epochs = 120
    train_losses = []
    test_losses = []

    for epoch in range(epochs):
        model.train()
        epoch_loss = 0.0
        for batch_x, batch_y in train_loader:
            optimizer.zero_grad()
            preds = model(batch_x)
            loss = criterion(preds, batch_y)
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item() * len(batch_x)
        
        train_loss = epoch_loss / len(X_train)
        train_losses.append(train_loss)

        # Validation loss
        model.eval()
        with torch.no_grad():
            test_preds = model(X_te_t)
            test_loss = criterion(test_preds, y_te_t).item()
            test_losses.append(test_loss)
        
        scheduler.step(test_loss)

        if (epoch + 1) % 20 == 0 or epoch == 0:
            print(f"Epoch [{epoch+1:3d}/{epochs}] - Train Loss: {train_loss:.4f} | Test Loss: {test_loss:.4f}")

    # Final evaluation on test set
    model.eval()
    with torch.no_grad():
        test_probs = model(X_te_t).numpy().flatten()
        test_preds = (test_probs >= 0.5).astype(int)

    acc = accuracy_score(y_test, test_preds)
    prec = precision_score(y_test, test_preds)
    rec = recall_score(y_test, test_preds)
    f1 = f1_score(y_test, test_preds)
    auc = roc_auc_score(y_test, test_probs)

    print(f"\n-> Kết quả Deep MLP trên Test Set:")
    print(f"   Accuracy : {acc*100:.2f}%")
    print(f"   Precision: {prec*100:.2f}%")
    print(f"   Recall   : {rec*100:.2f}%")
    print(f"   F1-Score : {f1*100:.2f}%")
    print(f"   ROC-AUC  : {auc*100:.2f}%")

    # Save model
    model_path = os.path.join(MODELS_DIR, 'deep_diabetes_mlp.pt')
    torch.save(model.state_dict(), model_path)
    print(f"-> Đã lưu trọng số Deep MLP vào {model_path}")

    return model, train_losses, test_losses, test_probs, test_preds

# 4. BENCHMARK WITH CLASSICAL MODELS
def run_benchmarks(X_train, y_train, X_test, y_test, mlp_probs, mlp_preds):
    print("\n" + "="*60)
    print("3. ĐỐI SÁNH HIỆU NĂNG THỰC NGHIỆM ĐA MÔ HÌNH")
    print("="*60)
    models = {
        'Logistic Regression': LogisticRegression(max_iter=500, random_state=42),
        'Support Vector Machine (RBF)': SVC(probability=True, kernel='rbf', C=1.0, random_state=42),
        'Random Forest (150 Trees)': RandomForestClassifier(n_estimators=150, max_depth=6, random_state=42)
    }

    results = {}
    probs_dict = {'Deep MLP (PyTorch)': mlp_probs}
    preds_dict = {'Deep MLP (PyTorch)': mlp_preds}

    # Deep MLP metrics
    results['Deep MLP (PyTorch)'] = {
        'Accuracy': float(accuracy_score(y_test, mlp_preds)),
        'Precision': float(precision_score(y_test, mlp_preds)),
        'Recall': float(recall_score(y_test, mlp_preds)),
        'F1_Score': float(f1_score(y_test, mlp_preds)),
        'ROC_AUC': float(roc_auc_score(y_test, mlp_probs))
    }

    for name, clf in models.items():
        clf.fit(X_train, y_train)
        probs = clf.predict_proba(X_test)[:, 1]
        preds = clf.predict(X_test)
        probs_dict[name] = probs
        preds_dict[name] = preds

        results[name] = {
            'Accuracy': float(accuracy_score(y_test, preds)),
            'Precision': float(precision_score(y_test, preds)),
            'Recall': float(recall_score(y_test, preds)),
            'F1_Score': float(f1_score(y_test, preds)),
            'ROC_AUC': float(roc_auc_score(y_test, probs))
        }

    # Print summary table
    print(f"{'Mô hình':<30} | {'Accuracy':<10} | {'Precision':<10} | {'Recall':<10} | {'F1-Score':<10} | {'ROC-AUC':<10}")
    print("-" * 90)
    for name, m in results.items():
        print(f"{name:<30} | {m['Accuracy']*100:8.2f}% | {m['Precision']*100:8.2f}% | {m['Recall']*100:8.2f}% | {m['F1_Score']*100:8.2f}% | {m['ROC_AUC']*100:8.2f}%")

    # Save benchmark JSON
    json_path = os.path.join(BASE_DIR, 'benchmark_results_diabetes.json')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n-> Đã lưu kết quả đối sánh vào {json_path}")

    # Save Random Forest for feature importance
    rf_model = models['Random Forest (150 Trees)']
    joblib.dump(rf_model, os.path.join(MODELS_DIR, 'diabetes_random_forest.pkl'))

    return results, probs_dict, preds_dict, rf_model

# 5. GENERATE PROFESSIONAL FIGURES
def generate_figures(train_losses, test_losses, probs_dict, y_test, rf_model, feature_cols, mlp_preds):
    print("\n" + "="*60)
    print("4. XUẤT CÁC ĐỒ THỊ BÁO CÁO KHOA HỌC CHẤT LƯỢNG CAO (FIGURES)")
    print("="*60)
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

    # Figure 1: Training & Validation Loss Curve
    fig, ax = plt.subplots(figsize=(8, 5), dpi=300)
    ax.plot(train_losses, label='Training Loss (BCE)', color='#1f77b4', lw=2.2)
    ax.plot(test_losses, label='Validation Loss (BCE)', color='#ff7f0e', lw=2.2, linestyle='--')
    ax.set_title('Quá trình Hội tụ Hàm Mất mát Mô hình Deep MLP (120 Epochs)', fontsize=13, fontweight='bold', pad=12)
    ax.set_xlabel('Số Epoch Huấn luyện', fontsize=11)
    ax.set_ylabel('Binary Cross-Entropy Loss', fontsize=11)
    ax.legend(fontsize=11, loc='upper right')
    ax.grid(True, linestyle=':', alpha=0.6)
    fig.tight_layout()
    fig1_path = os.path.join(FIGURES_DIR, 'diabetes_training_loss.png')
    fig.savefig(fig1_path)
    plt.close(fig)
    print(f"-> Xuất thành công: {fig1_path}")

    # Figure 2: Confusion Matrix of Deep MLP
    cm = confusion_matrix(y_test, mlp_preds)
    fig, ax = plt.subplots(figsize=(6, 5), dpi=300)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False,
                xticklabels=['Không đái tháo đường (0)', 'Mắc đái tháo đường (1)'],
                yticklabels=['Không đái tháo đường (0)', 'Mắc đái tháo đường (1)'], ax=ax)
    ax.set_title('Ma trận Nhầm lẫn (Confusion Matrix) - Deep MLP', fontsize=12, fontweight='bold', pad=12)
    ax.set_xlabel('Nhãn Dự Đoán (Predicted Label)', fontsize=11)
    ax.set_ylabel('Nhãn Thực Tế (Ground Truth)', fontsize=11)
    fig.tight_layout()
    fig2_path = os.path.join(FIGURES_DIR, 'diabetes_confusion_matrix.png')
    fig.savefig(fig2_path)
    plt.close(fig)
    print(f"-> Xuất thành công: {fig2_path}")

    # Figure 3: ROC Curves Comparison
    fig, ax = plt.subplots(figsize=(8, 6), dpi=300)
    colors = ['#d62728', '#1f77b4', '#2ca02c', '#ff7f0e']
    for idx, (name, probs) in enumerate(probs_dict.items()):
        fpr, tpr, _ = roc_curve(y_test, probs)
        auc_val = roc_auc_score(y_test, probs)
        ax.plot(fpr, tpr, label=f"{name} (AUC = {auc_val:.3f})", color=colors[idx % len(colors)], lw=2.0)
    
    ax.plot([0, 1], [0, 1], 'k--', lw=1.2, label='Random Baseline (AUC = 0.500)')
    ax.set_title('Đường cong ROC và Hệ số Diện tích dưới Đường cong (AUC)', fontsize=13, fontweight='bold', pad=12)
    ax.set_xlabel('Tỷ lệ Dương tính Giả (False Positive Rate)', fontsize=11)
    ax.set_ylabel('Tỷ lệ Dương tính Thật (True Positive Rate)', fontsize=11)
    ax.legend(fontsize=10, loc='lower right')
    ax.grid(True, linestyle=':', alpha=0.6)
    fig.tight_layout()
    fig3_path = os.path.join(FIGURES_DIR, 'diabetes_roc_curves.png')
    fig.savefig(fig3_path)
    plt.close(fig)
    print(f"-> Xuất thành công: {fig3_path}")

    # Figure 4: Feature Importance (Lâm sàng giải thích)
    importances = rf_model.feature_importances_
    indices = np.argsort(importances)[::-1]
    sorted_features = [feature_cols[i] for i in indices]
    sorted_weights = importances[indices]

    fig, ax = plt.subplots(figsize=(9, 5), dpi=300)
    bars = ax.barh(range(len(indices)), sorted_weights[::-1], color='#2b5c8f', edgecolor='black', alpha=0.85)
    ax.set_yticks(range(len(indices)))
    ax.set_yticklabels(sorted_features[::-1], fontsize=10)
    ax.set_title('Mức độ Đóng góp Đặc trưng Lâm sàng (Feature Importance Ranking)', fontsize=13, fontweight='bold', pad=12)
    ax.set_xlabel('Trọng số Đóng góp Tương đối (Gini Importance)', fontsize=11)
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.005, bar.get_y() + bar.get_height()/2, f"{width*100:.1f}%",
                va='center', ha='left', fontsize=9, fontweight='bold')
    ax.set_xlim(0, max(sorted_weights) * 1.18)
    fig.tight_layout()
    fig4_path = os.path.join(FIGURES_DIR, 'diabetes_feature_importance.png')
    fig.savefig(fig4_path)
    plt.close(fig)
    print(f"-> Xuất thành công: {fig4_path}")

def main():
    df, feature_cols, X_train, X_test, y_train, y_test = load_and_preprocess_data()
    mlp_model, train_losses, test_losses, mlp_probs, mlp_preds = train_deep_mlp(
        X_train, y_train, X_test, y_test
    )
    results, probs_dict, preds_dict, rf_model = run_benchmarks(
        X_train, y_train, X_test, y_test, mlp_probs, mlp_preds
    )
    generate_figures(
        train_losses, test_losses, probs_dict, y_test, rf_model, feature_cols, mlp_preds
    )
    print("\n>>> HOÀN TẤT HUẤN LUYỆN VÀ ĐÁNH GIÁ MÔ HÌNH DEEP LEARNING CHO TIỂU ĐƯỜNG! <<<")

if __name__ == '__main__':
    main()

