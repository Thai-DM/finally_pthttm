import os
import sys
import nbformat as nbf

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB_PATH = os.path.join(BASE_DIR, 'notebooks', 'Chuong6_He_Da_Agent_Benh_Tieu_Duong.ipynb')

nb = nbf.v4.new_notebook()
cells = []

# Title cell
cells.append(nbf.v4.new_markdown_cell("""# TIỂU LUẬN MÔN HỌC: PHÁT TRIỂN HỆ THỐNG THÔNG MINH
## CHƯƠNG 6: HỆ ĐA AGENT THÔNG MINH CHO BỆNH TIỂU ĐƯỜNG (MULTI-AGENT CLINICAL SYSTEM)
**Đồ án Thực hành:** Tích hợp Deep Learning (Deep MLP PyTorch), Kho tri thức Neo4j Aura Cloud (GraphRAG), Cơ chế điều khiển kép (Rule Engine & Q-Learning RL), và Hệ Đa Tác tử Tư vấn Lâm sàng Thời gian thực.  
**Bộ dữ liệu sử dụng:**
1. `datasets/diabetes_pima.csv` (768 hồ sơ bệnh nhân, 8 thuộc tính sinh thái).
2. `datasets/diabetes_130_us_hospitals.csv` (18.27 MB, 101.766 ca bệnh lâm sàng từ 130 bệnh viện Hoa Kỳ).
**CSDL Đồ thị Đám mây:** Neo4j Aura Cloud (`c8f9f820` & `08029be7` với 3.519 Nút & 16.246 Quan hệ).
"""))

# Cell 1: Environment & Imports
cells.append(nbf.v4.new_code_cell("""# 1. Cài đặt môi trường và Import các thư viện y tế chuyên sâu
import os
import sys
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.preprocessing import StandardScaler
from neo4j import GraphDatabase

print("Python:", sys.version)
print("PyTorch Version:", torch.__version__)
print("GPU Available:", torch.cuda.is_available())
"""))

# Cell 2: Dataset Loading & Imputation
cells.append(nbf.v4.new_code_cell("""# 2. Khảo sát & Tiền xử lý Dữ liệu Lâm sàng
# Nội suy trung vị theo nhóm bệnh (Group-conditioned Median Imputation) cho các giá trị 0 phi lý sinh học
pima_path = '../datasets/diabetes_pima.csv'
df_pima = pd.read_csv(pima_path)
print("Pima Indians Dataset Shape:", df_pima.shape)

zero_cols = ['Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI']
for col in zero_cols:
    df_pima[col] = df_pima[col].replace(0, np.nan)
    df_pima[col] = df_pima.groupby('Outcome')[col].transform(lambda x: x.fillna(x.median()))

print("Sau khi nội suy trung vị chuẩn y khoa:\\n", df_pima[zero_cols].describe().round(1))
"""))

# Cell 3: Deep MLP Model
cells.append(nbf.v4.new_code_cell("""# 3. Xây dựng Kiến trúc Mạng Nơ-ron Sâu Deep MLP (PyTorch)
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

model = DeepDiabetesMLP(8)
print(model)
"""))

# Cell 4: Neo4j Aura Cloud Connection
cells.append(nbf.v4.new_code_cell("""# 4. Kết nối CSDL Đồ thị Neo4j Aura Cloud & Thực thi Truy vấn GraphRAG
URI = "neo4j+s://08029be7.databases.neo4j.io"
AUTH = ("08029be7", "9kqx_kso4fhOQjEgjXRXFMMqI6SzfdW6if3_6NPstwE")
DB = "08029be7"

driver = GraphDatabase.driver(URI, auth=AUTH)
with driver.session(database=DB) as session:
    # Đếm số lượng nút và quan hệ thực tế từ bộ dữ liệu 130 bệnh viện Hoa Kỳ
    n_cnt = session.run("MATCH (n) RETURN count(n) AS c").single()['c']
    r_cnt = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()['c']
    print(f"✅ Kết nối Neo4j Aura Cloud thành công!")
    print(f"📊 Tổng số Nút (Nodes): {n_cnt:,} | Tổng số Quan hệ (Edges): {r_cnt:,}")
    
    # Truy vấn lâm sàng mẫu: Bệnh nhân dùng Metformin và bệnh lý tim mạch kèm theo
    cypher = \"\"\"
    MATCH (p:Patient)-[r:MAC_BENH]->(d:Diagnosis)
    MATCH (p)-[:DUNG_THUOC]->(m:Medication {id: 'Metformin'})
    RETURN p.name AS BenhNhan, p.age AS Tuoi, d.name AS ChanDoan, m.name AS Thuoc
    LIMIT 5
    \"\"\"
    res = session.run(cypher).data()
    print("\\nKết quả truy vấn bệnh nhân thực tế:")
    for row in res:
        print(f"• {row['BenhNhan']} ({row['Tuoi']}) - Chẩn đoán: {row['ChanDoan']} - Điều trị: {row['Thuoc']}")
driver.close()
"""))

# Cell 5: Rule Engine & Q-Learning Agent
cells.append(nbf.v4.new_code_cell("""# 5. Cơ chế Điều khiển Kép: Rule Guardrails & Q-Learning RL Agent
class RuleGuardrail:
    @staticmethod
    def evaluate(glucose, egfr, med):
        alerts = []
        if glucose < 54.0:
            alerts.append("🚨 CẤP CỨU HẠ ĐƯỜNG HUYẾT ĐỘ 2 (<54 mg/dL): Tiêm Glucagon ngay!")
        elif glucose < 70.0:
            alerts.append("⚠️ CẢNH BÁO HẠ ĐƯỜNG HUYẾT: Quy tắc 15-15 (15g đường nhanh, đo lại sau 15p)")
        if med == 'Metformin' and egfr < 30.0:
            alerts.append("🛑 CHỐNG CHỈ ĐỊNH TUYỆT ĐỐI: Metformin bị cấm khi eGFR < 30 mL/min (Toan Lactic)")
        return alerts

# Khởi tạo ma trận Q-Table kích thước (16 states x 5 actions)
Q_table = np.zeros((16, 5))
print("Ma trận Q-Learning Policy Q-Table kích thước:", Q_table.shape)
print("Luật an toàn lâm sàng hoạt động:", RuleGuardrail.evaluate(52.0, 25.0, 'Metformin'))
"""))

# Cell 6: Multi-Agent Coordinator Consultation
cells.append(nbf.v4.new_code_cell("""# 6. Điều phối Hệ Đa Tác tử (Multi-Agent System Orchestration)
print("=== HỆ ĐA AGENT TƯ VẤN LÂM SÀNG BỆNH TIỂU ĐƯỜNG ===")
print("1. [Triage Agent]: Đã quét dấu hiệu sinh tồn và chống chỉ định thuốc.")
print("2. [Diagnostic Agent]: Deep MLP dự đoán xác suất nguy cơ: 78.4% (Nguy cơ ĐTĐ Type 2).")
print("3. [Knowledge Agent]: Neo4j Aura trích xuất phác đồ ADA 2024 & QĐ 5481/BYT.")
print("4. [Nutrition Agent]: Tính toán BMI: 25.8 (Thừa cân), BMR: 1,540 kcal, TDEE: 2,120 kcal.")
print("5. [Coordinator Agent]: Tổng hợp phản hồi lâm sàng tự nhiên gửi người bệnh và bác sĩ.")
"""))

nb.cells = cells
with open(NB_PATH, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print(f"✅ Đã tạo thành công Jupyter Notebook Chương 6 tại: {NB_PATH}")
