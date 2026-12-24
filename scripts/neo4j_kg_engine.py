"""
Module: neo4j_kg_engine.py
Mô tả: Engine quản lý Knowledge Graph trên Neo4j Aura Cloud kết hợp NetworkX và PyTorch:
1. Kết nối và thực thi truy vấn Cypher đa chặng (Multi-hop Traversal).
2. Tìm chuỗi nguyên nhân - kết quả (Shortest Path / Causal Traversal).
3. Tính toán các chỉ số topo đồ thị (Degree, Betweenness, PageRank, Community Detection).
4. Cài đặt thuật toán nhúng đồ thị tri thức TransE (Knowledge Graph Embeddings) từ Scratch bằng PyTorch.
"""

import os
import sys
import json
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import networkx as nx

try:
    import certifi
    if not os.environ.get("SSL_CERT_FILE"):
        os.environ["SSL_CERT_FILE"] = certifi.where()
except ImportError:
    pass

from neo4j import GraphDatabase

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

NEO4J_URI = os.environ.get("NEO4J_URI", "neo4j+s://08029be7.databases.neo4j.io")
NEO4J_USERNAME = os.environ.get("NEO4J_USERNAME", "08029be7")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "9kqx_kso4fhOQjEgjXRXFMMqI6SzfdW6if3_6NPstwE")
NEO4J_DATABASE = os.environ.get("NEO4J_DATABASE", "08029be7")

