# -*- coding: utf-8 -*-
"""Shared styling, PTIT cover page, TOC, code excerpt reader, and OMML helpers."""

import os
import re
import sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)
REPORT_BUILDERS_DIR = os.path.join(BASE_DIR, "scripts", "report_builders")
if REPORT_BUILDERS_DIR not in sys.path:
    sys.path.insert(0, REPORT_BUILDERS_DIR)

from tieuluan_v5_core import (
    DocEnricherV4,
    latex_to_word_omml,
    sanitize_latex,
    COLOR_TEXT,
    COLOR_MUTED,
    COLOR_HEADING_1,
    COLOR_HEADING_2,
    COLOR_HEADING_3,
    COLOR_HIGHLIGHT,
    set_cell_background,
    set_cell_margins,
)


def read_code_excerpt(rel_path, start_line, end_line):
    """Read verbatim lines from a workspace source file with 1-based line numbers."""
    abs_path = os.path.join(BASE_DIR, rel_path.replace("/", os.sep))
    with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()
    s = max(1, start_line)
    e = min(len(lines), end_line)
    out = [f"{idx:04d}: {lines[idx - 1].rstrip()}" for idx in range(s, e + 1)]
    return "\n".join(out)


def count_lines(rel_path):
    abs_path = os.path.join(BASE_DIR, rel_path.replace("/", os.sep))
    with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
        return sum(1 for _ in f)


