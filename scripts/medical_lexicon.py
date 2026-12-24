# -*- coding: utf-8 -*-
"""
Module: medical_lexicon.py
Single Source of Truth cho toàn bộ ánh xạ song ngữ Việt - Anh và Chỉ mục Ngữ nghĩa Nút KG (Semantic KG Node Index):
  1. Cung cấp tập trung cho 4 thành phần:
     - diabetes_moe_transformer.py    (get_moe_bilingual_concepts)
     - build_diabetes_kg_from_csv_pdf.py (get_pdf_entity_keywords)
     - graph_rag_hybrid.py            (get_graphrag_alias_map, get_vi_to_en_map, expand_query_vi_to_en)
     - diabetes_multi_agent_system.py (extract_medical_keywords_smart + SemanticKGNodeIndex)
  2. Thay thế fallback cứng ["type 2"] bằng tìm kiếm tương đồng vector (TF-IDF Word + Char N-gram)
     trên toàn bộ các nút tri thức y khoa ngoài Patient/DocumentChunk.
"""

import json
import os
import re
import unicodedata
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
KG_DIR = os.path.join(BASE_DIR, "datasets", "knowledge_graph")
CONFIG_PATH = os.path.join(KG_DIR, "bilingual_ontology_config.json")
FULL_KG_PATH = os.path.join(KG_DIR, "kg_full_payload.json")
CORE_KG_PATH = os.path.join(KG_DIR, "kg_v2_payload.json")
TRIPLETS_PATH = os.path.join(KG_DIR, "diabetes_triplets.json")

_MOE_CONCEPT_ORDER: Tuple[str, ...] = (
    "concept_polyuria",
    "concept_polydipsia",
    "concept_polyphagia",
    "concept_weight_loss",
    "concept_weakness",
    "concept_blurring",
    "concept_delayed_healing",
    "concept_neuropathy",
    "concept_itching",
    "concept_hypertension",
    "concept_heart",
    "concept_cholesterol",
    "concept_obesity",
    "concept_exercise",
    "concept_smoking",
    "concept_renal",
)

_VI_STOPWORDS = frozenset({
    "la", "gi", "nhu", "the", "nao", "co", "duoc", "khong", "bi", "va", "hay", "hoac",
    "cua", "cho", "khi", "trong", "ngoai", "toi", "minh", "ban", "em", "anh", "chi",
    "bac", "si", "hoi", "ve", "neu", "thi", "tai", "sao", "vi", "nen", "can", "phai",
    "nhung", "cac", "mot", "nhieu", "it", "rat", "dang", "da", "se", "vua", "xem",
    "bao", "nhieu", "may", "lam", "dung", "uong", "an", "mac", "benh", "thuoc", "chi",
    "so", "xin", "tu", "van", "giai", "thich", "nhe", "a", "oi", "vay", "the",
})


# Chức năng: Chuẩn hóa chữ thường và loại bỏ dấu tiếng Việt (giữ quy đổi đ -> d)
def strip_vi_accents(text: str) -> str:
    """Chuẩn hóa chữ thường và bỏ dấu tiếng Việt (giữ 'đ' -> 'd')."""
    if not text:
        return ""
    s = str(text).lower().replace("đ", "d").replace("Đ", "d")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", s).strip()


# Chức năng: Đọc và cache cấu hình chân lý duy nhất bilingual_ontology_config.json
@lru_cache(maxsize=1)
def load_bilingual_config() -> Dict[str, Any]:
    """Đọc tệp cấu hình chân lý duy nhất bilingual_ontology_config.json."""
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# Chức năng: Lấy đúng thứ tự 16 khái niệm song ngữ CLINICAL_BILINGUAL_CONCEPTS cho MoE V2
@lru_cache(maxsize=1)
def get_moe_bilingual_concepts() -> List[Tuple[str, List[str]]]:
    """Trả về đúng thứ tự 16 CLINICAL_BILINGUAL_CONCEPTS phục vụ MoE V2 encoder."""
    cfg = load_bilingual_config()
    by_moe_id = {
        c["moe_concept_id"]: list(c["moe_keywords"])
        for c in cfg.get("concepts", [])
        if c.get("moe_concept_id") and c.get("moe_keywords")
    }
    return [(mid, by_moe_id[mid]) for mid in _MOE_CONCEPT_ORDER if mid in by_moe_id]


