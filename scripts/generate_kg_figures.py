"""
Script: generate_kg_figures.py
Mô tả: Tạo các hình vẽ trực quan hóa chất lượng cao chuẩn học thuật (DPI 300):
1. figures/chuong_kgrag_architecture.png: Sơ đồ kiến trúc 3 tầng Neo4j GraphRAG.
2. figures/chuong_kgrag_subgraphs.png: Trực quan hóa cấu trúc đồ thị Y tế & Tài chính/Vàng.
3. figures/chuong_kgrag_benchmark_comparison.png: Biểu đồ đối sánh định lượng 3 mô hình.
"""

import os
import sys
import json
import matplotlib.pyplot as plt
import numpy as np
import networkx as nx

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE_DIR, 'figures')
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#D1D5DB'
plt.rcParams['axes.linewidth'] = 0.8

def generate_architecture_figure():
    """Vẽ sơ đồ kiến trúc GraphRAG hệ thống"""
    fig, ax = plt.subplots(figsize=(12, 6.5), dpi=300)
    ax.axis('off')

    # Background canvas
    ax.set_facecolor('#F8FAFC')
    fig.patch.set_facecolor('#F8FAFC')

    from matplotlib.patches import FancyBboxPatch

    # Hộp 1: Dữ liệu đầu vào
    ax.text(0.12, 0.85, "TẦNG 1: NGUỒN DỮ LIỆU ĐA PHƯƠNG THỨC", fontsize=11, fontweight='bold', color='#1E3A8A', ha='center')
    box_data1 = FancyBboxPatch((0.02, 0.58), 0.20, 0.22, boxstyle="round,pad=0.02", fc="#EFF6FF", ec="#3B82F6", lw=1.5)
    ax.add_patch(box_data1)
    ax.text(0.12, 0.73, "Corpus Văn bản Y văn & BCTC", fontsize=9, fontweight='bold', ha='center', color='#1E40AF')
    ax.text(0.12, 0.65, "ADA Guidelines 2024\nQĐ 5481 BYT\nBCTC VN30 & Giá Vàng", fontsize=8, ha='center', color='#475569')

    box_data2 = FancyBboxPatch((0.02, 0.28), 0.20, 0.22, boxstyle="round,pad=0.02", fc="#FEF3C7", ec="#F59E0B", lw=1.5)
    ax.add_patch(box_data2)
    ax.text(0.12, 0.43, "Triplets Tri thức (h, r, t)", fontsize=9, fontweight='bold', ha='center', color='#92400E')
    ax.text(0.12, 0.35, "Thực thể: Bệnh, Thuốc, Cổ phiếu\nQuan hệ: Gây biến chứng,\nTác động vĩ mô, Chỉ định", fontsize=8, ha='center', color='#78350F')

    # Hộp 2: Tầng Lưu trữ & Indexing
    ax.text(0.44, 0.85, "TẦNG 2: LƯU TRỮ & CHỈ MỤC LAI (HYBRID)", fontsize=11, fontweight='bold', color='#1E3A8A', ha='center')
    box_store1 = FancyBboxPatch((0.32, 0.58), 0.24, 0.22, boxstyle="round,pad=0.02", fc="#F0FDF4", ec="#10B981", lw=1.5)
    ax.add_patch(box_store1)
    ax.text(0.44, 0.73, "Hybrid Text Indexer", fontsize=9, fontweight='bold', ha='center', color='#065F46')
    ax.text(0.44, 0.64, "• Okapi BM25 (Sparse)\n• Dense Vector Similarity\n• Reciprocal Rank Fusion", fontsize=8, ha='center', color='#047857')

    box_store2 = FancyBboxPatch((0.32, 0.28), 0.24, 0.22, boxstyle="round,pad=0.02", fc="#F5F3FF", ec="#8B5CF6", lw=1.5)
    ax.add_patch(box_store2)
    ax.text(0.44, 0.43, "Neo4j Aura Cloud Graph DB", fontsize=9, fontweight='bold', ha='center', color='#5B21B6')
    ax.text(0.44, 0.35, "• 88 Nodes & 72 Relationships\n• Multi-hop Cypher Traversal\n• Graph Embeddings (TransE)", fontsize=8, ha='center', color='#6D28D9')

    # Hộp 3: Tầng Hợp nhất GraphRAG & Trả lời
    ax.text(0.80, 0.85, "TẦNG 3: GRAPHRAG FUSION & DEPLOY", fontsize=11, fontweight='bold', color='#1E3A8A', ha='center')
    box_fusion = FancyBboxPatch((0.68, 0.38), 0.28, 0.38, boxstyle="round,pad=0.02", fc="#FFF1F2", ec="#F43F5E", lw=1.5)
    ax.add_patch(box_fusion)
    ax.text(0.82, 0.68, "GraphRAG Fusion Engine", fontsize=10, fontweight='bold', ha='center', color='#9F1239')
    ax.text(0.82, 0.58, "1. Nhận diện Thực thể (Linking)\n2. Rút trích Đồ thị con (Neo4j)\n3. Truy xuất Văn bản (Hybrid RRF)\n4. Ghép Prompt Bằng chứng\n5. Sinh câu trả lời có Trích dẫn", fontsize=8, ha='center', color='#BE123C')
    ax.text(0.82, 0.43, "Trực quan hóa Streamlit Dashboard", fontsize=8.5, fontweight='bold', ha='center', color='#1E3A8A')

    # Mũi tên kết nối
    ax.annotate('', xy=(0.32, 0.69), xytext=(0.22, 0.69), arrowprops=dict(arrowstyle="->", color="#3B82F6", lw=2))
    ax.annotate('', xy=(0.32, 0.39), xytext=(0.22, 0.39), arrowprops=dict(arrowstyle="->", color="#F59E0B", lw=2))
    ax.annotate('', xy=(0.68, 0.60), xytext=(0.56, 0.69), arrowprops=dict(arrowstyle="->", color="#10B981", lw=2))
    ax.annotate('', xy=(0.68, 0.50), xytext=(0.56, 0.39), arrowprops=dict(arrowstyle="->", color="#8B5CF6", lw=2))

    plt.title("HÌNH 4.1: KIẾN TRÚC TOÀN CẢNH HỆ THỐNG GRAPHRAG KẾT HỢP NEO4J AURA & HYBRID SEARCH",
              fontsize=12, fontweight='bold', pad=15, color='#0F172A')

    out_path = os.path.join(FIG_DIR, 'chuong_kgrag_architecture.png')
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Đã tạo: {out_path}")

