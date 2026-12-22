# -*- coding: utf-8 -*-
"""
Master Document Builder: 51 Questions for Oral Examination (PTIT)
Generates a verified, up-to-date DOCX with Theory, Formulas, Real Code Mapping & Live Demo Guide.
"""

import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from styles import (
    add_header_banner,
    add_section_header,
    add_question_block,
    set_cell_shading,
    set_cell_margins,
    set_cell_border_light,
    COLOR_PRIMARY,
    COLOR_TEXT_MAIN,
)
from part1_ml_dl import QUESTIONS_PART1
from part2_cnn_rnn import QUESTIONS_PART2
from part3_kg_rag import QUESTIONS_PART3
from part4_agents_rl import QUESTIONS_PART4
from part5_practical_project import QUESTIONS_PART5


def add_quick_lookup_table(doc, all_questions):
    """Bảng tra cứu nhanh 51 câu hỏi và tệp mã nguồn thực tế khi mở laptop tại bàn thi."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run("🗂️ BẢNG TRA CỨU NHANH 51 CÂU HỎI & VỊ TRÍ CODE TRÊN MÁY")
    r.font.name = "Segoe UI"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = COLOR_PRIMARY

    tbl = doc.add_table(rows=1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    widths = [Inches(0.65), Inches(3.25), Inches(2.6)]
    headers = ["Câu", "Chủ đề trọng tâm", "Tệp mã nguồn mở nhanh"]
    hdr_cells = tbl.rows[0].cells
    for i, htxt in enumerate(headers):
        hdr_cells[i].width = widths[i]
        set_cell_shading(hdr_cells[i], "0F2C59")
        set_cell_margins(hdr_cells[i], top=70, bottom=70, left=90, right=90)
        hp = hdr_cells[i].paragraphs[0]
        hr = hp.add_run(htxt)
        hr.font.name = "Segoe UI"
        hr.font.size = Pt(9.5)
        hr.font.bold = True
        hr.font.color.rgb = RGBColor(255, 255, 255)

    for idx, q in enumerate(all_questions):
        row_cells = tbl.add_row().cells
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        q_short = q["question_vi"].split("?")[0].strip()
        if len(q_short) > 78:
            q_short = q_short[:75] + "..."
        fp_short = q["code"]["file_path"]
        vals = [f"Q{q['id']}", q_short, fp_short]
        for i, val in enumerate(vals):
            row_cells[i].width = widths[i]
            set_cell_shading(row_cells[i], bg)
            set_cell_border_light(row_cells[i], "E2E8F0", "4")
            set_cell_margins(row_cells[i], top=45, bottom=45, left=80, right=80)
            rp = row_cells[i].paragraphs[0]
            rp.paragraph_format.space_after = Pt(0)
            rr = rp.add_run(val)
            rr.font.name = "Consolas" if i == 2 else "Segoe UI"
            rr.font.size = Pt(8.5)
            rr.font.bold = (i == 0)
            rr.font.color.rgb = COLOR_PRIMARY if i == 0 else COLOR_TEXT_MAIN


def build_document():
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    add_header_banner(
        doc,
        title="HỆ THỐNG CÂU HỎI & VỊ TRÍ CODE BẢO VỆ VẤN ĐÁP\nMÔN: PHÁT TRIỂN HỆ THỐNG THÔNG MINH",
        subtitle="Ngân hàng 51 câu hỏi thi Vấn đáp (examination_50_questions_v2.pdf) • Chuẩn xác 100% theo Mã nguồn & Thực nghiệm V2",
    )

    p_intro = doc.add_paragraph()
    p_intro.paragraph_format.space_before = Pt(6)
    p_intro.paragraph_format.space_after = Pt(12)
    r_intro = p_intro.add_run(
        "Tài liệu này bám sát trọn vẹn 51 câu hỏi (Question 1 – Question 51) trong đề cương thi vấn đáp PTIT 2026–2027 "
        "và tuân thủ nghiêm ngặt quy tắc bảo vệ vấn đáp: mọi kiến trúc, tên hàm, tên lớp, truy vấn Cypher và con số thực nghiệm "
        "đều được đối chiếu trực tiếp từ mã nguồn đang chạy trên máy.\n"
        "  • 📖 1. TRẢ LỜI LÝ THUYẾT: Định nghĩa chuẩn học thuật, công thức toán học, ví dụ thực tế và gợi ý trả lời nhanh 30s.\n"
        "  • 💻 2. VỊ TRÍ CODE DỰ ÁN & DEMO: Đường dẫn tệp thật trong baitaptieuluan/, tên lớp/hàm thật, trích đoạn code thật và thao tác demo trực tiếp trên Web App cổng 8000 / Streamlit cổng 8501."
    )
    r_intro.font.name = "Segoe UI"
    r_intro.font.size = Pt(9.5)
    r_intro.font.color.rgb = RGBColor(71, 85, 105)

    all_qs = QUESTIONS_PART1 + QUESTIONS_PART2 + QUESTIONS_PART3 + QUESTIONS_PART4 + QUESTIONS_PART5
    add_quick_lookup_table(doc, all_qs)

    add_section_header(
        doc,
        "CHƯƠNG 1. MACHINE LEARNING & DEEP LEARNING (CÂU 1 - 10)",
        "Nguyên lý cơ bản, công thức toán học, giải thuật tối ưu, huấn luyện Anti-Leakage và triển khai API/Web.",
    )
    for q in QUESTIONS_PART1:
        add_question_block(doc, q["id"], q["question_en"], q["question_vi"], q["theory"], q["code"])

    add_section_header(
        doc,
        "CHƯƠNG 2. CNN, RNN & LSTM (CÂU 11 - 18)",
        "Kiến trúc tích chập 2D (ScratchCNNMini, Keras/PyTorch CNN), mạng hồi quy chuỗi (ScratchRNNText, LSTM) và dự báo chuỗi thời gian.",
    )
    for q in QUESTIONS_PART2:
        add_question_block(doc, q["id"], q["question_en"], q["question_vi"], q["theory"], q["code"])

    add_section_header(
        doc,
        "CHƯƠNG 3. KNOWLEDGE GRAPHS, NEO4J & RAG (CÂU 19 - 28)",
        "Đồ thị tri thức Neo4j Aura (310 nodes, 833 rels), Cypher Traversal và Hybrid GraphRAG (Okapi BM25 + Dense Cosine + RRF).",
    )
    for q in QUESTIONS_PART3:
        add_question_block(doc, q["id"], q["question_en"], q["question_vi"], q["theory"], q["code"])

    add_section_header(
        doc,
        "CHƯƠNG 4. INTELLIGENT AGENTS & MULTI-AGENT SYSTEMS (CÂU 29 - 38)",
        "Hệ 8 tác tử phối hợp Blackboard, Safe Dueling Double DQN (17D/8D), Clinical Action Masking và xử lý xung đột an toàn.",
    )
    for q in QUESTIONS_PART4:
        add_question_block(doc, q["id"], q["question_en"], q["question_vi"], q["theory"], q["code"])

    add_section_header(
        doc,
        "CHƯƠNG 5. ỨNG DỤNG THỰC TẾ & HỆ ĐA TÁC TỬ TIỂU ĐƯỜNG (CÂU 39 - 51)",
        "Đối sánh Diabetes vs Stock vs House, MoE Transformer V2, Safe Deep RL, Hệ 8 Tác tử, Web App FastAPI (8000) + Giọng nói Tiếng Việt & Streamlit (8501).",
    )
    for q in QUESTIONS_PART5:
        add_question_block(doc, q["id"], q["question_en"], q["question_vi"], q["theory"], q["code"])

    output_dir_1 = r"D:\PHAT-TRIEN-HE-THONG-THONG-MINH"
    output_dir_2 = r"D:\PHAT-TRIEN-HE-THONG-THONG-MINH\baitaptieuluan"

    docx_path_1 = os.path.join(output_dir_1, "ON_THI_VAN_DAP_50_CAU_HOI_PTHTTT.docx")
    docx_path_2 = os.path.join(output_dir_2, "ON_THI_VAN_DAP_50_CAU_HOI_PTHTTT.docx")

    doc.save(docx_path_1)
    doc.save(docx_path_2)
    print("SAVED_DOCX:", docx_path_1, os.path.getsize(docx_path_1))
    print("SAVED_DOCX_MIRROR:", docx_path_2, os.path.getsize(docx_path_2))


if __name__ == "__main__":
    build_document()
