"""
Script: consolidate_full_cypher.py
Mô tả:
1. Đồng bộ thêm các thực thể & quan hệ Ontology còn thiếu từ diabetes_knowledge_graph.cypher
   (ADA/BYT Pathology, RiskFactor, DietFood, GlycemicIndex, TargetMetric, EmergencyProtocol, ICD-9...)
   lên Neo4j Aura (instance đang chạy `08029be7`).
2. Xuất TOÀN BỘ Knowledge Graph hợp nhất trên Neo4j (bao gồm:
   - Schema Constraints & Indexes
   - Tri thức ADA 2024 / BYT (Ontology + MedicalKnowledgeEntity)
   - Tri thức khai phá từ 7 bộ CSV (>711K bản ghi)
   - Tài liệu & 221 DocumentChunk từ 5 PDF CDC Hoa Kỳ
   - Toàn bộ ~2,978 Patient, 486 Diagnosis, 41 MedicalSpecialty, 6 LabResult)
   vào MỘT file .cypher duy nhất hoàn chỉnh (full standalone dump).
"""

import collections
import json
import math
import os
import re
import sys
from typing import Any, Dict, List, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_DIR = os.path.dirname(BASE_DIR)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
KG_DIR = os.path.join(BASE_DIR, "datasets", "knowledge_graph")
LEGACY_CYPHER = os.path.join(BASE_DIR, "diabetes_knowledge_graph.cypher")

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from neo4j_kg_engine import Neo4jKGEngine  # noqa: E402


def cypher_escape(val: Any) -> str:
    s = str(val)
    s = s.replace("\\", "\\\\").replace("'", "\\'").replace("\r", " ").replace("\n", " ")
    return s


def format_val(val: Any) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        if isinstance(val, float) and not math.isfinite(val):
            return "0.0"
        return str(val)
    if isinstance(val, list):
        return "[" + ", ".join(format_val(x) for x in val) + "]"
    return f"'{cypher_escape(val)}'"


def sync_legacy_cypher_ontology(kg: Neo4jKGEngine) -> None:
    """Đọc các câu lệnh MERGE Ontology/ICD9/Patient trong diabetes_knowledge_graph.cypher và nạp bổ sung nếu chưa có trên Neo4j."""
    if not os.path.exists(LEGACY_CYPHER):
        return

    with open(LEGACY_CYPHER, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip() and not line.strip().startswith("//")]

    existing_ids = {r["id"] for r in kg.query("MATCH (n) WHERE n.id IS NOT NULL RETURN n.id AS id")}
    existing_rels = {
        (r["src"], r["rel"], r["dst"])
        for r in kg.query("MATCH (a)-[r]->(b) WHERE a.id IS NOT NULL AND b.id IS NOT NULL RETURN DISTINCT a.id AS src, type(r) AS rel, b.id AS dst")
    }

    node_id_re = re.compile(r"\{id:\s*'([^']+)'\}")
    rel_any_re = re.compile(
        r"MATCH\s*\([^)]*\{id:\s*'([^']+)'\}\)\s*,\s*\([^)]*\{id:\s*'([^']+)'\}\)\s*MERGE\s*\([^)]+\)\s*-\[(?:[A-Za-z0-9_]+)?:([A-Za-z0-9_]+)"
    )

    stmts_to_run: List[str] = []
    for stmt in lines:
        if stmt.upper().startswith("CREATE CONSTRAINT") or stmt.upper().startswith("CREATE INDEX"):
            stmts_to_run.append(stmt.rstrip(";"))
            continue
        if stmt.upper().startswith("MERGE "):
            m = node_id_re.search(stmt)
            if m and m.group(1) not in existing_ids:
                stmts_to_run.append(stmt.rstrip(";"))
                existing_ids.add(m.group(1))
            continue
        if stmt.upper().startswith("MATCH "):
            m1 = rel_any_re.search(stmt)
            if m1:
                src, dst, rtype = m1.group(1), m1.group(2), m1.group(3)
                if (src, rtype, dst) not in existing_rels:
                    stmts_to_run.append(stmt.rstrip(";"))
                    existing_rels.add((src, rtype, dst))

    print(f"[SYNC LEGACY] Cần bổ sung {len(stmts_to_run)} câu lệnh từ diabetes_knowledge_graph.cypher lên Neo4j...")
    session_kwargs = {"database": kg.database} if kg.database else {}
    with kg.driver.session(**session_kwargs) as session:
        for i, stmt in enumerate(stmts_to_run, 1):
            session.run(stmt)
        # Bảo đảm tất cả các node tri thức mới (không phải Patient) đều có domain='Diabetes' nếu chưa có
        session.run(
            "MATCH (n:MedicalEntity) WHERE NOT n:Patient AND n.domain IS NULL SET n.domain = 'Diabetes'"
        )
    print(f"[SYNC LEGACY] Hoàn tất đồng bộ ({len(stmts_to_run)} câu lệnh).")