class ProjectReportBuilder(DocEnricherV4):
    """Extended academic enricher with natural word spacing (LEFT align) and PTIT red-update mode."""

    COLOR_RED = RGBColor(204, 0, 0)
    COLOR_RED_DARK = RGBColor(165, 0, 0)

    def __init__(self, doc, fig_dir):
        super().__init__(doc, fig_dir)
        self.figure_entries = []
        self.red_mode = False

    def set_red_mode(self, enabled: bool):
        self.red_mode = bool(enabled)

    def add_h2(self, text):
        p = super().add_h2(text)
        if self.red_mode:
            for r in p.runs:
                r.font.color.rgb = self.COLOR_RED_DARK
        return p

    def add_h3(self, text):
        p = super().add_h3(text)
        if self.red_mode:
            for r in p.runs:
                r.font.color.rgb = self.COLOR_RED_DARK
        return p

    def _append_styled_runs(self, p, text_clean, italic=False, base_color=None):
        """Render $math$, **bold**, and ==crimson red== inline spans cleanly."""
        font_color = base_color or COLOR_TEXT
        tokens = re.split(r'(\$[^$]+\$)', text_clean)
        for t in tokens:
            if t.startswith('$') and t.endswith('$') and len(t) > 2:
                latex_expr = t[1:-1]
                omml_elem = latex_to_word_omml(latex_expr)
                if omml_elem is not None:
                    p._p.append(omml_elem)
                else:
                    r_fb = p.add_run(sanitize_latex(latex_expr))
                    r_fb.font.name = 'Cambria Math'
                    r_fb.font.size = Pt(11.5)
                    r_fb.italic = True
                    r_fb.font.color.rgb = font_color
            elif t:
                sub_tokens = re.split(r'(==.+?==|\*\*.+?\*\*)', t)
                for st in sub_tokens:
                    if st.startswith('==') and st.endswith('==') and len(st) > 4:
                        r = p.add_run(st[2:-2])
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(12)
                        r.bold = True
                        r.font.color.rgb = COLOR_HIGHLIGHT
                    elif st.startswith('**') and st.endswith('**') and len(st) > 4:
                        r = p.add_run(st[2:-2])
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(12)
                        r.bold = True
                        r.font.color.rgb = font_color
                    elif st:
                        r = p.add_run(st)
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(12)
                        r.italic = italic
                        r.font.color.rgb = font_color

    def _render_single_p(self, text, bold_prefix="", italic=False, space_before=2, space_after=4,
                         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.25, is_highlighted=False):
        """Left-aligned by default to avoid stretched word gaps around English/code identifiers."""
        p = self.doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line_spacing
        base_color = (self.COLOR_RED if (self.red_mode or is_highlighted) else COLOR_TEXT)

        if bold_prefix:
            r_pre = p.add_run(bold_prefix + " ")
            r_pre.font.name = 'Times New Roman'
            r_pre.font.size = Pt(12)
            r_pre.bold = True
            r_pre.font.color.rgb = (self.COLOR_RED_DARK if (self.red_mode or is_highlighted) else RGBColor(0x0F, 0x17, 0x2A))

        text_clean = text.replace('\r\n', ' ').replace('\n', ' ').replace('\r', ' ').strip()
        self._append_styled_runs(p, text_clean, italic=italic, base_color=base_color)
        self.collected_elements.append(p._p)
        full_md = f"**{bold_prefix}** {text_clean}" if bold_prefix else text_clean
        self.md_lines.append(full_md + "\n")
        return p

    def add_p(self, text, bold_prefix="", italic=False, space_before=2, space_after=4,
              align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.25, is_highlighted=False):
        return super().add_p(
            text, bold_prefix=bold_prefix, italic=italic,
            space_before=space_before, space_after=space_after,
            align=align, line_spacing=line_spacing, is_highlighted=is_highlighted
        )

    def add_bullet(self, text, bold_prefix="", is_highlighted=False):
        p = self.doc.add_paragraph(style='List Bullet')
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.line_spacing = 1.22
        base_color = (self.COLOR_RED if (self.red_mode or is_highlighted) else COLOR_TEXT)

        if bold_prefix:
            r_pre = p.add_run(bold_prefix + " ")
            r_pre.font.name = 'Times New Roman'
            r_pre.font.size = Pt(12)
            r_pre.bold = True
            r_pre.font.color.rgb = (self.COLOR_RED_DARK if (self.red_mode or is_highlighted) else RGBColor(0x0F, 0x17, 0x2A))

        text_clean = text.replace('\r\n', ' ').replace('\n', ' ').replace('\r', ' ').strip()
        self._append_styled_runs(p, text_clean, italic=False, base_color=base_color)
        self.collected_elements.append(p._p)
        b_text = f"* **{bold_prefix}** {text_clean}" if bold_prefix else f"* {text_clean}"
        self.md_lines.append(b_text + "\n")
        return p

    def add_highlight_box(self, title, body_text):
        """Render a crisp academic crimson-red callout box for critical insights & safety points."""
        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        table.columns[0].width = Inches(6.5)
        cell = table.cell(0, 0)
        set_cell_background(cell, "FFF5F5")
        set_cell_margins(cell, top=100, bottom=100, left=160, right=140)
        tcPr = cell._element.get_or_add_tcPr()
        tcBorders = parse_xml(
            '<w:tcBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:left w:val="single" w:sz="24" w:space="0" w:color="C00000"/>'
            '<w:top w:val="single" w:sz="4" w:space="0" w:color="FECACA"/>'
            '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="FECACA"/>'
            '<w:right w:val="single" w:sz="4" w:space="0" w:color="FECACA"/>'
            '</w:tcBorders>'
        )
        tcPr.append(tcBorders)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.22
        rt = p.add_run(title + "\n")
        rt.font.name = "Times New Roman"
        rt.font.size = Pt(11.5)
        rt.bold = True
        rt.font.color.rgb = COLOR_HIGHLIGHT
        self._append_styled_runs(p, body_text.strip(), italic=False, base_color=COLOR_TEXT)
        self.collected_elements.append(table._tbl)
        self.md_lines.append(f"\n> **{title}:** {body_text}\n")
        return table

    def add_image_figure(self, img_rel_path, caption, width_inches=5.7):
        img_path = os.path.join(self.fig_dir, img_rel_path)
        if not os.path.exists(img_path):
            raise FileNotFoundError(f"Missing figure: {img_path}")
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run()
        run.add_picture(img_path, width=Inches(width_inches))
        self.collected_elements.append(p._p)

        p_cap = self.doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(8)
        r_cap = p_cap.add_run(caption)
        r_cap.font.name = "Times New Roman"
        r_cap.font.size = Pt(10.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = self.COLOR_RED if self.red_mode else COLOR_MUTED
        self.collected_elements.append(p_cap._p)
        self.figure_entries.append(caption)
        self.md_lines.append(f"\n![{caption}](figures/{img_rel_path})\n*{caption}*\n")

    def add_code_excerpt(self, rel_path, start_line, end_line, title_note=""):
        """Insert a Consolas source box pulled verbatim from workspace code."""
        excerpt = read_code_excerpt(rel_path, start_line, end_line)
        header = f"MÃ NGUỒN: {rel_path} (Dòng {start_line}–{end_line})"
        if title_note:
            header += f" — {title_note}"
        return self.add_code_box(excerpt, title=header)

    def add_table_data(self, headers, rows_data, caption="", col_widths=None, red_table=None):
        """Override with clean thin academic cell borders and optional red-update theme."""
        use_red = self.red_mode if red_table is None else red_table
        if caption:
            p_cap = self.doc.add_paragraph()
            p_cap.paragraph_format.space_before = Pt(8)
            p_cap.paragraph_format.space_after = Pt(3)
            p_cap.paragraph_format.keep_with_next = True
            r_cap = p_cap.add_run(caption)
            r_cap.font.name = "Times New Roman"
            r_cap.font.size = Pt(11)
            r_cap.bold = True
            r_cap.font.color.rgb = self.COLOR_RED_DARK if use_red else RGBColor(0x1E, 0x29, 0x3B)
            self.collected_elements.append(p_cap._p)
            self.md_lines.append(f"\n**{caption}**\n")

        table = self.doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = col_widths is None

        tblPr = table._tbl.tblPr
        if use_red:
            borders_xml = parse_xml(
                '<w:tblBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:top w:val="single" w:sz="6" w:space="0" w:color="DC2626"/>'
                '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="DC2626"/>'
                '<w:left w:val="single" w:sz="4" w:space="0" w:color="DC2626"/>'
                '<w:right w:val="single" w:sz="4" w:space="0" w:color="DC2626"/>'
                '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="FCA5A5"/>'
                '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="FCA5A5"/>'
                "</w:tblBorders>"
            )
        else:
            borders_xml = parse_xml(
                '<w:tblBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:top w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
                '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="334155"/>'
                '<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
                '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
                '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                "</w:tblBorders>"
            )
        tblPr.append(borders_xml)

        for c_idx, h_text in enumerate(headers):
            cell = table.cell(0, c_idx)
            if col_widths and c_idx < len(col_widths):
                cell.width = Inches(col_widths[c_idx])
            set_cell_background(cell, "FEE2E2" if use_red else "1E3A8A")
            set_cell_margins(cell, top=80, bottom=80, left=90, right=90)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(h_text)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10.5)
            r.bold = True
            r.font.color.rgb = self.COLOR_RED_DARK if use_red else RGBColor(0xFF, 0xFF, 0xFF)

        for r_idx, row in enumerate(rows_data):
            for c_idx, val in enumerate(row):
                cell = table.cell(r_idx + 1, c_idx)
                if col_widths and c_idx < len(col_widths):
                    cell.width = Inches(col_widths[c_idx])
                set_cell_margins(cell, top=55, bottom=55, left=85, right=85)
                if r_idx % 2 == 1:
                    set_cell_background(cell, "FFF5F5" if use_red else "F8FAFC")
                p = cell.paragraphs[0]
                p.alignment = (
                    WD_ALIGN_PARAGRAPH.CENTER
                    if c_idx == 0 and len(str(val)) <= 12
                    else WD_ALIGN_PARAGRAPH.LEFT
                )
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.15
                s_val = str(val)
                parts = re.split(r'(!!.+?!!)', s_val)
                for part in parts:
                    if not part:
                        continue
                    is_red_part = part.startswith("!!") and part.endswith("!!") and len(part) > 4
                    disp_val = part[2:-2] if is_red_part else part
                    r = p.add_run(disp_val)
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(10)
                    if is_red_part or use_red:
                        if is_red_part or (c_idx == 0 and use_red):
                            r.bold = True
                        r.font.color.rgb = self.COLOR_RED_DARK if is_red_part else (self.COLOR_RED if use_red else COLOR_TEXT)
                    else:
                        r.font.color.rgb = COLOR_TEXT

        self.collected_elements.append(table._tbl)
        self.md_lines.append("| " + " | ".join(headers) + " |\n")
        self.md_lines.append("| " + " | ".join(["---"] * len(headers)) + " |\n")
        for row in rows_data:
            self.md_lines.append("| " + " | ".join(str(v) for v in row) + " |\n")
        self.md_lines.append("\n")
        return table


