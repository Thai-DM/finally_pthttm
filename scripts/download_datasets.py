import os
import urllib.request
import zipfile
import numpy as np
import pandas as pd
from sklearn.datasets import load_breast_cancer

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'datasets')
os.makedirs(DATA_DIR, exist_ok=True)
print(f"Downloading datasets into single folder: {DATA_DIR}")

# 1. Breast Cancer (UCI via scikit-learn)
try:
    cancer = load_breast_cancer(as_frame=True)
    df_cancer = cancer.frame
    cancer_path = os.path.join(DATA_DIR, 'breast_cancer.csv')
    df_cancer.to_csv(cancer_path, index=False)
    print(f"[1/6] Saved Breast Cancer dataset: {cancer_path} ({df_cancer.shape})")
except Exception as e:
    print(f"Error loading Breast Cancer: {e}")

# 2. Wine Quality (UCI)
wine_url = "https://archive.ics.uci.edu/ml/machine-learning-databases/wine-quality/winequality-red.csv"
wine_path = os.path.join(DATA_DIR, 'winequality-red.csv')
try:
    if not os.path.exists(wine_path):
        print(f"Downloading Wine Quality from {wine_url}...")
        urllib.request.urlretrieve(wine_url, wine_path)
    df_wine = pd.read_csv(wine_path, sep=';')
    print(f"[2/6] Saved Wine Quality dataset: {wine_path} ({df_wine.shape})")
except Exception as e:
    print(f"Error loading Wine Quality: {e}")

# 3. MNIST Handwritten Digits
mnist_path = os.path.join(DATA_DIR, 'mnist.npz')
try:
    if not os.path.exists(mnist_path):
        import tensorflow as tf
        (x_tr, y_tr), (x_te, y_te) = tf.keras.datasets.mnist.load_data()
        np.savez_compressed(mnist_path, x_train=x_tr, y_train=y_tr, x_test=x_te, y_test=y_te)
    data_mnist = np.load(mnist_path)
    print(f"[3/6] Saved MNIST dataset: {mnist_path} (Train: {data_mnist['x_train'].shape}, Test: {data_mnist['x_test'].shape})")
except Exception as e:
    print(f"Error loading MNIST: {e}")

# 4. Fashion-MNIST
fmnist_path = os.path.join(DATA_DIR, 'fashion_mnist.npz')
try:
    if not os.path.exists(fmnist_path):
        import tensorflow as tf
        (fx_tr, fy_tr), (fx_te, fy_te) = tf.keras.datasets.fashion_mnist.load_data()
        np.savez_compressed(fmnist_path, x_train=fx_tr, y_train=fy_tr, x_test=fx_te, y_test=fy_te)
    data_fmnist = np.load(fmnist_path)
    print(f"[4/6] Saved Fashion-MNIST dataset: {fmnist_path} (Train: {data_fmnist['x_train'].shape}, Test: {data_fmnist['x_test'].shape})")
except Exception as e:
    print(f"Error loading Fashion-MNIST: {e}")

# 5. Jena Climate Temperature (Hourly subset)
jena_path = os.path.join(DATA_DIR, 'jena_climate_temp.csv')
try:
    if not os.path.exists(jena_path):
        import tensorflow as tf
        zip_path = tf.keras.utils.get_file(
            origin='https://storage.googleapis.com/tensorflow/tf-keras-datasets/jena_climate_2009_2016.csv.zip',
            fname='jena_climate_2009_2016.csv.zip',
            extract=True
        )
        csv_path = zip_path.replace('.zip', '')
        df_jena = pd.read_csv(csv_path)
        # Subsample to hourly data (every 6th 10-minute record) for fast and clean training
        df_jena_hourly = df_jena.iloc[5::6][['Date Time', 'T (degC)', 'p (mbar)', 'rh (%)']].copy()
        df_jena_hourly.to_csv(jena_path, index=False)
    df_jena_check = pd.read_csv(jena_path)
    print(f"[5/6] Saved Jena Climate dataset: {jena_path} ({df_jena_check.shape})")
except Exception as e:
    print(f"Error loading Jena Climate: {e}")

# 6. SMS Spam Collection (UCI)
spam_path = os.path.join(DATA_DIR, 'spam.csv')
try:
    if not os.path.exists(spam_path):
        spam_url = "https://raw.githubusercontent.com/justmarkham/pycon-2016-tutorial/master/data/sms.tsv"
        df_spam = pd.read_csv(spam_url, sep='\t', header=None, names=['label', 'message'])
        df_spam.to_csv(spam_path, index=False)
    df_spam_check = pd.read_csv(spam_path)
    print(f"[6/6] Saved SMS Spam dataset: {spam_path} ({df_spam_check.shape})")
except Exception as e:
    print(f"Error loading SMS Spam: {e}")

print("All datasets processed successfully in folder:", DATA_DIR)
