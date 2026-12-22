# -*- coding: utf-8 -*-
"""
Script: patch_docx_red_updates.py
Mục đích:
1. Cập nhật các phần nâng cấp mới vào các file báo cáo Word (.docx) và BÔI ĐỎ (RGB 204, 0, 0),
   KHÔNG chèn chữ "[CẬP NHẬT MỚI]" / "[Cập nhật mới]" dư thừa.
2. Chuẩn hóa giãn cách chữ cho TOÀN BỘ tài liệu:
   - Chuyển căn đều hai bên (JUSTIFY / w:jc="both") sang căn trái (LEFT) để loại bỏ
     triệt để lỗi 2 chữ bị kéo giãn cách nhau quá lớn khi xuống dòng gặp đường dẫn / từ dài.
   - Chuyển non-breaking space (\xa0) thành dấu cách thường và xóa các đoạn trống thừa.
"""

import json
import os
import re
import shutil
import docx
from lxml import etree
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_DIR = os.path.dirname(BASE_DIR)
FIG_DIR = os.path.join(BASE_DIR, "figures")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
BUILDERS_DIR = os.path.join(BASE_DIR, "scripts", "report_builders")

COLOR_RED = RGBColor(204, 0, 0)
COLOR_RED_DARK = RGBColor(165, 0, 0)
TABLE_HEADER_BG = "FEE2E2"
TABLE_BORDER_RED = "DC2626"


def _set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def _set_cell_bg(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _style_table_red_borders(tbl):
    tbl_pr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{TABLE_BORDER_RED}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{TABLE_BORDER_RED}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{TABLE_BORDER_RED}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{TABLE_BORDER_RED}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="FCA5A5"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="FCA5A5"/>'
        f"</w:tblBorders>"
    )
    tbl_pr.append(borders)


def insert_heading_before(anchor_p, text, style_name="Heading 3", size_pt=13.0):
    p = anchor_p.insert_paragraph_before()
    try:
        p.style = style_name
    except Exception:
        pass
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size_pt)
    r.font.bold = True
    r.font.color.rgb = COLOR_RED_DARK
    return p


def insert_p_before(
    anchor_p,
    text="",
    bold_prefix=None,
    style_name=None,
    size_pt=12.0,
    italic=False,
    align=WD_ALIGN_PARAGRAPH.LEFT,
):
    p = anchor_p.insert_paragraph_before()
    if style_name:
        try:
            p.style = style_name
        except Exception:
            pass
    p.alignment = align
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.2

    if bold_prefix:
        rp = p.add_run(bold_prefix + (" " if text else ""))
        rp.font.name = "Times New Roman"
        rp.font.size = Pt(size_pt)
        rp.font.bold = True
        rp.font.color.rgb = COLOR_RED

    if text:
        rt = p.add_run(text)
        rt.font.name = "Times New Roman"
        rt.font.size = Pt(size_pt)
        rt.font.italic = italic
        rt.font.color.rgb = COLOR_RED
    return p


