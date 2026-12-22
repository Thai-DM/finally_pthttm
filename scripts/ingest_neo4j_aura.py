"""
Script: ingest_neo4j_aura.py
Mô tả: Nạp 3 LOẠI DATA độc lập lên cơ sở dữ liệu đồ thị Neo4j Aura Cloud:
1. Diabetes Dataset (Y tế Bệnh tiểu đường) -> Gán nhãn :Diabetes, :Medical
2. Stock Dataset (Thị trường Chứng khoán VN30) -> Gán nhãn :Stock, :Finance
3. Gold Dataset (Thị trường Vàng & Hàng hóa) -> Gán nhãn :Gold, :Commodity
"""

import os
import sys
import json
import pandas as pd
from neo4j import GraphDatabase

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KG_DATA_DIR = os.path.join(BASE_DIR, 'datasets', 'knowledge_graph')

NEO4J_URI = "neo4j+s://78f51827.databases.neo4j.io"
NEO4J_USERNAME = "78f51827"
NEO4J_PASSWORD = "E_Af8Jn6oRbFfUbMhHfEwyXcGaIeL7VBCcHMO1NYs2M"

def clean_identifier(name: str) -> str:
    clean = "".join(c if c.isalnum() or c == '_' else '_' for c in name)
    if clean and clean[0].isdigit():
        clean = "Type_" + clean
    return clean

def get_driver():
    return GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))

def setup_constraints(session):
    print("\n[Bước 1] Thiết lập chỉ mục (Indexes) và ràng buộc duy nhất (Unique Constraints)...")
    try:
        session.run("CREATE CONSTRAINT entity_id_unique IF NOT EXISTS FOR (e:Entity) REQUIRE e.id IS UNIQUE")
    except Exception as e:
        print(f" -> Constraint Entity info: {e}")

    try:
        session.run("CREATE CONSTRAINT chunk_id_unique IF NOT EXISTS FOR (c:DocumentChunk) REQUIRE c.id IS UNIQUE")
    except Exception as e:
        print(f" -> Constraint DocumentChunk info: {e}")

def clear_old_data(session):
    print("\n[Bước 2] Dọn dẹp dữ liệu cũ trên Neo4j Aura...")
    session.run("MATCH (n) DETACH DELETE n")
    print(" -> Đã làm sạch các node và relationships cũ.")

def ingest_triplets(session, csv_file, primary_domain, secondary_domain):
    print(f"\n[Bước 3] Nạp Triplets miền '{primary_domain}' từ {os.path.basename(csv_file)}...")
    df = pd.read_csv(csv_file, encoding='utf-8-sig')
    count_rels = 0

    for _, row in df.iterrows():
        head = str(row['head']).strip()
        head_type = clean_identifier(str(row['head_type']).strip())
        relation = clean_identifier(str(row['relation']).strip().upper())
        tail = str(row['tail']).strip()
        tail_type = clean_identifier(str(row['tail_type']).strip())
        desc = str(row['description']).strip() if pd.notna(row['description']) else ""
        source = str(row['source']).strip() if pd.notna(row['source']) else ""

        query = f"""
        MERGE (h:Entity:{primary_domain}:{secondary_domain}:{head_type} {{id: $head_id}})
        ON CREATE SET h.name = $head_name, h.domain = $domain, h.type = $head_type
        
        MERGE (t:Entity:{primary_domain}:{secondary_domain}:{tail_type} {{id: $tail_id}})
        ON CREATE SET t.name = $tail_name, t.domain = $domain, t.type = $tail_type
        
        MERGE (h)-[r:{relation}]->(t)
        ON CREATE SET r.description = $desc, r.source = $source, r.domain = $domain
        """
        session.run(
            query,
            head_id=head, head_name=head.replace('_', ' '),
            tail_id=tail, tail_name=tail.replace('_', ' '),
            head_type=head_type, tail_type=tail_type,
            domain=primary_domain, desc=desc, source=source
        )
        count_rels += 1

    print(f" -> Đã nạp {count_rels} quan hệ cho miền {primary_domain}.")

def ingest_document_chunks(session, json_file, primary_domain):
    print(f"\n[Bước 4] Nạp Document Chunks miền '{primary_domain}'...")
    with open(json_file, 'r', encoding='utf-8') as f:
        docs = json.load(f)

    for doc in docs:
        doc_id = doc['id']
        title = doc['title']
        category = doc['category']
        content = doc['content']
        source = doc['source']

        query = """
        MERGE (c:DocumentChunk {id: $doc_id})
        ON CREATE SET c.title = $title, c.category = $category,
                      c.content = $content, c.source = $source,
                      c.domain = $domain
        """
        session.run(query, doc_id=doc_id, title=title, category=category, content=content, source=source, domain=primary_domain)

        link_query = f"""
        MATCH (c:DocumentChunk {{id: $doc_id}})
        MATCH (e:Entity)
        WHERE (e:{primary_domain} OR e.domain = $domain)
          AND (c.content CONTAINS e.name OR c.content CONTAINS e.id)
        MERGE (c)-[r:MENTIONS]->(e)
        ON CREATE SET r.domain = $domain
        """
        session.run(link_query, doc_id=doc_id, domain=primary_domain)

    print(f" -> Đã nạp {len(docs)} Document Chunks cho miền {primary_domain}.")

def verify_and_report(session):
    print("\n" + "=" * 65)
    print("BÁO CÁO TỔNG QUAN 3 LOẠI DỮ LIỆU TRÊN NEO4J AURA CLOUD")
    print("=" * 65)

    total_n = session.run("MATCH (n) RETURN count(n) AS cnt").single()['cnt']
    total_r = session.run("MATCH ()-[r]->() RETURN count(r) AS cnt").single()['cnt']
    print(f"=> TỔNG CỘNG: {total_n} NODES và {total_r} RELATIONSHIPS")

    # Thống kê số lượng node theo 3 miền
    for d_name in ["Diabetes", "Stock", "Gold"]:
        cnt = session.run(f"MATCH (n:{d_name}) RETURN count(n) AS cnt").single()['cnt']
        print(f"   • Miền {d_name}: {cnt} thực thể")

    doc_cnt = session.run("MATCH (c:DocumentChunk) RETURN count(c) AS cnt").single()['cnt']
    print(f"   • Document Chunks: {doc_cnt} tài liệu")

def main():
    driver = get_driver()
    try:
        with driver.session() as session:
            setup_constraints(session)
            clear_old_data(session)

            # 1. Dataset 1: Diabetes
            ingest_triplets(session, os.path.join(KG_DATA_DIR, "diabetes_triplets.csv"), "Diabetes", "Medical")
            ingest_document_chunks(session, os.path.join(KG_DATA_DIR, "diabetes_corpus.json"), "Diabetes")

            # 2. Dataset 2: Stock
            ingest_triplets(session, os.path.join(KG_DATA_DIR, "stock_triplets.csv"), "Stock", "Finance")
            ingest_document_chunks(session, os.path.join(KG_DATA_DIR, "stock_corpus.json"), "Stock")

            # 3. Dataset 3: Gold
            ingest_triplets(session, os.path.join(KG_DATA_DIR, "gold_triplets.csv"), "Gold", "Commodity")
            ingest_document_chunks(session, os.path.join(KG_DATA_DIR, "gold_corpus.json"), "Gold")

            verify_and_report(session)
    finally:
        driver.close()
        print("\nHoàn tất nạp 3 loại data lên Neo4j Aura Cloud!")

if __name__ == "__main__":
    main()
