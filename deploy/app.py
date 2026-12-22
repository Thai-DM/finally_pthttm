import os
import sys
import pandas as pd
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.graph_rag_hybrid import GraphRAGSystem

st.set_page_config(
    page_title="Bác Sĩ Ảo – Dự đoán & Tư vấn Tiểu đường",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .main-header {
        font-size: 2rem;
        font-weight: 800;
        color: #0F172A;
        text-align: center;
        margin-bottom: 4px;
    }
    .sub-header {
        font-size: 1rem;
        color: #475569;
        text-align: center;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🩺 BÁC SĨ ẢO – DỰ ĐOÁN & TƯ VẤN BỆNH TIỂU ĐƯỜNG</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Hỗ trợ sàng lọc nguy cơ, giải thích chỉ số và tư vấn dinh dưỡng – thuốc điều trị theo chuẩn ADA 2024 & Bộ Y tế</div>', unsafe_allow_html=True)

tabs = st.tabs([
    "🩺 Bác Sĩ Ảo Tiểu Đường",
    "📚 Hỏi Đáp Tri Thức Tiểu Đường",
])

try:
    from diabetes_dashboard_tab import render_diabetes_tab
    render_diabetes_tab(tabs[0])
except Exception as e:
    with tabs[0]:
        st.error(f"Lỗi khi hiển thị Bác sĩ Ảo: {e}")

with tabs[1]:
    @st.cache_resource
    def load_graph_rag():
        return GraphRAGSystem()

    try:
        grag_sys = load_graph_rag()
    except Exception:
        grag_sys = None

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {
                "role": "assistant",
                "avatar": "🩺",
                "content": (
                    "Xin chào! Tôi là **Trợ lý Tư vấn Bệnh Đái tháo đường**. "
                    "Bạn có thể hỏi về chỉ số đường huyết, HbA1c, thuốc điều trị (Metformin, SGLT2i...), "
                    "chức năng thận eGFR, chế độ dinh dưỡng hoặc các biến chứng tiểu đường."
                ),
                "documents": [],
                "citations": [],
            }
        ]

    col_title, col_clear = st.columns([4, 1])
    with col_title:
        st.markdown("**💡 Câu hỏi gợi ý:**")
    with col_clear:
        if st.button("🗑️ Xóa lịch sử chat", use_container_width=True):
            st.session_state.chat_history = [st.session_state.chat_history[0]]
            st.rerun()

    quick_questions = [
        "Chỉ số HbA1c và glucose lúc đói bao nhiêu thì mắc đái tháo đường?",
        "Thuốc Metformin có tác dụng gì và chống chỉ định khi nào?",
        "Thuốc ức chế SGLT2 Empagliflozin có lợi ích gì cho tim và thận?",
        "Hội chứng 4 nhiều trong triệu chứng đái tháo đường gồm những gì?",
    ]

    cols_qp = st.columns(len(quick_questions))
    selected_quick_prompt = None
    for idx, q_text in enumerate(quick_questions):
        with cols_qp[idx]:
            if st.button(q_text, key=f"qp_{idx}", use_container_width=True):
                selected_quick_prompt = q_text

    for msg in st.session_state.chat_history:
        avatar = msg.get("avatar", "👤" if msg["role"] == "user" else "🩺")
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"], unsafe_allow_html=True)
            if msg.get("documents"):
                with st.expander(f"📄 Nguồn tham khảo y khoa ({len(msg['documents'])} tài liệu)", expanded=False):
                    for d in msg["documents"]:
                        st.markdown(f"- **{d.get('title', 'Tài liệu')}** ({d.get('source', 'Chuyên ngành')}): {d.get('content', '')}")

    user_input = st.chat_input("Nhập câu hỏi về bệnh tiểu đường (ví dụ: HbA1c 6.8% có phải tiểu đường không?)...")
    active_prompt = selected_quick_prompt if selected_quick_prompt else user_input

    if active_prompt:
        st.session_state.chat_history.append({"role": "user", "content": active_prompt})
        if grag_sys:
            with st.spinner("Đang tra cứu thông tin y khoa..."):
                ans_data = grag_sys.answer_query(active_prompt, mode="graph_rag", explicit_domain="Diabetes")
            st.session_state.chat_history.append({
                "role": "assistant",
                "avatar": "🩺",
                "content": ans_data["answer"],
                "documents": ans_data.get("retrieved_documents", []),
                "citations": ans_data.get("citations", []),
            })
            st.rerun()
        else:
            st.error("Không thể khởi tạo hệ thống tra cứu tri thức tiểu đường.")
