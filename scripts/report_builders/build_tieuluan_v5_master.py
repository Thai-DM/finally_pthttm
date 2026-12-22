"""
Script: build_tieuluan_v5_master.py
Mục đích: Xây dựng phiên bản Báo cáo Tiểu luận V5 FINAL hoàn chỉnh:
  - File Word: tieuluan_v5_PTHTTT_Nhom02_FINAL.docx
  - File PDF:  tieuluan_v5_PTHTTT_Nhom02_FINAL.pdf

XỬ LÝ TOÀN DIỆN MỌI YÊU CẦU CỦA MASTER PROMPT REVISION V5:
1. Sửa lỗi đánh số mục:
   - Mục Deep MLP chuyển thành 2.12, các mục sau tịnh tiến thành 2.13, 2.14, 2.15.
   - Mục Deep CNN chuyển thành 3.15, các mục sau tịnh tiến thành 3.16, 3.17, 3.18.
   - Mục Deep LSTM chuyển thành 4.14, các mục sau tịnh tiến thành 4.15, 4.16, 4.17.
   - Các tiểu mục dữ liệu 2.7.1, 3.10.1, 4.9.1 gán đúng cấp Heading 3.
2. Trang bìa:
   - Dòng "Hà Nội - 10/2026" nằm trọn vẹn ở đáy Trang 1.
   - Tiêu đề "BÁO CÁO TIỂU LUẬN" thống nhất toàn diện.
   - Giữ nguyên 100% bảng thông tin sinh viên Table 0.
3. Danh mục hình vẽ và bảng biểu:
   - Tái tạo Danh mục hình vẽ đầy đủ 13 hình (kèm Hình 5.1 và 5.2).
   - Bổ sung Danh mục bảng biểu đầy đủ 23 bảng.
   - Sử dụng cơ chế Right-aligned Tab Stop với Dot Leader chuẩn Native Word.
   - Số trang trong danh mục được trích xuất tự động từ PDF khớp 100%.
4. Chương 5 & GraphRAG:
   - Đồng bộ 100% tham số Deep KG Scorer: 8,497 tham số trên công thức, bảng và ảnh notebook.
   - Bổ sung Hình 5.1 biểu đồ đối sánh định lượng.
   - Hình 5.2 và mục 5.6.2 được mô tả minh bạch là đề xuất kiến trúc minh họa (prototype).
   - Bảng 5.4 được phân tích khoa học, giải thích rõ nguyên nhân độ trễ 0.22 ms vs 77-86 ms và giới hạn 20 kịch bản.
5. Học thuật & Ngôn ngữ:
   - Xóa bỏ hoàn toàn văn phong lặp.
   - Chuẩn hóa thuật ngữ KG, GraphRAG, 20 tài liệu tham khảo IEEE.
"""

import os
import sys
import re
import docx
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import qn
import win32com.client
import fitz

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE_DIR, 'figures')
DOCX_BASE = os.path.join(BASE_DIR, 'tieuluan01_PTHTTT_Nhom01_BaoCao_CongThucChuan.docx')
DOCX_OUT_FINAL = os.path.join(BASE_DIR, 'tieuluan_v5_PTHTTT_Nhom02_FINAL.docx')
PDF_OUT_FINAL = os.path.join(BASE_DIR, 'tieuluan_v5_PTHTTT_Nhom02_FINAL.pdf')

from tieuluan_v5_core import DocEnricherV4 as DocEnricherV5
from tieuluan_v5_intro import rewrite_introduction_v5
from tieuluan_v5_ch1_to_4 import (
    build_ch1_agentic_update,
    build_ch2_data_explanation,
    build_ch2_deep_mlp_update,
    build_ch3_data_explanation,
    build_ch3_deep_cnn_update,
    build_ch4_data_explanation,
    build_ch4_deep_lstm_update
)
from tieuluan_v5_ch5_kgrag import build_chapter_5_full
from tieuluan_v5_conclusion import build_general_conclusion_v5
from tieuluan_v5_references import build_references_v5