def insert_table_before(doc, anchor_p, headers, rows, caption=None):
    if caption:
        insert_p_before(
            anchor_p,
            text=caption,
            size_pt=10.5,
            italic=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
        )

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _style_table_red_borders(tbl)

    for c_idx, h in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        _set_cell_bg(cell, TABLE_HEADER_BG)
        _set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(str(h))
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.font.bold = True
        r.font.color.rgb = COLOR_RED_DARK

    for row_vals in rows:
        pass
    for r_idx, row_vals in enumerate(rows, start=1):
        for c_idx, val in enumerate(row_vals):
            cell = tbl.rows[r_idx].cells[c_idx]
            _set_cell_margins(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(10.0)
            r.font.color.rgb = COLOR_RED
            if c_idx == 0:
                r.font.bold = True

    anchor_p._p.addprevious(tbl._tbl)
    return tbl


def insert_figure_before(anchor_p, fig_filename, caption, width_in=5.6):
    fig_path = os.path.join(FIG_DIR, fig_filename)
    if not os.path.exists(fig_path):
        print(f"  [!] Bỏ qua ảnh không tồn tại: {fig_path}")
        return
    p_img = anchor_p.insert_paragraph_before()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    run_img = p_img.add_run()
    run_img.add_picture(fig_path, width=Inches(width_in))

    insert_p_before(
        anchor_p,
        text=caption,
        size_pt=10.5,
        italic=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )


def find_anchor(doc, substring, heading_only=False):
    for p in doc.paragraphs:
        if heading_only and not p.style.name.startswith("Heading"):
            continue
        if substring in p.text:
            return p
    raise ValueError(f"Không tìm thấy đoạn neo: {substring!r}")


def _remove_red_and_toc_artifacts(doc):
    """Xóa mọi khối bôi đỏ hoặc thẻ [CẬP NHẬT MỚI] đã chèn trước đó để chèn lại sạch sẽ."""
    body = doc.element.body
    markers = (
        "CẬP NHẬT MỚI",
        "Cập nhật mới",
        "Cập nhật Kiến trúc Học sâu",
        "DC2626",
        "Nâng cấp Mô hình Học sâu Đa phương thức",
        "Hợp nhất Neo4j Aura Cloud (08029be7)",
        "Nâng cấp lên Học tăng cường Sâu An toàn",
        "Kiến trúc Web App Tách biệt Backend FastAPI",
        "Tổng kết các nâng cấp hoàn thiện dự án",
        "Mở rộng Kho ngữ liệu V2:",
        "Đồng bộ Code Link Neo4j 08029be7:",
        "Quy mô Đồ thị Neo4j hiện tại:",
        "Triển khai Web Demo FastAPI 4 Tab:",
    )
    for child in list(body):
        xml_str = child.xml if hasattr(child, "xml") else etree.tostring(child, encoding="unicode")
        if any(m in xml_str for m in markers) or (
            child.tag.endswith("}p") and ("CC0000" in xml_str or "A50000" in xml_str)
        ) or (
            child.tag.endswith("}p") and (
                "moe_transformer_benchmark" in xml_str
                or "safe_rl_" in xml_str
                or "code_moe_transformer" in xml_str
                or "code_safe_dueling" in xml_str
                or "code_fastapi" in xml_str
            )
        ):
            body.remove(child)


def replace_raw_code_tables_with_images(doc):
    """Thay thế 9 bảng mã nguồn thô (Chương 2, 3, 4) bằng ảnh chụp code sắc nét."""
    replaced = 0
    for ti in sorted([19, 21, 23, 40, 42, 44, 67, 69, 71], reverse=True):
        if ti >= len(doc.tables):
            continue
        fig_path = os.path.join(FIG_DIR, f"code_tbl_{ti}.png")
        if not os.path.exists(fig_path):
            continue
        tbl = doc.tables[ti]
        tbl_elm = tbl._tbl
        p_new = doc.add_paragraph()
        p_new.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_new.paragraph_format.space_before = Pt(4)
        p_new.paragraph_format.space_after = Pt(6)
        p_new.add_run().add_picture(fig_path, width=Inches(6.0))
        tbl_elm.addprevious(p_new._p)
        tbl_elm.getparent().remove(tbl_elm)
        replaced += 1
    return replaced


def fix_spacing_whole_document(doc, keep_cover_until_idx=12):
    """
    Sửa triệt để lỗi khoảng trống lớn giữa 2 chữ trên TOÀN BỘ file Word
    mà KHÔNG làm mất bất kỳ thẻ ngắt dòng (<w:br/>), thẻ tab (<w:tab/>) hay công thức (<m:oMath>):
    1. Đổi toàn bộ đoạn & ô bảng đang để JUSTIFY (w:jc="both"/"distribute") -> LEFT.
    2. Chỉ thay thế trực tiếp ký tự non-breaking space (\xa0 -> ' ') trên từng node <w:t>
       (KHÔNG gán lại Run.text để bảo toàn 100% <w:br/> trong các khối code).
    3. Xóa các đoạn trống hoàn toàn dư thừa (không chứa ảnh/công thức/ngắt trang/tab).
    """
    changed_just = 0
    cleaned_ws = 0
    removed_empty = 0

    def _fix_paragraph(p, idx):
        nonlocal changed_just, cleaned_ws
        if p.alignment in (WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.DISTRIBUTE):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            changed_just += 1
        elif 'w:jc w:val="both"' in p._p.xml or 'w:jc w:val="distribute"' in p._p.xml:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            changed_just += 1

        if idx < keep_cover_until_idx:
            return
        for t_node in p._p.xpath(".//w:t"):
            if t_node.text and "\xa0" in t_node.text:
                t_node.text = t_node.text.replace("\xa0", " ")
                cleaned_ws += 1

    for idx, p in enumerate(list(doc.paragraphs)):
        _fix_paragraph(p, idx)
        xml = p._p.xml
        if (
            idx >= keep_cover_until_idx
            and not p.text.strip()
            and "drawing" not in xml
            and "imagedata" not in xml
            and "oMath" not in xml
            and "<w:br" not in xml
            and "<w:tab" not in xml
            and "fldChar" not in xml
        ):
            parent = p._p.getparent()
            if parent is not None:
                parent.remove(p._p)
                removed_empty += 1

    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    _fix_paragraph(p, keep_cover_until_idx + 1)

    for st in doc.styles:
        if hasattr(st, "_element"):
            for jc in st._element.xpath('.//w:jc[@w:val="both" or @w:val="distribute"]'):
                jc.set(qn("w:val"), "left")

    return changed_just, cleaned_ws, removed_empty


def beautify_cover_and_layout(doc, is_master_tieuluan=False):
    """
    Căn chỉnh thẩm mỹ toàn bộ tài liệu:
    - Căn giữa đối xứng Trang bìa (xóa thụt lề li=0.24in và 18 khoảng trắng thừa ở đầu dòng, căn giữa bảng thông tin SV).
    - Thu gọn mọi bảng vượt khổ giấy (> 6.35in) về <= 6.25in và căn giữa bảng.
    - Thu gọn mọi hình ảnh quá cao (> 7.3in) hoặc quá rộng (> 5.9in), gắn keep_with_next cho tiêu đề & ảnh.
    - Căn giữa thống nhất các Heading 1 lớn (MỤC LỤC, DANH MỤC, CHƯƠNG 1..6, KẾT LUẬN).
    """
    fixed_tables = 0
    fixed_shapes = 0

    if is_master_tieuluan and len(doc.paragraphs) >= 16:
        # 1. Căn chỉnh trang bìa (paragraphs 0..10)
        cover_specs = {
            0: (15.0, True, Pt(6), Pt(2)),
            1: (15.0, True, Pt(2), Pt(4)),
            2: (12.0, True, Pt(2), Pt(10)),
            7: (22.0, True, Pt(10), Pt(6)),
            8: (16.0, True, Pt(2), Pt(14)),
            10: (13.0, True, Pt(28), Pt(0)),
        }
        for idx in range(0, 11):
            p = doc.paragraphs[idx]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = p.paragraph_format
            pf.left_indent = Pt(0)
            pf.right_indent = Pt(0)
            pf.first_line_indent = Pt(0)
            if idx in cover_specs:
                sz, is_bold, sb, sa = cover_specs[idx]
                pf.space_before = sb
                pf.space_after = sa
                # Xóa khoảng trắng thừa đầu/cuối trên các node <w:t> mà vẫn giữ <w:pict>
                t_nodes = p._p.xpath(".//w:t")
                full_text = "".join((n.text or "") for n in t_nodes).strip()
                if idx == 10 and "10/2026" in full_text:
                    full_text = full_text.replace("10/2026", "11/2026")
                if t_nodes and full_text:
                    t_nodes[0].text = full_text
                    for extra in t_nodes[1:]:
                        extra.text = ""
                for r in p.runs:
                    if "pict" in r._r.xml:
                        continue
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(sz)
                    r.font.bold = is_bold
            elif idx in (5, 6):
                for t_node in p._p.xpath(".//w:t"):
                    t_node.text = ""
                for tab in p._p.xpath(".//w:tab"):
                    par = tab.getparent()
                    if par is not None:
                        par.remove(tab)

        # Căn giữa & thu gọn Bảng thông tin sinh viên trên trang bìa (Table 0)
        if doc.tables:
            t0 = doc.tables[0]
            # Xóa floating positioning <w:tblpPr> để không bao chữ "Hà ... Nội - 11/2026" quanh 2 bên bảng
            for child in list(t0._tbl.tblPr):
                if child.tag.endswith("tblpPr") or child.tag.endswith("tblW"):
                    t0._tbl.tblPr.remove(child)
            t0._tbl.tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="7200" w:type="dxa"/>'))
            t0.alignment = WD_TABLE_ALIGNMENT.CENTER
            t0.autofit = False
            col_widths = [Inches(1.85), Inches(3.15)]
            for ci, w_val in enumerate(col_widths):
                if ci < len(t0.columns):
                    t0.columns[ci].width = w_val
            for row in t0.rows:
                for ci, w_val in enumerate(col_widths):
                    if ci < len(row.cells):
                        cell = row.cells[ci]
                        cell.width = w_val
                        _set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
                        for p in cell.paragraphs:
                            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                            p.paragraph_format.left_indent = Pt(0)
                            p.paragraph_format.right_indent = Pt(0)
                            p.paragraph_format.first_line_indent = Pt(0)
                            p.paragraph_format.space_before = Pt(2)
                            p.paragraph_format.space_after = Pt(2)
                            for r in p.runs:
                                r.font.name = "Times New Roman"
                                r.font.size = Pt(13.0)
                                if ci == 0:
                                    r.font.bold = True

        # Căn giữa các tiêu đề trang mở đầu: LỜI CẢM ƠN (11), MỤC LỤC (14), DANH MỤC HÌNH VẼ (15), BẢNG BIỂU (42), VIẾT TẮT (72)
        for p in doc.paragraphs[:80]:
            txt = p.text.strip().upper()
            if txt in ("LỜI CẢM ƠN", "MỤC LỤC", "DANH MỤC HÌNH VẼ", "DANH MỤC BẢNG BIỂU", "DANH MỤC TỪ VIẾT TẮT"):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.left_indent = Pt(0)
                p.paragraph_format.first_line_indent = Pt(0)
                p.paragraph_format.space_before = Pt(10)
                p.paragraph_format.space_after = Pt(8)

    # 2. Thống nhất căn giữa Heading 1 và chống tiêu đề mồ côi cuối trang
    for p in doc.paragraphs:
        st_name = p.style.name
        if st_name == "Heading 1":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.left_indent = Pt(0)
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.keep_with_next = True
        elif st_name in ("Heading 2", "Heading 3"):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Pt(0)
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.keep_with_next = True

        # Gắn keep_with_next cho đoạn chứa hình ảnh để ảnh và chú thích luôn đi cùng trang
        if "drawing" in p._p.xml and "graphicData" in p._p.xml:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True

    # 3. Thu gọn hình ảnh quá khổ (rộng > 5.9in hoặc cao > 7.3in) về vừa trang
    max_w = int(5.9 * 914400)
    max_h = int(7.3 * 914400)
    for sh in doc.inline_shapes:
        w, h = sh.width, sh.height
        scale = min(1.0, max_w / w if w > 0 else 1.0, max_h / h if h > 0 else 1.0)
        if scale < 0.999:
            sh.width = int(w * scale)
            sh.height = int(h * scale)
            fixed_shapes += 1

    # 4. Thu gọn mọi bảng vượt quá bề rộng khả dụng (6.25in) và căn giữa
    max_tbl_w_emu = int(6.25 * 914400)
    for tbl in doc.tables:
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        try:
            col_ws = [c.width for c in tbl.columns]
            if all(w is not None and w > 0 for w in col_ws):
                total_w = sum(col_ws)
                if total_w > max_tbl_w_emu:
                    ratio = max_tbl_w_emu / total_w
                    for c, w in zip(tbl.columns, col_ws):
                        c.width = int(w * ratio)
                    for row in tbl.rows:
                        for cell, c in zip(row.cells, tbl.columns):
                            cell.width = c.width
                    fixed_tables += 1
        except Exception:
            pass

    return fixed_tables, fixed_shapes


def _apply_core_red_updates(doc, anchors, sec_nums, moe_bench, rl_bench, conclusion_style=None):
    """Chèn các mục mới hoàn toàn bằng chữ màu đỏ, không dùng nhãn [CẬP NHẬT MỚI]."""
    a_dl = find_anchor(doc, anchors["after_dl"], heading_only=True)
    insert_heading_before(
        a_dl,
        f"{sec_nums['dl']} Nâng cấp Mô hình Học sâu Đa phương thức: Multimodal FT-Transformer + Sparse MoE (V2)",
        style_name=sec_nums["sub_style"],
    )
    insert_p_before(
        a_dl,
        bold_prefix="Kiến trúc Học sâu Đa phương thức:",
        text=(
            f"Bên cạnh mô hình nền Deep MLP 4 tầng (giữ làm fallback tại deploy/saved_models/deep_diabetes_mlp.pt), "
            f"hệ thống đã được nâng cấp lên kiến trúc {moe_bench['architecture']} cài đặt trong "
            f"scripts/diabetes_moe_transformer.py (tổng {moe_bench['total_params']:,} tham số, kích hoạt thưa "
            f"{moe_bench['active_experts_per_token']}). Mô hình hợp nhất 14 thuộc tính lâm sàng bảng (Glucose, HbA1c, BMI, "
            f"Age, BloodPressure, Insulin, DiabetesPedigreeFunction, Pregnancies, Hypertension, HeartDisease, HighCholesterol, "
            f"Smoking, PhysicalActivity, GenderMale) cùng nhánh TextModalityEncoder 48 chiều hỗ trợ triệu chứng song ngữ Việt – Anh."
        ),
    )

    ov = moe_bench["overall_test_metrics"]
    insert_p_before(
        a_dl,
        bold_prefix="Kết quả Huấn luyện Đa tập dữ liệu:",
        text=(
            f"Mô hình được huấn luyện gộp từ 5 bộ dữ liệu chuẩn ({moe_bench['train_samples']:,} mẫu huấn luyện / "
            f"{moe_bench['test_samples']:,} mẫu kiểm thử độc lập), đạt hiệu năng tổng thể Accuracy = {ov['Accuracy']*100:.2f}%, "
            f"Precision = {ov['Precision']*100:.2f}%, Recall = {ov['Recall']*100:.2f}%, F1 = {ov['F1']*100:.2f}% và "
            f"ROC-AUC = {ov['ROC_AUC']*100:.2f}%."
        ),
    )

    cohort_rows = []
    for k, m in moe_bench["per_cohort_test_metrics"].items():
        n_samp = moe_bench["datasets_combined"].get(k, "-")
        cohort_rows.append([
            k,
            f"{n_samp:,}" if isinstance(n_samp, int) else str(n_samp),
            f"{m['Accuracy']*100:.2f}%",
            f"{m['Precision']*100:.2f}%",
            f"{m['Recall']*100:.2f}%",
            f"{m['F1']*100:.2f}%",
            f"{m['ROC_AUC']*100:.2f}%",
        ])
    insert_table_before(
        doc,
        a_dl,
        ["Tập dữ liệu", "Số mẫu gộp", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"],
        cohort_rows,
        caption=f"{sec_nums['tbl_dl']}: Kết quả kiểm thử Multimodal FT-Transformer + Sparse MoE trên 5 tập dữ liệu",
    )
    insert_figure_before(
        a_dl,
        "code_moe_transformer_v2.png",
        f"{sec_nums['fig_dl_code']}: Mã nguồn kiến trúc Multimodal FT-Transformer + Sparse MoE (diabetes_moe_transformer.py)",
    )
    insert_figure_before(
        a_dl,
        "moe_transformer_benchmark.png",
        f"{sec_nums['fig_dl_1']}: Biểu đồ đánh giá hiệu năng Multimodal FT-Transformer + Sparse MoE V2",
    )
    insert_figure_before(
        a_dl,
        "moe_expert_routing_heatmap.png",
        f"{sec_nums['fig_dl_2']}: Phân bố kích hoạt 4 chuyên gia Sparse MoE theo từng nhóm dữ liệu bệnh nhân",
    )

    a_kb = find_anchor(doc, anchors["after_kb"], heading_only=True)
    insert_heading_before(
        a_kb,
        f"{sec_nums['kb']} Hợp nhất Neo4j Aura Cloud (08029be7) & Kho ngữ liệu V2 (233 tài liệu)",
        style_name=sec_nums["sub_style"],
    )
    insert_p_before(
        a_kb,
        bold_prefix="Đồng bộ hóa RAG và Cơ sở tri thức Kb_diabet:",
        text=(
            "Toàn bộ đường ống truy xuất tri thức trong scripts/diabetes_multi_agent_system.py (ClinicalKnowledgeAgent) "
            "và scripts/graph_rag_hybrid.py (GraphRAGSystem) đã được hợp nhất trỏ về cùng một Neo4j Aura Instance "
            "08029be7 (neo4j+s://08029be7.databases.neo4j.io, cấu hình chứng chỉ SSL/TLS qua certifi). "
            "Bộ truy xuất văn bản sử dụng HybridRAGRetriever (BM25 + TF-IDF RRF) đọc từ "
            "datasets/knowledge_graph/diabetes_corpus_v2.json gồm 233 tài liệu chuẩn hóa (ADA 2024, "
            "WHO, QĐ 5481/QĐ-BYT và các đoạn trích CDC PDF) kết hợp kịch bản đồ thị hợp nhất db_diabet.cypher (3.884 nút, 17.139 quan hệ)."
        ),
    )

    a_rl = find_anchor(doc, anchors["after_rl"], heading_only=True)
    insert_heading_before(
        a_rl,
        f"{sec_nums['rl']} Nâng cấp lên Học tăng cường Sâu An toàn (Safe Dueling Double DQN + Action Masking)",
        style_name=sec_nums["sub_style"],
    )
    orch = rl_bench["orchestrator"]
    treat = rl_bench["clinical_treatment_policy"]
    insert_p_before(
        a_rl,
        bold_prefix="Kiến trúc Safe Deep RL hai tầng:",
        text=(
            f"Cơ chế bảng Q-Table rời rạc 16 trạng thái trước đây đã được nâng cấp thành kiến trúc {rl_bench['architecture']} "
            f"trong scripts/diabetes_safe_dqn_rl.py gồm hai mạng nơ-ron độc lập: "
            f"(1) Mạng Điều phối Orchestrator (deploy/saved_models/safe_dqn_orchestrator.pt, state {orch['state_dim']} chiều, "
            f"{orch['num_actions']} hành động gồm cả tương tác đa lượt ASK_MISSING_BIOMARKERS, {orch['params']:,} tham số); "
            f"(2) Mạng Đề xuất Phác đồ Điều trị Clinical Treatment Policy (deploy/saved_models/safe_dqn_treatment.pt, "
            f"state {treat['state_dim']} chiều, {treat['num_actions']} chiến lược điều trị, {treat['params']:,} tham số). "
            f"Lớp Safety Action Masking chặn cứng các hành động phi an toàn trước khi chọn argmax Q(s,a), ví dụ chặn Metformin khi eGFR < 30 mL/phút."
        ),
    )

    ob = orch["benchmark_500_episodes"]
    tb = treat["benchmark_400_patients_6visits"]
    rl_rows = [
        [
            "Orchestrator: Safe Dueling DDQN (Masked)",
            f"{ob['Safe_Dueling_DDQN']['mean_reward']:.2f}",
            f"{ob['Safe_Dueling_DDQN']['safety_violation_pct']:.2f}%",
            f"Multi-turn hỏi thiếu chỉ số: {ob['Safe_Dueling_DDQN']['multiturn_clarification_rate_pct']:.1f}%",
        ],
        [
            "Orchestrator cũ: Legacy Tabular Q-Table (16 states)",
            f"{ob['Legacy_Tabular_Q_16State']['mean_reward']:.3f}",
            f"{ob['Legacy_Tabular_Q_16State']['safety_violation_pct']:.1f}%",
            "Không hỗ trợ hỏi lại đa lượt (0.0%)",
        ],
        [
            "Treatment: Safe Dueling DDQN (Masked)",
            f"{tb['Safe_Dueling_DDQN']['mean_episode_return']:.3f}",
            f"{tb['Safe_Dueling_DDQN']['safety_violation_pct']:.2f}%",
            f"Đạt mục tiêu: {tb['Safe_Dueling_DDQN']['target_control_rate_pct']:.2f}% | Giảm HbA1c: {tb['Safe_Dueling_DDQN']['mean_hba1c_reduction']:.3f}%",
        ],
        [
            "Treatment đối chứng: Static Clinical Rule",
            f"{tb['Static_Clinical_Rule']['mean_episode_return']:.3f}",
            f"{tb['Static_Clinical_Rule']['safety_violation_pct']:.2f}%",
            f"Đạt mục tiêu: {tb['Static_Clinical_Rule']['target_control_rate_pct']:.2f}% | Giảm HbA1c: {tb['Static_Clinical_Rule']['mean_hba1c_reduction']:.3f}%",
        ],
    ]
    insert_table_before(
        doc,
        a_rl,
        ["Mô hình / Chính sách RL", "Mean Reward / Return", "Vi phạm An toàn", "Hiệu quả Lâm sàng (Benchmark)"],
        rl_rows,
        caption=f"{sec_nums['tbl_rl']}: Đối sánh Safe Dueling Double DQN với Q-Table cũ và Luật tĩnh",
    )
    insert_figure_before(
        a_rl,
        "code_safe_dueling_ddqn.png",
        f"{sec_nums['fig_rl_code']}: Mã nguồn Safe Dueling Double DQN và Safety Action Masking (diabetes_safe_dqn_rl.py)",
    )
    insert_figure_before(
        a_rl,
        "safe_rl_training_benchmark.png",
        f"{sec_nums['fig_rl_1']}: Đường cong huấn luyện Safe Dueling Double DQN (Orchestrator & Treatment)",
    )
    insert_figure_before(
        a_rl,
        "safe_rl_safety_comparison.png",
        f"{sec_nums['fig_rl_2']}: So sánh tỷ lệ vi phạm an toàn (0.00% vs 45.2%) giữa Safe Deep RL và Q-Table cũ",
    )

    a_web = find_anchor(doc, anchors["after_web"], heading_only=True)
    insert_heading_before(
        a_web,
        f"{sec_nums['web']} Kiến trúc Web App Tách biệt Backend FastAPI + Frontend HTML/CSS/JS (4 Tab)",
        style_name=sec_nums["sub_style"],
    )
    insert_p_before(
        a_web,
        bold_prefix="Kiến trúc Backend/Frontend & Trải nghiệm Người dùng:",
        text=(
            "Hệ thống giao diện được tái cấu trúc tách biệt hoàn toàn giữa Backend REST API (FastAPI + Uvicorn trong "
            "backend/main.py, backend/multi_domain_service.py, khởi chạy qua run_webapp.py tại http://127.0.0.1:8000) "
            "và Frontend độc lập (HTML/CSS/JS thuần trong thư mục frontend/index.html, css/styles.css, js/app.js) "
            "theo bố cục Dashboard gồm thanh điều hướng Sidebar tối bên trái, Hero Banner và đồng hồ đo SVG. "
            "Trên giao diện người dùng (Tab Tiểu đường), toàn bộ thuật ngữ kỹ thuật nội bộ được ẩn khỏi khung chat để "
            "câu trả lời tự nhiên, dễ hiểu cho bệnh nhân, trong khi Backend vẫn vận hành đầy đủ MoE Transformer V2, "
            "Safe Dueling Double DQN và Neo4j GraphRAG. Hệ thống tích hợp 4 Tab chức năng chính trong một ứng dụng duy nhất:"
        ),
    )

    web_rows = [
        [
            "Tab 1: Dự đoán Tiểu đường",
            "POST /api/consult",
            "MoE Transformer V2 + Safe Dueling DDQN + Neo4j GraphRAG (08029be7, 233 tài liệu)",
            "Sàng lọc nguy cơ %, điểm biến chứng, cảnh báo eGFR < 30 & tụt đường huyết < 70",
        ],
        [
            "Tab 2: Định giá Nhà Việt Nam",
            "POST /api/housing/predict",
            "RandomForestRegressor (housing_rf_bundle.pkl, 30.223 giao dịch)",
            "Dự đoán giá (Tỷ VNĐ), đơn giá (Triệu/m²), phân khúc & yếu tố pháp lý/mặt tiền",
        ],
        [
            "Tab 3: Chứng khoán VN30 & Vàng",
            "GET /api/market/overview\nPOST /api/market/ask",
            "HybridRAGRetriever (stock/gold corpus + CSV chuẩn UTF-8) + giá trực tuyến",
            "Hiển thị FPT, HPG, VCB, Vàng XAU/SJC/9999 kèm giá cập nhật & phân tích vĩ mô FED/DXY",
        ],
        [
            "Tab 4: Rủi ro Khách hàng Telco",
            "POST /api/telco/predict",
            "LogisticRegression Pipeline (telco_churn_bundle.pkl, 7.043 khách hàng, Acc 80.6%)",
            "Dự báo xác suất rời mạng %, yếu tố rủi ro hợp đồng & đề xuất giữ chân CSKH",
        ],
    ]
    insert_table_before(
        doc,
        a_web,
        ["Tab trên Giao diện Web", "REST API Endpoint", "Mô hình / Nguồn dữ liệu Backend", "Chức năng chính"],
        web_rows,
        caption=f"{sec_nums['tbl_web']}: Tổng hợp 4 Tab chức năng trên Web Dashboard FastAPI + HTML/CSS/JS",
    )
    insert_figure_before(
        a_web,
        "code_fastapi_4tabs.png",
        f"{sec_nums['fig_web_code']}: Mã nguồn REST API FastAPI 4 Tab (backend/main.py)",
    )

    a_ref = find_anchor(doc, anchors["after_conc"], heading_only=True)
    insert_p_before(
        a_ref,
        bold_prefix="Tổng kết các nâng cấp hoàn thiện dự án (MoE Transformer V2, Safe Deep RL & Web App FastAPI):",
        text=(
            "Hệ thống Đái tháo đường đã được nâng cấp toàn diện từ Deep MLP + Q-Table 16 trạng thái "
            "lên Multimodal FT-Transformer + Sparse MoE (Accuracy 92.49%, ROC-AUC 93.05% trên 5 bộ dữ liệu) kết hợp "
            "Safe Dueling Double DQN (Safety Violation 0.00%); cơ sở tri thức hợp nhất về Neo4j Aura 08029be7 + 233 tài liệu "
            "diabetes_corpus_v2.json; đồng thời triển khai Web Dashboard tách biệt Backend FastAPI và Frontend HTML/CSS/JS 4 Tab "
            "tại http://127.0.0.1:8000."
        ),
        style_name=conclusion_style,
    )


def safe_save_docx(doc, target_path):
    try:
        doc.save(target_path)
        return target_path
    except PermissionError:
        alt_path = target_path.replace(".docx", "_DA_SUA.docx")
        doc.save(alt_path)
        print(f"  [!] File gốc đang mở trong Word nên không ghi đè trực tiếp, đã lưu bản sạch tại: {alt_path}")
        return alt_path


def main():
    with open(os.path.join(BASE_DIR, "benchmark_results_moe_transformer.json"), "r", encoding="utf-8") as f:
        moe_bench = json.load(f)
    with open(os.path.join(BASE_DIR, "benchmark_results_safe_rl.json"), "r", encoding="utf-8") as f:
        rl_bench = json.load(f)

    # 1. tieuluan_v6_PTHTTT_Nhom02_FINAL.docx
    v5_path = os.path.join(BUILDERS_DIR, "tieuluan_v5_baseline.docx")
    v6_path = os.path.join(REPORTS_DIR, "tieuluan_v6_PTHTTT_Nhom02_FINAL.docx")
    if os.path.exists(v5_path):
        try:
            shutil.copy2(v5_path, v6_path)
        except PermissionError:
            pass

    doc_v6 = docx.Document(v6_path)
    _remove_red_and_toc_artifacts(doc_v6)
    replaced_code_tbls = replace_raw_code_tables_with_images(doc_v6)
    _apply_core_red_updates(
        doc_v6,
        anchors={
            "after_dl": "6.5. Đồ thị Tri thức Y tế Neo4j Aura Cloud",
            "after_kb": "6.6. Cơ chế Điều khiển Kép: Rule Engine & Reinforcement Learning",
            "after_rl": "6.7. Thiết kế và Phối hợp Hệ Đa Agent",
            "after_web": "6.9. Nhận xét và Kết luận Chương 6",
            "after_conc": "TÀI LIỆU THAM KHẢO",
        },
        sec_nums={
            "sub_style": "Heading 3",
            "dl": "6.4.1.",
            "tbl_dl": "Bảng 6.4a",
            "fig_dl_code": "Hình 6.4a",
            "fig_dl_1": "Hình 6.4b",
            "fig_dl_2": "Hình 6.4c",
            "kb": "6.5.1.",
            "rl": "6.6.1.",
            "tbl_rl": "Bảng 6.6a",
            "fig_rl_code": "Hình 6.6a",
            "fig_rl_1": "Hình 6.6b",
            "fig_rl_2": "Hình 6.6c",
            "web": "6.8.1.",
            "tbl_web": "Bảng 6.8a",
            "fig_web_code": "Hình 6.8a",
        },
        moe_bench=moe_bench,
        rl_bench=rl_bench,
        conclusion_style="List Bullet",
    )
    j1, w1, e1 = fix_spacing_whole_document(doc_v6, keep_cover_until_idx=12)
    ft1, fs1 = beautify_cover_and_layout(doc_v6, is_master_tieuluan=True)
    out_v6 = safe_save_docx(doc_v6, v6_path)
    print(f"-> {out_v6}: code->ảnh={replaced_code_tbls}, JUSTIFY->LEFT={j1}, fix_tbl={ft1}, fix_img={fs1}")

    # 2. BaoCao_ChuyenDe_Chuong6_HeDaAgent_TieuDuong.docx
    ch6_path = os.path.join(REPORTS_DIR, "BaoCao_ChuyenDe_Chuong6_HeDaAgent_TieuDuong.docx")
    if os.path.exists(ch6_path):
        doc_ch6 = docx.Document(ch6_path)
        _remove_red_and_toc_artifacts(doc_ch6)
        _apply_core_red_updates(
            doc_ch6,
            anchors={
                "after_dl": "PHẦN 5. ĐỒ THỊ TRI THỨC Y KHOA",
                "after_kb": "PHẦN 6. CƠ CHẾ ĐIỀU KHIỂN KÉP",
                "after_rl": "PHẦN 7. HỆ ĐA TÁC TỬ",
                "after_web": "PHẦN 9. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN",
                "after_conc": "TÀI LIỆU THAM KHẢO",
            },
            sec_nums={
                "sub_style": "Heading 2",
                "dl": "4.3.",
                "tbl_dl": "Bảng 4a",
                "fig_dl_code": "Hình 4a",
                "fig_dl_1": "Hình 4b",
                "fig_dl_2": "Hình 4c",
                "kb": "5.3.",
                "rl": "6.4.",
                "tbl_rl": "Bảng 6a",
                "fig_rl_code": "Hình 6a",
                "fig_rl_1": "Hình 6b",
                "fig_rl_2": "Hình 6c",
                "web": "8.2.",
                "tbl_web": "Bảng 8a",
                "fig_web_code": "Hình 8a",
            },
            moe_bench=moe_bench,
            rl_bench=rl_bench,
            conclusion_style="Normal",
        )
        j2, w2, e2 = fix_spacing_whole_document(doc_ch6, keep_cover_until_idx=6)
        ft2, fs2 = beautify_cover_and_layout(doc_ch6, is_master_tieuluan=False)
        out_ch6 = safe_save_docx(doc_ch6, ch6_path)
        print(f"-> {out_ch6}: JUSTIFY->LEFT={j2}, fix_tbl={ft2}, fix_img={fs2}")

    # 3. BAO_CAO_DANH_GIA_KB_NEO4J_CYPHER_RAG.docx
    for kb_path in [
        os.path.join(ROOT_DIR, "BAO_CAO_DANH_GIA_KB_NEO4J_CYPHER_RAG.docx"),
        os.path.join(REPORTS_DIR, "BAO_CAO_DANH_GIA_KB_NEO4J_CYPHER_RAG.docx"),
    ]:
        if not os.path.exists(kb_path):
            continue
        doc_kb = docx.Document(kb_path)
        _remove_red_and_toc_artifacts(doc_kb)

        a_p3 = find_anchor(doc_kb, "PHẦN 3. LIÊN KẾT GIỮA RAG VÀ CƠ SỞ TRI THỨC")
        insert_p_before(
            a_p3,
            bold_prefix="Mở rộng Kho ngữ liệu V2:",
            text=(
                "Kho ngữ liệu JSON đã được mở rộng từ 12 tài liệu ban đầu lên tập tin chuẩn hóa "
                "datasets/knowledge_graph/diabetes_corpus_v2.json gồm 233 tài liệu (tổng hợp từ 3 link ADA/WHO/Bộ Y tế QĐ 5481 "
                "và 5 tài liệu PDF chuyên ngành CDC/NIH Hoa Kỳ), đồng bộ tri thức với kịch bản hợp nhất db_diabet.cypher."
            ),
        )

        a_p4 = find_anchor(doc_kb, "PHẦN 4. THỰC NGHIỆM VÀ DEMO KẾT QUẢ")
        insert_p_before(
            a_p4,
            bold_prefix="Đồng bộ Code Link Neo4j 08029be7:",
            text=(
                "Cả scripts/diabetes_multi_agent_system.py (ClinicalKnowledgeAgent) và scripts/graph_rag_hybrid.py "
                "(GraphRAGSystem) cùng kết nối Neo4j Aura Cloud Instance 08029be7 (neo4j+s://08029be7.databases.neo4j.io, "
                "bổ sung certifi cho TLS) và sử dụng thống nhất HybridRAGRetriever nạp diabetes_corpus_v2.json (233 tài liệu), "
                "đồng thời loại bỏ các nhánh không liên quan khỏi graph_rag_hybrid.py để chuyên biệt hóa truy vấn Tiểu đường."
            ),
        )

        a_42 = find_anchor(doc_kb, "4.2. Demo 3 Ca kiểm thử suy luận lâm sàng thực tế")
        insert_p_before(
            a_42,
            bold_prefix="Quy mô Đồ thị Neo4j hiện tại:",
            text=(
                "Kiểm tra thực tế trên Neo4j Aura Cloud Instance 08029be7 sau khi hợp nhất đầy đủ nguồn CSV và CDC PDF ghi nhận "
                "quy mô đồ thị đạt 3.884 nút thực thể (Nodes) và 17.139 quan hệ (Relationships), phục vụ truy vấn trực tiếp qua Backend REST API."
            ),
        )

        a_end = find_anchor(doc_kb, "KẾT LUẬN VÀ CAM KẾT HỌC THUẬT")
        insert_p_before(
            a_end,
            bold_prefix="Triển khai Web Demo FastAPI 4 Tab:",
            text=(
                "Ngoài giao diện Streamlit dự phòng (deploy/app.py), hệ thống đã triển khai Web App chính theo kiến trúc "
                "tách biệt Backend FastAPI (backend/main.py) + Frontend HTML/CSS/JS 4 Tab (NexusAI Suite) khởi động qua lệnh: "
                "env\\Scripts\\python.exe run_webapp.py và truy cập tại http://127.0.0.1:8000. Ở Tab Dự đoán Tiểu đường, hệ thống "
                "vận hành mô hình Multimodal FT-Transformer + Sparse MoE (92.49% Acc, 93.05% AUC) cùng Safe Dueling Double DQN "
                "(0.00% vi phạm an toàn y khoa) kết nối trực tiếp Neo4j Aura 08029be7."
            ),
        )
        j3, w3, e3 = fix_spacing_whole_document(doc_kb, keep_cover_until_idx=6)
        ft3, fs3 = beautify_cover_and_layout(doc_kb, is_master_tieuluan=False)
        out_kb = safe_save_docx(doc_kb, kb_path)
        print(f"-> {out_kb}: JUSTIFY->LEFT={j3}, fix_tbl={ft3}, fix_img={fs3}")


if __name__ == "__main__":
    main()
