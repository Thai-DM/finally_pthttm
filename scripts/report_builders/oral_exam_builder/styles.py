# -*- coding: utf-8 -*-
"""
Styles and Document Formatting Helpers for Oral Exam Builder
Flows Question and Theoretical Answer together continuously without breaking tables.
"""

import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

# Color palette
COLOR_PRIMARY = RGBColor(15, 44, 89)        # Navy Deep #0F2C59
COLOR_SECONDARY = RGBColor(2, 132, 199)     # Sky Blue #0284C7
COLOR_TEXT_MAIN = RGBColor(30, 41, 59)      # Slate 800 #1E293B
COLOR_TEXT_MUTED = RGBColor(100, 116, 139)  # Slate 500 #64748B
COLOR_SUCCESS = RGBColor(6, 95, 70)         # Green 800 #065F46
COLOR_AMBER = RGBColor(180, 83, 9)          # Amber 700 #B45309
COLOR_CODE_BG = "F8FAFC"


import re as _re

def add_formatted_runs(p, text, font_size=10, color=COLOR_TEXT_MAIN, italic=False, bold=False):
    """Parse **bold**, *italic*, and `code` markers cleanly into native Word runs."""
    tokens = _re.split(r'(\*{2}[^*]+\*{2}|\*[^*\n]+\*|`[^`]+`)', str(text))
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            r = p.add_run(tok[2:-2].replace("`", ""))
            r.font.name = "Segoe UI"
            r.font.size = Pt(font_size)
            r.font.bold = True
            r.font.italic = italic
            r.font.color.rgb = color
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            r = p.add_run(tok[1:-1].replace("`", ""))
            r.font.name = "Segoe UI"
            r.font.size = Pt(font_size)
            r.font.bold = bold
            r.font.italic = True
            r.font.color.rgb = color
        elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
            r = p.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(max(8.5, font_size - 0.5))
            r.font.bold = True
            r.font.italic = italic
            r.font.color.rgb = COLOR_PRIMARY
        else:
            r = p.add_run(tok)
            r.font.name = "Segoe UI"
            r.font.size = Pt(font_size)
            r.font.bold = bold
            r.font.italic = italic
            r.font.color.rgb = color