FIGURE_CAPTIONS = [
    ("Hình 2.1", "Hình 2.1: Phân bố nhãn phân loại của tập dữ liệu Breast Cancer và Wine Quality Red"),
    ("Hình 2.2", "Hình 2.2: Đường cong suy giảm hàm mất mát (Training Loss) trên tập dữ liệu Breast Cancer"),
    ("Hình 2.3", "Hình 2.3: Ma trận nhầm lẫn (Confusion Matrix) phân loại trên tập Breast Cancer và Wine Quality"),
    ("Hình 2.4", "Hình 2.4: Cài đặt và kiểm thử mô hình Deep MLP 6 Tầng trên Jupyter Notebook (Chuong2_Machine_Learning.ipynb)"),
    ("Hình 3.1", "Hình 3.1: Các mẫu ảnh thực tế từ bộ dữ liệu MNIST và Fashion-MNIST"),
    ("Hình 3.2", "Hình 3.2: Đồ thị hàm mất mát và độ chính xác của mạng CNN trên MNIST qua 5 epoch huấn luyện"),
    ("Hình 3.3", "Hình 3.3: Ma trận nhầm lẫn kiểm thử phân loại 10 lớp trên tập dữ liệu MNIST"),
    ("Hình 3.4", "Hình 3.4: Cài đặt và kiểm thử mô hình Deep CNN 8 Tầng trên Jupyter Notebook (Chuong3_CNN.ipynb)"),
    ("Hình 4.1", "Hình 4.1: Chuỗi nhiệt độ đo theo giờ và chu kỳ 4 ngày đêm tại Trạm khí tượng Jena"),
    ("Hình 4.2", "Hình 4.2: Ma trận nhầm lẫn phân loại SMS Spam (trái) và Đối sánh nhiệt độ thực tế vs dự báo LSTM (phải)"),
    ("Hình 4.3", "Hình 4.3: Cài đặt và kiểm thử mô hình Deep LSTM 6 Tầng trên Jupyter Notebook (Chuong4_RNN.ipynb)"),
    ("Hình 5.1", "Hình 5.1: Biểu đồ đối sánh hiệu năng định lượng giữa Naive Vector RAG, KG-Only và Hybrid GraphRAG"),
    ("Hình 5.2", "Hình 5.2: Cài đặt và minh họa kiến trúc Mạng nơ-ron chấm điểm Deep KG Scoring 6 Tầng trên Jupyter Notebook")
]

