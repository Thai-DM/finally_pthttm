"""
Đẩy Knowledge Graph Đái Tháo Đường V2 (từ 7 CSV + 5 PDF Y khoa) lên Neo4j Aura / Local Neo4j.
Sử dụng UNWIND batch để nạp toàn bộ 283 nodes & 802 relationships trong vài giây (không cần APOC).

Cách dùng:
  1) Dùng biến môi trường hoặc file .env:
     NEO4J_URI=neo4j+s://<id>.databases.neo4j.io
     NEO4J_USERNAME=neo4j
     NEO4J_PASSWORD=<password>
     python scripts/push_cypher_to_neo4j.py

  2) Hoặc truyền trực tiếp qua CLI:
     python scripts/push_cypher_to_neo4j.py --uri neo4j+s://xxxx.databases.neo4j.io --user neo4j --password "..."

  3) Hoặc dùng lại cấu hình mặc định trong neo4j_kg_engine.py:
     python scripts/push_cypher_to_neo4j.py --fallback-default
"""

import argparse
import collections
import json
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

try:
    import certifi
    if not os.environ.get("SSL_CERT_FILE"):
        os.environ["SSL_CERT_FILE"] = certifi.where()
except ImportError:
    pass

from neo4j import GraphDatabase
from neo4j.exceptions import AuthError, Neo4jError, ServiceUnavailable

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
ROOT_DIR = os.path.dirname(BASE_DIR)
DEFAULT_PAYLOAD = os.path.join(BASE_DIR, "datasets", "knowledge_graph", "kg_v2_payload.json")

CONSTRAINTS_AND_INDEXES = [
    "CREATE CONSTRAINT IF NOT EXISTS FOR (e:MedicalEntity) REQUIRE e.id IS UNIQUE",
    "CREATE CONSTRAINT IF NOT EXISTS FOR (d:DatasetSource) REQUIRE d.id IS UNIQUE",
    "CREATE CONSTRAINT IF NOT EXISTS FOR (p:PDFDocument) REQUIRE p.id IS UNIQUE",
    "CREATE CONSTRAINT IF NOT EXISTS FOR (c:DocumentChunk) REQUIRE c.id IS UNIQUE",
    "CREATE INDEX IF NOT EXISTS FOR (e:MedicalEntity) ON (e.name)",
]