def generate_subgraphs_figure():
    """Vẽ cấu trúc đồ thị tri thức mẫu cho cả 2 miền (Medical & Finance)"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), dpi=300)

    # Đồ thị 1: Medical (Bệnh tiểu đường)
    G1 = nx.DiGraph()
    G1.add_edge("Tiểu đường T2", "Metformin", label="Đầu tay")
    G1.add_edge("Tiểu đường T2", "HbA1c >= 6.5%", label="Chẩn đoán")
    G1.add_edge("Tiểu đường T2", "Loét bàn chân", label="Biến chứng")
    G1.add_edge("Tiểu đường T2", "Empagliflozin", label="Bảo vệ tim")
    G1.add_edge("Metformin", "Ức chế tạo glucose", label="Cơ chế")
    G1.add_edge("Loét bàn chân", "Mất cảm giác thần kinh", label="Nguyên nhân")

    pos1 = nx.spring_layout(G1, seed=42)
    node_colors1 = ['#EF4444' if n == 'Tiểu đường T2' else '#10B981' if n in ['Metformin', 'Empagliflozin'] else '#3B82F6' for n in G1.nodes()]
    nx.draw_networkx_nodes(G1, pos1, ax=ax1, node_color=node_colors1, node_size=1600, alpha=0.9)
    nx.draw_networkx_labels(G1, pos1, ax=ax1, font_size=8, font_weight='bold', font_color='white')
    nx.draw_networkx_edges(G1, pos1, ax=ax1, edge_color='#64748B', arrowsize=14, width=1.5)
    edge_labels1 = nx.get_edge_attributes(G1, 'label')
    nx.draw_networkx_edge_labels(G1, pos1, edge_labels=edge_labels1, ax=ax1, font_size=7, font_color='#DC2626')
    ax1.set_title("A. Đồ thị Tri thức Y tế Bệnh Tiểu đường (Medical KB)", fontsize=11, fontweight='bold', color='#1E3A8A')
    ax1.axis('off')

    # Đồ thị 2: Finance & Gold (Tài chính & Giá Vàng)
    G2 = nx.DiGraph()
    G2.add_edge("Lãi suất FED", "Giá Vàng XAU", label="Tác động nghịch")
    G2.add_edge("Chỉ số DXY", "Giá Vàng XAU", label="Áp lực giảm")
    G2.add_edge("Giá Vàng XAU", "Vàng miếng SJC", label="Quy đổi")
    G2.add_edge("Tỷ giá USD/VND", "Cổ phiếu FPT", label="Hưởng lợi xuất khẩu")
    G2.add_edge("Lãi suất NHNN", "VN-Index", label="Kích thích dòng tiền")
    G2.add_edge("Đầu tư công", "Cổ phiếu HPG", label="Tăng cầu thép")

    pos2 = nx.spring_layout(G2, seed=12)
    node_colors2 = ['#F59E0B' if 'Vàng' in n else '#8B5CF6' if 'Cổ phiếu' in n or n == 'VN-Index' else '#0284C7' for n in G2.nodes()]
    nx.draw_networkx_nodes(G2, pos2, ax=ax2, node_color=node_colors2, node_size=1600, alpha=0.9)
    nx.draw_networkx_labels(G2, pos2, ax=ax2, font_size=8, font_weight='bold', font_color='white')
    nx.draw_networkx_edges(G2, pos2, ax=ax2, edge_color='#64748B', arrowsize=14, width=1.5)
    edge_labels2 = nx.get_edge_attributes(G2, 'label')
    nx.draw_networkx_edge_labels(G2, pos2, edge_labels=edge_labels2, ax=ax2, font_size=7, font_color='#B45309')
    ax2.set_title("B. Đồ thị Tri thức Tài chính & Thị trường Vàng (Finance KB)", fontsize=11, fontweight='bold', color='#1E3A8A')
    ax2.axis('off')

    out_path = os.path.join(FIG_DIR, 'chuong_kgrag_subgraphs.png')
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Đã tạo: {out_path}")

def generate_benchmark_figure():
    """Vẽ biểu đồ đối sánh 3 mô hình từ file benchmark_results_kgrag.json"""
    json_path = os.path.join(BASE_DIR, 'benchmark_results_kgrag.json')
    if not os.path.exists(json_path):
        return

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    models = ["1. Pure Vector RAG", "2. Pure Neo4j KG", "3. GraphRAG (Fusion)"]
    keys = ["vector_only", "kg_only", "graph_rag"]

    precisions = [data[k]['precision'] * 100 for k in keys]
    recalls = [data[k]['recall'] * 100 for k in keys]
    faithfulness = [data[k]['faithfulness'] * 100 for k in keys]
    latencies = [data[k]['latency_ms'] for k in keys]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5), dpi=300)

    # Biểu đồ cột: Chất lượng truy xuất & Chống ảo giác
    x = np.arange(len(models))
    width = 0.25

    rects1 = ax1.bar(x - width, precisions, width, label='Precision (%)', color='#3B82F6')
    rects2 = ax1.bar(x, recalls, width, label='Recall (%)', color='#10B981')
    rects3 = ax1.bar(x + width, faithfulness, width, label='Faithfulness (%)', color='#F59E0B')

    ax1.set_ylabel('Tỷ lệ phần trăm (%)', fontsize=10, fontweight='bold')
    ax1.set_title('Đối sánh Chất lượng Truy xuất & Mức độ Chống Ảo giác', fontsize=11, fontweight='bold', color='#1E3A8A')
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, fontsize=9)
    ax1.legend(loc='lower right', fontsize=9)
    ax1.grid(axis='y', linestyle='--', alpha=0.5)

    for rects in [rects1, rects2, rects3]:
        for rect in rects:
            height = rect.get_height()
            ax1.annotate(f'{height:.1f}%',
                         xy=(rect.get_x() + rect.get_width() / 2, height),
                         xytext=(0, 3), textcoords="offset points",
                         ha='center', va='bottom', fontsize=7.5, fontweight='bold')

    # Biểu đồ cột: Thời gian phản hồi (Latency)
    colors_lat = ['#60A5FA', '#818CF8', '#A78BFA']
    bars = ax2.bar(models, latencies, color=colors_lat, width=0.45, edgecolor='#4338CA', lw=1.2)
    ax2.set_ylabel('Thời gian phản hồi (mili-giây - ms)', fontsize=10, fontweight='bold')
    ax2.set_title('Đối sánh Độ trễ Truy vấn Thời gian thực (Latency)', fontsize=11, fontweight='bold', color='#1E3A8A')
    ax2.grid(axis='y', linestyle='--', alpha=0.5)

    for bar in bars:
        h = bar.get_height()
        ax2.annotate(f'{h:.2f} ms',
                     xy=(bar.get_x() + bar.get_width() / 2, h),
                     xytext=(0, 3), textcoords="offset points",
                     ha='center', va='bottom', fontsize=8.5, fontweight='bold')

    out_path = os.path.join(FIG_DIR, 'chuong_kgrag_benchmark_comparison.png')
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Đã tạo: {out_path}")

def main():
    print("=" * 60)
    print("TẠO HÌNH VẼ MINH HỌA HỌC THUẬT CHO CHƯƠNG KNOWLEDGE GRAPH & RAG")
    print("=" * 60)
    generate_architecture_figure()
    generate_subgraphs_figure()
    generate_benchmark_figure()
    print("Hoàn tất tạo hình vẽ!")

if __name__ == "__main__":
    main()