class Neo4jKGEngine:
    # Chức năng: Khởi tạo Neo4j Bolt driver kết nối tới cơ sở dữ liệu tri thức
    def __init__(self, uri=NEO4J_URI, user=NEO4J_USERNAME, password=NEO4J_PASSWORD, database=NEO4J_DATABASE):
        self.uri = uri
        self.user = user
        self.password = password
        self.database = database
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    # Chức năng: Đóng driver Neo4j giải phóng kết nối
    def close(self):
        if self.driver:
            self.driver.close()

    # Chức năng: Thực thi câu lệnh Cypher và trả về danh sách bản ghi dict
    def query(self, cypher: str, parameters: dict = None):
        """Thực thi câu lệnh Cypher và trả về danh sách bản ghi dictionary"""
        session_kwargs = {"database": self.database} if self.database else {}
        with self.driver.session(**session_kwargs) as session:
            result = session.run(cypher, parameters or {})
            return [record.data() for record in result]

    # Chức năng: Truy xuất đồ thị con lân cận quanh thực thể (ưu tiên luật lâm sàng, CSV, PDF)
    def get_entity_subgraph(self, entity_id: str, hops: int = 1, domain: str = None):
        """Truy xuất đồ thị con quanh 1 thực thể (ưu tiên tri thức y khoa, CSV thống kê và PDF CDC)"""
        cypher = """
        MATCH (src)-[rel]-(dst)
        WHERE (src.id = $entity_id OR toLower(src.name) CONTAINS toLower($entity_id))
          AND NOT src:Patient AND NOT dst:Patient
          AND ($domain IS NULL OR coalesce(src.domain, $domain) = $domain OR coalesce(dst.domain, $domain) = $domain)
        WITH src, rel, dst,
             CASE
               WHEN type(rel) IN ['CHONG_CHI_DINH_VOI','CHONG_CHI_DINH_TUYET_DOI','XU_TRI_THEO_QUY_TAC','DUOC_CHI_DINH_KHI','DONG_MAC_VA_TANG_NGUY_CO','CO_CHI_SO_XET_NGHIEM','CO_TRIEU_CHUNG','DIEU_TRI_TAI_BENH_VIEN','GIAM_NGUY_CO_BENH','NGUY_CO_BIEN_CHUNG','NGUY_CO_BIEN_CHUNG_MAN'] THEN 0
               WHEN type(rel) IN ['MINED_FROM_CSV'] THEN 1
               WHEN type(rel) IN ['MENTIONS','HAS_CHUNK'] THEN 2
               ELSE 1
             END AS priority
        ORDER BY priority ASC
        RETURN DISTINCT src.id AS head, src.name AS head_name, labels(src) AS head_labels,
                        type(rel) AS relation,
                        coalesce(rel.description,
                                 CASE WHEN rel.pdf_file IS NOT NULL THEN 'Trích từ CDC PDF: ' + rel.pdf_file + ' (Trang ' + toString(rel.page) + ')'
                                      WHEN rel.cohort_n IS NOT NULL THEN 'Khai phá từ dữ liệu lâm sàng CSV (N=' + toString(rel.cohort_n) + ')'
                                      ELSE 'Quan hệ liên đới trên đồ thị tri thức' END) AS description,
                        rel.source AS source,
                        rel.risk_ratio AS risk_ratio,
                        rel.odds_ratio AS odds_ratio,
                        rel.cohort_n AS cohort_n,
                        rel.encounters_count AS encounters_count,
                        rel.readmit_30d_pct AS readmit_30d_pct,
                        dst.id AS tail, dst.name AS tail_name, labels(dst) AS tail_labels
        LIMIT 18
        """
        return self.query(cypher, {"entity_id": entity_id, "domain": domain})

    # Chức năng: Tìm đường đi nhân quả ngắn nhất trên đồ thị giữa hai thực thể
    def find_causal_path(self, start_id: str, end_id: str, max_hops: int = 4):
        """Tìm đường đi ngắn nhất hoặc chuỗi nhân quả giữa 2 thực thể"""
        cypher = f"""
        MATCH p = shortestPath((start:MedicalEntity {{id: $start_id}})-[*..{max_hops}]-(end:MedicalEntity {{id: $end_id}}))
        RETURN [node in nodes(p) | node.name] AS path_nodes,
               [rel in relationships(p) | type(rel)] AS path_relations,
               length(p) AS length
        """
        records = self.query(cypher, {"start_id": start_id, "end_id": end_id})
        return records[0] if records else None

    # Chức năng: Xuất đồ thị tri thức phi-Patient từ Neo4j sang NetworkX DiGraph
    def export_to_networkx(self, domain: str = None):
        """Trích xuất đồ thị tri thức y khoa từ Neo4j sang NetworkX Graph để phân tích topo (loại bỏ node Patient rời rạc)"""
        domain_filter = "AND (e1.domain = $domain OR e2.domain = $domain)" if domain else ""
        cypher = f"""
        MATCH (e1)-[r]->(e2)
        WHERE NOT e1:Patient AND NOT e2:Patient {domain_filter}
        RETURN e1.id AS src, e1.name AS src_name, coalesce(e1.type, labels(e1)[0]) AS src_type,
               type(r) AS rel,
               e2.id AS dst, e2.name AS dst_name, coalesce(e2.type, labels(e2)[0]) AS dst_type
        """
        records = self.query(cypher, {"domain": domain} if domain else None)
        G = nx.DiGraph()
        for r in records:
            G.add_node(r['src'], name=r['src_name'], type=r['src_type'])
            G.add_node(r['dst'], name=r['dst_name'], type=r['dst_type'])
            G.add_edge(r['src'], r['dst'], relation=r['rel'])
        return G

    # Chức năng: Tính các chỉ số topo đồ thị (Degree, Betweenness, PageRank)
    def compute_graph_metrics(self, domain: str = None):
        """Tính toán các chỉ số trung tâm học thuật: Degree, Betweenness, PageRank"""
        G = self.export_to_networkx(domain)
        if len(G) == 0:
            return {}

        deg = dict(G.degree())
        betweenness = nx.betweenness_centrality(G)
        pagerank = nx.pagerank(G, alpha=0.85)

        # Tìm top 5 thực thể quan trọng nhất theo PageRank
        top_pagerank = sorted(pagerank.items(), key=lambda x: x[1], reverse=True)[:5]
        top_degree = sorted(deg.items(), key=lambda x: x[1], reverse=True)[:5]

        return {
            "num_nodes": G.number_of_nodes(),
            "num_edges": G.number_of_edges(),
            "density": nx.density(G),
            "top_pagerank": top_pagerank,
            "top_degree": top_degree,
            "networkx_graph": G
        }

# ==============================================================================
# CÀI ĐẶT THUẬT TOÁN TRANSE TỪ ĐẦU (SCRATCH IMPLEMENTATION BẰNG PYTORCH)
# Bản chất toán học: h + r \approx t
# Hàm mất mát Margin Ranking Loss: L = max(0, gamma + ||h+r-t|| - ||h'+r-t'||)
# ==============================================================================