# Chức năng: Tổng hợp từ điển 18 nhóm thực thể dùng khi bóc tách PDF CDC
@lru_cache(maxsize=1)
def get_pdf_entity_keywords() -> Dict[str, List[str]]:
    """Tổng hợp từ điển ENTITY_KEYWORDS thống nhất để nối PDF CDC -> thực thể KG."""
    cfg = load_bilingual_config()
    out: Dict[str, List[str]] = {}
    for c in cfg.get("concepts", []):
        eid = c.get("pdf_entity_id")
        kws = c.get("pdf_en_keywords") or []
        if eid and kws:
            out[eid] = list(kws)
    for eid, kws in cfg.get("extra_pdf_entity_bridges", {}).items():
        if eid not in out:
            out[eid] = list(kws)
        else:
            merged = list(out[eid])
            for k in kws:
                if k not in merged:
                    merged.append(k)
            out[eid] = merged
    return out


# Chức năng: Tạo bản đồ ánh xạ Neo4j Node ID sang danh sách alias song ngữ
@lru_cache(maxsize=1)
def get_graphrag_alias_map() -> Dict[str, List[str]]:
    """Trả về bản đồ Neo4j Node ID -> danh sách alias song ngữ cho Hybrid GraphRAG."""
    cfg = load_bilingual_config()
    alias_map: Dict[str, List[str]] = {}
    for c in cfg.get("concepts", []):
        for node_id, kws in c.get("neo4j_aliases", {}).items():
            existing = alias_map.setdefault(node_id, [])
            for kw in kws:
                if kw not in existing:
                    existing.append(kw)
    return alias_map


# Chức năng: Lấy từ điển mở rộng cụm từ khóa Việt -> Anh phục vụ tìm kiếm PDF CDC
@lru_cache(maxsize=1)
def get_vi_to_en_map() -> Dict[str, str]:
    """Trả về từ điển mở rộng truy vấn Việt -> Anh thống nhất cho tài liệu PDF CDC."""
    cfg = load_bilingual_config()
    vi_en: Dict[str, str] = {}
    for c in cfg.get("concepts", []):
        for vi_term, en_phrase in c.get("vi_to_en", {}).items():
            vi_en[vi_term] = en_phrase
    return vi_en


# Chức năng: Khớp từ khóa có kiểm tra biên từ để tránh bắt nhầm chuỗi con
def _match_alias(t_low: str, t_plain: str, alias: str) -> bool:
    """Khớp từ khóa có kiểm tra biên từ để tránh khớp nhầm chuỗi con (vd: 'cá' trong 'acarbose', 'ure' trong 'pressure')."""
    al_low = alias.lower().strip()
    al_plain = strip_vi_accents(alias)
    if not al_plain:
        return False
    # Dùng biên từ đầy đủ cho từ ngắn (<= 5 ký tự) hoặc từ đơn ASCII để tránh nhiễu
    if len(al_plain) <= 5 or " " not in al_plain:
        pat_low = r"(?<![0-9a-zA-ZÀ-ỹ_])" + re.escape(al_low) + r"(?![0-9a-zA-ZÀ-ỹ_])"
        if re.search(pat_low, t_low):
            return True
        pat_plain = r"(?<![0-9a-zA-Z_])" + re.escape(al_plain) + r"(?![0-9a-zA-Z_])"
        return bool(re.search(pat_plain, t_plain))
    pat_low = r"(?<![0-9a-zA-ZÀ-ỹ_])" + re.escape(al_low)
    if re.search(pat_low, t_low):
        return True
    pat_plain = r"(?<![0-9a-zA-Z_])" + re.escape(al_plain)
    return bool(re.search(pat_plain, t_plain))