def _attach_behind_page_frame(paragraph, border_img_path):
    """Attach ornate PTIT border image anchored behind text across A4 page."""
    if not os.path.exists(border_img_path):
        return
    run = paragraph.add_run()
    inline_shape = run.add_picture(border_img_path, width=Cm(19.2), height=Cm(27.8))
    inline = run._r.xpath(".//wp:inline")[0]
    blip_embed = inline.xpath(".//a:blip/@r:embed")[0]
    cx = inline.find(qn("wp:extent")).get("cx")
    cy = inline.find(qn("wp:extent")).get("cy")
    drawing = inline.getparent()
    drawing.remove(inline)

    anchor_xml = f"""
    <wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0"
               relativeHeight="0" behindDoc="1" locked="0" layoutInCell="1" allowOverlap="1"
               xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
               xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
               xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"
               xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
      <wp:simplePos x="0" y="0"/>
      <wp:positionH relativeFrom="page"><wp:align>center</wp:align></wp:positionH>
      <wp:positionV relativeFrom="page"><wp:align>center</wp:align></wp:positionV>
      <wp:extent cx="{cx}" cy="{cy}"/>
      <wp:effectExtent l="0" t="0" r="0" b="0"/>
      <wp:wrapNone/>
      <wp:docPr id="901" name="PTITCoverFrame"/>
      <wp:cNvGraphicFramePr>
        <a:graphicFrameLocks noChangeAspect="1"/>
      </wp:cNvGraphicFramePr>
      <a:graphic>
        <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
          <pic:pic>
            <pic:nvPicPr>
              <pic:cNvPr id="901" name="PTITCoverFrame"/>
              <pic:cNvPicPr/>
            </pic:nvPicPr>
            <pic:blipFill>
              <a:blip r:embed="{blip_embed}"/>
              <a:stretch><a:fillRect/></a:stretch>
            </pic:blipFill>
            <pic:spPr>
              <a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
              <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
            </pic:spPr>
          </pic:pic>
        </a:graphicData>
      </a:graphic>
    </wp:anchor>
    """
    drawing.append(parse_xml(anchor_xml))