def classify_node_group(labels: List[str]) -> int:
    lbl_set = set(labels)
    if "DatasetSource" in lbl_set:
        return 1
    if "PDFDocument" in lbl_set:
        return 2
    if "DocumentChunk" in lbl_set:
        return 3
    if "Patient" in lbl_set:
        return 6
    if lbl_set & {"Diagnosis", "MedicalSpecialty", "LabResult"}:
        return 4
    return 0  # Core Ontology, MedicalKnowledgeEntity, Disease, Symptom, Biomarker, Medication, DietFood...


def export_full_cypher(kg: Neo4jKGEngine) -> None:
    print("[EXPORT] Đang tải toàn bộ Nodes & Relationships từ Neo4j Aura...")
    nodes = kg.query(
        "MATCH (n) WHERE n.id IS NOT NULL "
        "RETURN n.id AS id, labels(n) AS labels, properties(n) AS props "
        "ORDER BY n.id"
    )
    rels = kg.query(
        "MATCH (a)-[r]->(b) WHERE a.id IS NOT NULL AND b.id IS NOT NULL "
        "RETURN a.id AS src, labels(a) AS src_labels, type(r) AS type, "
        "b.id AS dst, labels(b) AS dst_labels, properties(r) AS props"
    )

    print(f"[EXPORT] Đọc được từ Neo4j: {len(nodes):,} nodes, {len(rels):,} relationships.")

    # Đếm các cặp (src, type, dst) trùng lặp để chọn khóa MERGE giữ nguyên toàn bộ quan hệ
    pair_counts = collections.Counter((r["src"], r["type"], r["dst"]) for r in rels)

    constraints = [
        "CREATE CONSTRAINT IF NOT EXISTS FOR (e:MedicalEntity) REQUIRE e.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (d:Diagnosis) REQUIRE d.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (m:Medication) REQUIRE m.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (s:MedicalSpecialty) REQUIRE s.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (l:LabResult) REQUIRE l.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Patient) REQUIRE p.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (k:MedicalKnowledgeEntity) REQUIRE k.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (ds:DatasetSource) REQUIRE ds.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (pdf:PDFDocument) REQUIRE pdf.id IS UNIQUE;",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (c:DocumentChunk) REQUIRE c.id IS UNIQUE;",
        "CREATE INDEX IF NOT EXISTS FOR (e:MedicalEntity) ON (e.name);",
    ]

    nodes_sorted = sorted(nodes, key=lambda n: (classify_node_group(n["labels"]), n["id"]))

    group_headers = {
        0: "// --- PHẦN 1: ONTOLOGY Y KHOA ADA 2024/BYT, BỆNH HỌC, TRIỆU CHỨNG, THUỐC, DINH DƯỠNG & CHỈ SỐ ---",
        1: "// --- PHẦN 2A: NGUỒN DỮ LIỆU THỰC NGHIỆM (7 BỘ CSV >711K BẢN GHI) ---",
        2: "// --- PHẦN 2B: TÀI LIỆU PDF CHÍNH THỐNG TỪ CDC / NIH HOA KỲ (5 PDF - 84 TRANG) ---",
        3: "// --- PHẦN 2C: CÁC ĐOẠN VĂN BẢN TRI THỨC TRÍCH XUẤT TỪ PDF (DOCUMENT CHUNKS) ---",
        4: "// --- PHẦN 3: DANH MỤC MÃ BỆNH ICD-9, CHUYÊN KHOA & XÉT NGHIỆM NỘI TRÚ ---",
        6: "// --- PHẦN 4: HỒ SƠ BỆNH ÁN LÂM SÀNG (130 BỆNH VIỆN HOA KỲ) ---",
    }

    lines: List[str] = [
        "// ==============================================================================",
        "// ĐỒ THỊ TRI THỨC ĐÁI THÁO ĐƯỜNG TOÀN DIỆN (FULL UNIFIED KNOWLEDGE GRAPH DUMP)",
        f"// TỔNG HỢP HỢP NHẤT: {len(nodes):,} NODES & {len(rels):,} RELATIONSHIPS",
        "// NGUỒN DỮ LIỆU:",
        "//   1) Ontology lâm sàng ADA 2024 & Bộ Y tế VN (QĐ 5481/BYT)",
        "//   2) 7 bộ CSV lâm sàng (>711,414 bản ghi: Pima, 130-US Hospitals, Sylhet, Iraqi Lab, 100k EHR, BRFSS 253k x2)",
        "//   3) 5 tài liệu PDF CDC/NIH (84 trang, 221 DocumentChunk liên kết thực thể)",
        "//   4) 2,978 hồ sơ bệnh nhân thực tế, 486 mã ICD-9, 41 chuyên khoa & 6 nhóm xét nghiệm",
        "// ==============================================================================",
        "",
        "// --- PHẦN 0: SCHEMA CONSTRAINTS & INDEXES ---",
        *constraints,
        "",
    ]

    current_group = -1
    for n in nodes_sorted:
        grp = classify_node_group(n["labels"])
        if grp != current_group:
            lines.append("")
            lines.append(group_headers[grp])
            current_group = grp

        labels = n["labels"] or ["MedicalEntity"]
        # Đưa MedicalEntity lên đầu nếu có để MATCH theo constraint chính nhanh nhất (trừ DatasetSource/PDFDocument/DocumentChunk)
        if "MedicalEntity" in labels:
            ordered_labels = ["MedicalEntity"] + [l for l in labels if l != "MedicalEntity"]
        else:
            ordered_labels = list(labels)
        primary_lbl = ordered_labels[0]
        extra_lbls = ordered_labels[1:]

        set_items: List[str] = []
        if extra_lbls:
            set_items.append("n:" + ":".join(extra_lbls))
        props = n.get("props") or {}
        for k in sorted(props.keys()):
            if k == "id":
                continue
            set_items.append(f"n.{k} = {format_val(props[k])}")

        set_clause = f" ON CREATE SET {', '.join(set_items)}" if set_items else ""
        lines.append(f"MERGE (n:{primary_lbl} {{id: '{cypher_escape(n['id'])}'}}) {set_clause.strip()};")

    # Sắp xếp relationship: tri thức/CSV/PDF lên trước, hồ sơ bệnh nhân (MAC_BENH, DUNG_THUOC...) xuống sau
    def rel_sort_key(r: Dict[str, Any]) -> Tuple[int, str, str, str]:
        is_patient = 1 if ("Patient" in r["src_labels"] or "Patient" in r["dst_labels"]) else 0
        return (is_patient, r["type"], r["src"], r["dst"])

    rels_sorted = sorted(rels, key=rel_sort_key)

    lines.append("")
    lines.append("// --- PHẦN 5A: QUAN HỆ TRI THỨC Y KHOA, THỐNG KÊ CSV & TRÍCH DẪN PDF ---")
    patient_section_started = False

    for r in rels_sorted:
        is_patient = "Patient" in r["src_labels"] or "Patient" in r["dst_labels"]
        if is_patient and not patient_section_started:
            lines.append("")
            lines.append("// --- PHẦN 5B: QUAN HỆ HỒ SƠ BỆNH ÁN LÂM SÀNG (PATIENT CLINICAL LINKS) ---")
            patient_section_started = True

        src = cypher_escape(r["src"])
        dst = cypher_escape(r["dst"])
        rtype = r["type"]
        props = dict(r.get("props") or {})

        src_lbl = "Patient" if "Patient" in r["src_labels"] else ("MedicalEntity" if "MedicalEntity" in r["src_labels"] else r["src_labels"][0])
        dst_lbl = "Patient" if "Patient" in r["dst_labels"] else ("MedicalEntity" if "MedicalEntity" in r["dst_labels"] else r["dst_labels"][0])

        is_dup_pair = pair_counts[(r["src"], rtype, r["dst"])] > 1
        merge_props: Dict[str, Any] = {}
        if "source" in props:
            merge_props["source"] = props.pop("source")
        elif is_dup_pair and props:
            # Dùng thuộc tính đầu tiên làm khóa phân biệt (vd: type='PrimaryDiag' vs 'SecondaryDiag')
            first_k = sorted(props.keys())[0]
            merge_props[first_k] = props.pop(first_k)

        if merge_props:
            merge_key = " {" + ", ".join(f"{k}: {format_val(v)}" for k, v in merge_props.items()) + "}"
        else:
            merge_key = ""

        set_parts = [f"r.{k} = {format_val(props[k])}" for k in sorted(props.keys())]
        set_clause = f" ON CREATE SET {', '.join(set_parts)}" if set_parts else ""

        lines.append(
            f"MATCH (a:{src_lbl} {{id: '{src}'}}), (b:{dst_lbl} {{id: '{dst}'}}) "
            f"MERGE (a)-[r:{rtype}{merge_key}]->(b){set_clause};"
        )

    lines.extend([
        "",
        "// --- PHẦN 6: CÂU LỆNH CYPHER TRUY VẤN MẪU PHỤC VỤ DEMO & CHẤM ĐIỂM ---",
        "// 1. Thống kê tổng số Node theo từng nhãn:",
        "// MATCH (n) UNWIND labels(n) AS lbl RETURN lbl, count(*) AS SoLuong ORDER BY SoLuong DESC;",
        "// 2. Xem yếu tố nguy cơ & Risk Ratio khai phá từ 353k mẫu CSV:",
        "// MATCH (a)-[r:DONG_MAC_VA_TANG_NGUY_CO|GIAM_NGUY_CO_BENH]->(d:Disease) RETURN a.name, type(r), r.risk_ratio, r.cohort_n, r.source;",
        "// 3. Xem các đoạn tri thức CDC PDF liên kết thực thể y khoa:",
        "// MATCH (p:PDFDocument)-[:HAS_CHUNK]->(c:DocumentChunk)-[:MENTIONS]->(e:MedicalEntity) RETURN p.name, c.page, e.name LIMIT 25;",
        "// 4. Xem mạng lưới bệnh nhân điều trị Metformin & đối chiếu chống chỉ định ADA:",
        "// MATCH (p:Patient)-[:DUNG_THUOC]->(m:Medication {id: 'Metformin'}) RETURN p, m LIMIT 25;",
        "",
    ])

    cypher_text = "\n".join(lines)
    out_paths = [
        os.path.join(BASE_DIR, "db_diabet_v2.cypher"),
        os.path.join(BASE_DIR, "db_diabet.cypher"),
        os.path.join(ROOT_DIR, "db_diabet.cypher"),
    ]
    try:
        os.makedirs(r"C:\db_diabet", exist_ok=True)
        out_paths.append(r"C:\db_diabet\db_diabet.cypher")
    except Exception:
        pass

    for p in out_paths:
        with open(p, "w", encoding="utf-8") as f:
            f.write(cypher_text)
        size_kb = os.path.getsize(p) / 1024.0
        print(f"-> Đã ghi FULL Cypher ({len(lines):,} dòng, {size_kb:,.1f} KB): {p}")

    full_payload_path = os.path.join(KG_DIR, "kg_full_payload.json")
    with open(full_payload_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "nodes": [{"id": n["id"], "labels": n["labels"], "props": n["props"]} for n in nodes_sorted],
                "rels": [{"src": r["src"], "type": r["type"], "dst": r["dst"], "props": r["props"]} for r in rels_sorted],
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"-> Đã lưu Full JSON snapshot: {full_payload_path}")


def main() -> int:
    print("=" * 72)
    print("HỢP NHẤT TOÀN BỘ DỮ LIỆU NEO4J + ONTOLOGY + CSV + PDF VÀO 1 FILE CYPHER")
    print("=" * 72)
    kg = Neo4jKGEngine()
    try:
        sync_legacy_cypher_ontology(kg)
        export_full_cypher(kg)
    finally:
        kg.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
