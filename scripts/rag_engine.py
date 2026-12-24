"""
Module: rag_engine.py
Mô tả: Engine truy xuất tài liệu (Retrieval Engine) chuẩn học thuật kết hợp:
1. Okapi BM25 (Sparse Lexical Retrieval) tự cài đặt từ Scratch với đầy đủ công thức toán.
2. Dense Semantic Vector Embedding (TF-IDF / N-gram Cosine Similarity).
3. Reciprocal Rank Fusion (RRF) để kết hợp tối ưu giữa Dense và Sparse (Hybrid Search).
"""

import os
import sys
import json
import math
import re
from typing import List, Dict, Tuple
import numpy as np

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Chức năng: Tách từ và chuẩn hóa chữ thường cho chuỗi văn bản
def tokenize(text: str) -> List[str]:
    """Tách từ đơn giản và loại bỏ ký tự đặc biệt, chuẩn hóa chữ thường"""
    text = text.lower()
    tokens = re.findall(r'\b\w+\b', text)
    return tokens

# ==============================================================================
# CÀI ĐẶT OKAPI BM25 TỪ SCRATCH
# ==============================================================================

class OkapiBM25:
    # Chức năng: Khởi tạo chỉ mục Okapi BM25, tính tần suất tài liệu (DF) và IDF
    def __init__(self, corpus: List[Dict], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus = corpus
        self.N = len(corpus)
        self.doc_tokens = [tokenize(doc['content']) for doc in corpus]
        self.doc_lens = [len(tokens) for tokens in self.doc_tokens]
        self.avgdl = sum(self.doc_lens) / (self.N if self.N > 0 else 1)

        # Tính toán Document Frequency (DF) cho từng từ
        self.df = {}
        for tokens in self.doc_tokens:
            unique_tokens = set(tokens)
            for token in unique_tokens:
                self.df[token] = self.df.get(token, 0) + 1

        # Tính toán IDF theo chuẩn Robertson-Spärck Jones
        self.idf = {}
        for token, freq in self.df.items():
            self.idf[token] = math.log((self.N - freq + 0.5) / (freq + 0.5) + 1.0)

    # Chức năng: Tính điểm tương đồng Okapi BM25 giữa truy vấn và một tài liệu
    def score(self, query_tokens: List[str], doc_idx: int) -> float:
        score = 0.0
        doc = self.doc_tokens[doc_idx]
        doc_len = self.doc_lens[doc_idx]

        # Đếm tần suất từ trong tài liệu (TF)
        tf_dict = {}
        for token in doc:
            tf_dict[token] = tf_dict.get(token, 0) + 1

        for token in query_tokens:
            if token not in tf_dict:
                continue
            tf = tf_dict[token]
            idf = self.idf.get(token, 0.0)
            numerator = tf * (self.k1 + 1.0)
            denominator = tf + self.k1 * (1.0 - self.b + self.b * (doc_len / self.avgdl))
            score += idf * (numerator / denominator)

        return score

    # Chức năng: Tìm kiếm và xếp hạng Top-K tài liệu theo điểm Okapi BM25
    def search(self, query: str, top_k: int = 3) -> List[Tuple[Dict, float]]:
        query_tokens = tokenize(query)
        scores = []
        for idx in range(self.N):
            s = self.score(query_tokens, idx)
            scores.append((self.corpus[idx], s))
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

# ==============================================================================
# CÀI ĐẶT DENSE SEMANTIC VECTOR SIMILARITY
# ==============================================================================

class DenseVectorRetriever:
    # Chức năng: Khởi tạo bộ truy xuất vector dày (Dense) và dựng chỉ mục RAM
    def __init__(self, corpus: List[Dict]):
        self.corpus = corpus
        self.vocab = {}
        self.doc_vectors = []
        self._build_index()

    # Chức năng: Xây dựng từ điển 1-gram/2-gram và vector chuẩn hóa L2 cho từng tài liệu
    def _build_index(self):
        doc_token_lists = [tokenize(doc['content']) for doc in self.corpus]
        # Xây dựng từ điển với n-gram (1-gram và 2-gram)
        for tokens in doc_token_lists:
            for i, t in enumerate(tokens):
                if t not in self.vocab:
                    self.vocab[t] = len(self.vocab)
                if i < len(tokens) - 1:
                    bigram = f"{t}_{tokens[i+1]}"
                    if bigram not in self.vocab:
                        self.vocab[bigram] = len(self.vocab)

        # Vector hóa tài liệu (Tần suất chuẩn hóa L2)
        dim = len(self.vocab)
        for tokens in doc_token_lists:
            vec = np.zeros(dim, dtype=np.float32)
            for i, t in enumerate(tokens):
                vec[self.vocab[t]] += 1.0
                if i < len(tokens) - 1:
                    bigram = f"{t}_{tokens[i+1]}"
                    vec[self.vocab[bigram]] += 1.5  # Trọng số ưu tiên bigram cụm từ
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec /= norm
            self.doc_vectors.append(vec)

    # Chức năng: Tìm Top-K tài liệu theo độ tương đồng Cosine trên vector 1-gram/2-gram
    def search(self, query: str, top_k: int = 3) -> List[Tuple[Dict, float]]:
        tokens = tokenize(query)
        dim = len(self.vocab)
        query_vec = np.zeros(dim, dtype=np.float32)
        for i, t in enumerate(tokens):
            if t in self.vocab:
                query_vec[self.vocab[t]] += 1.0
            if i < len(tokens) - 1:
                bigram = f"{t}_{tokens[i+1]}"
                if bigram in self.vocab:
                    query_vec[self.vocab[bigram]] += 1.5

        norm = np.linalg.norm(query_vec)
        if norm > 0:
            query_vec /= norm

        scores = []
        for idx, doc_vec in enumerate(self.doc_vectors):
            cos_sim = float(np.dot(query_vec, doc_vec))
            scores.append((self.corpus[idx], cos_sim))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

# ==============================================================================
# HYBRID SEARCH: RECIPROCAL RANK FUSION (RRF)
# ==============================================================================

class HybridRAGRetriever:
    # Chức năng: Khởi tạo bộ truy xuất lai kết hợp OkapiBM25, DenseVector và RRF
    def __init__(self, corpus: List[Dict], rrf_k: int = 60):
        self.corpus = corpus
        self.bm25 = OkapiBM25(corpus)
        self.dense = DenseVectorRetriever(corpus)
        self.rrf_k = rrf_k

    # Chức năng: Tìm kiếm lai kết hợp thứ hạng BM25 và Dense qua Reciprocal Rank Fusion (RRF)
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """Thực thi kết hợp Hybrid Search qua thuật toán Reciprocal Rank Fusion"""
        bm25_res = self.bm25.search(query, top_k=len(self.corpus))
        dense_res = self.dense.search(query, top_k=len(self.corpus))

        rrf_scores = {}
        for rank, (doc, _) in enumerate(bm25_res):
            doc_id = doc['id']
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + 1.0 / (self.rrf_k + rank + 1)

        for rank, (doc, _) in enumerate(dense_res):
            doc_id = doc['id']
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0.0) + 1.0 / (self.rrf_k + rank + 1)

        doc_map = {doc['id']: doc for doc in self.corpus}
        sorted_docs = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)

        results = []
        for doc_id, score in sorted_docs[:top_k]:
            doc_data = dict(doc_map[doc_id])
            doc_data['rrf_score'] = score
            results.append(doc_data)

        return results

if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(BASE_DIR, 'datasets', 'knowledge_graph', 'diabetes_corpus.json'), 'r', encoding='utf-8') as f:
        corpus = json.load(f)

    hybrid = HybridRAGRetriever(corpus)
    test_query = "Chỉ số xét nghiệm HbA1c và glucose lúc đói chẩn đoán tiểu đường"
    res = hybrid.search(test_query, top_k=2)
    print(f"Test Hybrid Search với truy vấn: '{test_query}'")
    for r in res:
        print(f" -> [{r['id']}] {r['title']} (RRF: {r['rrf_score']:.5f})")