def create_ptit_document():
    """Create A4 document with PTIT academic margins and Times New Roman base style."""
    doc = Document()
    for s in doc.sections:
        s.page_width = Cm(21.0)
        s.page_height = Cm(29.7)
        s.top_margin = Cm(2.4)
        s.bottom_margin = Cm(2.4)
        s.left_margin = Cm(2.8)
        s.right_margin = Cm(2.0)
        s.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    return doc


def add_ptit_project_cover(doc):
    """Build PTIT cover page matching the sample Project Report & student cover metadata."""
    cover_assets = os.path.join(BASE_DIR, "scratch", "cover_assets")
    frame_path = os.path.join(cover_assets, "image1.png")
    logo_path = os.path.join(cover_assets, "image2.jpeg")

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(12)
    p_inst.paragraph_format.space_after = Pt(4)
    p_inst.paragraph_format.line_spacing = 1.25
    _attach_behind_page_frame(p_inst, frame_path)

    r1 = p_inst.add_run("HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG\n")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(14)
    r1.bold = True
    r1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    r2 = p_inst.add_run("KHOA CÔNG NGHỆ THÔNG TIN 1\n")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(13.5)
    r2.bold = True
    r2.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    p_sep = doc.add_paragraph()
    p_sep.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sep.paragraph_format.space_before = Pt(0)
    p_sep.paragraph_format.space_after = Pt(18)
    rs = p_sep.add_run("--------***--------")
    rs.font.name = "Times New Roman"
    rs.font.size = Pt(12)
    rs.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    if os.path.exists(logo_path):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(8)
        p_logo.paragraph_format.space_after = Pt(22)
        p_logo.add_run().add_picture(logo_path, width=Cm(3.6))

    p_report = doc.add_paragraph()
    p_report.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_report.paragraph_format.space_before = Pt(10)
    p_report.paragraph_format.space_after = Pt(8)
    p_report.paragraph_format.line_spacing = 1.3
    rr1 = p_report.add_run("BÁO CÁO PROJECT\n")
    rr1.font.name = "Times New Roman"
    rr1.font.size = Pt(22)
    rr1.bold = True
    rr1.font.color.rgb = RGBColor(0x99, 0x00, 0x00)
    rr2 = p_report.add_run("PHÁT TRIỂN CÁC HỆ THỐNG THÔNG MINH")
    rr2.font.name = "Times New Roman"
    rr2.font.size = Pt(16)
    rr2.bold = True
    rr2.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    p_topic = doc.add_paragraph()
    p_topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_topic.paragraph_format.space_before = Pt(18)
    p_topic.paragraph_format.space_after = Pt(34)
    p_topic.paragraph_format.line_spacing = 1.35
    rt1 = p_topic.add_run("ĐỀ TÀI:\n")
    rt1.font.name = "Times New Roman"
    rt1.font.size = Pt(13)
    rt1.bold = True
    rt1.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
    rt2 = p_topic.add_run(
        "HỆ ĐA TÁC TỬ THÔNG MINH HỖ TRỢ CHẨN ĐOÁN,\n"
        "TIÊN LƯỢNG VÀ TƯ VẤN BỆNH ĐÁI THÁO ĐƯỜNG\n"
        "(Tích hợp Multimodal FT-Transformer + Sparse MoE, Safe Dueling DDQN,\n"
        "Hybrid GraphRAG Neo4j và Rule Guardrails)"
    )
    rt2.font.name = "Times New Roman"
    rt2.font.size = Pt(14)
    rt2.bold = True
    rt2.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    tbl = doc.add_table(rows=5, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblPr.append(
        parse_xml(
            '<w:tblBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:top w:val="none"/><w:bottom w:val="none"/><w:left w:val="none"/>'
            '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
            "</w:tblBorders>"
        )
    )
    info = [
        ("Giáo viên hướng dẫn", ": PGS.TS. Trần Đình Quế"),
        ("Sinh viên thực hiện", ": Dương Minh Thái"),
        ("Mã sinh viên", ": B23DCCN742"),
        ("Lớp / Nhóm", ": Lớp 06 — Nhóm 02"),
        ("Học kỳ", ": I.2026"),
    ]
    for idx, (k, v) in enumerate(info):
        c0 = tbl.cell(idx, 0)
        c1 = tbl.cell(idx, 1)
        c0.width = Inches(2.2)
        c1.width = Inches(3.2)
        for cell, txt, is_bold in [(c0, k, True), (c1, v, idx in (0, 1))]:
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(txt)
            r.font.name = "Times New Roman"
            r.font.size = Pt(13)
            r.bold = is_bold
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    p_loc = doc.add_paragraph()
    p_loc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_loc.paragraph_format.space_before = Pt(64)
    p_loc.paragraph_format.space_after = Pt(0)
    rl = p_loc.add_run("Hà Nội – 2026")
    rl.font.name = "Times New Roman"
    rl.font.size = Pt(13)
    rl.bold = True
    rl.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    doc.add_page_break()


def configure_headers_and_footers(doc):
    """Set clean running header and right-aligned page numbers on body pages."""
    for s in doc.sections:
        s.different_first_page_header_footer = True
        hdr = s.header
        ph = hdr.paragraphs[0]
        ph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rh = ph.add_run("Báo cáo Project – Phát triển các Hệ thống Thông minh (PTIT)")
        rh.font.name = "Times New Roman"
        rh.font.size = Pt(9.5)
        rh.italic = True
        rh.font.color.rgb = COLOR_MUTED

        ftr = s.footer
        pf = ftr.paragraphs[0]
        pf.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rf = pf.add_run("Trang ")
        rf.font.name = "Times New Roman"
        rf.font.size = Pt(10)
        rf.font.color.rgb = COLOR_MUTED
        fld = parse_xml(
            '<w:fldSimple xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:instr="PAGE"/>'
        )
        pf._p.append(fld)


def add_toc_and_figure_placeholders(doc, enricher):
    """Add MỤC LỤC (native Word TOC field) and DANH MỤC HÌNH ẢNH placeholder."""
    enricher.add_h1("MỤC LỤC", page_break=False)
    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.space_before = Pt(4)
    p_toc.paragraph_format.space_after = Pt(8)
    run_toc = p_toc.add_run()
    for elem_xml in [
        '<w:fldChar xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fldCharType="begin"/>',
        '<w:instrText xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u </w:instrText>',
        '<w:fldChar xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fldCharType="separate"/>',
        '<w:fldChar xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fldCharType="end"/>',
    ]:
        run_toc._r.append(parse_xml(elem_xml))

    enricher.add_h1("DANH MỤC HÌNH ẢNH", page_break=True)
    p_fig_idx = doc.add_paragraph()
    p_fig_idx.paragraph_format.space_before = Pt(4)
    p_fig_idx.paragraph_format.space_after = Pt(6)
    r_note = p_fig_idx.add_run("Danh sách các hình minh họa và biểu đồ thực nghiệm trong báo cáo:")
    r_note.font.name = "Times New Roman"
    r_note.font.size = Pt(11.5)
    r_note.italic = True
    r_note.font.color.rgb = COLOR_MUTED
    return p_fig_idx

