"""
Module: tieuluan_v4_core.py
Chứa các hàm tiện ích nòng cốt phục vụ biên tập báo cáo học thuật chuẩn mực:
1. Chuyển đổi LaTeX sang Native Word OMML (Office Math Markup Language) chuẩn Microsoft Office.
2. Quản lý styles Heading 1, Heading 2, Heading 3 chuẩn Word để Mục lục (TOC) tự động cập nhật chính xác.
3. Tạo bảng biểu, công thức toán đánh số căn phải, chèn hình ảnh và caption chuẩn học viện.
4. Áp dụng chuẩn typography học thuật (Times New Roman, màu văn bản trang trọng, không dùng văn phong quảng cáo).
"""

import os
import sys
import re
import docx
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn

import latex2mathml.converter
import lxml.etree as ET

# Định vị stylesheet MML2OMML.XSL chuẩn của Microsoft Office
xslt_path = r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"
if not os.path.exists(xslt_path):
    alt_paths = [
        r"C:\Program Files (x86)\Microsoft Office\root\Office16\MML2OMML.XSL",
        r"C:\Program Files\Microsoft Office\Office16\MML2OMML.XSL",
        r"C:\Program Files (x86)\Microsoft Office\Office16\MML2OMML.XSL"
    ]
    for p in alt_paths:
        if os.path.exists(p):
            xslt_path = p
            break

xslt = ET.parse(xslt_path)
transform = ET.XSLT(xslt)

def sanitize_latex(s):
    replacements = {
        '\x07': r'\a',
        '\x08': r'\b',
        '\x0c': r'\f',
        '\x0b': r'\v',
        '\t': r'\t',
        '\r': r'\r',
        '\n': r'\n'
    }
    for k, v in replacements.items():
        if k in s:
            s = s.replace(k, v)
    return s

def latex_to_word_omml(latex_str):
    """Chuyển đổi chuỗi công thức LaTeX thành phần tử Native Word OMML m:oMath chuẩn xác"""
    latex_str = sanitize_latex(latex_str)
    try:
        mathml = latex2mathml.converter.convert(latex_str)
        root = ET.fromstring(mathml)
        ns = {'m': 'http://www.w3.org/1998/Math/MathML'}
        
        # Chuẩn hóa cases thành mfenced để Word render ngoặc nhọn co giãn lớn
        for mrow in root.xpath('//m:mrow', namespaces=ns):
            children = list(mrow)
            if len(children) == 2 and children[0].tag.endswith('mo') and children[0].text == '{' and children[1].tag.endswith('mtable'):
                mrow.tag = '{http://www.w3.org/1998/Math/MathML}mfenced'
                mrow.attrib['open'] = '{'
                mrow.attrib['close'] = ''
                mrow.remove(children[0])

        omml_tree = transform(root)
        
        # Sửa lỗi ô vuông chấm chấm [::] của m:nary (sum, prod, int):
        ns_omml = {'m': 'http://schemas.openxmlformats.org/officeDocument/2006/math'}
        naries = omml_tree.xpath('//m:nary', namespaces=ns_omml)
        for nary in reversed(naries):
            e = nary.find('m:e', namespaces=ns_omml)
            if e is not None and len(e) == 0:
                parent = nary.getparent()
                if parent is not None:
                    nary_idx = parent.index(nary)
                    following_siblings = list(parent)[nary_idx + 1:]
                    for sib in following_siblings:
                        parent.remove(sib)
                        e.append(sib)

        omml_str = ET.tostring(omml_tree, encoding='unicode')
        return parse_xml(omml_str)
    except Exception as e:
        print(f"Lỗi chuyển đổi OMML cho '{latex_str}': {e}")
        return None