def set_cell_shading(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_border_light(cell, color_hex="CBD5E1", sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>\n'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="0284C7"/>\n'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>\n'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>\n'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)

def add_header_banner(doc, title, subtitle):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    run_inst = p.add_run("HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG (PTIT)\nKHOA CÔNG NGHỆ THÔNG TIN\n")
    run_inst.font.name = "Segoe UI"
    run_inst.font.size = Pt(11)
    run_inst.font.bold = True
    run_inst.font.color.rgb = COLOR_TEXT_MUTED

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(6)
    run_title = p2.add_run(title)
    run_title.font.name = "Segoe UI"
    run_title.font.size = Pt(18)
    run_title.font.bold = True
    run_title.font.color.rgb = COLOR_PRIMARY

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_after = Pt(20)
    run_sub = p3.add_run(subtitle)
    run_sub.font.name = "Segoe UI"
    run_sub.font.size = Pt(11)
    run_sub.font.italic = True
    run_sub.font.color.rgb = COLOR_SECONDARY

def add_section_header(doc, section_title, focus_text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(28)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(section_title)
    run.font.name = "Segoe UI"
    run.font.size = Pt(15)
    run.font.bold = True
    run.font.color.rgb = COLOR_PRIMARY

    if focus_text:
        pf = doc.add_paragraph()
        pf.paragraph_format.space_after = Pt(14)
        pf.paragraph_format.keep_with_next = True
        run_f = pf.add_run(f"📌 Trọng tâm ôn tập: {focus_text}")
        run_f.font.name = "Segoe UI"
        run_f.font.size = Pt(10)
        run_f.font.italic = True
        run_f.font.color.rgb = COLOR_TEXT_MUTED

def add_question_block(doc, q_id, q_en, q_vi, theory_dict, code_dict):
    """
    Renders Question and Theoretical Answer seamlessly together in continuous flow,
    followed by Code Location & Live Demo Guide.
    """
    # 1. Question Title (Heading 2)
    pq = doc.add_paragraph()
    pq.paragraph_format.space_before = Pt(18)
    pq.paragraph_format.space_after = Pt(2)
    pq.paragraph_format.keep_with_next = True
    
    run_num = pq.add_run(f"Question {q_id}: ")
    run_num.font.name = "Segoe UI"
    run_num.font.size = Pt(12.5)
    run_num.font.bold = True
    run_num.font.color.rgb = COLOR_PRIMARY

    run_en = pq.add_run(q_en)
    run_en.font.name = "Segoe UI"
    run_en.font.size = Pt(12)
    run_en.font.bold = True
    run_en.font.color.rgb = COLOR_TEXT_MAIN

    # Vietnamese translation
    if q_vi:
        pvi = doc.add_paragraph()
        pvi.paragraph_format.space_before = Pt(0)
        pvi.paragraph_format.space_after = Pt(6)
        pvi.paragraph_format.keep_with_next = True
        run_vi = pvi.add_run(f"👉 Dịch nghĩa: {q_vi}")
        run_vi.font.name = "Segoe UI"
        run_vi.font.size = Pt(10)
        run_vi.font.italic = True
        run_vi.font.color.rgb = COLOR_TEXT_MUTED

    # 2. PART 1: THEORETICAL ANSWER (Đi liền ngay dưới câu hỏi)
    p_p1_header = doc.add_paragraph()
    p_p1_header.paragraph_format.space_before = Pt(4)
    p_p1_header.paragraph_format.space_after = Pt(4)
    p_p1_header.paragraph_format.keep_with_next = True
    
    r_p1_h = p_p1_header.add_run("📖 1. Nội dung trả lời lý thuyết (Theoretical Answer):")
    r_p1_h.font.name = "Segoe UI"
    r_p1_h.font.size = Pt(11)
    r_p1_h.font.bold = True
    r_p1_h.font.color.rgb = COLOR_SECONDARY

    # Add theory points as bulleted / indented paragraphs
    for point in theory_dict.get('points', []):
        pt = doc.add_paragraph()
        pt.paragraph_format.left_indent = Inches(0.2)
        pt.paragraph_format.space_before = Pt(2)
        pt.paragraph_format.space_after = Pt(3)
        pt.paragraph_format.line_spacing = 1.15
        
        if isinstance(point, tuple):
            h_text, b_text = point
            r_bullet = pt.add_run("• ")
            r_bullet.font.name = "Segoe UI"
            r_bullet.font.size = Pt(10)
            r_bullet.font.bold = True
            r_bullet.font.color.rgb = COLOR_SECONDARY
            
            sep = ":\n" if b_text.lstrip().startswith(("• ", "1. ")) else ": "
            add_formatted_runs(pt, h_text + sep, font_size=10, color=COLOR_TEXT_MAIN, bold=True)
            
            add_formatted_runs(pt, b_text, font_size=10, color=COLOR_TEXT_MAIN)
        else:
            r_bullet = pt.add_run("• ")
            r_bullet.font.name = "Segoe UI"
            r_bullet.font.size = Pt(10)
            r_bullet.font.bold = True
            r_bullet.font.color.rgb = COLOR_SECONDARY

            add_formatted_runs(pt, str(point), font_size=10, color=COLOR_TEXT_MAIN)

    # Quick oral tip (30s cheat-sheet)
    if theory_dict.get('oral_cheat_sheet'):
        p_tip = doc.add_paragraph()
        p_tip.paragraph_format.left_indent = Inches(0.2)
        p_tip.paragraph_format.space_before = Pt(4)
        p_tip.paragraph_format.space_after = Pt(8)
        
        r_tip_t = p_tip.add_run("⚡ Ý chính trả lời phỏng vấn nhanh (30s): ")
        r_tip_t.font.name = "Segoe UI"
        r_tip_t.font.size = Pt(9.5)
        r_tip_t.font.bold = True
        r_tip_t.font.color.rgb = COLOR_PRIMARY
        
        add_formatted_runs(p_tip, theory_dict["oral_cheat_sheet"], font_size=9.5, color=COLOR_TEXT_MAIN, italic=True)

    # 3. PART 2: CODE MAPPING & LIVE DEMO GUIDE
    p_p2_header = doc.add_paragraph()
    p_p2_header.paragraph_format.space_before = Pt(6)
    p_p2_header.paragraph_format.space_after = Pt(4)
    p_p2_header.paragraph_format.keep_with_next = True

    r_p2_h = p_p2_header.add_run("💻 2. Vị trí Code trong dự án & Hướng dẫn Demo (Code Mapping):")
    r_p2_h.font.name = "Segoe UI"
    r_p2_h.font.size = Pt(11)
    r_p2_h.font.bold = True
    r_p2_h.font.color.rgb = COLOR_SUCCESS

    # File location
    p_loc = doc.add_paragraph()
    p_loc.paragraph_format.left_indent = Inches(0.2)
    p_loc.paragraph_format.space_before = Pt(1)
    p_loc.paragraph_format.space_after = Pt(2)
    
    r_f_lbl = p_loc.add_run("📁 Đường dẫn file: ")
    r_f_lbl.font.name = "Segoe UI"
    r_f_lbl.font.size = Pt(9.5)
    r_f_lbl.font.bold = True
    r_f_lbl.font.color.rgb = COLOR_TEXT_MAIN

    r_f_val = p_loc.add_run(code_dict.get('file_path', 'N/A'))
    r_f_val.font.name = "Consolas"
    r_f_val.font.size = Pt(9.5)
    r_f_val.font.bold = True
    r_f_val.font.color.rgb = COLOR_AMBER

    # Component / Function
    if code_dict.get('component'):
        p_comp = doc.add_paragraph()
        p_comp.paragraph_format.left_indent = Inches(0.2)
        p_comp.paragraph_format.space_before = Pt(1)
        p_comp.paragraph_format.space_after = Pt(3)
        
        r_c_lbl = p_comp.add_run("⚙️ Hàm / Lớp: ")
        r_c_lbl.font.name = "Segoe UI"
        r_c_lbl.font.size = Pt(9.5)
        r_c_lbl.font.bold = True
        r_c_lbl.font.color.rgb = COLOR_TEXT_MAIN

        r_c_val = p_comp.add_run(code_dict['component'].replace('`', ''))
        r_c_val.font.name = "Consolas"
        r_c_val.font.size = Pt(9.5)
        r_c_val.font.color.rgb = COLOR_PRIMARY

    # Code Snippet (Monospaced in a neat light table)
    if code_dict.get('snippet'):
        tbl_snip = doc.add_table(rows=1, cols=1)
        tbl_snip.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl_snip.autofit = False
        c_s = tbl_snip.cell(0, 0)
        c_s.width = Inches(6.5)
        set_cell_shading(c_s, COLOR_CODE_BG)
        set_cell_border_light(c_s, "E2E8F0", "4")
        set_cell_margins(c_s, top=80, bottom=80, left=120, right=120)
        
        p_code = c_s.paragraphs[0]
        p_code.paragraph_format.line_spacing = 1.05
        p_code.paragraph_format.space_after = Pt(0)
        r_c = p_code.add_run(code_dict['snippet'].strip())
        r_c.font.name = "Consolas"
        r_c.font.size = Pt(8.5)
        r_c.font.color.rgb = RGBColor(30, 41, 59)

    # Demo Instructions
    if code_dict.get('demo_guide'):
        p_demo = doc.add_paragraph()
        p_demo.paragraph_format.left_indent = Inches(0.2)
        p_demo.paragraph_format.space_before = Pt(4)
        p_demo.paragraph_format.space_after = Pt(6)
        
        r_d_lbl = p_demo.add_run("🎯 Hướng dẫn mở code & thuyết minh: ")
        r_d_lbl.font.name = "Segoe UI"
        r_d_lbl.font.size = Pt(9.5)
        r_d_lbl.font.bold = True
        r_d_lbl.font.color.rgb = COLOR_SUCCESS

        add_formatted_runs(p_demo, code_dict["demo_guide"], font_size=9.5, color=COLOR_TEXT_MAIN)

    # End horizontal separator
    p_sep = doc.add_paragraph()
    p_sep.paragraph_format.space_before = Pt(8)
    p_sep.paragraph_format.space_after = Pt(12)
    r_line = p_sep.add_run("―" * 65)
    r_line.font.name = "Segoe UI"
    r_line.font.size = Pt(8)
    r_line.font.color.rgb = RGBColor(226, 232, 240)