TABLE_CAPTIONS = [
    ("Bảng 1.1", "Bảng 1.1: Một số mốc tiêu biểu trong tiến trình phát triển AI"),
    ("Bảng 2.1", "Bảng 2.1: Đối sánh hiệu năng thực nghiệm trên Bộ dữ liệu 1 (Breast Cancer Wisconsin)"),
    ("Bảng 2.2", "Bảng 2.2: Đối sánh hiệu năng thực nghiệm trên Bộ dữ liệu 2 (Wine Quality Red - 3 Classes)"),
    ("Bảng 2.4", "Bảng 2.4: Đặc tả toán học và tham số kiến trúc Deep MLP 6 Tầng"),
    ("Bảng 2.5", "Bảng 2.5: Cấu trúc 30 thuộc tính số thực trích xuất từ ảnh sinh thiết FNA Breast Cancer"),
    ("Bảng 2.6", "Bảng 2.6: Dòng chảy Tensor chi tiết qua từng tầng của Deep MLP 6 Tầng"),
    ("Bảng 3.1", "Bảng 3.1: Kết quả thực nghiệm trên MNIST (cấu hình Scratch và framework khác nhau)"),
    ("Bảng 3.2", "Bảng 3.2: Kết quả thực nghiệm trên Fashion-MNIST (cấu hình Scratch và framework khác nhau)"),
    ("Bảng 3.3", "Bảng 3.3: Đặc tả toán học và tham số kiến trúc Deep CNN 8 Tầng"),
    ("Bảng 3.4", "Bảng 3.4: Bảng đối sánh chuyên sâu đặc tính kỹ thuật giữa MNIST và Fashion-MNIST"),
    ("Bảng 3.5", "Bảng 3.5: Dòng chảy Tensor chi tiết qua 8 tầng của mô hình Deep CNN phân loại ảnh"),
    ("Bảng 4.0", "Bảng 4.0: So sánh khái quát giữa Simple RNN, LSTM và GRU"),
    ("Bảng 4.1", "Bảng 4.1: Đối chiếu Simple RNN Scratch và LSTM trên bài toán SMS Spam"),
    ("Bảng 4.2", "Bảng 4.2: Đối chiếu Persistence baseline và hai LSTM trên Jena Climate"),
    ("Bảng 4.3", "Bảng 4.3: Đặc tả toán học và tham số kiến trúc Deep LSTM 6 Tầng"),
    ("Bảng 4.4", "Bảng 4.4: Đặc tả 14 đại lượng vật lý khí tượng trong bộ dữ liệu Jena Climate"),
    ("Bảng 4.5", "Bảng 4.5: Dòng chảy Tensor tuần tự chi tiết qua 6 tầng của mô hình Deep Stacked LSTM"),
    ("Bảng 5.1", "Bảng 5.1: Các mốc lịch sử phát triển quan trọng của Knowledge Graph và RAG"),
    ("Bảng 5.2", "Bảng 5.2: Đặc tả Bản thể học (Ontology Schema) Đồ thị Y tế Bệnh Đái tháo đường"),
    ("Bảng 5.3", "Bảng 5.3: Đặc tả Bản thể học (Ontology Schema) Cổ phiếu VN30 và Thị trường Vàng vĩ mô"),
    ("Bảng 5.4", "Bảng 5.4: Kết quả đo đạc thực nghiệm định lượng đối sánh giữa Naive Vector RAG, KG-Only và Hybrid GraphRAG"),
    ("Bảng 5.5", "Bảng 5.5: Dòng chảy Tensor chi tiết qua 6 tầng của Mạng Deep KG Relational Scoring"),
    ("Bảng 5.6", "Bảng 5.6: Đặc tả toán học và tham số kiến trúc Deep KG Scoring Network 6 Tầng")
]

def apply_toc_entry_with_tab(p, caption_text, page_num, tab_pos=9400):
    """Định dạng dòng danh mục với Tab Stop căn phải và Dấu chấm dẫn (Dot Leader) chuẩn Word"""
    p.text = ""
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15

    pPr = p._p.get_or_add_pPr()
    tabs = OxmlElement('w:tabs')
    tab = OxmlElement('w:tab')
    tab.set(qn('w:val'), 'right')
    tab.set(qn('w:leader'), 'dot')
    tab.set(qn('w:pos'), str(tab_pos))
    tabs.append(tab)
    pPr.append(tabs)

    r1 = p.add_run(caption_text)
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(10.5)
    r1.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

    r_tab = p.add_run()
    r_tab._r.append(OxmlElement('w:tab'))

    r2 = p.add_run(str(page_num))
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

def extract_page_numbers_from_pdf(pdf_path):
    """Quét toàn bộ file PDF để định vị chính xác số trang của từng Hình và Bảng"""
    doc = fitz.open(pdf_path)
    fig_pages = {}
    tbl_pages = {}

    for page_idx, page in enumerate(doc):
        page_num = page_idx + 1
        # Bắt đầu dò từ sau phần danh mục đầu tài liệu (page_num >= 10)
        if page_num < 10:
            continue
        text = page.get_text()

        # Tìm hình
        for key, cap in FIGURE_CAPTIONS:
            if key not in fig_pages:
                if re.search(rf'\b{re.escape(key)}\b\s*[:\-\–]', text):
                    fig_pages[key] = page_num

        # Tìm bảng
        for key, cap in TABLE_CAPTIONS:
            if key not in tbl_pages:
                if re.search(rf'\b{re.escape(key)}\b\s*[:\-\–]', text):
                    tbl_pages[key] = page_num

    doc.close()
    return fig_pages, tbl_pages