# Bảng màu chuẩn mực học thuật
COLOR_TEXT = RGBColor(0x1F, 0x29, 0x37)          # Xám than đen chuẩn học thuật cho văn bản chính
COLOR_MUTED = RGBColor(0x4B, 0x55, 0x63)         # Xám phụ đề / chú thích
COLOR_HEADING_1 = RGBColor(0x1E, 0x3A, 0x8A)     # Xanh Navy đậm sang trọng
COLOR_HEADING_2 = RGBColor(0x1D, 0x4E, 0xD8)     # Xanh dương đậm chuẩn mực
COLOR_HEADING_3 = RGBColor(0x33, 0x41, 0x55)     # Xám thép đậm
COLOR_HIGHLIGHT = RGBColor(0xC0, 0x00, 0x00)     # Đỏ chuẩn học thuật nổi bật (Crimson Red) cho điểm nhấn quan trọng

def set_cell_background(cell, fill_hex):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

class DocEnricherV4:
    """Quản lý việc tạo và thu thập các thành phần nội dung với chuẩn Heading Word Native."""
    def __init__(self, doc, fig_dir):
        self.doc = doc
        self.fig_dir = fig_dir
        self.collected_elements = []
        self.md_lines = []

    def clear(self):
        self.collected_elements = []

    def _render_single_p(self, text, bold_prefix="", italic=False, space_before=2, space_after=4, 
                         align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.3, is_highlighted=False):
        p = self.doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line_spacing

        font_color = COLOR_HIGHLIGHT if is_highlighted else COLOR_TEXT

        if bold_prefix:
            r_pre = p.add_run(bold_prefix + " ")
            r_pre.font.name = 'Times New Roman'
            r_pre.font.size = Pt(12)
            r_pre.bold = True
            r_pre.font.color.rgb = COLOR_HIGHLIGHT if is_highlighted else COLOR_TEXT

        # Thay thế mọi ký tự xuống dòng bằng khoảng trắng đơn để triệt tiêu hoàn toàn lỗi giãn dòng của Word
        text_clean = text.replace('\r\n', ' ').replace('\n', ' ').replace('\r', ' ').strip()

        tokens = re.split(r'(\$[^$]+\$)', text_clean)
        for t in tokens:
            if t.startswith('$') and t.endswith('$') and len(t) > 2:
                latex_expr = t[1:-1]
                omml_elem = latex_to_word_omml(latex_expr)
                if omml_elem is not None:
                    p._p.append(omml_elem)
                else:
                    r_fallback = p.add_run(sanitize_latex(latex_expr))
                    r_fallback.font.name = 'Cambria Math'
                    r_fallback.font.size = Pt(11.5)
                    r_fallback.italic = True
                    r_fallback.font.color.rgb = font_color
            elif t:
                sub_tokens = re.split(r'(\*\*[^*]+\*\*)', t)
                for st in sub_tokens:
                    if st.startswith('**') and st.endswith('**') and len(st) > 4:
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

        self.collected_elements.append(p._p)
        full_md = f"**{bold_prefix}** {text_clean}" if bold_prefix else text_clean
        self.md_lines.append(full_md + "\n")
        return p

    def add_p(self, text, bold_prefix="", italic=False, space_before=2, space_after=4, 
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.3, is_highlighted=False):
        # Nếu chuỗi có chứa ký tự xuống dòng \n, tuyệt đối không đưa \n vào add_run (gây lỗi giãn cách chữ của Word).
        # Tách từng dòng thành các đoạn hoặc bullet riêng biệt.
        if '\n' in text:
            raw_lines = [l.strip() for l in text.split('\n') if l.strip()]
            p_last = None
            for idx, line in enumerate(raw_lines):
                cur_prefix = bold_prefix if idx == 0 else ""
                cur_sp_before = space_before if idx == 0 else 1.5
                cur_sp_after = space_after if idx == len(raw_lines) - 1 else 2.0
                
                # Nếu là dòng gạch đầu dòng bullet
                if line.startswith('• ') or line.startswith('- ') or line.startswith('* '):
                    bullet_text = line[2:].strip()
                    p_last = self.add_bullet(bullet_text, bold_prefix=cur_prefix, is_highlighted=is_highlighted)
                else:
                    p_last = self._render_single_p(
                        line, bold_prefix=cur_prefix, italic=italic,
                        space_before=cur_sp_before, space_after=cur_sp_after,
                        align=align, line_spacing=line_spacing, is_highlighted=is_highlighted
                    )
            return p_last
        else:
            return self._render_single_p(
                text, bold_prefix=bold_prefix, italic=italic,
                space_before=space_before, space_after=space_after,
                align=align, line_spacing=line_spacing, is_highlighted=is_highlighted
            )

    def add_bullet(self, text, bold_prefix="", is_highlighted=False):
        p = self.doc.add_paragraph(style='List Bullet')
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.line_spacing = 1.25

        font_color = COLOR_HIGHLIGHT if is_highlighted else COLOR_TEXT

        if bold_prefix:
            r_pre = p.add_run(bold_prefix + " ")
            r_pre.font.name = 'Times New Roman'
            r_pre.font.size = Pt(12)
            r_pre.bold = True
            r_pre.font.color.rgb = COLOR_HIGHLIGHT if is_highlighted else COLOR_TEXT

        # Khử sạch \n trong bullet để không bị Word kéo giãn chữ dòng cuối
        text_clean = text.replace('\r\n', ' ').replace('\n', ' ').replace('\r', ' ').strip()

        tokens = re.split(r'(\$[^$]+\$)', text_clean)
        for t in tokens:
            if t.startswith('$') and t.endswith('$') and len(t) > 2:
                latex_expr = t[1:-1]
                omml_elem = latex_to_word_omml(latex_expr)
                if omml_elem is not None:
                    p._p.append(omml_elem)
                else:
                    r_fallback = p.add_run(sanitize_latex(latex_expr))
                    r_fallback.font.name = 'Cambria Math'
                    r_fallback.font.size = Pt(11.5)
                    r_fallback.italic = True
                    r_fallback.font.color.rgb = font_color
            elif t:
                sub_tokens = re.split(r'(\*\*[^*]+\*\*)', t)
                for st in sub_tokens:
                    if st.startswith('**') and st.endswith('**') and len(st) > 4:
                        r = p.add_run(st[2:-2])
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(12)
                        r.bold = True
                        r.font.color.rgb = font_color
                    elif st:
                        r = p.add_run(st)
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(12)
                        r.font.color.rgb = font_color

        self.collected_elements.append(p._p)
        b_text = f"* **{bold_prefix}** {text_clean}" if bold_prefix else f"* {text_clean}"
        self.md_lines.append(b_text + "\n")
        return p

    def add_h1(self, text, page_break=True):
        """Tạo Heading 1 chuẩn Word Native kèm thuộc tính keep_with_next"""
        if page_break:
            self.doc.add_page_break()
        p = self.doc.add_paragraph(style='Heading 1')
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.keep_with_next = True
        p.text = ""  # Xóa text mặc định nếu có
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(16)
        run.bold = True
        run.font.color.rgb = COLOR_HEADING_1
        self.collected_elements.append(p._p)
        self.md_lines.append(f"\n# {text}\n")
        return p

    def add_h2(self, text):
        """Tạo Heading 2 chuẩn Word Native kèm thuộc tính keep_with_next"""
        p = self.doc.add_paragraph(style='Heading 2')
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        p.text = ""
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(13.5)
        run.bold = True
        run.font.color.rgb = COLOR_HEADING_2
        self.collected_elements.append(p._p)
        self.md_lines.append(f"\n## {text}\n")
        return p

    def add_h3(self, text):
        """Tạo Heading 3 chuẩn Word Native kèm thuộc tính keep_with_next"""
        p = self.doc.add_paragraph(style='Heading 3')
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        p.text = ""
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.bold = True
        run.font.color.rgb = COLOR_HEADING_3
        self.collected_elements.append(p._p)
        self.md_lines.append(f"\n### {text}\n")
        return p

    def add_math_block(self, latex_str, eq_num=""):
        """Tạo bảng 1x2 không viền hiển thị công thức toán Native OMML căn giữa, số thứ tự căn phải"""
        table = self.doc.add_table(rows=1, cols=2)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False

        tblPr = table._tbl.tblPr
        tblBorders = OxmlElement('w:tblBorders')
        for b_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
            b = OxmlElement(f'w:{b_name}')
            b.set(qn('w:val'), 'none')
            tblBorders.append(b)
        tblPr.append(tblBorders)

        cell_eq = table.cell(0, 0)
        cell_eq.width = Inches(5.6)
        p0 = cell_eq.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.space_before = Pt(4)
        p0.paragraph_format.space_after = Pt(4)
        p0.paragraph_format.line_spacing = 1.0

        omml_elem = latex_to_word_omml(latex_str)
        if omml_elem is not None:
            p0._p.append(omml_elem)
        else:
            r0 = p0.add_run(latex_str)
            r0.font.name = 'Cambria Math'
            r0.font.size = Pt(11)
            r0.font.italic = True
            r0.font.color.rgb = COLOR_TEXT

        cell_num = table.cell(0, 1)
        cell_num.width = Inches(0.9)
        p1 = cell_num.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.paragraph_format.space_before = Pt(4)
        p1.paragraph_format.space_after = Pt(4)
        if eq_num:
            r_num = p1.add_run(f"({eq_num})")
            r_num.font.name = 'Times New Roman'
            r_num.font.size = Pt(11)
            r_num.bold = True
            r_num.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

        self.collected_elements.append(table._tbl)
        self.md_lines.append(f"\n$$\n{latex_str} \\tag{{{eq_num}}}\n$$\n")
        return table

    def add_table_data(self, headers, rows_data, caption=""):
        """Tạo bảng dữ liệu chuẩn học viện với hàng tiêu đề nhã nhặn và viền mảnh chuyên nghiệp"""
        if caption:
            p_cap = self.doc.add_paragraph()
            p_cap.paragraph_format.space_before = Pt(8)
            p_cap.paragraph_format.space_after = Pt(3)
            p_cap.paragraph_format.keep_with_next = True
            r_cap = p_cap.add_run(caption)
            r_cap.font.name = 'Times New Roman'
            r_cap.font.size = Pt(11)
            r_cap.bold = True
            r_cap.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            self.collected_elements.append(p_cap._p)
            self.md_lines.append(f"\n**{caption}**\n")

        table = self.doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        
        # Tiêu đề bảng: Nền xám xanh nhạt thanh lịch E2E8F0
        for c_idx, h_text in enumerate(headers):
            cell = table.cell(0, c_idx)
            set_cell_background(cell, "E2E8F0")
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(h_text)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(10.5)
            r.bold = True
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

        # Các dòng dữ liệu
        for r_idx, row in enumerate(rows_data):
            for c_idx, val in enumerate(row):
                cell = table.cell(r_idx + 1, c_idx)
                set_cell_margins(cell, top=60, bottom=60, left=90, right=90)
                if r_idx % 2 == 1:
                    set_cell_background(cell, "F8FAFC")
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 or c_idx == len(row)-1 else WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(str(val))
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10)
                r.font.color.rgb = COLOR_TEXT

        self.collected_elements.append(table._tbl)
        header_line = "| " + " | ".join(headers) + " |"
        sep_line = "| " + " | ".join(["---"] * len(headers)) + " |"
        self.md_lines.append(header_line)
        self.md_lines.append(sep_line)
        for row in rows_data:
            self.md_lines.append("| " + " | ".join([str(v) for v in row]) + " |")
        self.md_lines.append("\n")

    def add_image_figure(self, img_rel_path, caption):
        """Chèn hình ảnh trung tâm và caption học thuật chuẩn xác"""
        img_path = os.path.join(self.fig_dir, img_rel_path)
        if os.path.exists(img_path):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            run = p.add_run()
            run.add_picture(img_path, width=Inches(5.8))
            self.collected_elements.append(p._p)
            
            p_cap = self.doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_before = Pt(2)
            p_cap.paragraph_format.space_after = Pt(8)
            r_cap = p_cap.add_run(caption)
            r_cap.font.name = 'Times New Roman'
            r_cap.font.size = Pt(10.5)
            r_cap.font.italic = True
            r_cap.font.color.rgb = COLOR_MUTED
            self.collected_elements.append(p_cap._p)
            self.md_lines.append(f"\n![{caption}](figures/{img_rel_path})\n*{caption}*\n")

    def add_code_box(self, code_str, title="MÃ NGUỒN CÀI ĐẶT TRÊN JUPYTER NOTEBOOK"):
        """Chèn khung mã nguồn chuyên nghiệp từ Jupyter Notebook với viền nhấn bên trái và font Consolas"""
        p_title = self.doc.add_paragraph()
        p_title.paragraph_format.space_before = Pt(8)
        p_title.paragraph_format.space_after = Pt(2)
        p_title.paragraph_format.keep_with_next = True
        r_t = p_title.add_run(f"💻 {title}:")
        r_t.font.name = 'Consolas'
        r_t.font.size = Pt(10)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        self.collected_elements.append(p_title._p)

        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        table.columns[0].width = Inches(6.5)
        cell = table.cell(0, 0)
        set_cell_background(cell, "F8FAFC")
        set_cell_margins(cell, top=100, bottom=100, left=160, right=160)
        
        tcPr = cell._element.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        left_b = OxmlElement('w:left')
        left_b.set(qn('w:val'), 'single')
        left_b.set(qn('w:sz'), '18') # 2.25 pt
        left_b.set(qn('w:color'), '0284C7') # Sky blue
        tcBorders.append(left_b)
        tcPr.append(tcBorders)

        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(code_str.strip())
        run.font.name = 'Consolas'
        run.font.size = Pt(9.0)
        run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
        
        self.collected_elements.append(table._tbl)
        self.md_lines.append(f"\n**💻 {title}:**\n```python\n{code_str.strip()}\n```\n")
        return table

    def add_output_box(self, output_str, title="KẾT QUẢ THỰC THI CELL TRÊN JUPYTER NOTEBOOK"):
        """Chèn khung kết quả thực thi cell thực tế (Console Output / Logs)"""
        p_title = self.doc.add_paragraph()
        p_title.paragraph_format.space_before = Pt(4)
        p_title.paragraph_format.space_after = Pt(2)
        p_title.paragraph_format.keep_with_next = True
        r_t = p_title.add_run(f"📋 {title}:")
        r_t.font.name = 'Consolas'
        r_t.font.size = Pt(9.5)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(0x04, 0x78, 0x57)
        self.collected_elements.append(p_title._p)

        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        table.columns[0].width = Inches(6.5)
        cell = table.cell(0, 0)
        set_cell_background(cell, "F0FDF4")
        set_cell_margins(cell, top=80, bottom=80, left=160, right=160)
        
        tcPr = cell._element.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        left_b = OxmlElement('w:left')
        left_b.set(qn('w:val'), 'single')
        left_b.set(qn('w:sz'), '18')
        left_b.set(qn('w:color'), '10B981') # Emerald green
        tcBorders.append(left_b)
        tcPr.append(tcBorders)

        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(output_str.strip())
        run.font.name = 'Consolas'
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(0x06, 0x5F, 0x46)
        
        self.collected_elements.append(table._tbl)
        self.md_lines.append(f"\n**📋 {title}:**\n```text\n{output_str.strip()}\n```\n")
        return table
