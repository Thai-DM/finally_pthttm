# -*- coding: utf-8 -*-
"""Entry point: Build PTIT Project Report (.docx & .pdf) specifically for this project."""

import os
import sys
import io

if sys.platform == "win32":
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
    except Exception:
        pass

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

import fitz
import win32com.client
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

from report_style import (
    BASE_DIR,
    ProjectReportBuilder,
    create_ptit_document,
    add_ptit_project_cover,
    configure_headers_and_footers,
    add_toc_and_figure_placeholders,
    COLOR_TEXT,
)
from sec_ch1_ch2_theory import build_ch1_and_ch2
from sec_ch3_ch4_design_flow import build_ch3_and_ch4
from sec_ch5_ch6_impl_eval import build_ch5_ch6_and_refs


def populate_figure_list(doc, anchor_p, figure_entries):
    """Insert formatted List of Figures right after DANH MỤC HÌNH ẢNH heading."""
    insert_after = anchor_p._p
    for cap in figure_entries:
        p_new = doc.add_paragraph()
        p_new.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_new.paragraph_format.space_before = Pt(2)
        p_new.paragraph_format.space_after = Pt(2)
        p_new.paragraph_format.left_indent = Pt(12)
        r = p_new.add_run(cap)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        r.font.color.rgb = COLOR_TEXT
        # Move newly created paragraph immediately after anchor_p
        doc._body._body.remove(p_new._p)
        insert_after.addnext(p_new._p)
        insert_after = p_new._p


def main():
    fig_dir = os.path.join(BASE_DIR, "figures")
    out_docx = os.path.join(
        BASE_DIR, "reports", "BaoCao_Project_PTHTTT_HeDaTacTu_TieuDuong.docx"
    )
    out_pdf = os.path.join(
        BASE_DIR, "reports", "BaoCao_Project_PTHTTT_HeDaTacTu_TieuDuong.pdf"
    )

    doc = create_ptit_document()
    add_ptit_project_cover(doc)
    configure_headers_and_footers(doc)

    enricher = ProjectReportBuilder(doc, fig_dir)
    p_fig_anchor = add_toc_and_figure_placeholders(doc, enricher)

    build_ch1_and_ch2(enricher)
    build_ch3_and_ch4(enricher)
    build_ch5_ch6_and_refs(enricher)

    populate_figure_list(doc, p_fig_anchor, enricher.figure_entries)

    os.makedirs(os.path.dirname(out_docx), exist_ok=True)
    doc.save(out_docx)
    print(f"Saved DOCX: {out_docx} (figures={len(enricher.figure_entries)})")

    word = None
    try:
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        wdoc = word.Documents.Open(os.path.abspath(out_docx))
        for toc in wdoc.TablesOfContents:
            toc.Update()
        for fld in wdoc.Fields:
            fld.Update()
        # Save back to DOCX so TOC page numbers persist inside the .docx file too!
        wdoc.Save()
        wdoc.SaveAs(os.path.abspath(out_pdf), FileFormat=17)
        wdoc.Close(SaveChanges=False)
        word.Quit()
        word = None
        print(f"Updated TOC & exported PDF: {out_pdf}")

        pdf = fitz.open(out_pdf)
        print(f"Total PDF pages: {len(pdf)}")
        prev_dir = os.path.join(BASE_DIR, "scratch", "report_preview")
        os.makedirs(prev_dir, exist_ok=True)
        for pg_idx in [0, 1, 2, 3, len(pdf) - 6, len(pdf) - 4, len(pdf) - 2]:
            if 0 <= pg_idx < len(pdf):
                pix = pdf[pg_idx].get_pixmap(dpi=130)
                pix.save(os.path.join(prev_dir, f"page_{pg_idx+1:03d}.png"))
        pdf.close()
        print(f"Rendered preview PNGs in: {prev_dir}")
    except Exception as ex:
        print(f"Word COM error: {ex}")
        if word is not None:
            try:
                word.Quit()
            except Exception:
                pass
        raise


if __name__ == "__main__":
    main()