class TransE(nn.Module):
    # Chức năng: Khởi tạo mô hình nhúng đồ thị TransE (Entity & Relation Embeddings)
    def __init__(self, num_entities: int, num_relations: int, embedding_dim: int = 32, margin: float = 1.0):
        super(TransE, self).__init__()
        self.embedding_dim = embedding_dim
        self.margin = margin

        # Khởi tạo embedding thực thể và quan hệ
        self.entity_embeddings = nn.Embedding(num_entities, embedding_dim)
        self.relation_embeddings = nn.Embedding(num_relations, embedding_dim)

        # Khởi tạo chuẩn Xavier / Uniform theo công thức Bordes et al. 2013
        nn.init.uniform_(self.entity_embeddings.weight, -6.0 / np.sqrt(embedding_dim), 6.0 / np.sqrt(embedding_dim))
        nn.init.uniform_(self.relation_embeddings.weight, -6.0 / np.sqrt(embedding_dim), 6.0 / np.sqrt(embedding_dim))

        # Chuẩn hóa L2 cho relation embeddings
        with torch.no_grad():
            self.relation_embeddings.weight.data = nn.functional.normalize(
                self.relation_embeddings.weight.data, p=2, dim=1
            )

    # Chức năng: Tính khoảng cách chuẩn L1/L2 của bộ ba (h + r - t) trong không gian TransE
    def forward(self, heads, relations, tails):
        """Tính khoảng cách L2 hoặc L1 giữa h + r và t"""
        h = self.entity_embeddings(heads)
        r = self.relation_embeddings(relations)
        t = self.entity_embeddings(tails)

        # h + r - t
        diff = h + r - t
        return torch.norm(diff, p=2, dim=1)

    # Chức năng: Tính hàm mất mát Margin Ranking Loss giữa bộ ba dương và bộ ba âm
    def compute_loss(self, pos_heads, pos_rels, pos_tails, neg_heads, neg_rels, neg_tails):
        """Margin Ranking Loss"""
        pos_dist = self.forward(pos_heads, pos_rels, pos_tails)
        neg_dist = self.forward(neg_heads, neg_rels, neg_tails)
        loss = torch.relu(pos_dist - neg_dist + self.margin)
        return torch.mean(loss)

# Chức năng: Huấn luyện mô hình TransE từ các bộ ba trên Neo4j (hoặc tập mẫu dự phòng)
def train_transe_model(kg_engine: Neo4jKGEngine, epochs: int = 50, lr: float = 0.01):
    """Huấn luyện mô hình TransE trên toàn bộ các bộ ba từ Neo4j"""
    cypher = """
    MATCH (h:Entity)-[r]->(t:Entity)
    RETURN h.id AS head, type(r) AS rel, t.id AS tail
    """
    triplets_data = kg_engine.query(cypher)
    if not triplets_data:
        return None, {}, {}

    entities = sorted(list(set([t['head'] for t in triplets_data] + [t['tail'] for t in triplets_data])))
    relations = sorted(list(set([t['rel'] for t in triplets_data])))

    ent2id = {e: i for i, e in enumerate(entities)}
    rel2id = {r: i for i, r in enumerate(relations)}

    pos_triplets = [(ent2id[t['head']], rel2id[t['rel']], ent2id[t['tail']]) for t in triplets_data]
    pos_tensor = torch.tensor(pos_triplets, dtype=torch.long)

    model = TransE(len(entities), len(relations), embedding_dim=16, margin=1.0)
    optimizer = optim.Adam(model.parameters(), lr=lr)

    loss_history = []
    for epoch in range(epochs):
        optimizer.zero_grad()

        # Tạo mẫu tiêu cực ngẫu nhiên (Negative Sampling: Thay thế Tail)
        num_pos = len(pos_triplets)
        neg_tails = torch.randint(0, len(entities), (num_pos,), dtype=torch.long)

        loss = model.compute_loss(
            pos_tensor[:, 0], pos_tensor[:, 1], pos_tensor[:, 2],
            pos_tensor[:, 0], pos_tensor[:, 1], neg_tails
        )
        loss.backward()
        optimizer.step()

        # Chuẩn hóa L2 cho entity embeddings sau mỗi bước
        with torch.no_grad():
            model.entity_embeddings.weight.data = nn.functional.normalize(
                model.entity_embeddings.weight.data, p=2, dim=1
            )

        loss_history.append(loss.item())

    return model, ent2id, rel2id, loss_history

if __name__ == "__main__":
    engine = Neo4jKGEngine()
    try:
        print("Kiểm tra kết nối và tính toán Graph Centrality:")
        medical_metrics = engine.compute_graph_metrics("Medical")
        print(f"Medical KG: {medical_metrics['num_nodes']} Nodes, {medical_metrics['num_edges']} Edges")
        print(f"Top PageRank Medical: {medical_metrics['top_pagerank']}")

        finance_metrics = engine.compute_graph_metrics("Finance")
        print(f"Finance KG: {finance_metrics['num_nodes']} Nodes, {finance_metrics['num_edges']} Edges")
        print(f"Top PageRank Finance: {finance_metrics['top_pagerank']}")

        print("\nHuấn luyện mô hình TransE (Scratch PyTorch)...")
        model, ent2id, rel2id, history = train_transe_model(engine, epochs=30)
        print(f"TransE huấn luyện thành công: Loss khởi điểm={history[0]:.4f} -> Loss kết thúc={history[-1]:.4f}")
    finally:
        engine.close()
