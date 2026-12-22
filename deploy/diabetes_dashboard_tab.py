# -*- coding: utf-8 -*-
"""
Module: diabetes_dashboard_tab.py
Mục đích: Giao diện Web Tư Vấn Y Tế Lâm Sàng Hiện Đại (Elite Clinical Telehealth UI)
Hệ Thống Trợ Lý Y Tế Đa Tác Tử Bệnh Tiểu Đường (AI Diabetes Health Companion)
Tương tác hội thoại trực tiếp, tư vấn chuẩn mực y khoa ADA 2024 & Bộ Y tế,
kết hợp Deep Learning, Neo4j Aura Cloud GraphRAG, Rule Safety Engine và Reinforcement Learning.
Thiết kế thẩm mỹ cao cấp: giao diện chat thanh lịch, không nói thừa, minh bạch 100% bằng chứng đồ thị.
"""

import os
import sys
import streamlit as st
import pandas as pd
try:
    import certifi
    if not os.environ.get("SSL_CERT_FILE"):
        os.environ["SSL_CERT_FILE"] = certifi.where()
except ImportError:
    pass

from neo4j import GraphDatabase

# Path setup
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(BASE_DIR, 'scripts')
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from diabetes_multi_agent_system import (
    DiabetesMultiAgentCoordinator,
    VIETNAMESE_FOOD_DB,
    build_daily_medication_schedule,
    calculate_ckd_epi_egfr,
    extract_metrics_from_chat,
)

# Neo4j Instances Config (Ưu tiên Instance 08029be7 đang hoạt động - 3,884 Nodes | 17,139 Rels)
NEO4J_INSTANCES = {
    "08029be7 (AuraDB Free - Live KB 3,884 Nodes)": {
        "uri": os.environ.get("NEO4J_URI", "neo4j+s://08029be7.databases.neo4j.io"),
        "auth": (os.environ.get("NEO4J_USERNAME", "08029be7"), os.environ.get("NEO4J_PASSWORD", "9kqx_kso4fhOQjEgjXRXFMMqI6SzfdW6if3_6NPstwE")),
        "db": os.environ.get("NEO4J_DATABASE", "08029be7"),
        "nodes": 3884,
        "rels": 17139
    },
    "c8f9f820 (AuraDB Professional - Standby)": {
        "uri": "neo4j+s://c8f9f820.databases.neo4j.io",
        "auth": ("neo4j", "J4wukyJ-HAXoTvja8x6hpSm9RmgkvX1dz7lFWwyApR0"),
        "db": "neo4j",
        "nodes": 3546,
        "rels": 16275
    }
}

def execute_neo4j_query(inst_key: str, cypher_query: str):
    cfg = NEO4J_INSTANCES[inst_key]
    try:
        driver = GraphDatabase.driver(cfg["uri"], auth=cfg["auth"])
        with driver.session(database=cfg["db"]) as session:
            res = session.run(cypher_query).data()
        driver.close()
        return pd.DataFrame(res), None
    except Exception as e:
        return None, str(e)

def render_glucose_spectrum_bar(val: float):
    """Vẽ thanh phổ đo đường huyết trực quan với kim chỉ thị thời gian thực."""
    clamped_val = min(300.0, max(40.0, val))
    pct = (clamped_val - 40.0) / (300.0 - 40.0) * 100.0

    if val < 54.0:
        status_text = "🚨 HẠ ĐƯỜNG HUYẾT NẶNG ĐỘ 2 (&lt; 54 mg/dL)"
        status_bg, status_fg, border_col = "#FEE2E2", "#991B1B", "#F87171"
    elif val < 70.0:
        status_text = "⚠️ CẢNH BÁO: HẠ ĐƯỜNG HUYẾT (&lt; 70 mg/dL)"
        status_bg, status_fg, border_col = "#FEF3C7", "#92400E", "#FBBF24"
    elif val <= 130.0:
        status_text = "✅ ĐƯỜNG HUYẾT ĐÓI MỤC TIÊU AN TOÀN (80 - 130 mg/dL)"
        status_bg, status_fg, border_col = "#D1FAE5", "#065F46", "#34D399"
    elif val <= 180.0:
        status_text = "⚠️ ĐƯỜNG HUYẾT SAU ĂN / HƠI CAO (130 - 180 mg/dL)"
        status_bg, status_fg, border_col = "#FEF9C3", "#854D0E", "#FACC15"
    elif val < 250.0:
        status_text = "⚠️ VƯỢT NGƯỠNG MỤC TIÊU AN TOÀN (180 - 250 mg/dL)"
        status_bg, status_fg, border_col = "#FFEDD5", "#9A3412", "#FB923C"
    else:
        status_text = "🚨 TĂNG ĐƯỜNG HUYẾT NGUY HIỂM (&gt;= 250 mg/dL)"
        status_bg, status_fg, border_col = "#FEE2E2", "#991B1B", "#EF4444"

    return f"""<div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 12px; padding: 12px 14px; margin: 10px 0 14px 0;"><div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px;"><span style="font-size: 12px; font-weight: 700; color: #475569; text-transform: uppercase; letter-spacing: 0.5px;">Chỉ số Glucose máu</span><div><span style="font-size: 28px; font-weight: 800; color: #0F172A; line-height: 1;">{val:.1f}</span> <span style="font-size: 12px; font-weight: 600; color: #64748B;">mg/dL</span></div></div><div style="position: relative; margin: 14px 4px 8px 4px;"><div style="height: 12px; border-radius: 6px; background: linear-gradient(to right, #EF4444 0%, #EF4444 11.5%, #10B981 11.5%, #10B981 34.6%, #F59E0B 34.6%, #F59E0B 53.8%, #EA580C 53.8%, #EA580C 80.7%, #DC2626 80.7%, #DC2626 100%);"></div><div style="position: absolute; left: calc({pct:.1f}% - 6px); top: -4px; width: 12px; height: 20px; background: #0F172A; border: 2px solid #FFFFFF; border-radius: 3px; box-shadow: 0 2px 6px rgba(0,0,0,0.35);"></div></div><div style="display: flex; justify-content: space-between; font-size: 10px; font-weight: 600; color: #64748B; margin-bottom: 8px;"><span>&lt; 70 Hạ</span><span>80 - 130 Đói chuẩn</span><span>130 - 180 Sau ăn</span><span>&gt; 180 Cao</span></div><div style="background: {status_bg}; color: {status_fg}; border: 1px solid {border_col}; padding: 6px 10px; border-radius: 8px; font-size: 12px; font-weight: 700; text-align: center;">{status_text}</div></div>"""

def render_bmi_indicator(weight_kg: float, height_cm: float):
    """Tính toán và hiển thị thẻ thể trạng BMI trực quan chuẩn WPRO Châu Á."""
    bmi = round(weight_kg / ((height_cm / 100.0) ** 2), 1)
    if bmi < 18.5:
        cat = "Thiếu cân / Gầy"
        c_bg, c_fg, c_bd = "#EFF6FF", "#1E40AF", "#93C5FD"
    elif bmi < 23.0:
        cat = "Bình thường (Chuẩn WPRO Châu Á)"
        c_bg, c_fg, c_bd = "#ECFDF5", "#065F46", "#6EE7B7"
    elif bmi < 25.0:
        cat = "Thừa cân (Tiền béo phì)"
        c_bg, c_fg, c_bd = "#FEF3C7", "#92400E", "#FDE68A"
    else:
        cat = "Béo phì (Tăng đề kháng insulin)"
        c_bg, c_fg, c_bd = "#FEE2E2", "#991B1B", "#FCA5A5"

    html = f"""<div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 10px 14px; margin-top: 6px; margin-bottom: 12px;"><div style="display: flex; justify-content: space-between; align-items: center;"><span style="font-size: 12px; color: #64748B; font-weight: 600;">Chỉ số khối cơ thể (BMI):</span><span style="font-size: 15px; font-weight: 800; color: #0F172A;">{bmi} kg/m²</span></div><div style="margin-top: 6px; background: {c_bg}; color: {c_fg}; border: 1px solid {c_bd}; padding: 4px 8px; border-radius: 6px; font-size: 11.5px; font-weight: 700; text-align: center;">{cat}</div></div>"""
    return html, bmi

