import os
import sys
import io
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

def latex_to_word_omml(latex_str):
    """Chuyển đổi chuỗi LaTeX thành đối tượng OXML Word OMML Native chuẩn mực"""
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
        
        # Sửa triệt để ô vuông chấm chấm [::] của m:nary (sum, prod, int):
        # MML2OMML.XSL để trống m:e, khiến Word hiện placeholder rỗng.
        # Chuyển toàn bộ các phần tử đứng sau m:nary vào trong m:e!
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

class ReportContext:
    def __init__(self, doc, md_lines, fig_dir):
        self.doc = doc
        self.md_lines = md_lines
        self.fig_dir = fig_dir

    def add_p(self, text, bold_prefix="", italic=False, space_before=2, space_after=4, align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.25):
        p = self.doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line_spacing

        if bold_prefix:
            r_pre = p.add_run(bold_prefix + " ")
            r_pre.font.name = 'Times New Roman'
            r_pre.font.size = Pt(12)
            r_pre.bold = True
            r_pre.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

        tokens = re.split(r'(\$[^$]+\$)', text)
        for t in tokens:
            if t.startswith('$') and t.endswith('$') and len(t) > 2:
                latex_expr = t[1:-1]
                omml_elem = latex_to_word_omml(latex_expr)
                if omml_elem is not None:
                    p._p.append(omml_elem)
                else:
                    r_fallback = p.add_run(latex_expr)
                    r_fallback.font.name = 'Cambria Math'
                    r_fallback.font.size = Pt(11.5)
                    r_fallback.italic = True
            elif t:
                sub_tokens = re.split(r'(\*\*[^*]+\*\*)', t)
                for st in sub_tokens:
                    if st.startswith('**') and st.endswith('**') and len(st) > 4:
                        r = p.add_run(st[2:-2])
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(12)
                        r.bold = True
                        r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
                    elif st:
                        r = p.add_run(st)
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(12)
                        r.italic = italic
                        r.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

        full_md = f"**{bold_prefix}** {text}" if bold_prefix else text
        if italic:
            full_md = f"*{full_md}*"
        self.md_lines.append(full_md + "\n")
        return p

    def add_bullet(self, text, bold_prefix=""):
        p = self.doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.line_spacing = 1.2

        if bold_prefix:
            r_pre = p.add_run(bold_prefix + " ")
            r_pre.font.name = 'Times New Roman'
            r_pre.font.size = Pt(12)
            r_pre.bold = True
            r_pre.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

        tokens = re.split(r'(\$[^$]+\$)', text)
        for t in tokens:
            if t.startswith('$') and t.endswith('$') and len(t) > 2:
                latex_expr = t[1:-1]
                omml_elem = latex_to_word_omml(latex_expr)
                if omml_elem is not None:
                    p._p.append(omml_elem)
                else:
                    r_fallback = p.add_run(latex_expr)
                    r_fallback.font.name = 'Cambria Math'
                    r_fallback.font.size = Pt(11.5)
                    r_fallback.italic = True
            elif t:
                sub_tokens = re.split(r'(\*\*[^*]+\*\*)', t)
                for st in sub_tokens:
                    if st.startswith('**') and st.endswith('**') and len(st) > 4:
                        r = p.add_run(st[2:-2])
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(12)
                        r.bold = True
                        r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
                    elif st:
                        r = p.add_run(st)
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(12)
                        r.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

        b_text = f"* **{bold_prefix}** {text}" if bold_prefix else f"* {text}"
        self.md_lines.append(b_text)
        return p

    def add_h1(self, text):
        self.doc.add_page_break()
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(16)
        run.bold = True
        run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
        self.md_lines.append(f"\n# {text}\n")
        return p

    def add_h2(self, text):
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(13.5)
        run.bold = True
        run.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)
        self.md_lines.append(f"\n## {text}\n")
        return p

    def add_h3(self, text):
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.bold = True
        run.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
        self.md_lines.append(f"\n### {text}\n")
        return p

    def add_math_block(self, latex_str, eq_num=""):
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

        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        md_tag = f" \\tag{{{eq_num}}}" if eq_num else ""
        self.md_lines.append(f"\n$$\n{latex_str}{md_tag}\n$$\n")

    def add_code_box(self, code_str, title="MÃ NGUỒN CÀI ĐẶT THỰC NGHIỆM"):
        p_title = self.doc.add_paragraph()
        p_title.paragraph_format.space_before = Pt(6)
        p_title.paragraph_format.space_after = Pt(2)
        r_t = p_title.add_run(f"💻 {title}:")
        r_t.font.name = 'Consolas'
        r_t.font.size = Pt(9.5)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)

        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        table.columns[0].width = Inches(6.5)
        cell = table.cell(0, 0)
        self._set_cell_background(cell, "F8FAFC")
        self._set_cell_margins(cell, top=100, bottom=100, left=150, right=150)

        tcPr = cell._element.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        for b_name in ['top', 'left', 'bottom', 'right']:
            b = OxmlElement(f'w:{b_name}')
            b.set(qn('w:val'), 'single')
            b.set(qn('w:sz'), '6')
            b.set(qn('w:space'), '0')
            b.set(qn('w:color'), 'CBD5E1')
            tcBorders.append(b)
        tcPr.append(tcBorders)

        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.1
        run = p.add_run(code_str.strip())
        run.font.name = 'Consolas'
        run.font.size = Pt(9.0)
        run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        self.md_lines.append(f"\n**💻 {title}:**\n```python\n{code_str.strip()}\n```\n")

    def add_output_box(self, output_str, title="KẾT QUẢ THỰC THI THỰC TẾ (CONSOLE OUTPUT / LOGS)"):
        p_title = self.doc.add_paragraph()
        p_title.paragraph_format.space_before = Pt(4)
        p_title.paragraph_format.space_after = Pt(2)
        r_t = p_title.add_run(f"📋 {title}:")
        r_t.font.name = 'Consolas'
        r_t.font.size = Pt(9.5)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(0x04, 0x78, 0x57)

        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        table.columns[0].width = Inches(6.5)
        cell = table.cell(0, 0)
        self._set_cell_background(cell, "F1F5F9")
        self._set_cell_margins(cell, top=100, bottom=100, left=150, right=150)

        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.05
        run = p.add_run(output_str.strip())
        run.font.name = 'Consolas'
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

        self.doc.add_paragraph().paragraph_format.space_after = Pt(3)
        self.md_lines.append(f"\n**📋 {title}:**\n```text\n{output_str.strip()}\n```\n")

    def add_image_figure(self, img_rel_path, caption):
        img_path = os.path.join(self.fig_dir, img_rel_path)
        if os.path.exists(img_path):
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run()
            run.add_picture(img_path, width=Inches(6.0))

            p_cap = self.doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_before = Pt(2)
            p_cap.paragraph_format.space_after = Pt(8)
            r_cap = p_cap.add_run(caption)
            r_cap.font.name = 'Times New Roman'
            r_cap.font.size = Pt(10.5)
            r_cap.font.italic = True
            r_cap.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
            self.md_lines.append(f"\n![{caption}](figures/{img_rel_path})\n*{caption}*\n")

    def add_table_data(self, headers, rows_data, caption=""):
        if caption:
            p_cap = self.doc.add_paragraph()
            p_cap.paragraph_format.space_before = Pt(6)
            p_cap.paragraph_format.space_after = Pt(2)
            r_cap = p_cap.add_run(caption)
            r_cap.font.name = 'Times New Roman'
            r_cap.font.size = Pt(11)
            r_cap.bold = True
            r_cap.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            self.md_lines.append(f"\n**{caption}**\n")

        table = self.doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True

        for c_idx, h_text in enumerate(headers):
            cell = table.cell(0, c_idx)
            self._set_cell_background(cell, "E2E8F0")
            self._set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(h_text)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(10)
            r.bold = True
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

        for r_idx, row in enumerate(rows_data):
            for c_idx, val in enumerate(row):
                cell = table.cell(r_idx + 1, c_idx)
                self._set_cell_margins(cell, top=60, bottom=60, left=90, right=90)
                if r_idx % 2 == 1:
                    self._set_cell_background(cell, "F8FAFC")
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(str(val))
                r.font.name = 'Times New Roman'
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

        self.doc.add_paragraph().paragraph_format.space_after = Pt(4)

        header_line = "| " + " | ".join(headers) + " |"
        sep_line = "| " + " | ".join(["---"] * len(headers)) + " |"
        self.md_lines.append(header_line)
        self.md_lines.append(sep_line)
        for row in rows_data:
            self.md_lines.append("| " + " | ".join([str(v) for v in row]) + " |")
        self.md_lines.append("\n")

    def _set_cell_background(self, cell, fill_hex):
        tcPr = cell._element.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), fill_hex)
        tcPr.append(shd)

    def _set_cell_margins(self, cell, top=100, bottom=100, left=150, right=150):
        tcPr = cell._element.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
            node = OxmlElement(m)
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)