def load_dotenv_file(paths: List[str]) -> None:
    """Đọc các biến NEO4J_* từ file .env nếu chưa có trong os.environ."""
    for env_path in paths:
        if not os.path.exists(env_path):
            continue
        with open(env_path, "r", encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k and k not in os.environ:
                    os.environ[k] = v


def resolve_connection(args: argparse.Namespace) -> Tuple[Optional[str], Optional[str], Optional[str], Optional[str]]:
    load_dotenv_file([
        os.path.join(BASE_DIR, ".env"),
        os.path.join(ROOT_DIR, ".env"),
    ])

    uri = args.uri or os.environ.get("NEO4J_URI")
    user = args.user or os.environ.get("NEO4J_USERNAME") or os.environ.get("NEO4J_USER")
    password = args.password or os.environ.get("NEO4J_PASSWORD")
    database = args.database or os.environ.get("NEO4J_DATABASE")

    if args.fallback_default and (not uri or not user or not password):
        sys.path.insert(0, SCRIPT_DIR)
        try:
            import neo4j_kg_engine  # type: ignore

            uri = uri or getattr(neo4j_kg_engine, "NEO4J_URI", None)
            user = user or getattr(neo4j_kg_engine, "NEO4J_USERNAME", None)
            password = password or getattr(neo4j_kg_engine, "NEO4J_PASSWORD", None)
            database = database or getattr(neo4j_kg_engine, "NEO4J_DATABASE", None)
        except Exception:
            pass

    return uri, user, password, database


def push_payload_to_neo4j(
    driver: Any,
    payload_path: str,
    clear_existing: bool = False,
    batch_size: int = 200,
    database: Optional[str] = None,
) -> Dict[str, Any]:
    with open(payload_path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    nodes = payload.get("nodes", [])
    rels = payload.get("rels", [])

    session_kwargs = {"database": database} if database else {}
    with driver.session(**session_kwargs) as session:
        if clear_existing:
            print("[NEO4J] Đang dọn dữ liệu cũ trước khi nạp mới (--clear)...")
            session.run("MATCH (n) DETACH DELETE n")

        for stmt in CONSTRAINTS_AND_INDEXES:
            session.run(stmt)
        print(f"[NEO4J] Đã đảm bảo {len(CONSTRAINTS_AND_INDEXES)} constraints & indexes.")

        # Nhóm node theo bộ nhãn (PrimaryLabel + ExtraLabels) để MERGE không cần APOC
        nodes_by_labels: Dict[Tuple[str, ...], List[Dict[str, Any]]] = collections.defaultdict(list)
        for n in nodes:
            labels = tuple(n["labels"])
            props = {k: v for k, v in n.get("props", {}).items() if k != "id"}
            nodes_by_labels[labels].append({"id": n["id"], "props": props})

        pushed_nodes = 0
        for labels_tuple, rows in nodes_by_labels.items():
            primary_label = labels_tuple[0]
            extra_labels = labels_tuple[1:]
            extra_set = f", n:{':'.join(extra_labels)}" if extra_labels else ""
            cypher = (
                f"UNWIND $rows AS row "
                f"MERGE (n:{primary_label} {{id: row.id}}) "
                f"SET n += row.props{extra_set}"
            )
            for i in range(0, len(rows), batch_size):
                batch = rows[i : i + batch_size]
                session.run(cypher, rows=batch)
                pushed_nodes += len(batch)
        print(f"[NEO4J] Đã đẩy/MERGE {pushed_nodes} nodes theo batch.")

        # Nhóm relationship theo (type, has_source) để giữ riêng từng nguồn dataset khi trùng (src, type, dst)
        rels_by_kind: Dict[Tuple[str, bool], List[Dict[str, Any]]] = collections.defaultdict(list)
        for r in rels:
            props = dict(r.get("props", {}))
            has_source = "source" in props and props["source"] is not None
            source_val = props.pop("source", None) if has_source else None
            rels_by_kind[(r["type"], has_source)].append({
                "src": r["src"],
                "dst": r["dst"],
                "source": source_val,
                "props": props,
            })

        pushed_rels = 0
        for (rtype, has_source), rows in rels_by_kind.items():
            if has_source:
                cypher = (
                    f"UNWIND $rows AS row "
                    f"MATCH (a {{id: row.src}}), (b {{id: row.dst}}) "
                    f"MERGE (a)-[r:{rtype} {{source: row.source}}]->(b) "
                    f"SET r += row.props"
                )
            else:
                cypher = (
                    f"UNWIND $rows AS row "
                    f"MATCH (a {{id: row.src}}), (b {{id: row.dst}}) "
                    f"MERGE (a)-[r:{rtype}]->(b) "
                    f"SET r += row.props"
                )
            for i in range(0, len(rows), batch_size):
                batch = rows[i : i + batch_size]
                session.run(cypher, rows=batch)
                pushed_rels += len(batch)
        print(f"[NEO4J] Đã đẩy/MERGE {pushed_rels} relationships theo batch.")

        # Kiểm chứng lại tổng số lượng trên Neo4j sau khi nạp
        total_nodes = session.run("MATCH (n) RETURN count(n) AS c").single()["c"]
        total_rels = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
        label_counts = [
            (r["lbl"], r["cnt"])
            for r in session.run("MATCH (n) UNWIND labels(n) AS lbl RETURN lbl, count(*) AS cnt ORDER BY cnt DESC")
        ]
        rel_counts = [
            (r["t"], r["cnt"])
            for r in session.run("MATCH ()-[r]->() RETURN type(r) AS t, count(*) AS cnt ORDER BY cnt DESC")
        ]

    return {
        "total_nodes": total_nodes,
        "total_rels": total_rels,
        "label_counts": label_counts,
        "rel_counts": rel_counts,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Nạp Diabetes Knowledge Graph V2 lên Neo4j.")
    parser.add_argument("--uri", help="Neo4j URI (vd: neo4j+s://xxxx.databases.neo4j.io)")
    parser.add_argument("--user", help="Neo4j username (mặc định: neo4j)")
    parser.add_argument("--password", help="Neo4j password")
    parser.add_argument("--database", help="Tên database Neo4j (nếu khác mặc định)")
    parser.add_argument("--payload", default=DEFAULT_PAYLOAD, help="Đường dẫn tới kg_v2_payload.json")
    parser.add_argument("--clear", action="store_true", help="Xóa toàn bộ node/edge cũ trước khi nạp")
    parser.add_argument("--fallback-default", action="store_true", help="Dùng fallback từ neo4j_kg_engine.py nếu thiếu env")
    args = parser.parse_args()

    uri, user, password, database = resolve_connection(args)
    if not uri or not user or not password:
        print("[LỖI CẤU HÌNH] Thiếu NEO4J_URI / NEO4J_USERNAME / NEO4J_PASSWORD.")
        print("Hãy tạo file .env hoặc truyền --uri --user --password (hoặc dùng --fallback-default).")
        return 2

    if not os.path.exists(args.payload):
        print(f"[LỖI FILE] Không tìm thấy payload: {args.payload}")
        print("Hãy chạy scripts/build_diabetes_kg_from_csv_pdf.py trước.")
        return 2

    print("=" * 72)
    print(f"KẾT NỐI & ĐẨY KNOWLEDGE GRAPH LÊN NEO4J: {uri} (db={database or 'default'})")
    print("=" * 72)

    driver = None
    try:
        driver = GraphDatabase.driver(uri, auth=(user, password), connection_timeout=15)
        driver.verify_connectivity()
        print("[NEO4J] Kết nối thành công!")
        stats = push_payload_to_neo4j(driver, args.payload, clear_existing=args.clear, database=database)
        print("-" * 72)
        print(f"[KIỂM CHỨNG NEO4J] Tổng Nodes: {stats['total_nodes']} | Tổng Relationships: {stats['total_rels']}")
        print("  - Nodes theo nhãn:", stats["label_counts"])
        print("  - Relationships theo loại:", stats["rel_counts"])
        return 0
    except AuthError as exc:
        print(f"[LỖI XÁC THỰC NEO4J] Sai username hoặc password cho {uri}: {exc}")
        return 1
    except (ServiceUnavailable, Neo4jError, OSError) as exc:
        print(f"[KHÔNG THỂ KẾT NỐI NEO4J] URI={uri}")
        print(f"Chi tiết lỗi: {exc}")
        print("\nHướng dẫn khắc phục nhanh:")
        print("  1. Nếu dùng Neo4j Aura Free/Trial: vào https://console.neo4j.io/ kiểm tra xem instance có đang bị PAUSED không -> bấm 'Resume' (hoặc tạo instance mới rồi cập nhật NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD).")
        print("  2. Nếu dùng Neo4j Desktop / Docker local: bật DBMS trên cổng 7687 rồi chạy với --uri bolt://localhost:7687.")
        print("  3. Hoặc import trực tiếp file Cypher chuẩn đã tạo tại: baitaptieuluan/db_diabet_v2.cypher (hoặc C:\\db_diabet\\db_diabet.cypher) vào Neo4j Browser / Workspace.")
        return 1
    finally:
        if driver is not None:
            driver.close()


if __name__ == "__main__":
    raise SystemExit(main())