def render_kidney_safety_badge(egfr_val: float):
    """Hiển thị thẻ cảnh báo dược lý Metformin dựa trên độ lọc cầu thận eGFR."""
    if egfr_val >= 45.0:
        status_text = f"🟢 eGFR {egfr_val:.0f} mL/phút: Thận tốt (Được dùng Metformin bình thường)"
        bg, fg, bd = "#ECFDF5", "#065F46", "#6EE7B7"
    elif egfr_val >= 30.0:
        status_text = f"🟡 eGFR {egfr_val:.0f} mL/phút: Suy thận 3b (Giảm 50% liều Metformin, max 1000mg)"
        bg, fg, bd = "#FEF3C7", "#92400E", "#FDE68A"
    else:
        status_text = f"⛔ eGFR {egfr_val:.0f} mL/phút: Suy thận nặng (CHỐNG CHỈ ĐỊNH METFORMIN - Toan Lactic)"
        bg, fg, bd = "#FEE2E2", "#991B1B", "#FCA5A5"

    return f"""<div style="margin-top: 6px; margin-bottom: 12px; background: {bg}; color: {fg}; border: 1px solid {bd}; padding: 7px 10px; border-radius: 8px; font-size: 11.5px; font-weight: 700;">{status_text}</div>"""

def render_diabetes_tab(tab_container):
    with tab_container:
        # ==============================================================================
        # TIÊM MÃ CSS THẨM MỸ CAO CẤP (ELITE TELEHEALTH DESIGN SYSTEM)
        # ==============================================================================
        st.markdown("""
        <style>
            /* Nút gợi ý nhanh dạng viên thuốc bo tròn tinh tế */
            .stButton button {
                border-radius: 20px !important;
                border: 1px solid #CBD5E1 !important;
                background: #FFFFFF !important;
                color: #1E293B !important;
                font-size: 0.85rem !important;
                font-weight: 600 !important;
                padding: 6px 14px !important;
                transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
                box-shadow: 0 1px 3px rgba(0,0,0,0.03) !important;
            }
            .stButton button:hover {
                border-color: #0284C7 !important;
                color: #0284C7 !important;
                background: #F0F9FF !important;
                transform: translateY(-1px) !important;
                box-shadow: 0 4px 12px rgba(2, 132, 199, 0.15) !important;
            }

            /* Khung tin nhắn hội thoại người dùng (User Bubble) */
            div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) {
                background: linear-gradient(135deg, #F0FDF4 0%, #DCFCE7 100%) !important;
                border: 1px solid #BBF7D0 !important;
                border-radius: 16px 16px 4px 16px !important;
                box-shadow: 0 2px 8px rgba(0,0,0,0.03) !important;
                padding: 14px 18px !important;
                margin-bottom: 12px !important;
            }

            /* Khung tin nhắn phản hồi Bác sĩ (Doctor Assistant Bubble) */
            div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-assistant"]) {
                background: #FFFFFF !important;
                border: 1px solid #E2E8F0 !important;
                border-left: 5px solid #0D9488 !important;
                border-radius: 4px 16px 16px 16px !important;
                box-shadow: 0 4px 16px rgba(0,0,0,0.04) !important;
                padding: 18px 22px !important;
                margin-bottom: 14px !important;
            }

            div[data-testid="stChatMessage"] p, div[data-testid="stChatMessage"] li {
                color: #1E293B !important;
                font-size: 0.96rem !important;
                line-height: 1.65 !important;
            }

            /* Khối Lời khuyên Bác sĩ (Blockquote) */
            div[data-testid="stChatMessage"] blockquote {
                background: linear-gradient(135deg, #F0FDF4 0%, #ECFDF5 100%) !important;
                border-left: 4px solid #10B981 !important;
                border-radius: 8px !important;
                padding: 12px 16px !important;
                margin: 14px 0 6px 0 !important;
                color: #065F46 !important;
                font-size: 0.94rem !important;
            }
        </style>
        """, unsafe_allow_html=True)

        # ==============================================================================
        # HEADER BANNER TRỢ LÝ SỨC KHỎE BÁC SĨ ẢO
        # ==============================================================================
        st.markdown("""
        <div style="background: linear-gradient(135deg, #091E2A 0%, #0F3A44 35%, #115E59 70%, #047857 100%); padding: 22px 26px; border-radius: 16px; color: white; margin-bottom: 18px; box-shadow: 0 8px 24px rgba(0,0,0,0.18);">
            <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px;">
                <div>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span style="font-size: 26px;">🩺</span>
                        <h2 style="color: #ffffff; margin: 0; font-size: 22px; font-weight: 800; letter-spacing: -0.3px;">BÁC SĨ ẢO — ĐỒNG HÀNH CÙNG BẠN KIỂM SOÁT TIỂU ĐƯỜNG</h2>
                    </div>
                    <p style="margin: 6px 0 0 0; font-size: 13.5px; color: #E2E8F0;">
                        Tư vấn sức khỏe cá nhân hóa • Tiêu chuẩn <b>ADA 2024 & Bộ Y tế</b> • Đồng hành cùng bạn mỗi ngày
                    </p>
                </div>
                <div style="display: flex; flex-direction: column; gap: 6px; background: rgba(255,255,255,0.12); padding: 10px 16px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.2); backdrop-filter: blur(6px);">
                    <span style="font-size: 12.5px; color: #A7F3D0; font-weight: 700;">🩺 Đánh giá chỉ số tức thì</span>
                    <span style="font-size: 12.5px; color: #BAE6FD; font-weight: 700;">🍚 Tư vấn ăn uống cá nhân hóa</span>
                    <span style="font-size: 12.5px; color: #FDE047; font-weight: 700;">🚨 Cảnh báo sớm khi đường huyết bất thường</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Khởi tạo Coordinator & Hồ sơ Gia đình (Bản thân / Bố / Mẹ)
        if 'coordinator' not in st.session_state:
            st.session_state.coordinator = DiabetesMultiAgentCoordinator()

        if 'family_profiles' not in st.session_state:
            def _welcome_msg(label: str):
                return [{
                    "role": "assistant",
                    "content": (
                        f"Xin chào! Đang mở hồ sơ **{label}**.\n\n"
                        "Tôi ở đây để đồng hành và tư vấn trực tiếp về: chế độ ăn uống (kể cả món Việt, so sánh 2 món), "
                        "cách dùng thuốc an toàn, quy đổi `mmol/L`, tính `eGFR` từ Creatinine và lịch nhắc 24h.\n\n"
                        "> 💡 Bạn có thể nhắn tự nhiên kiểu *\"Sáng nay tôi đo đường 9.2 mmol/L, cân 74kg\"* để tự động quy đổi & cập nhật hồ sơ!"
                    ),
                    "debug_info": None,
                }]

            st.session_state.family_profiles = {
                "👤 Bản thân": {
                    "p_glucose": 145.0, "p_hba1c": 6.8, "p_weight": 72.0, "p_height": 165.0,
                    "p_age": 48, "p_med": "Chưa dùng thuốc", "p_egfr": 75.0,
                    "glucose_log": [
                        {"Ngày / Lần đo": "Ngày 1 (Sáng đói)", "Thời điểm": "Trước ăn sáng", "Glucose (mg/dL)": 132.0, "HbA1c (%)": 6.9},
                        {"Ngày / Lần đo": "Ngày 1 (Sau trưa)", "Thời điểm": "Sau ăn 2 giờ", "Glucose (mg/dL)": 176.0, "HbA1c (%)": 6.9},
                        {"Ngày / Lần đo": "Ngày 2 (Sáng đói)", "Thời điểm": "Trước ăn sáng", "Glucose (mg/dL)": 126.0, "HbA1c (%)": 6.8},
                        {"Ngày / Lần đo": "Ngày 2 (Sau tối)", "Thời điểm": "Sau ăn 2 giờ", "Glucose (mg/dL)": 164.0, "HbA1c (%)": 6.8},
                    ],
                    "chat_messages": _welcome_msg("Bản thân"),
                },
                "👴 Bố": {
                    "p_glucose": 168.0, "p_hba1c": 7.6, "p_weight": 66.0, "p_height": 164.0,
                    "p_age": 68, "p_med": "Metformin", "p_egfr": 52.0,
                    "glucose_log": [
                        {"Ngày / Lần đo": "Ngày 1 (Sáng đói)", "Thời điểm": "Trước ăn sáng", "Glucose (mg/dL)": 158.0, "HbA1c (%)": 7.6},
                        {"Ngày / Lần đo": "Ngày 2 (Sau ăn)", "Thời điểm": "Sau ăn 2 giờ", "Glucose (mg/dL)": 194.0, "HbA1c (%)": 7.6},
                    ],
                    "chat_messages": _welcome_msg("Bố (68 tuổi — Metformin)"),
                },
                "👵 Mẹ": {
                    "p_glucose": 124.0, "p_hba1c": 6.2, "p_weight": 58.0, "p_height": 155.0,
                    "p_age": 64, "p_med": "Chưa dùng thuốc", "p_egfr": 80.0,
                    "glucose_log": [
                        {"Ngày / Lần đo": "Ngày 1 (Sáng đói)", "Thời điểm": "Trước ăn sáng", "Glucose (mg/dL)": 118.0, "HbA1c (%)": 6.2},
                        {"Ngày / Lần đo": "Ngày 2 (Sau ăn)", "Thời điểm": "Sau ăn 2 giờ", "Glucose (mg/dL)": 142.0, "HbA1c (%)": 6.2},
                    ],
                    "chat_messages": _welcome_msg("Mẹ (64 tuổi — Tiền ĐTĐ)"),
                },
            }

        if 'active_profile_name' not in st.session_state:
            st.session_state.active_profile_name = "👤 Bản thân"

        def _load_profile_into_state(prof_name: str):
            pdata = st.session_state.family_profiles[prof_name]
            for wk in ("p_glucose", "p_hba1c", "p_weight", "p_height", "p_age", "p_med", "p_egfr"):
                st.session_state[wk] = pdata[wk]
            st.session_state.glucose_log = list(pdata["glucose_log"])
            st.session_state.chat_messages = list(pdata["chat_messages"])

        if "p_glucose" not in st.session_state:
            _load_profile_into_state(st.session_state.active_profile_name)

        # Áp dụng các chỉ số vừa trích xuất tự động (hoặc tính eGFR / đổi mmol/L) trước khi vẽ widget
        pending_updates = st.session_state.pop("_pending_profile_updates", None)
        if pending_updates:
            key_map = {
                "Glucose": "p_glucose",
                "HbA1c": "p_hba1c",
                "weight_kg": "p_weight",
                "height_cm": "p_height",
                "Age": "p_age",
                "medication": "p_med",
                "egfr": "p_egfr",
            }
            for src_k, val in pending_updates.items():
                target_k = key_map.get(src_k)
                if target_k:
                    st.session_state[target_k] = val

        def _on_profile_change():
            prev_name = st.session_state.active_profile_name
            new_name = st.session_state.profile_selector
            if prev_name != new_name:
                st.session_state.family_profiles[prev_name] = {
                    wk: st.session_state[wk]
                    for wk in ("p_glucose", "p_hba1c", "p_weight", "p_height", "p_age", "p_med", "p_egfr")
                }
                st.session_state.family_profiles[prev_name]["glucose_log"] = list(st.session_state.glucose_log)
                st.session_state.family_profiles[prev_name]["chat_messages"] = list(st.session_state.chat_messages)
                st.session_state.active_profile_name = new_name
                _load_profile_into_state(new_name)
                st.session_state.pop("last_rl_feedback", None)

        # Chia bố cục 2 cột: Cột trái (Hồ sơ sức khỏe bệnh nhân) | Cột phải (Khung chat hội thoại thực tế)
        col_profile, col_chat = st.columns([1.15, 2.35], gap="medium")

        # ==============================================================================
        # CỘT 1: HỒ SƠ LÂM SÀNG BỆNH NHÂN (PATIENT EHR CARD + HỒ SƠ GIA ĐÌNH)
        # ==============================================================================
        with col_profile:
            st.markdown("""<div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; padding: 14px 18px; margin-bottom: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.03);"><div style="display: flex; align-items: center; justify-content: space-between;"><span style="font-size: 14px; font-weight: 800; color: #0F172A;">📋 HỒ SƠ SỨC KHỎE GIA ĐÌNH</span></div><div style="font-size: 12px; color: #64748B; margin-top: 4px;">Chuyển nhanh hồ sơ theo dõi từng thành viên hoặc nhập chỉ số bên dưới:</div></div>""", unsafe_allow_html=True)
            st.selectbox(
                "Chọn hồ sơ theo dõi:",
                list(st.session_state.family_profiles.keys()),
                index=list(st.session_state.family_profiles.keys()).index(st.session_state.active_profile_name),
                key="profile_selector",
                on_change=_on_profile_change,
            )

            with st.container():
                p_glucose = st.number_input(
                    "Đường huyết đo được (mg/dL):",
                    min_value=30.0, max_value=450.0, step=1.0, key="p_glucose",
                    help="Đường huyết đói bình thường: 80-130 mg/dL. Tiền ĐTĐ: 100-125. ĐTĐ: >= 126. Hạ đường huyết: < 70."
                )
                st.caption(f"🔄 Tương đương: **`{p_glucose / 18.018:.1f} mmol/L`** *(theo đơn vị máy đo Việt Nam)*")
                with st.expander("🔢 Nhập theo mmol/L để quy đổi sang mg/dL", expanded=False):
                    mm_c1, mm_c2 = st.columns([1.4, 1.0])
                    with mm_c1:
                        in_mmol = st.number_input("Chỉ số (mmol/L):", 1.5, 30.0, round(p_glucose / 18.018, 1), 0.1, key="in_mmol_conv")
                    with mm_c2:
                        st.write("")
                        if st.button("Áp dụng mg/dL", key="btn_apply_mmol", use_container_width=True):
                            st.session_state["_pending_profile_updates"] = {"Glucose": round(in_mmol * 18.018, 1)}
                            st.rerun()

                p_hba1c = st.number_input(
                    "Chỉ số HbA1c (% — nhập 0 nếu chưa xét nghiệm):",
                    min_value=0.0, max_value=18.0, step=0.1, key="p_hba1c",
                    help="Bình thường < 5.7%, Tiền ĐTĐ: 5.7-6.4%, ĐTĐ: >= 6.5%. Nhập 0 nếu chưa có kết quả."
                )

                # Hiển thị thanh phổ đường huyết với kim chỉ thị trực quan
                st.markdown(render_glucose_spectrum_bar(p_glucose), unsafe_allow_html=True)

                # Cảnh báo an toàn y tế cấp cứu khi đường huyết bất thường
                if p_glucose < 70.0:
                    st.error("🚨 **CẢNH BÁO HẠ ĐƯỜNG HUYẾT (< 70 mg/dL):** Hãy uống ngay 15g đường (1/2 lon nước ngọt, 3 viên kẹo hoặc 1 cốc nước đường), nghỉ ngơi và đo lại sau 15 phút. Nếu vẫn mệt lả hoặc lơ mơ, cần liên hệ ngay cơ sở y tế hoặc gọi cấp cứu 115!")
                elif p_glucose >= 250.0:
                    st.warning("⚠️ **CẢNH BÁO ĐƯỜNG HUYẾT CAO (≥ 250 mg/dL):** Chỉ số đang vượt ngưỡng an toàn cao. Hãy uống nhiều nước lọc, dùng thuốc đúng chỉ định và theo dõi sát. Liên hệ nhân viên y tế nếu xuất hiện nôn ói, khó thở hoặc mệt lả.")

                c_w, c_h = st.columns(2)
                with c_w:
                    p_weight = st.number_input("Cân nặng (kg):", 30.0, 160.0, step=0.5, key="p_weight")
                with c_h:
                    p_height = st.number_input("Chiều cao (cm):", 120.0, 210.0, step=0.5, key="p_height")

                bmi_html, bmi_calc = render_bmi_indicator(p_weight, p_height)
                st.markdown(bmi_html, unsafe_allow_html=True)

                p_age = st.slider("Tuổi:", 18, 90, key="p_age")
                p_med = st.selectbox(
                    "Thuốc đang sử dụng:",
                    ["Chưa dùng thuốc", "Metformin", "Empagliflozin (SGLT2i)", "Gliclazide (Sulfonylurea)", "Insulin", "Khác"],
                    key="p_med",
                )

                p_egfr = st.number_input(
                    "Độ lọc cầu thận eGFR (mL/min):",
                    min_value=10.0, max_value=120.0, step=5.0, key="p_egfr",
                    help="eGFR < 30 chống chỉ định dùng Metformin"
                )
                with st.expander("🧮 Chưa có eGFR? Tính từ Creatinine trên phiếu XN", expanded=False):
                    cr_u = st.selectbox("Đơn vị Creatinine:", ["µmol/L (Phổ biến tại VN)", "mg/dL"], key="cr_unit")
                    cr_val = st.number_input(
                        "Chỉ số Creatinine máu:",
                        0.3, 1200.0, 95.0 if "µmol" in cr_u else 1.05, 1.0 if "µmol" in cr_u else 0.05,
                        key="cr_val"
                    )
                    cr_sex = st.radio("Giới tính:", ["Nam", "Nữ"], horizontal=True, key="cr_sex")
                    egfr_calc = calculate_ckd_epi_egfr(cr_val, p_age, cr_sex == "Nam", unit=cr_u)
                    st.caption(f"Kết quả ước tính (CKD-EPI 2021): **`eGFR ≈ {egfr_calc} mL/phút`**")
                    if st.button("Áp dụng eGFR vào hồ sơ", key="btn_apply_egfr", use_container_width=True):
                        st.session_state["_pending_profile_updates"] = {"egfr": max(10.0, min(120.0, egfr_calc))}
                        st.rerun()
                st.markdown(render_kidney_safety_badge(p_egfr), unsafe_allow_html=True)

                p_symptoms = st.multiselect(
                    "Triệu chứng hiện tại:",
                    ["Khát nước nhiều", "Tiểu nhiều lần", "Sụt cân nhanh", "Nhìn mờ", "Vã mồ hôi lạnh", "Run tay chân", "Mệt mỏi", "Buồn nôn/Đau bụng"],
                    default=["Khát nước nhiều", "Tiểu nhiều lần"] if p_glucose > 140 else []
                )

        # ==============================================================================
        # CỘT 2: KHUNG HỘI THOẠI TRỰC TIẾP VỚI BÁC SĨ (REAL-TIME CHAT)
        # ==============================================================================
        with col_chat:
            # Header bác sĩ trực tuyến
            st.markdown("""
            <div style="background: linear-gradient(135deg, #FFFFFF 0%, #F8FAFC 100%); border: 1px solid #E2E8F0; border-radius: 14px; padding: 12px 18px; display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.03);">
                <div style="display: flex; align-items: center; gap: 12px;">
                    <div style="width: 42px; height: 42px; border-radius: 50%; background: linear-gradient(135deg, #0EA5E9, #0D9488); display: flex; align-items: center; justify-content: center; font-size: 22px; box-shadow: 0 3px 8px rgba(13,148,136,0.25);">
                        🩺
                    </div>
                    <div>
                        <div style="font-size: 15px; font-weight: 800; color: #0F172A; letter-spacing: -0.2px;">Bác sĩ Ảo Chuyên khoa Nội tiết & Chuyển hóa</div>
                        <div style="font-size: 12px; color: #64748B; display: flex; align-items: center; gap: 6px;">
                            <span style="color: #10B981; font-weight: 700;">● Đang trực tuyến</span>
                            <span>• Chuẩn ADA 2024 & Bộ Y tế</span>
                            <span>• Hỗ trợ tư vấn 24/7</span>
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Gợi ý câu hỏi nhanh theo 3 nhóm chuyên khoa
            q_col1, q_col2, q_col3 = st.columns(3)
            quick_query = None
            with q_col1:
                st.caption("🥗 **Dinh dưỡng:**")
                if st.button("🥩 Tôi muốn ăn thịt?", key="qp_meat", use_container_width=True):
                    quick_query = "Tôi muốn ăn thịt, người bị tiểu đường có được ăn thịt không và ăn loại nào tốt?"
                if st.button("🍚 Ăn gạo lứt hay khoai?", key="qp_carb", use_container_width=True):
                    quick_query = "Người tiểu đường nên ăn cơm gạo lứt hay khoai lang thì tốt hơn?"
            with q_col2:
                st.caption("💊 **Dùng thuốc:**")
                if st.button("💊 Uống Metformin lúc nào?", key="qp_met_time", use_container_width=True):
                    quick_query = "Thuốc Metformin nên uống vào lúc nào trong ngày và có tác dụng phụ gì?"
                if st.button("⚠️ Suy thận có uống Metformin?", key="qp_met_kidney", use_container_width=True):
                    quick_query = "Bệnh nhân suy thận eGFR 25 có được uống thuốc Metformin không?"
            with q_col3:
                st.caption("🩺 **Chỉ số & Cấp cứu:**")
                if st.button("📊 Đánh giá chỉ số của tôi", key="qp_eval", use_container_width=True):
                    quick_query = "Bác sĩ đánh giá giúp tôi toàn diện tình trạng đường huyết và nguy cơ biến chứng dựa trên các chỉ số hiện tại của tôi."
                if st.button("🚨 Tụt đường huyết < 70", key="qp_hypo", use_container_width=True):
                    quick_query = "Tôi vừa đo đường huyết 55 mg/dL, thấy đói cồn cào và run tay chân, phải làm gì ngay bây giờ?"

            st.markdown("<div style='margin-bottom: 10px;'></div>", unsafe_allow_html=True)

            # Khung hiển thị lịch sử tin nhắn
            chat_box = st.container(height=490)
            with chat_box:
                for msg_idx, msg in enumerate(st.session_state.chat_messages):
                    if msg["role"] == "user":
                        with st.chat_message("user"):
                            st.write(msg["content"])
                    else:
                        with st.chat_message("assistant", avatar="🩺"):
                            st.markdown(msg["content"])

            # Nút phản hồi 👍/👎 cập nhật trực tuyến mạng Safe Dueling Double DQN
            if len(st.session_state.chat_messages) > 1 and st.session_state.chat_messages[-1]["role"] == "assistant":
                fb_c1, fb_c2, fb_c3 = st.columns([1.2, 1.3, 3.0])
                with fb_c1:
                    if st.button("👍 Hữu ích", key="fb_like_btn", use_container_width=True):
                        q_up = st.session_state.coordinator.submit_feedback(1.0)
                        st.session_state.last_rl_feedback = f"✅ Đã ghi nhận phản hồi tích cực (+RL, Q={q_up})"
                with fb_c2:
                    if st.button("👎 Chưa đúng", key="fb_dislike_btn", use_container_width=True):
                        q_up = st.session_state.coordinator.submit_feedback(0.0)
                        st.session_state.last_rl_feedback = f"⚠️ Đã ghi nhận phản hồi điều chỉnh (-RL, Q={q_up})"
                with fb_c3:
                    if st.session_state.get("last_rl_feedback"):
                        st.caption(st.session_state.last_rl_feedback)

            # Hàng công cụ dưới đáy: Ô nhập liệu và nút Làm mới hội thoại
            c_input, c_reset = st.columns([5.5, 1])
            with c_input:
                user_input = st.chat_input("Hôm nay bạn muốn hỏi gì? (ví dụ: Tôi có nên ăn phở không?)")
            with c_reset:
                if st.button("🔄 Làm mới", use_container_width=True, help="Xóa lịch sử chat và bắt đầu phiên tư vấn mới"):
                    st.session_state.chat_messages = [
                        {
                            "role": "assistant",
                            "content": (
                                "Xin chào bạn! Tôi là **Bác sĩ Ảo chuyên khoa Nội tiết & Đái tháo đường**.\n\n"
                                "Tôi ở đây để đồng hành và tư vấn trực tiếp cho bạn về: "
                                "chế độ ăn uống dinh dưỡng, cách dùng thuốc an toàn, kiểm soát đường huyết và phòng ngừa biến chứng lâu dài.\n\n"
                                "> 💡 Bạn có thể bấm chọn nhanh các câu hỏi mẫu bên dưới hoặc **gõ bất kỳ câu hỏi nào** vào khung chat nhé!"
                            ),
                            "debug_info": None
                        }
                    ]
                    st.session_state.pop("last_rl_feedback", None)
                    st.rerun()

            # Dòng an toàn y tế cố định dưới khu vực chat
            st.caption("ℹ️ *Thông tin chỉ mang tính tham khảo, không thay thế chẩn đoán của bác sĩ.*")

            query_to_process = quick_query if quick_query else user_input

            if query_to_process:
                # 1. Thêm tin nhắn người dùng vào lịch sử
                st.session_state.chat_messages.append({"role": "user", "content": query_to_process, "debug_info": None})

                # 1B. Smart Chat Slot Filling: tự bóc chỉ số nếu người dùng gõ tự nhiên vào chat
                auto_extracted = extract_metrics_from_chat(query_to_process, only_self_report=True)
                eff_glucose = auto_extracted.get("Glucose", p_glucose)
                eff_hba1c = auto_extracted.get("HbA1c", p_hba1c)
                eff_weight = auto_extracted.get("weight_kg", p_weight)
                eff_height = auto_extracted.get("height_cm", p_height)
                eff_age = auto_extracted.get("Age", p_age)
                eff_egfr = auto_extracted.get("egfr", p_egfr)
                eff_med = auto_extracted.get("medication", p_med)
                eff_bmi = round(eff_weight / ((eff_height / 100.0) ** 2), 1)

                if auto_extracted:
                    # Chỉ giữ các khóa khớp với widget hồ sơ khi lưu pending update
                    pending_clean = {k: v for k, v in auto_extracted.items() if k != "Glucose_mmol"}
                    if pending_clean:
                        st.session_state["_pending_profile_updates"] = pending_clean

                # 2. Thu thập dữ liệu hồ sơ bệnh nhân
                patient_payload = {
                    'Glucose': eff_glucose,
                    'HbA1c': eff_hba1c,
                    'BMI': eff_bmi,
                    'Age': eff_age,
                    'BloodPressure': 80.0,
                    'SkinThickness': 25.0,
                    'Insulin': 120.0,
                    'DiabetesPedigreeFunction': 0.60,
                    'Pregnancies': 1,
                    'symptoms': p_symptoms,
                    'medication': eff_med if eff_med != "Chưa dùng thuốc" else "",
                    'egfr': eff_egfr,
                    'weight_kg': eff_weight,
                    'height_cm': eff_height
                }

                # 3. Gọi Bác sĩ AI xử lý qua Multi-Agent Coordinator
                consult_res = st.session_state.coordinator.consult(patient_payload, query_to_process)
                final_reply = consult_res["doctor_response"]
                if auto_extracted:
                    summary_tags = ", ".join(f"{k}={v}" for k, v in auto_extracted.items())
                    final_reply = f"📝 *Đã tự động cập nhật hồ sơ từ tin nhắn của bạn:* **`{summary_tags}`**\n\n" + final_reply

                # 4. Lưu câu trả lời vào lịch sử và tải lại giao diện
                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": final_reply,
                    "debug_info": consult_res
                })
                st.rerun()

        # ==============================================================================
        # TIỆN ÍCH CHĂM SÓC HÀNG NGÀY (PRODUCT TOOLS — 100% OFFLINE)
        # ==============================================================================
        st.markdown("<div style='margin-top: 22px;'></div>", unsafe_allow_html=True)
        st.markdown(f"### 🌟 Tiện ích Chăm sóc Hàng ngày — {st.session_state.active_profile_name}")
        tab_log, tab_food, tab_sched, tab_whatif, tab_plan = st.tabs([
            "📈 Sổ tay Đường huyết",
            "🍜 Tra cứu & So sánh Món Việt",
            "⏰ Lịch 24h theo thuốc",
            "🎯 Giả lập Cân nặng & Đường",
            "🗓️ Thực đơn 7 ngày & Phiếu cá nhân",
        ])

        with tab_log:
            l_c1, l_c2, l_c3 = st.columns([2, 1.5, 1.2])
            with l_c1:
                log_slot = st.selectbox("Thời điểm đo:", ["Trước ăn sáng", "Sau ăn 2 giờ", "Trước khi ngủ"], key="log_slot")
            with l_c2:
                st.metric("Chỉ số sắp lưu", f"{p_glucose:.1f} mg/dL", f"HbA1c {p_hba1c:.1f}%")
            with l_c3:
                st.write("")
                if st.button("📌 Lưu lần đo này", use_container_width=True, key="btn_save_log"):
                    st.session_state.glucose_log.append({
                        "Ngày / Lần đo": f"Lần {len(st.session_state.glucose_log) + 1} ({log_slot})",
                        "Thời điểm": log_slot,
                        "Glucose (mg/dL)": round(float(p_glucose), 1),
                        "HbA1c (%)": round(float(p_hba1c), 1),
                    })
                    st.rerun()

            df_log = pd.DataFrame(st.session_state.glucose_log)
            if not df_log.empty:
                avg_glu = df_log["Glucose (mg/dL)"].mean()
                in_target_pct = (df_log["Glucose (mg/dL)"].between(80.0, 180.0).mean()) * 100.0
                est_a1c = (avg_glu + 46.7) / 28.7
                m1, m2, m3 = st.columns(3)
                m1.metric("Đường huyết trung bình", f"{avg_glu:.1f} mg/dL")
                m2.metric("Tỷ lệ trong ngưỡng an toàn", f"{in_target_pct:.0f}%", "80–180 mg/dL")
                m3.metric("Ước lượng HbA1c (eAG)", f"{est_a1c:.1f}%", "Quy đổi ADA")
                st.line_chart(df_log.set_index("Ngày / Lần đo")[["Glucose (mg/dL)"]], height=220)
                with st.expander("📋 Xem bảng chi tiết các lần đo", expanded=False):
                    st.dataframe(df_log, use_container_width=True)
                    if st.button("🗑️ Đặt lại sổ tay mặc định", key="btn_reset_log"):
                        st.session_state.pop("glucose_log", None)
                        st.rerun()

        with tab_food:
            food_options = {info["name"]: info for info in VIETNAMESE_FOOD_DB.values()}
            food_names = list(food_options.keys())
            chosen_dish = st.selectbox("Chọn nhanh món ăn Việt Nam bạn sắp dùng:", food_names, key="food_pick")
            f_info = food_options[chosen_dish]
            fc1, fc2, fc3, fc4 = st.columns(4)
            fc1.metric("Chỉ số GI", f"{f_info['gi']}")
            fc2.metric("Năng lượng", f"{f_info['kcal']} kcal")
            fc3.metric("Tinh bột (Carb)", f"{f_info['carb_g']} g")
            fc4.metric("Đi bộ bù trừ", f"{f_info['walk_mins']} phút")
            st.info(f"**Đánh giá:** {f_info['light']}\n\n**Mẹo ăn tại quán:** {f_info['tips']}")

            with st.expander("⚖️ So sánh trực diện 2 món ăn Việt (A vs B)", expanded=True):
                cmp1, cmp2 = st.columns(2)
                with cmp1:
                    dish_a_name = st.selectbox("Món A:", food_names, index=0, key="cmp_dish_a")
                with cmp2:
                    dish_b_name = st.selectbox("Món B:", food_names, index=min(3, len(food_names) - 1), key="cmp_dish_b")
                fa, fb = food_options[dish_a_name], food_options[dish_b_name]
                df_cmp = pd.DataFrame([
                    {"Món ăn": fa["name"], "GI": fa["gi"], "Calo (kcal)": fa["kcal"], "Carb (g)": fa["carb_g"], "Đi bộ bù (phút)": fa["walk_mins"], "Đánh giá": fa["light"]},
                    {"Món ăn": fb["name"], "GI": fb["gi"], "Calo (kcal)": fb["kcal"], "Carb (g)": fb["carb_g"], "Đi bộ bù (phút)": fb["walk_mins"], "Đánh giá": fb["light"]},
                ])
                st.dataframe(df_cmp, use_container_width=True, hide_index=True)
                winner = fa if (fa["gi"], fa["carb_g"]) <= (fb["gi"], fb["carb_g"]) else fb
                st.success(f"🏆 **Lựa chọn dịu nhẹ hơn cho đường huyết:** **{winner['name']}** (GI ≈ {winner['gi']}, {winner['carb_g']}g Carb). {winner['tips']}")

        with tab_sched:
            st.markdown(f"**⏰ Thời gian biểu dùng thuốc & sinh hoạt 24 giờ cho phác đồ:** `{p_med}`")
            sched_rows = build_daily_medication_schedule(p_med, p_glucose)
            st.dataframe(pd.DataFrame(sched_rows), use_container_width=True, hide_index=True)
            st.caption("💡 Đổi mục **Thuốc đang sử dụng** ở cột bên trái để lịch nhắc 24h tự cập nhật theo đúng thuốc của bạn.")

        with tab_whatif:
            st.caption("Kéo thử mục tiêu cân nặng và đường huyết để xem mức độ rủi ro sức khỏe cải thiện ra sao:")
            wc1, wc2 = st.columns(2)
            with wc1:
                sim_weight = st.slider("Cân nặng mục tiêu (kg):", 40.0, 140.0, max(40.0, round(p_weight - 4.0, 1)), 0.5, key="sim_w")
            with wc2:
                sim_glucose = st.slider("Đường huyết mục tiêu (mg/dL):", 70.0, 300.0, min(p_glucose, 118.0), 1.0, key="sim_g")
            sim_bmi = round(sim_weight / ((p_height / 100.0) ** 2), 1)
            base_diag = st.session_state.coordinator.diagnostic_agent.run({
                'Glucose': p_glucose, 'HbA1c': p_hba1c, 'BMI': bmi_calc, 'Age': p_age,
                'BloodPressure': 80.0, 'symptoms': p_symptoms, 'medication': p_med if p_med != "Chưa dùng thuốc" else "",
            })
            sim_diag = st.session_state.coordinator.diagnostic_agent.run({
                'Glucose': sim_glucose, 'HbA1c': min(p_hba1c, 6.4) if p_hba1c > 0 else 6.2, 'BMI': sim_bmi, 'Age': p_age,
                'BloodPressure': 80.0, 'symptoms': [], 'medication': p_med if p_med != "Chưa dùng thuốc" else "",
            })
            delta_comp = sim_diag["complication_risk_score"] - base_diag["complication_risk_score"]
            sc1, sc2, sc3 = st.columns(3)
            sc1.metric("BMI mới dự kiến", f"{sim_bmi} kg/m²", f"{sim_bmi - bmi_calc:+.1f}")
            sc2.metric("Điểm rủi ro biến chứng", f"{sim_diag['complication_risk_score']:.1f}/100", f"{delta_comp:+.1f} điểm", delta_color="inverse")
            weeks_est = max(1, int(abs(p_weight - sim_weight) / 0.5))
            sc3.metric("Thời gian gợi ý an toàn", f"~{weeks_est} tuần", "Giảm ~0.5 kg/tuần")

        with tab_plan:
            nut_now = st.session_state.coordinator.nutrition_agent.run(weight_kg=p_weight, height_cm=p_height, age=p_age)
            st.markdown(f"**🎯 Mục tiêu năng lượng cá nhân:** `{nut_now['target_daily_calories']:.0f} kcal/ngày` (BMI hiện tại: **{nut_now['bmi']}** — *{nut_now['bmi_category']}*)")
            weekly_menu = [
                ["Thứ 2", "Cháo yến mạch ức gà + 1 trứng (GI 45)", "Cơm gạo lứt + cá hồi áp chảo + cải xanh (GI 50)", "Khoai lang luộc + đậu hũ hấp + canh rau"],
                ["Thứ 3", "Bún gạo lứt thịt bằm nhiều giá (GI 48)", "Cơm gạo lứt + ức gà luộc + bông cải (GI 50)", "Canh bí đỏ thịt nạc + salad dầu oliu"],
                ["Thứ 4", "2 lát bánh mì đen + trứng ốp la + dưa leo", "Miến dong gà xé + rau cải (GI 48)", "Cá thu kho nhạt + 1/2 bát cơm lứt + su su"],
                ["Thứ 5", "Khoai lang luộc + 1 hộp sữa chua không đường", "Cơm gạo lứt + thịt bò xào đậu que (GI 50)", "Đậu phụ sốt cà chua + rau muống luộc"],
                ["Thứ 6", "Cháo yến mạch nấm đông cô + tôm (GI 45)", "Bún chả ít bún + nhiều xà lách (chấm nhẹ)", "Ức gà nướng nồi chiên + bí xanh luộc"],
                ["Thứ 7", "Phở gà (1/2 bánh phở) + giá trần (GI 58)", "Cơm gạo lứt + cá diêu hồng hấp gừng (GI 50)", "Canh chua cá lóc nhiều dọc mùng/giá"],
                ["Chủ nhật", "Hủ tiếu tôm thịt (2/3 bánh) + rau sống", "Cơm gạo lứt + thịt lợn thăn luộc + rau cải", "1 củ khoai lang nhỏ + sữa hạt không đường"],
            ]
            st.dataframe(pd.DataFrame(weekly_menu, columns=["Ngày", "Bữa Sáng", "Bữa Trưa", "Bữa Tối"]), use_container_width=True, hide_index=True)

            st.markdown("**✅ Checklist thói quen hôm nay:**")
            hc1, hc2, hc3, hc4 = st.columns(4)
            hc1.checkbox("💊 Uống thuốc đúng giờ", key="hb_med")
            hc2.checkbox("💧 Uống đủ 2L nước", key="hb_water")
            hc3.checkbox("🚶 Đi bộ 30p sau ăn", key="hb_walk")
            hc4.checkbox("🦶 Kiểm tra bàn chân", key="hb_foot")

            sched_for_export = build_daily_medication_schedule(p_med, p_glucose)
            export_txt = (
                f"PHIEU THEO DOI & CHAM SOC SUC KHOE TIEU DUONG ({st.session_state.active_profile_name})\n"
                f"==============================================\n"
                f"- Duong huyet: {p_glucose:.1f} mg/dL ({p_glucose / 18.018:.1f} mmol/L) | HbA1c: {p_hba1c:.1f}%\n"
                f"- Can nang: {p_weight:.1f} kg | Chieu cao: {p_height:.1f} cm | BMI: {bmi_calc}\n"
                f"- Tuoi: {p_age} | eGFR: {p_egfr:.0f} mL/phut | Thuoc: {p_med}\n"
                f"- Muc tieu nang luong: {nut_now['target_daily_calories']:.0f} kcal/ngay\n"
                f"- Bai tap khuyen nghi: {nut_now['exercise_recommendation']}\n\n"
                f"LICH NHAC 24H THEO THUOC ({p_med}):\n"
                + "\n".join(f"- {s['Khung giờ']} | {s['Hoạt động']} ({s['Lưu ý']})" for s in sched_for_export)
                + "\n\nTHUC DON MAU 7 NGAY (GI THAP):\n"
                + "\n".join(f"- {row[0]}: Sang [{row[1]}] | Trua [{row[2]}] | Toi [{row[3]}]" for row in weekly_menu)
            )
            st.download_button(
                "📥 Tải Phiếu Chăm Sóc & Thực Đơn 7 Ngày (.txt)",
                data=export_txt.encode("utf-8"),
                file_name="phieu_cham_soc_tieu_duong.txt",
                mime="text/plain",
                use_container_width=True,
            )

        # ==============================================================================
        # CÔNG NGHỆ ĐẰNG SAU (DÀNH CHO NHÀ PHÁT TRIỂN & ĐÁNH GIÁ KỸ THUẬT)
        # ==============================================================================
        st.markdown("<div style='margin-top: 24px;'></div>", unsafe_allow_html=True)
        with st.expander("⚙️ Công nghệ đằng sau", expanded=False):
            t_kg, t_arch = st.tabs(["🌐 Đồ thị Tri thức Neo4j Aura Cloud", "🏛️ Kiến trúc Hệ thống & Benchmark"])

            with t_kg:
                st.markdown("""
                Đồ thị tri thức lâm sàng hợp nhất từ **7 tập dữ liệu CSV y khoa (>711k hồ sơ gốc)** và **5 tài liệu PDF chính thống từ CDC Hoa Kỳ (84 trang)**,
                đóng gói Cypher tại `C:\\db_diabet\\db_diabet.cypher` và đồng bộ trực tiếp lên **Neo4j Aura Cloud (`08029be7`)**.
                """)

                # Thẻ thống kê instance
                k_col1, k_col2, k_col3 = st.columns(3)
                with k_col1:
                    st.success("🟢 **Live Instance: 08029be7 (AuraDB Free)**\n\n• **3,884 Nodes** | **17,139 Edges**\n\n• Giao thức: `neo4j+s://` (Đang kết nối Hybrid RAG)")
                with k_col2:
                    st.warning("🟡 **Standby: c8f9f820 (Professional)**\n\n• **3,546 Nodes** | **16,275 Edges** (Bản v1)\n\n• Dự phòng")
                with k_col3:
                    st.info("📊 **Nguồn Dữ liệu Mở rộng V2**\n\n• **7 bộ CSV** (Pima, 100k EHR, CDC BRFSS, Iraqi HbA1c, Symptoms, US130)\n\n• **5 PDF CDC** (`DocumentChunk`)\n\n• **Hybrid RAG Corpus**: 233 docs")

                st.markdown("##### 🚀 Truy vấn Dữ liệu Thực tế Trực tiếp qua Cypher:")
                q_mode = st.selectbox(
                    "Chọn kịch bản truy vấn lâm sàng từ Neo4j Aura:",
                    [
                        "💊 Nhóm 1: Bệnh nhân điều trị bằng thuốc Metformin & Bệnh lý kèm theo",
                        "💉 Nhóm 2: Bệnh nhân điều trị bằng Insulin & Thời gian nằm viện điều trị",
                        "🫀 Nhóm 3: Bệnh nhân Đái tháo đường kèm Biến chứng Tim mạch (CAD) hoặc Suy tim",
                        "🏥 Nhóm 4: Thống kê Top Chuyên khoa Y tế tiếp nhận điều trị nhiều nhất",
                        "🔬 Nhóm 5: Bệnh nhân có Kết quả Xét nghiệm HbA1c cao bất thường (>8%)",
                        "✏️ Nhập câu lệnh Cypher tùy chỉnh (Custom Cypher Query)"
                    ]
                )

                cypher_map = {
                    "💊 Nhóm 1: Bệnh nhân điều trị bằng thuốc Metformin & Bệnh lý kèm theo": """
MATCH (p:Patient)-[r:MAC_BENH]->(d:Diagnosis)
MATCH (p)-[:DUNG_THUOC]->(m:Medication {id: 'Metformin'})
RETURN p.name AS Bệnh_Nhân, p.age AS Tuổi, p.gender AS Giới_Tính, 
       p.time_in_hospital AS Số_Ngày_Nằm_Viện, d.name AS Chẩn_Đoán_ICD9, m.name AS Thuốc_Điều_Trị
LIMIT 15
""",
                    "💉 Nhóm 2: Bệnh nhân điều trị bằng Insulin & Thời gian nằm viện điều trị": """
MATCH (p:Patient)-[r:MAC_BENH]->(d:Diagnosis)
MATCH (p)-[dm:DUNG_THUOC]->(m:Medication {id: 'Insulin'})
RETURN p.name AS Bệnh_Nhân, p.age AS Tuổi, p.gender AS Giới_Tính,
       p.time_in_hospital AS Số_Ngày_Nằm_Viện, dm.dosage_status AS Tình_Trạng_Liều, d.name AS Chẩn_Đoán
LIMIT 15
""",
                    "🫀 Nhóm 3: Bệnh nhân Đái tháo đường kèm Biến chứng Tim mạch (CAD) hoặc Suy tim": """
MATCH (p:Patient)-[:MAC_BENH]->(d1:Diagnosis)
MATCH (p)-[:MAC_BENH]->(d2:Diagnosis)
WHERE (d1.name CONTAINS '414' OR d1.name CONTAINS '428') AND d2.name CONTAINS '250'
RETURN p.name AS Bệnh_Nhân, p.age AS Tuổi, d1.name AS Biến_Chứng_Tim_Mạch, d2.name AS Đái_Tháo_Đường, p.time_in_hospital AS Ngày_Nằm_Viện
LIMIT 15
""",
                    "🏥 Nhóm 4: Thống kê Top Chuyên khoa Y tế tiếp nhận điều trị nhiều nhất": """
MATCH (p:Patient)-[:DIEU_TRI_TAI]->(s:MedicalSpecialty)
RETURN s.name AS Chuyên_Khoa_Y_Tế, count(p) AS Số_Lượng_Bệnh_Nhân
ORDER BY Số_Lượng_Bệnh_Nhân DESC
LIMIT 10
""",
                    "🔬 Nhóm 5: Bệnh nhân có Kết quả Xét nghiệm HbA1c cao bất thường (>8%)": """
MATCH (p:Patient)-[:CO_KET_QUA_XN]->(l:LabResult)
MATCH (p)-[:DUNG_THUOC]->(m:Medication)
RETURN p.name AS Bệnh_Nhân, p.age AS Tuổi, l.name AS Xét_Nghiệm, m.name AS Thuốc_Đang_Dùng, p.num_medications AS Tổng_Số_Thuốc
LIMIT 15
"""
                }

                default_cypher = cypher_map.get(q_mode, "MATCH (n) RETURN labels(n) AS Label, count(n) AS SoLuong ORDER BY SoLuong DESC")
                user_cypher = st.text_area("Câu lệnh Cypher sẽ được gửi tới Neo4j Aura:", value=default_cypher.strip(), height=120)

                c_target, c_run = st.columns([2, 1])
                with c_target:
                    target_inst = st.selectbox("Chọn Instance Neo4j Aura để truy vấn:", list(NEO4J_INSTANCES.keys()))
                with c_run:
                    st.write("")
                    st.write("")
                    btn_run_cypher = st.button("🚀 Thực Thi Truy Vấn Trực Tiếp", use_container_width=True)

                if btn_run_cypher or ('df_graph_cache' not in st.session_state and q_mode):
                    with st.spinner(f"Đang kết nối qua giao thức Bolt tới {target_inst}..."):
                        df_res, err = execute_neo4j_query(target_inst, user_cypher)
                        if err:
                            st.error(f"Lỗi khi thực thi Cypher: {err}")
                        elif df_res is not None and not df_res.empty:
                            st.session_state.df_graph_cache = df_res
                            st.success(f"✅ Đã truy vấn thành công {len(df_res)} bản ghi thực tế từ Neo4j Aura Cloud!")
                        else:
                            st.info("Truy vấn thành công nhưng không có bản ghi nào khớp điều kiện.")

                if 'df_graph_cache' in st.session_state and st.session_state.df_graph_cache is not None:
                    st.dataframe(st.session_state.df_graph_cache, use_container_width=True)

                st.caption("""
                💡 **Hướng dẫn kiểm tra trên Console Neo4j Aura (`console.neo4j.io`):**  
                1. Mở trang web Neo4j Aura, bấm phím **F5 (Reload)** để cập nhật số đếm nút.  
                2. Bấm nút **"Open"** ở góc phải -> chọn **"Query"** (hoặc Workspace).  
                3. Dán câu lệnh Cypher: `MATCH (p:Patient)-[r:MAC_BENH]->(d:Diagnosis) RETURN p, r, d LIMIT 30;` -> Bấm nút Play (▶) để chiêm ngưỡng mạng lưới chùm sáng đồ thị 3D!
                """)

            with t_arch:
                arch_img_path = os.path.join(BASE_DIR, 'figures', 'arch_du_an_minh_hoa.png')
                if not os.path.exists(arch_img_path):
                    arch_img_path = os.path.join(BASE_DIR, 'figures', 'diabetes_multi_agent_architecture.png')
                if os.path.exists(arch_img_path):
                    st.image(arch_img_path, caption="Sơ đồ Kiến trúc Hệ Thống Đa Tác Tử Thông Minh cho Bệnh Đái Tháo Đường (Phiên bản V2)", use_container_width=True)
                st.markdown("""
                * **Khối 1: DB Đa nguồn** (5 Cohort lâm sàng hợp nhất **62.288 hồ sơ** cho MoE V2 + 7 CSV & 5 PDF CDC cho Kho tri thức).
                * **Khối 2: Deep Learning V2** (**Multimodal FT-Transformer + Noisy Top-2 Sparse MoE** — 264.218 params, 4 Experts: **Accuracy 92,49%**, **ROC-AUC 0,9305** trên 12.458 ca test; Fallback V1: DeepDiabetesMLP 85,06% Acc / 91,33% AUC).
                * **Khối 3 & 4: KB & Hybrid GraphRAG** (Neo4j Aura Cloud `08029be7` với **3.884 Nodes / 17.139 Edges** + Okapi BM25 / Dense Cosine RRF trên `diabetes_corpus_v2.json` 233 chunks + Fallback `diabetes_triplets.json`: **Recall 0,7508**, **Faithfulness 0,9375**).
                * **Khối 5: Rule Engine & Safe Deep RL** (7 luật cấp cứu/chống chỉ định + **2 mạng Safe Dueling Double DQN + Clinical Action Masking**: **0,0% vi phạm an toàn**, cập nhật trực tuyến 👍/👎).
                * **Khối 6: Tools & Multi-Agent (6 Agents)** (`TriageSafetyAgent`, `DiagnosticAgent`, `ClinicalKnowledgeAgent`, `LifestyleNutritionAgent`, `DiabetesRLAgent`, `DiabetesMultiAgentCoordinator`).
                """)

                import json
                moe_bench_path = os.path.join(BASE_DIR, 'benchmark_results_moe_transformer.json')
                if os.path.exists(moe_bench_path):
                    with open(moe_bench_path, 'r', encoding='utf-8') as f:
                        moe_b = json.load(f)
                    st.markdown("**📊 Benchmark Multimodal FT-Transformer + Sparse MoE V2 (từng Cohort):**")
                    rows_moe = {"Tổng hợp 5 Cohort (12.458 ca)": moe_b["overall_test_metrics"]}
                    rows_moe.update(moe_b["per_cohort_test_metrics"])
                    df_moe = pd.DataFrame(rows_moe).T[['Accuracy', 'Precision', 'Recall', 'F1', 'ROC_AUC']] * 100
                    st.dataframe(df_moe.style.format("{:.2f}%").highlight_max(axis=0, color='#D1FAE5'), use_container_width=True)

                bench_path = os.path.join(BASE_DIR, 'benchmark_results_diabetes.json')
                if os.path.exists(bench_path):
                    with open(bench_path, 'r', encoding='utf-8') as f:
                        b_data = json.load(f)
                    st.markdown("**📉 Đối chứng Baseline V1 (trên tập Pima Indians):**")
                    df_b = pd.DataFrame(b_data).T[['Accuracy', 'Precision', 'Recall', 'F1_Score', 'ROC_AUC']] * 100
                    st.dataframe(df_b.style.format("{:.2f}%").highlight_max(axis=0, color='#E0F2FE'), use_container_width=True)
