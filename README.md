# finally_pthttm

Hệ Đa Tác Tử Thông Minh Hỗ Trợ Chẩn Đoán, Tiên Lượng và Tư Vấn Bệnh Đái Tháo Đường (PTIT - Phát triển các Hệ thống Thông minh).

## Thành phần chính
- **Triage & Safety Guardrails (`scripts/diabetes_rule_engine.py`)**: 7 luật an toàn lâm sàng ADA 2024 / QĐ 5481 BYT.
- **Multimodal FT-Transformer + Sparse MoE V2 (`scripts/diabetes_moe_transformer.py`)**: Phân loại nguy cơ & biến chứng đa nguồn.
- **Safe Dueling Double DQN (`scripts/diabetes_safe_dqn_rl.py`)**: Điều phối tác tử & phác đồ điều trị an toàn với Action Masking.
- **Hybrid GraphRAG & Single Source of Truth (`scripts/medical_lexicon.py`, `scripts/graph_rag_hybrid.py`, `scripts/neo4j_kg_engine.py`)**: Kết nối Neo4j Aura (`3.884` nút, `17.139` quan hệ), `Okapi BM25 + Dense Cosine RRF`, và `SemanticKGNodeIndex`.
- **Web App & API (`backend/main.py`, `frontend/`, `deploy/app.py`, `run_webapp.py`)**: Giao diện FastAPI + Streamlit kèm Trợ lý Giọng nói Tiếng Việt.

## Mở nhanh bộ tài liệu & sơ đồ tổng hợp khi chuyển máy
Chạy `open_pinned_docs.bat` trong thư mục gốc repo để mở lại toàn bộ 10 tài liệu `.md` và sơ đồ `.png` trên Antigravity IDE / VS Code, sau đó nhấn `Ctrl + K` rồi `Shift + Enter` (hoặc chuột phải $\rightarrow$ **Pin**) cho các tab cần ghim.