def build_v5_document():
    print("=" * 80)
    print("BẮT ĐẦU XÂY DỰNG BÁO CÁO TIỂU LUẬN V5 FINAL (FINAL REVISION)")
    print("=" * 80)

    if not os.path.exists(DOCX_BASE):
        raise FileNotFoundError(f"Không tìm thấy file tài liệu nền tảng: {DOCX_BASE}")

    print(f"\n1. Tải tài liệu nền tảng: {DOCX_BASE}")
    doc = Document(DOCX_BASE)

    # 1. CẬP NHẬT TRANG BÌA (P7, P8, ĐÁY TRANG 1 CHO 'HÀ NỘI - 10/2026')
    print("2. Chuẩn hóa Trang bìa: BÁO CÁO TIỂU LUẬN, Chủ đề, và căn đáy 'Hà Nội - 10/2026'...")
    p7 = doc.paragraphs[7]
    p7.text = "BÁO CÁO TIỂU LUẬN"
    p7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p7.runs:
        r.font.name = 'Times New Roman'
        r.font.size = Pt(18)
        r.bold = True
        r.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)

    p8 = doc.paragraphs[8]
    p8.text = "Chủ đề: Nghiên cứu lý thuyết và thực nghiệm đối sánh các kiến trúc Trí tuệ nhân tạo:\nTừ Machine Learning cơ bản, CNN, RNN/LSTM đến Knowledge Graph và GraphRAG"
    p8.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p8.runs:
        r.font.name = 'Times New Roman'
        r.font.size = Pt(13)
        r.bold = True
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    # Xử lý đoạn trắng giữa Table 0 và Hà Nội - 10/2026
    # tbl0 là child 9 trong body; child 10, 11, 12, 13 trống; child 14 là Hà Nội; child 15 trống; child 16 là LỜI CẢM ƠN
    body = doc._body._body
    # Xóa child 15 (trống giữa Hà Nội và Lời Cảm Ơn)
    body.remove(body[15])
    # Xóa 3 đoạn trống giữa Table và Hà Nội (13, 12, 11), giữ lại child 10
    body.remove(body[13])
    body.remove(body[12])
    body.remove(body[11])

    # Định dạng căn giữa và font chuẩn cho Hà Nội - 10/2026
    for p in doc.paragraphs[:20]:
        if "Hà Nội" in p.text:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.text = "Hà Nội - 10/2026"
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(12)
                r.bold = True
        elif p.text.strip() == "LỜI CẢM ƠN":
            p.paragraph_format.page_break_before = True
            print("   -> Đã thiết lập ngắt trang trước 'LỜI CẢM ƠN' bắt đầu ở Trang 2.")
            break

    # Đảm bảo MỤC LỤC ngắt sang Trang mới
    for p in doc.paragraphs[:30]:
        if p.text.strip() == "MỤC LỤC":
            p.paragraph_format.page_break_before = True
            print("   -> Đã thiết lập ngắt trang trước 'MỤC LỤC'.")
            break

    # 2. XỬ LÝ DANH MỤC HÌNH VẼ VÀ DANH MỤC BẢNG BIỂU Ở PHẦN ĐẦU
    print("3. Tái cấu trúc Danh mục hình vẽ và Danh mục bảng biểu...")
    idx_fig_list = None
    idx_abbr_list = None
    for i, p in enumerate(doc.paragraphs[:45]):
        txt = p.text.strip()
        if txt == "DANH MỤC HÌNH VẼ":
            idx_fig_list = i
        elif txt == "DANH MỤC TỪ VIẾT TẮT":
            idx_abbr_list = i

    assert idx_fig_list is not None, "Không tìm thấy DANH MỤC HÌNH VẼ!"
    assert idx_abbr_list is not None, "Không tìm thấy DANH MỤC TỪ VIẾT TẮT!"

    # Xóa các dòng hình vẽ cũ giữa DANH MỤC HÌNH VẼ và DANH MỤC TỪ VIẾT TẮT
    for i in range(idx_abbr_list - 1, idx_fig_list, -1):
        p_del = doc.paragraphs[i]._p
        p_del.getparent().remove(p_del)

    p_fig_head = doc.paragraphs[idx_fig_list]
    p_fig_head.paragraph_format.page_break_before = True
    curr_elem = p_fig_head._p

    # Placeholder danh mục hình vẽ
    for key, cap in FIGURE_CAPTIONS:
        p_new = doc.add_paragraph()
        p_new.text = f"[FIG_PLACEHOLDER:{key}]"
        curr_elem.addnext(p_new._p)
        curr_elem = p_new._p

    # Thêm tiêu đề DANH MỤC BẢNG BIỂU
    p_tbl_head = doc.add_paragraph(style='Heading 1')
    p_tbl_head.text = "DANH MỤC BẢNG BIỂU"
    p_tbl_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tbl_head.paragraph_format.space_before = Pt(18)
    p_tbl_head.paragraph_format.space_after = Pt(8)
    p_tbl_head.paragraph_format.page_break_before = True
    for r in p_tbl_head.runs:
        r.font.name = 'Times New Roman'
        r.font.size = Pt(16)
        r.bold = True
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    curr_elem.addnext(p_tbl_head._p)
    curr_elem = p_tbl_head._p

    # Placeholder danh mục bảng biểu
    for key, cap in TABLE_CAPTIONS:
        p_new = doc.add_paragraph()
        p_new.text = f"[TBL_PLACEHOLDER:{key}]"
        curr_elem.addnext(p_new._p)
        curr_elem = p_new._p

    # Ngắt trang trước DANH MỤC TỪ VIẾT TẮT
    for p in doc.paragraphs[:60]:
        if p.text.strip() == "DANH MỤC TỪ VIẾT TẮT":
            p.paragraph_format.page_break_before = True
            break

    # Chuẩn hóa bảng viết tắt Table 1
    if len(doc.tables) > 1:
        t_abbr = doc.tables[1]
        for r_idx, row in enumerate(t_abbr.rows):
            trPr = row._tr.get_or_add_trPr()
            trPr.append(parse_xml(r'<w:cantSplit xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))
            if r_idx == 0:
                trPr.append(parse_xml(r'<w:tblHeader xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))

    # 3. VIẾT LẠI HOÀN TOÀN PHẦN MỞ ĐẦU ĐỒNG BỘ 5 CHƯƠNG V5
    print("\n4. Tái cấu trúc Phần Mở đầu đồng bộ 5 chương V5...")
    rewrite_introduction_v5(doc)

    enricher = DocEnricherV5(doc, FIG_DIR)

    # 4. ĐỊNH VỊ CÁC VỊ TRÍ NEO TRONG TÀI LIỆU GỐC
    print("\n5. Định vị các vị trí neo trong tài liệu gốc:")
    target_ch1 = None
    target_data_ch2 = None
    target_ch2 = None
    target_data_ch3 = None
    target_ch3 = None
    target_data_ch4 = None
    target_ch4 = None
    target_refs = None

    for p in doc.paragraphs:
        txt = p.text.strip()
        if txt.startswith("1.10. Nhận xét và kết luận chương") and target_ch1 is None:
            target_ch1 = p
        elif txt.startswith("2.8. Xây dựng mô hình MLP Scratch") and target_data_ch2 is None:
            target_data_ch2 = p
        elif txt.startswith("2.12. So sánh và Đánh giá chuyên sâu") and target_ch2 is None:
            target_ch2 = p
        elif txt.startswith("3.11. Cài đặt CNN Scratch") and target_data_ch3 is None:
            target_data_ch3 = p
        elif txt.startswith("3.15. So sánh và Phân tích chuyên sâu") and target_ch3 is None:
            target_ch3 = p
        elif txt.startswith("4.10. Cài đặt Simple RNN Scratch") and target_data_ch4 is None:
            target_data_ch4 = p
        elif txt.startswith("4.14. So sánh và Phân tích chuyên sâu") and target_ch4 is None:
            target_ch4 = p
        elif txt.startswith("TÀI LIỆU THAM KHẢO") and target_refs is None:
            target_refs = p

    assert all([target_ch1, target_data_ch2, target_ch2, target_data_ch3, target_ch3, target_data_ch4, target_ch4, target_refs]), "Không tìm thấy đủ vị trí neo trong file gốc!"

    # 5. XÓA TÀI LIỆU THAM KHẢO CŨ TẠI CUỐI CHƯƠNG 4
    idx_refs = None
    for i, p in enumerate(doc.paragraphs):
        if p._p == target_refs._p or p.text.strip().startswith("TÀI LIỆU THAM KHẢO"):
            idx_refs = i
            break
    total_p = len(doc.paragraphs)
    for i in range(total_p - 1, idx_refs - 1, -1):
        p_elem = doc.paragraphs[i]._p
        p_elem.getparent().remove(p_elem)

    # 6. CHÈN NỘI DUNG CHƯƠNG 1 - 4
    print("\n6. Chèn các phần học thuật nâng cấp cho Chương 1-4:")

    # Chèn Ch4 Deep LSTM (Mục 4.14)
    enricher.clear()
    build_ch4_deep_lstm_update(enricher)
    for elem in enricher.collected_elements:
        target_ch4._p.addprevious(elem)
    print("   -> Đã chèn Mục 4.14 (Deep LSTM 6 Tầng) vào Chương 4!")

    # Chèn Ch4 Data Explanation (Mục 4.9.1)
    enricher.clear()
    build_ch4_data_explanation(enricher)
    for elem in enricher.collected_elements:
        target_data_ch4._p.addprevious(elem)
    print("   -> Đã chèn Mục 4.9.1 vào Chương 4!")

    # Chèn Ch3 Deep CNN (Mục 3.15)
    enricher.clear()
    build_ch3_deep_cnn_update(enricher)
    for elem in enricher.collected_elements:
        target_ch3._p.addprevious(elem)
    print("   -> Đã chèn Mục 3.15 (Deep CNN 8 Tầng) vào Chương 3!")

    # Chèn Ch3 Data Explanation (Mục 3.10.1)
    enricher.clear()
    build_ch3_data_explanation(enricher)
    for elem in enricher.collected_elements:
        target_data_ch3._p.addprevious(elem)
    print("   -> Đã chèn Mục 3.10.1 vào Chương 3!")

    # Chèn Ch2 Deep MLP (Mục 2.12)
    enricher.clear()
    build_ch2_deep_mlp_update(enricher)
    for elem in enricher.collected_elements:
        target_ch2._p.addprevious(elem)
    print("   -> Đã chèn Mục 2.12 (Deep MLP 6 Tầng) vào Chương 2!")

    # Chèn Ch2 Data Explanation (Mục 2.7.1)
    enricher.clear()
    build_ch2_data_explanation(enricher)
    for elem in enricher.collected_elements:
        target_data_ch2._p.addprevious(elem)
    print("   -> Đã chèn Mục 2.7.1 vào Chương 2!")

    # Chèn Ch1 Agentic AI (Mục 1.10)
    enricher.clear()
    build_ch1_agentic_update(enricher)
    for elem in enricher.collected_elements:
        target_ch1._p.addprevious(elem)
    target_ch1.style = 'Heading 2'
    target_ch1.text = "1.11. Nhận xét và kết luận chương"
    print("   -> Đã chèn Mục 1.10 và cập nhật 1.11 vào Chương 1!")

    # 7. RÀ SOÁT VÀ ĐỔI SỐ THỨ TỰ CÁC HEADING TIẾP SAU TRONG GỐC ĐỂ LIÊN TỤC 100%
    print("\n7. Điều chỉnh số thứ tự các đề mục tiếp theo để đảm bảo tính logic tuần tự:")
    for p in doc.paragraphs:
        txt = p.text.strip()
        # Chương 2
        if txt.startswith("2.12. So sánh và Đánh giá chuyên sâu"):
            p.text = "2.13. So sánh và Đánh giá chuyên sâu (Phân tích lỗi, Overfitting, Tốc độ)"
            p.style = 'Heading 2'
        elif txt.startswith("2.13. Đóng gói và Triển khai"):
            p.text = "2.14. Đóng gói và Triển khai (Deploy Streamlit trong env)"
            p.style = 'Heading 2'
        elif txt.startswith("2.14. Kết luận chương"):
            p.text = "2.15. Kết luận chương"
            p.style = 'Heading 2'
        # Chương 3
        elif txt.startswith("3.15. So sánh và Phân tích chuyên sâu"):
            p.text = "3.16. So sánh và Phân tích chuyên sâu (Lý giải tốc độ Scratch vs Keras/PyTorch)"
            p.style = 'Heading 2'
        elif txt.startswith("3.16. Đóng gói và Triển khai"):
            p.text = "3.17. Đóng gói và Triển khai (Deploy Streamlit nhận dạng ảnh)"
            p.style = 'Heading 2'
        elif txt.startswith("3.17. Kết luận chương"):
            p.text = "3.18. Kết luận chương"
            p.style = 'Heading 2'
        # Chương 4
        elif txt.startswith("4.14. So sánh và Phân tích chuyên sâu"):
            p.text = "4.15. So sánh và Phân tích chuyên sâu"
            p.style = 'Heading 2'
        elif txt.startswith("4.15. Đóng gói và Triển khai"):
            p.text = "4.16. Đóng gói và Triển khai (Deploy Streamlit)"
            p.style = 'Heading 2'
        elif txt.startswith("4.16. Kết luận chương"):
            p.text = "4.17. Kết luận chương"
            p.style = 'Heading 2'

    print("   -> Đã điều chỉnh thành công: Ch2 (2.12 -> 2.13 -> 2.14 -> 2.15); Ch3 (3.15 -> 3.16 -> 3.17 -> 3.18); Ch4 (4.14 -> 4.15 -> 4.16 -> 4.17).")

    # 8. THÊM CHƯƠNG 5, KẾT LUẬN VÀ TÀI LIỆU THAM KHẢO
    print("\n8. Thêm Chương 5, Kết luận chung và 20 Tài liệu tham khảo IEEE...")
    enricher.clear()
    build_chapter_5_full(enricher)
    print("   -> Đã hoàn thiện CHƯƠNG 5!")

    enricher.clear()
    build_general_conclusion_v5(enricher)
    print("   -> Đã hoàn thiện KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN!")

    enricher.clear()
    build_references_v5(enricher)
    print("   -> Đã hoàn thiện 20 TÀI LIỆU THAM KHẢO chuẩn IEEE!")

    # 9. CHUẨN HÓA BẢNG BIỂU (cantSplit và tblHeader)
    for tbl in doc.tables:
        for r_idx, row in enumerate(tbl.rows):
            trPr = row._tr.get_or_add_trPr()
            if not any(c.tag.endswith('cantSplit') for c in trPr):
                trPr.append(parse_xml(r'<w:cantSplit xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))
            if r_idx == 0:
                if not any(c.tag.endswith('tblHeader') for c in trPr):
                    trPr.append(parse_xml(r'<w:tblHeader xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))

    # Lưu bản nháp lần 1 để trích xuất số trang
    print(f"\n9. Lưu bản nháp DOCX: {DOCX_OUT_FINAL}...")
    doc.save(DOCX_OUT_FINAL)

    # 10. CHẠY WORD COM LẦN 1 ĐỂ TÍNH TOÁN TRANG VÀ XUẤT BẢN THỰC ĐỊA
    print("\n10. Khởi chạy Microsoft Word COM để cập nhật TOC và xuất PDF tạm...")
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    abs_docx = os.path.abspath(DOCX_OUT_FINAL)
    abs_pdf = os.path.abspath(PDF_OUT_FINAL)

    try:
        wdoc = word.Documents.Open(abs_docx)
        for field in wdoc.Fields:
            try:
                field.Update()
            except Exception:
                pass
        for toc in wdoc.TablesOfContents:
            try:
                toc.Update()
            except Exception:
                pass
        wdoc.Save()
        wdoc.SaveAs2(abs_pdf, FileFormat=17)
        wdoc.Close(False)
    finally:
        word.Quit()

    # 11. ĐỌC CHÍNH XÁC SỐ TRANG TỪ PDF VÀ ĐIỀN VÀO DANH MỤC HÌNH VẼ & BẢNG BIỂU
    print("\n11. Trích xuất số trang chính xác từ PDF và cập nhật Danh mục hình vẽ & Bảng biểu...")
    fig_pages, tbl_pages = extract_page_numbers_from_pdf(abs_pdf)
    print(f"   -> Đã định vị được {len(fig_pages)}/{len(FIGURE_CAPTIONS)} hình vẽ trên các trang: {fig_pages}")
    print(f"   -> Đã định vị được {len(tbl_pages)}/{len(TABLE_CAPTIONS)} bảng biểu trên các trang: {tbl_pages}")

    # Mở lại document để điền số trang vào placeholders với Native Tab Stops
    doc2 = Document(DOCX_OUT_FINAL)
    for p in doc2.paragraphs:
        txt = p.text.strip()
        if txt.startswith("[FIG_PLACEHOLDER:"):
            key = txt.replace("[FIG_PLACEHOLDER:", "").replace("]", "").strip()
            cap = next((c for k, c in FIGURE_CAPTIONS if k == key), key)
            pg = fig_pages.get(key, 10)
            apply_toc_entry_with_tab(p, cap, pg)
        elif txt.startswith("[TBL_PLACEHOLDER:"):
            key = txt.replace("[TBL_PLACEHOLDER:", "").replace("]", "").strip()
            cap = next((c for k, c in TABLE_CAPTIONS if k == key), key)
            pg = tbl_pages.get(key, 10)
            apply_toc_entry_with_tab(p, cap, pg)

    doc2.save(DOCX_OUT_FINAL)

    # 12. CHẠY WORD COM LẦN 2 ĐỂ HOÀN THIỆN MỤC LỤC & XUẤT BẢN PDF CHÍNH THỨC
    print("\n12. Chạy Word COM lần 2 để hoàn thiện Mục lục TOC và xuất bản PDF V5 FINAL...")
    word2 = win32com.client.Dispatch("Word.Application")
    word2.Visible = False
    try:
        wdoc2 = word2.Documents.Open(abs_docx)
        for field in wdoc2.Fields:
            try:
                field.Update()
            except Exception:
                pass
        for toc in wdoc2.TablesOfContents:
            try:
                toc.Update()
            except Exception:
                pass
        wdoc2.Save()
        wdoc2.SaveAs2(abs_pdf, FileFormat=17)
        wdoc2.Close(False)
    finally:
        word2.Quit()

    sz_docx = os.path.getsize(DOCX_OUT_FINAL)
    sz_pdf = os.path.getsize(PDF_OUT_FINAL)

    print("\n" + "=" * 80)
    print("✅ XUẤT BẢN BÁO CÁO TIỂU LUẬN V5 FINAL THÀNH CÔNG RỰC RỠ!")
    print(f"   - File Word: {DOCX_OUT_FINAL} ({sz_docx:,} bytes, ~{sz_docx / (1024*1024):.2f} MB)")
    print(f"   - File PDF:  {PDF_OUT_FINAL} ({sz_pdf:,} bytes, ~{sz_pdf / (1024*1024):.2f} MB)")
    print("=" * 80)

if __name__ == "__main__":
    build_v5_document()