# Chức năng: Mở rộng các khái niệm tiếng Việt trong câu hỏi sang từ khóa tiếng Anh
def expand_query_vi_to_en(query: str) -> List[str]:
    """Rút trích danh sách cụm tiếng Anh tương ứng với các khái niệm tiếng Việt trong câu hỏi."""
    q_low = (query or "").lower()
    q_plain = strip_vi_accents(query)
    vi_en = get_vi_to_en_map()
    expanded: List[str] = []
    seen = set()
    for vi_term, en_phrase in vi_en.items():
        if _match_alias(q_low, q_plain, vi_term):
            if en_phrase not in seen:
                seen.add(en_phrase)
                expanded.append(en_phrase)
    return expanded


# Chức năng: Nạp danh sách thực thể tri thức phi-Patient từ payload KG và kho triplets cục bộ
def _load_local_kg_entities(include_diagnosis: bool = True) -> Dict[str, Dict[str, Any]]:
    """Nạp toàn bộ thực thể tri thức lõi (ngoài Patient/DocumentChunk) từ payload KG cục bộ."""
    entities: Dict[str, Dict[str, Any]] = {}
    excluded = {"Patient", "DocumentChunk", "DatasetSource", "PDFDocument"}

    for payload_path in (FULL_KG_PATH, CORE_KG_PATH):
        if not os.path.exists(payload_path):
            continue
        with open(payload_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for node in data.get("nodes", []):
            nid = node.get("id")
            labels = set(node.get("labels", []))
            if not nid or (labels & excluded):
                continue
            if not include_diagnosis and "Diagnosis" in labels:
                continue
            props = node.get("props", {})
            name = props.get("name") or node.get("name") or nid.replace("_", " ")
            eng = props.get("english_name") or node.get("english_name") or ""
            desc = " ".join(
                str(props.get(k, "") or "")
                for k in ("description", "drug_class", "type", "category", "code")
            ).strip()
            if nid not in entities:
                entities[nid] = {
                    "id": nid,
                    "name": name,
                    "english_name": eng,
                    "description": desc,
                    "domain": props.get("domain", "Diabetes"),
                    "type": props.get("type") or (sorted(labels)[0] if labels else "MedicalEntity"),
                }

    if os.path.exists(TRIPLETS_PATH):
        with open(TRIPLETS_PATH, "r", encoding="utf-8") as f:
            triplets = json.load(f)
        for t in triplets:
            for id_k, name_k, type_k in [("head", "head_name", "head_type"), ("tail", "tail_name", "tail_type")]:
                eid = t.get(id_k)
                if eid and eid not in entities:
                    entities[eid] = {
                        "id": eid,
                        "name": t.get(name_k, eid.replace("_", " ")),
                        "english_name": eid.replace("_", " "),
                        "description": t.get("description", ""),
                        "domain": "Diabetes",
                        "type": t.get(type_k, "MedicalKnowledgeEntity"),
                    }
    return entities


# Chức năng: Hợp nhất kho bộ ba tri thức ngoại tuyến (880 bộ ba phi-Patient) từ tệp JSON
def _load_local_kg_triplets() -> List[Dict[str, Any]]:
    """Nạp toàn bộ bộ ba tri thức ngoại tuyến (diabetes_triplets.json + cạnh phi-Patient từ payload KG)."""
    entities = _load_local_kg_entities(include_diagnosis=True)
    triplets: List[Dict[str, Any]] = []
    seen = set()

    if os.path.exists(TRIPLETS_PATH):
        with open(TRIPLETS_PATH, "r", encoding="utf-8") as f:
            for t in json.load(f):
                h = t.get("head")
                r = t.get("relation")
                tail = t.get("tail")
                if not (h and r and tail):
                    continue
                key = (h, r, tail)
                if key in seen:
                    continue
                seen.add(key)
                row = dict(t)
                row.setdefault("head_name", entities.get(h, {}).get("name") or h.replace("_", " "))
                row.setdefault("tail_name", entities.get(tail, {}).get("name") or tail.replace("_", " "))
                triplets.append(row)

    for payload_path in (FULL_KG_PATH, CORE_KG_PATH):
        if not os.path.exists(payload_path):
            continue
        with open(payload_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        node_labels = {
            n.get("id"): set(n.get("labels", []))
            for n in data.get("nodes", [])
            if n.get("id")
        }
        for rel in data.get("rels", []):
            h = rel.get("src")
            r = rel.get("type")
            tail = rel.get("dst")
            if not (h and r and tail):
                continue
            hl = node_labels.get(h, set())
            tl = node_labels.get(tail, set())
            if ("Patient" in hl) or ("Patient" in tl):
                continue
            key = (h, r, tail)
            if key in seen:
                continue
            seen.add(key)
            props = rel.get("props") or {}
            desc = props.get("description") or ""
            if not desc:
                if props.get("pdf_file"):
                    desc = f"Trích từ CDC PDF: {props['pdf_file']} (Trang {props.get('page', '?')})"
                elif props.get("cohort_n") is not None:
                    desc = f"Khai phá từ dữ liệu lâm sàng CSV (N={props['cohort_n']})"
                else:
                    desc = f"Quan hệ tri thức {r} trên Knowledge Graph"
            triplets.append({
                "head": h,
                "head_name": entities.get(h, {}).get("name") or h.replace("_", " "),
                "relation": r,
                "tail": tail,
                "tail_name": entities.get(tail, {}).get("name") or tail.replace("_", " "),
                "description": desc,
                "source": props.get("source", os.path.basename(payload_path)),
                "cohort_n": props.get("cohort_n"),
                "encounters_count": props.get("encounters_count"),
            })
    return triplets


class SemanticKGNodeIndex:
    """
    Chỉ mục tìm kiếm vector đa dạng thức (Word TF-IDF + Char N-gram 3..5) trên tất cả nút KG phi-Patient.
    Giúp hệ thống tự động tìm đúng nút Neo4j ngay cả khi câu hỏi dùng từ mới/lạ chưa nằm trong từ điển cứng.
    """

    # Chức năng: Dựng chỉ mục TF-IDF Word và Char N-gram trên toàn bộ nút KG phi-Patient
    def __init__(self, entities: Optional[Dict[str, Dict[str, Any]]] = None):
        self.entities_map = entities if entities is not None else _load_local_kg_entities(include_diagnosis=True)
        alias_map = get_graphrag_alias_map()

        # Ghép thêm từ khóa đồng nghĩa trong config vào văn bản mô tả nút để tăng độ phủ song ngữ
        self.node_ids: List[str] = []
        corpus_docs: List[str] = []
        for nid, ent in self.entities_map.items():
            self.node_ids.append(nid)
            aliases_str = " ".join(alias_map.get(nid, []))
            raw_text = " ".join([
                str(nid).replace("_", " "),
                str(ent.get("name", "")),
                str(ent.get("english_name", "")),
                str(ent.get("description", "")),
                aliases_str,
            ])
            norm_text = strip_vi_accents(raw_text)
            corpus_docs.append(f"{raw_text.lower()} {norm_text}".strip())

        self.word_vec = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
        self.char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=1, sublinear_tf=True)
        if corpus_docs:
            self.word_mat = self.word_vec.fit_transform(corpus_docs)
            self.char_mat = self.char_vec.fit_transform(corpus_docs)
        else:
            self.word_mat = None
            self.char_mat = None

    # Chức năng: Tìm Top-K nút KG gần nghĩa nhất bằng độ tương đồng Cosine song ngữ
    def search(self, query: str, top_k: int = 4, min_score: float = 0.14) -> List[Dict[str, Any]]:
        """Tìm các nút KG gần nghĩa nhất với truy vấn bất kể tiếng Việt có dấu, không dấu hay tiếng Anh."""
        if not query or self.word_mat is None or not self.node_ids:
            return []
        q_norm = f"{query.lower()} {strip_vi_accents(query)}".strip()
        qw = self.word_vec.transform([q_norm])
        qc = self.char_vec.transform([q_norm])
        sim_w = cosine_similarity(qw, self.word_mat).ravel()
        sim_c = cosine_similarity(qc, self.char_mat).ravel()
        scores = 0.65 * sim_w + 0.35 * sim_c

        top_idx = np.argsort(scores)[::-1][:top_k]
        hits: List[Dict[str, Any]] = []
        for idx in top_idx:
            sc = float(scores[idx])
            if sc < min_score:
                continue
            nid = self.node_ids[int(idx)]
            ent = dict(self.entities_map[nid])
            ent["semantic_score"] = round(sc, 4)
            hits.append(ent)
        return hits


# Chức năng: Khởi tạo và cache singleton SemanticKGNodeIndex trên RAM
@lru_cache(maxsize=1)
def get_semantic_kg_index() -> SemanticKGNodeIndex:
    """Singleton SemanticKGNodeIndex nạp sẵn trên RAM."""
    return SemanticKGNodeIndex()


# Chức năng: Lọc stopword và rút trích các từ khóa nội dung thực cho truy vấn Cypher
def _extract_meaningful_query_tokens(query: str, max_tokens: int = 3) -> List[str]:
    """Rút trích từ khóa thực nội dung trực tiếp từ câu hỏi (loại bỏ stopword) cho truy vấn Cypher."""
    tokens = re.findall(r"[0-9a-zA-ZÀ-ỹ_]{3,}", (query or "").lower())
    out: List[str] = []
    for tok in tokens:
        plain = strip_vi_accents(tok)
        if plain in _VI_STOPWORDS or len(plain) < 3:
            continue
        if tok not in out:
            out.append(tok)
        if len(out) >= max_tokens:
            break
    return out


# Chức năng: Bóc tách từ khóa + node_ids từ SSOT và tự fallback SemanticKGNodeIndex
def extract_medical_keywords_smart(
    text: str,
    semantic_index: Optional[SemanticKGNodeIndex] = None,
    top_k_nodes: int = 4,
) -> Dict[str, Any]:
    """
    Bộ trích xuất từ khóa & nút Neo4j hợp nhất:
      1. Quét toàn bộ danh sách concepts trong Single Source of Truth (bilingual_ontology_config.json).
      2. Nếu không khớp từ điển cứng -> KHÔNG ép mù về ['type 2'], mà kích hoạt SemanticKGNodeIndex
         để truy tìm nút KG gần nghĩa nhất + rút trích từ khóa nội dung cho Cypher CONTAINS.
    """
    cfg = load_bilingual_config()
    t_low = (text or "").lower()
    t_plain = strip_vi_accents(text)

    matched_keywords: List[str] = []
    matched_node_ids: List[str] = []

    for c in cfg.get("concepts", []):
        aliases = c.get("aliases", [])
        if any(_match_alias(t_low, t_plain, al) for al in aliases):
            cid = c["canonical_id"]
            if cid not in matched_keywords:
                matched_keywords.append(cid)
            for nid in c.get("neo4j_aliases", {}).keys():
                if nid not in matched_node_ids:
                    matched_node_ids.append(nid)

    if matched_keywords:
        return {
            "keywords": matched_keywords,
            "node_ids": matched_node_ids,
            "match_source": "unified_lexicon",
            "semantic_hits": [],
        }

    # Semantic Node Index fallback (thay thế hoàn toàn fallback cứng ['type 2'])
    idx = semantic_index if semantic_index is not None else get_semantic_kg_index()
    sem_hits = idx.search(text, top_k=top_k_nodes, min_score=0.14)
    sem_node_ids = [h["id"] for h in sem_hits]
    sem_kws: List[str] = []
    for h in sem_hits:
        raw_lbl = str(h.get("name") or h.get("id") or "").split("(")[0].strip().lower()
        if raw_lbl and raw_lbl not in sem_kws:
            sem_kws.append(raw_lbl)
        eng_lbl = str(h.get("english_name") or "").strip().lower()
        if eng_lbl and eng_lbl not in sem_kws:
            sem_kws.append(eng_lbl)

    content_tokens = _extract_meaningful_query_tokens(text, max_tokens=3)
    combined_kws = content_tokens + [k for k in sem_kws if k not in content_tokens]

    if sem_hits or content_tokens:
        return {
            "keywords": combined_kws[:4] if combined_kws else ["diabetes"],
            "node_ids": sem_node_ids,
            "match_source": "semantic_node_index",
            "semantic_hits": sem_hits,
        }

    # Chỉ dùng khi câu đầu vào hoàn toàn rỗng nghĩa (ví dụ "xin chào")
    return {
        "keywords": ["diabetes"],
        "node_ids": ["KB_DIAB_TYPE2", "Diabetes_Mellitus"],
        "match_source": "minimal_default",
        "semantic_hits": [],
    }

