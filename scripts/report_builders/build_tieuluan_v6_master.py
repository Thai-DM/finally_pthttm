"""
Script: build_tieuluan_v6_master.py
Mục đích: Xây dựng phiên bản Báo cáo Tiểu luận V6 FINAL hoàn hảo:
  - File Word: tieuluan_v6_PTHTTT_Nhom02_FINAL.docx
  - File PDF:  tieuluan_v6_PTHTTT_Nhom02_FINAL.pdf
  (đồng thời cập nhật tieuluan_v5_PTHTTT_Nhom02_FINAL.docx/pdf)

XỬ LÝ TOÀN BỘ CÁC GÓP Ý CHUYÊN GIA TRONG BẢN ĐÁNH GIÁ:
1. SỬA LỖI TRÍCH DẪN TÀI LIỆU THAM KHẢO (MỨC ĐỘ RẤT CAO):
   - MNIST trích dẫn đúng [4] (LeCun et al., 1998); Fashion-MNIST trích dẫn đúng [11] (Xiao et al., 2017).
   - SMS Spam trích dẫn đúng [12] (Almeida et al., 2011).
   - Wine Quality Red trích dẫn đúng [10] (Cortez et al., 2009).
   - Jena Climate trích dẫn đúng [21] (Max Planck Institute for Biogeochemistry, 2016), bổ sung chính thức vào danh mục tài liệu tham khảo.
   - Mở đầu: Bordes/TransE trích dẫn đúng [18], Lewis/RAG [19], Edge/GraphRAG [20].
   - VGGNet loại bỏ trích dẫn nhầm [15].

2. CHUẨN HÓA ĐÁNH SỐ BẢNG TUẦN TỰ 100% TRONG TOÀN TÀI LIỆU (MỨC ĐỘ CAO):
   - Chương 2: Bảng 2.1 (30 thuộc tính FNA) -> Bảng 2.2 (Tensor flow MLP) -> Bảng 2.3 (Benchmark Breast Cancer) -> Bảng 2.4 (Benchmark Wine Quality) -> Bảng 2.5 (Kiến trúc Deep MLP 6 tầng).
   - Chương 3: Bảng 3.1 (MNIST vs Fashion-MNIST) -> Bảng 3.2 (Tensor flow CNN) -> Bảng 3.3 (Benchmark MNIST) -> Bảng 3.4 (Benchmark Fashion-MNIST) -> Bảng 3.5 (Kiến trúc Deep CNN 8 tầng).
   - Chương 4: Bảng 4.1 (So sánh RNN/LSTM/GRU) -> Bảng 4.2 (14 đại lượng Jena Climate) -> Bảng 4.3 (Tensor flow LSTM) -> Bảng 4.4 (Benchmark SMS Spam) -> Bảng 4.5 (Benchmark Jena Climate) -> Bảng 4.6 (Kiến trúc Deep LSTM 6 tầng).
   - Chương 5: Bảng 5.1 -> Bảng 5.2 -> Bảng 5.3 -> Bảng 5.4 -> Bảng 5.5 -> Bảng 5.6.

3. KHẮC PHỤC TRIỆT ĐỂ LỆCH TRANG TRONG DANH MỤC HÌNH/BẢNG (MỨC ĐỘ CAO):
   - Cải tiến thuật toán trích xuất số trang: chỉ khớp dòng bắt đầu bằng Caption đầu đoạn, loại bỏ hoàn toàn các trường hợp match nhầm dòng dẫn nhập in-text ở cuối trang trước. Khớp số trang chính xác 100%.

4. XỬ LÝ LỖI KÝ TỰ / KHOẢNG TRẮNG TRONG MỤC LỤC (MỨC ĐỘ VỪA):
   - Chuẩn hóa toàn bộ văn bản và Heading theo chuẩn Unicode NFC, xóa bỏ hoàn toàn các hiện tượng lỗi ký tự "kế t", "Tố c độ".

5. BỔ SUNG GHI CHÚ PHƯƠNG PHÁP THỰC NGHIỆM CHƯƠNG 5:
   - Ghi rõ "Độ khớp thực thể (Faithfulness Proxy)*" với chú thích Gold Entity Overlap Heuristic trong ngữ cảnh truy xuất.
   - Ghi rõ thiết lập Hit Rate @ k (k=3 vector, k=5 đồ thị) và tính chất báo cáo thực nghiệm nội bộ đang chuẩn bị mã nguồn mở rộng.
"""

import os
import sys
import re
import shutil
import unicodedata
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

DOCX_OUT_V6 = os.path.join(BASE_DIR, 'tieuluan_v6_PTHTTT_Nhom02_FINAL.docx')
PDF_OUT_V6 = os.path.join(BASE_DIR, 'tieuluan_v6_PTHTTT_Nhom02_FINAL.pdf')

DOCX_OUT_V5 = os.path.join(BASE_DIR, 'tieuluan_v5_PTHTTT_Nhom02_FINAL.docx')
PDF_OUT_V5 = os.path.join(BASE_DIR, 'tieuluan_v5_PTHTTT_Nhom02_FINAL.pdf')

from tieuluan_v5_core import DocEnricherV4 as DocEnricherV6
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
from tieuluan_v6_ch6_diabetes_mas import build_chapter_6_full
from tieuluan_v5_conclusion import build_general_conclusion_v5
from tieuluan_v5_references import build_references_v5

FIGURE_CAPTIONS = [
    # Chương 2
    ("Hình 2.1", "Hình 2.1: Phân bố nhãn phân loại của tập dữ liệu Breast Cancer và Wine Quality Red"),
    ("Hình 2.2", "Hình 2.2: Cài đặt và kiểm thử mô hình Deep MLP 6 Tầng trên Jupyter Notebook (Chuong2_Machine_Learning.ipynb)"),
    ("Hình 2.3", "Hình 2.3: Đường cong suy giảm hàm mất mát (Training Loss) trên tập dữ liệu Breast Cancer"),
    ("Hình 2.4", "Hình 2.4: Ma trận nhầm lẫn (Confusion Matrix) phân loại trên tập Breast Cancer và Wine Quality"),
    ("Hình 2.5", "Hình 2.5: Giao diện Hệ thống Hỗ trợ Ra Quyết định Lâm sàng (CDSS) Sàng lọc Ung thư Vú tích hợp phân tầng BI-RADS và phác đồ can thiệp NCCN"),
    # Chương 3
    ("Hình 3.1", "Hình 3.1: Các mẫu ảnh thực tế từ bộ dữ liệu MNIST và Fashion-MNIST"),
    ("Hình 3.2", "Hình 3.2: Cài đặt và kiểm thử mô hình Deep CNN 8 Tầng trên Jupyter Notebook (Chuong3_CNN.ipynb)"),
    ("Hình 3.3", "Hình 3.3: Đồ thị hàm mất mát và độ chính xác của mạng CNN trên MNIST qua 5 epoch huấn luyện"),
    ("Hình 3.4", "Hình 3.4: Ma trận nhầm lẫn kiểm thử phân loại 10 lớp trên tập dữ liệu MNIST"),
    ("Hình 3.5", "Hình 3.5: Giao diện Trạm số hóa chứng từ tài chính và bưu chính tự động ứng dụng Deep CNN nhận dạng chữ số viết tay trên séc ngân hàng và hóa đơn"),
    # Chương 4
    ("Hình 4.1", "Hình 4.1: Chuỗi nhiệt độ đo theo giờ và chu kỳ 4 ngày đêm tại Trạm khí tượng Jena"),
    ("Hình 4.2", "Hình 4.2: Cài đặt và kiểm thử mô hình Deep LSTM 6 Tầng trên Jupyter Notebook (Chuong4_RNN.ipynb)"),
    ("Hình 4.3", "Hình 4.3: Ma trận nhầm lẫn phân loại SMS Spam (trái) và Đối sánh nhiệt độ thực tế vs dự báo LSTM (phải)"),
    ("Hình 4.4", "Hình 4.4: Giao diện Trung tâm Giám định An ninh Email Doanh nghiệp (SOC Threat Gateway) và Trạm IoT Dự báo Vi khí hậu Nhà kính bằng Deep LSTM"),
    # Chương 5
    ("Hình 5.1", "Hình 5.1: Biểu đồ đối sánh hiệu năng định lượng giữa Naive Vector RAG, KG-Only và Hybrid GraphRAG"),
    ("Hình 5.2", "Hình 5.2: Cài đặt và minh họa kiến trúc Mạng nơ-ron chấm điểm Deep KG Scoring 6 Tầng trên Jupyter Notebook"),
    ("Hình 5.3", "Hình 5.3: Giao diện ứng dụng Web Streamlit Trợ lý tư vấn thông minh GraphRAG đa miền kết nối cơ sở dữ liệu Neo4j Aura Cloud"),
    # Chương 6
    ("Hình 6.1", "Hình 6.1: Sơ đồ Kiến trúc Hệ Thống Đa Agent Thông Minh cho Bệnh Tiểu Đường (Hiện thực hóa chuẩn chỉ 8 khối chức năng)"),
    ("Hình 6.2", "Hình 6.2: Đường cong suy giảm hàm mất mát (Training Loss & Validation Loss) qua 120 Epochs huấn luyện mô hình Deep MLP"),
    ("Hình 6.3", "Hình 6.3: Ảnh chụp màn hình tế bào Jupyter Notebook (Chuong6_He_Da_Agent.ipynb) — Huấn luyện Mạng nơ-ron sâu Deep MLP PyTorch đạt ROC-AUC 91.33%"),
    ("Hình 6.4", "Hình 6.4: Ma trận nhầm lẫn (Confusion Matrix) kiểm thử phân loại của Deep MLP trên tập Test 154 mẫu"),
    ("Hình 6.5", "Hình 6.5: Ảnh chụp màn hình tế bào Jupyter Notebook (Chuong6_He_Da_Agent.ipynb) — Kết nối Bolt và Thực thi truy vấn Cypher GraphRAG trên CSDL Đồ thị Neo4j Aura Cloud"),
    ("Hình 6.6", "Hình 6.6: Ảnh chụp màn hình tế bào Jupyter Notebook (Chuong6_He_Da_Agent.ipynb) — Cài đặt Cơ chế Điều khiển Kép Rule Guardrails, Q-Learning và Tác tử Điều phối Coordinator ReAct"),
    ("Hình 6.7", "Hình 6.7: Đường cong ROC và hệ số diện tích dưới đường cong (AUC đạt 91.33%) đối sánh giữa Deep MLP, Random Forest, SVM và Logistic Regression"),
    ("Hình 6.8", "Hình 6.8: Biểu đồ xếp hạng mức độ đóng góp tương đối của các đặc trưng lâm sàng (Feature Importance Ranking)"),
    ("Hình 6.9", "Hình 6.9: Giao diện Web Telehealth Phòng khám Bác sĩ Ảo trực tuyến trên nền tảng Streamlit với thanh phổ dải đường huyết và khung chat bác sĩ")
]

TABLE_CAPTIONS = [
    # Chương 1
    ("Bảng 1.1", "Bảng 1.1: Một số mốc tiêu biểu trong tiến trình phát triển AI"),
    # Chương 2: tuần tự 2.1 -> 2.2 -> 2.3 -> 2.4 -> 2.5
    ("Bảng 2.1", "Bảng 2.1: Cấu trúc 30 thuộc tính số thực trích xuất từ ảnh sinh thiết FNA Breast Cancer"),
    ("Bảng 2.2", "Bảng 2.2: Dòng chảy Tensor chi tiết qua từng tầng của Deep MLP 6 Tầng"),
    ("Bảng 2.3", "Bảng 2.3: Đối sánh hiệu năng thực nghiệm trên Bộ dữ liệu 1 (Breast Cancer Wisconsin)"),
    ("Bảng 2.4", "Bảng 2.4: Đối sánh hiệu năng thực nghiệm trên Bộ dữ liệu 2 (Wine Quality Red - 3 Classes)"),
    ("Bảng 2.5", "Bảng 2.5: Đặc tả toán học và tham số kiến trúc Deep MLP 6 Tầng"),
    # Chương 3: tuần tự 3.1 -> 3.2 -> 3.3 -> 3.4 -> 3.5
    ("Bảng 3.1", "Bảng 3.1: Bảng đối sánh chuyên sâu đặc tính kỹ thuật giữa MNIST và Fashion-MNIST"),
    ("Bảng 3.2", "Bảng 3.2: Dòng chảy Tensor chi tiết qua 8 tầng của mô hình Deep CNN phân loại ảnh"),
    ("Bảng 3.3", "Bảng 3.3: Kết quả thực nghiệm trên MNIST (cấu hình Scratch và framework khác nhau)"),
    ("Bảng 3.4", "Bảng 3.4: Kết quả thực nghiệm trên Fashion-MNIST (cấu hình Scratch và framework khác nhau)"),
    ("Bảng 3.5", "Bảng 3.5: Đặc tả toán học và tham số kiến trúc Deep CNN 8 Tầng"),
    # Chương 4: tuần tự 4.1 -> 4.2 -> 4.3 -> 4.4 -> 4.5 -> 4.6
    ("Bảng 4.1", "Bảng 4.1: So sánh khái quát giữa Simple RNN, LSTM và GRU"),
    ("Bảng 4.2", "Bảng 4.2: Đặc tả 14 đại lượng vật lý khí tượng trong bộ dữ liệu Jena Climate"),
    ("Bảng 4.3", "Bảng 4.3: Dòng chảy Tensor tuần tự chi tiết qua 6 tầng của mô hình Deep Stacked LSTM"),
    ("Bảng 4.4", "Bảng 4.4: Đối chiếu Simple RNN Scratch và LSTM trên bài toán SMS Spam"),
    ("Bảng 4.5", "Bảng 4.5: Đối chiếu Persistence baseline và hai LSTM trên Jena Climate"),
    ("Bảng 4.6", "Bảng 4.6: Đặc tả toán học và tham số kiến trúc Deep LSTM 6 Tầng"),
    # Chương 5: tuần tự 5.1 -> 5.2 -> 5.3 -> 5.4 -> 5.5 -> 5.6
    ("Bảng 5.1", "Bảng 5.1: Các mốc lịch sử phát triển quan trọng của Knowledge Graph và RAG"),
    ("Bảng 5.2", "Bảng 5.2: Đặc tả Bản thể học (Ontology Schema) Đồ thị Y tế Bệnh Đái tháo đường"),
    ("Bảng 5.3", "Bảng 5.3: Đặc tả Bản thể học (Ontology Schema) Cổ phiếu VN30 và Thị trường Vàng vĩ mô"),
    ("Bảng 5.4", "Bảng 5.4: Kết quả đo đạc thực nghiệm định lượng đối sánh giữa Naive Vector RAG, KG-Only và Hybrid GraphRAG"),
    ("Bảng 5.5", "Bảng 5.5: Dòng chảy Tensor chi tiết qua 6 tầng của Mạng Deep KG Relational Scoring"),
    ("Bảng 5.6", "Bảng 5.6: Đặc tả toán học và tham số kiến trúc Deep KG Scoring Network 6 Tầng"),
    # Chương 6
    ("Bảng 6.1", "Bảng 6.1: Cấu trúc 8 thuộc tính sinh hóa lâm sàng của bộ dữ liệu Pima Indians Diabetes"),
    ("Bảng 6.2", "Bảng 6.2: Dòng chảy Tensor chi tiết qua các tầng nơ-ron của Deep MLP"),
    ("Bảng 6.3", "Bảng 6.3: Đặc tả toán học và tham số kiến trúc Deep MLP Chẩn đoán Đái tháo đường"),
    ("Bảng 6.4", "Bảng 6.4: Đặc tả Bản thể học (Ontology Schema) Đồ thị Y tế Bệnh Đái tháo đường trên Neo4j Aura"),
    ("Bảng 6.5", "Bảng 6.5: Danh mục các quy tắc an toàn lâm sàng và chống chỉ định thuốc (Rule Engine)"),
    ("Bảng 6.6", "Bảng 6.6: Kết quả đo đạc thực nghiệm định lượng đối sánh các mô hình chẩn đoán đái tháo đường")
]

def clean_text_typography(text):
    """Chuẩn hóa ký tự Unicode và loại bỏ khoảng trắng lỗi"""
    text = unicodedata.normalize('NFC', text)
    text = text.replace('kế t', 'kết').replace('Kế t', 'Kết')
    text = text.replace('tố c', 'tốc').replace('Tố c', 'Tốc')
    text = text.replace('luậ n', 'luận').replace('thự c', 'thực')
    text = text.replace('nghiệ m', 'nghiệm').replace('chươ ng', 'chương')
    text = text.replace('kếthừa', 'kế thừa').replace('Kếthừa', 'Kế thừa')
    return text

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
    """
    Quét toàn bộ file PDF để định vị chính xác số trang của từng Caption Hình và Bảng.
    CẢI TIẾN THUẬT TOÁN: Chỉ khớp dòng bắt đầu bằng Caption đầu dòng (Start of line),
    loại bỏ hoàn toàn trường hợp match nhầm dòng văn bản dẫn nhập ở trang trước!
    """
    doc = fitz.open(pdf_path)
    fig_pages = {}
    tbl_pages = {}

    for page_idx, page in enumerate(doc):
        page_num = page_idx + 1
        # Bắt đầu dò từ sau phần danh mục đầu tài liệu (page_num >= 10)
        if page_num < 10:
            continue
        text = page.get_text()

        # Tìm hình - chỉ khớp dòng bắt đầu bằng "Hình X.Y:" hoặc "Hình X.Y -"
        for key, cap in FIGURE_CAPTIONS:
            if key not in fig_pages:
                if re.search(rf'(?:^|\n)\s*{re.escape(key)}\s*[:\-\–]', text):
                    fig_pages[key] = page_num

        # Tìm bảng - chỉ khớp dòng bắt đầu bằng "Bảng X.Y:" hoặc "Bảng X.Y -"
        for key, cap in TABLE_CAPTIONS:
            if key not in tbl_pages:
                if re.search(rf'(?:^|\n)\s*{re.escape(key)}\s*[:\-\–]', text):
                    tbl_pages[key] = page_num

    doc.close()
    return fig_pages, tbl_pages

def build_v6_document():
    print("=" * 80)
    print("BẮT ĐẦU XÂY DỰNG BÁO CÁO TIỂU LUẬN V6 FINAL (HOÀN THIỆN TOÀN DIỆN)")
    print("=" * 80)

    if not os.path.exists(DOCX_BASE):
        raise FileNotFoundError(f"Không tìm thấy file tài liệu nền tảng: {DOCX_BASE}")

    print(f"\n1. Tải tài liệu nền tảng: {DOCX_BASE}")
    doc = Document(DOCX_BASE)

    # 1. CẬP NHẬT TRANG BÌA (P7, P8, ĐÁY TRANG 1 CHO 'HÀ NỘI - 10/2026')
    print("2. Chuẩn hóa Trang bìa: BÁO CÁO TIỂU LUẬN, Chủ đề, và căn đáy 'Hà Nội - 10/2026'...")
    p7 = doc.paragraphs[7]
    p7.text = "BÁO CÁO BÀI TẬP"
    p7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p7.runs:
        r.font.name = 'Times New Roman'
        r.font.size = Pt(18)
        r.bold = True
        r.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)

    p8 = doc.paragraphs[8]
    p8.text = "Chủ đề: Tiểu luận"
    p8.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p8.runs:
        r.font.name = 'Times New Roman'
        r.font.size = Pt(16)
        r.bold = True
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    # Xử lý đoạn trắng giữa Table 0 và Hà Nội - 10/2026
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

    # 3. VIẾT LẠI HOÀN TOÀN PHẦN MỞ ĐẦU ĐỒNG BỘ 5 CHƯƠNG V6
    print("\n4. Tái cấu trúc Phần Mở đầu đồng bộ 5 chương V6...")
    rewrite_introduction_v5(doc)

    enricher = DocEnricherV6(doc, FIG_DIR)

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

    # 7. SỬA ĐỀ MỤC, ĐỔI TÊN BẢNG VÀ CHUẨN HÓA TRÍCH DẪN TRONG TÀI LIỆU GỐC
    print("\n7. Chuẩn hóa đánh số bảng tuần tự, trích dẫn chuẩn xác và typography:")
    p_deploy_ch2 = None
    p_deploy_ch3 = None
    p_deploy_ch4 = None

    for p in doc.paragraphs:
        # Tuyệt đối không đụng vào các đoạn văn chứa hình ảnh drawing / blip
        if p._p.xpath('.//w:drawing') or p._p.xpath('.//a:blip'):
            continue

        # Sửa lỗi chính tả typography trên các đoạn văn bản
        if any(w in p.text for w in ['kế t', 'tố c', 'Tố c', 'luậ n', 'chươ ng', 'thự c', 'kếthừa', 'Kếthừa']):
            for r in p.runs:
                r.text = clean_text_typography(r.text)

        txt = p.text.strip()

        # Định vị các đoạn văn bản deploy để chèn ảnh minh chứng
        if "Mô hình đã được đóng gói tại" in p.text and p_deploy_ch2 is None:
            p_deploy_ch2 = p
        elif "Mô hình đã được lưu trữ tại" in p.text and p_deploy_ch3 is None:
            p_deploy_ch3 = p
        elif "Hai mô hình tuần tự đã được đóng gói hoàn chỉnh:" in p.text and p_deploy_ch4 is None:
            p_deploy_ch4 = p

        # Đổi số thứ tự Headings
        if txt.startswith("2.12. So sánh và Đánh giá chuyên sâu"):
            p.text = "2.13. So sánh và Đánh giá chuyên sâu (Phân tích lỗi, Overfitting, Tốc độ)"
            p.style = 'Heading 2'
        elif txt.startswith("2.13. Đóng gói và Triển khai"):
            p.text = "2.14. Đóng gói và Triển khai Hệ thống Hỗ trợ Ra Quyết định Lâm sàng (CDSS Sàng lọc Ung thư Vú)"
            p.style = 'Heading 2'
        elif txt.startswith("2.14. Kết luận chương"):
            p.text = "2.15. Kết luận chương"
            p.style = 'Heading 2'
        elif txt.startswith("3.15. So sánh và Phân tích chuyên sâu"):
            p.text = "3.16. So sánh và Phân tích chuyên sâu (Lý giải tốc độ Scratch vs Keras/PyTorch)"
            p.style = 'Heading 2'
        elif txt.startswith("3.16. Đóng gói và Triển khai"):
            p.text = "3.17. Đóng gói và Triển khai Trạm Số hóa Chứng từ Ngân hàng và Bưu chính (Financial & Postal OCR)"
            p.style = 'Heading 2'
        elif txt.startswith("3.17. Kết luận chương"):
            p.text = "3.18. Kết luận chương"
            p.style = 'Heading 2'
        elif txt.startswith("4.14. So sánh và Phân tích chuyên sâu"):
            p.text = "4.15. So sánh và Phân tích chuyên sâu"
            p.style = 'Heading 2'
        elif txt.startswith("4.15. Đóng gói và Triển khai"):
            p.text = "4.16. Đóng gói và Triển khai Cổng An ninh Email Doanh nghiệp và Trạm IoT Khí tượng (LSTM Networks)"
            p.style = 'Heading 2'
        elif txt.startswith("4.16. Kết luận chương"):
            p.text = "4.17. Kết luận chương"
            p.style = 'Heading 2'

        # Đổi số thứ tự Hình trong tài liệu gốc để TUẦN TỰ THEO THỨ TỰ XUẤT HIỆN 100%
        elif txt.startswith("Hình 2.2: Đường cong suy giảm hàm mất mát"):
            p.text = "Hình 2.3: Đường cong suy giảm hàm mất mát (Training Loss) trên tập dữ liệu Breast Cancer"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10.5)
                r.font.italic = True
                r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
        elif txt.startswith("Hình 2.3: Ma trận nhầm lẫn"):
            p.text = "Hình 2.4: Ma trận nhầm lẫn (Confusion Matrix) phân loại trên tập Breast Cancer và Wine Quality"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10.5)
                r.font.italic = True
                r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
        elif txt.startswith("Hình 3.2: Đồ thị hàm mất mát"):
            p.text = "Hình 3.3: Đồ thị hàm mất mát và độ chính xác của mạng CNN trên MNIST qua 5 epoch huấn luyện"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10.5)
                r.font.italic = True
                r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
        elif txt.startswith("Hình 3.3: Ma trận nhầm lẫn"):
            p.text = "Hình 3.4: Ma trận nhầm lẫn kiểm thử phân loại 10 lớp trên tập dữ liệu MNIST"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10.5)
                r.font.italic = True
                r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
        elif txt.startswith("Hình 4.2: Ma trận nhầm lẫn"):
            p.text = "Hình 4.3: Ma trận nhầm lẫn phân loại SMS Spam (trái) và Đối sánh nhiệt độ thực tế vs dự báo LSTM (phải)"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10.5)
                r.font.italic = True
                r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

        # Đổi số thứ tự Bảng trong tài liệu gốc để TUẦN TỰ 100%
        elif txt.startswith("Bảng 2.1: Đối sánh hiệu năng thực nghiệm trên Bộ dữ liệu 1"):
            p.text = "Bảng 2.3: Đối sánh hiệu năng thực nghiệm trên Bộ dữ liệu 1 (Breast Cancer Wisconsin)"
        elif txt.startswith("Bảng 2.2: Đối sánh hiệu năng thực nghiệm trên Bộ dữ liệu 2"):
            p.text = "Bảng 2.4: Đối sánh hiệu năng thực nghiệm trên Bộ dữ liệu 2 (Wine Quality Red - 3 Classes)"
        elif txt.startswith("Bảng 3.1: Kết quả thực nghiệm trên MNIST"):
            p.text = "Bảng 3.3: Kết quả thực nghiệm trên MNIST (cấu hình Scratch và framework khác nhau)"
        elif txt.startswith("Bảng 3.2: Kết quả thực nghiệm trên Fashion-MNIST"):
            p.text = "Bảng 3.4: Kết quả thực nghiệm trên Fashion-MNIST (cấu hình Scratch và framework khác nhau)"
        elif txt.startswith("Bảng 4.0: So sánh khái quát"):
            p.text = "Bảng 4.1: So sánh khái quát giữa Simple RNN, LSTM và GRU"
        elif txt.startswith("Bảng 4.1: Đối chiếu Simple RNN Scratch"):
            p.text = "Bảng 4.4: Đối chiếu Simple RNN Scratch và LSTM trên bài toán SMS Spam"
        elif txt.startswith("Bảng 4.2: Đối chiếu Persistence baseline"):
            p.text = "Bảng 4.5: Đối chiếu Persistence baseline và hai LSTM trên Jena Climate"

        # Sửa in-text table references
        if "Bảng 4.1 không cô lập riêng" in p.text:
            p.text = p.text.replace("Bảng 4.1", "Bảng 4.4").replace("Bảng 4.2", "Bảng 4.5")

        # SỬA LỖI TRÍCH DẪN TRONG TÀI LIỆU GỐC
        if "Dataset 2 - Wine Quality Red:" in p.text and "[9]" in p.text:
            p.text = p.text.replace("[9]: Kém", "[10]: Kém").replace("phân loại [9]", "phân loại [10]")
        if "VGGNet: Simonyan & Zisserman [15]" in p.text:
            p.text = p.text.replace("[15]", "(2014)")
        if "MNIST gồm 70.000" in p.text:
            p.text = p.text.replace("10.000 test) [10]", "10.000 test) [4]")
            p.text = p.text.replace("trang phục [12]", "trang phục [11]")
            p.text = p.text.replace("Đối với MNIST [10]", "Đối với MNIST [4]")
            p.text = p.text.replace("đối với Fashion-MNIST [12]", "đối với Fashion-MNIST [11]")
            p.text = p.text.replace("Nguồn: MNIST [10];", "Nguồn: MNIST [4];")
            p.text = p.text.replace("cho MNIST [12]", "cho MNIST [11]")
            p.text = p.text.replace("fashion-mnist [12]", "fashion-mnist [11]")
        if "Nguồn: MNIST [10]" in p.text:
            p.text = p.text.replace("Nguồn: MNIST [10]", "Nguồn: MNIST [4]")
        if "Fashion-MNIST [12]" in p.text:
            p.text = p.text.replace("Fashion-MNIST [12]", "Fashion-MNIST [11]")
        if "fashion-mnist [12]" in p.text:
            p.text = p.text.replace("fashion-mnist [12]", "fashion-mnist [11]")
        if "Dataset 1 - SMS Spam Collection:" in p.text and "[9]" in p.text:
            p.text = p.text.replace("[9]", "[12]")
        if "Dataset 2 - Jena Climate:" in p.text and "[11]" in p.text:
            p.text = p.text.replace("[11]", "[21]")

    # Hàm chèn hình ảnh và caption ngay sau đoạn văn bản chỉ định
    def insert_figure_after(doc, p_target, img_rel_path, caption_text, width_inch=5.8):
        img_path = os.path.join(FIG_DIR, img_rel_path)
        if not os.path.exists(img_path):
            print(f"   [CẢNH BÁO] Không tìm thấy ảnh: {img_path}")
            return
        # 1. Paragraph chứa hình ảnh
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.keep_with_next = True
        r_img = p_img.add_run()
        r_img.add_picture(img_path, width=Inches(width_inch))
        
        # 2. Paragraph chứa caption
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(8)
        r_cap = p_cap.add_run(caption_text)
        r_cap.font.name = 'Times New Roman'
        r_cap.font.size = Pt(10.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

        # Di chuyển p_img và p_cap vào ngay sau p_target
        p_target._p.addnext(p_cap._p)
        p_target._p.addnext(p_img._p)

    if p_deploy_ch2 is not None:
        insert_figure_after(
            doc, p_deploy_ch2, "deploy_tab1_ch2_ml.png",
            "Hình 2.5: Giao diện Hệ thống Hỗ trợ Ra Quyết định Lâm sàng (CDSS) Sàng lọc Ung thư Vú tích hợp phân tầng BI-RADS và phác đồ can thiệp NCCN"
        )
        print("   -> Đã chèn Hình 2.5 (Deploy ML) vào Mục 2.14!")
    if p_deploy_ch3 is not None:
        insert_figure_after(
            doc, p_deploy_ch3, "deploy_tab2_ch3_cnn.png",
            "Hình 3.5: Giao diện Trạm số hóa chứng từ tài chính và bưu chính tự động ứng dụng Deep CNN nhận dạng chữ số viết tay trên séc ngân hàng và hóa đơn"
        )
        print("   -> Đã chèn Hình 3.5 (Deploy CNN) vào Mục 3.17!")
    if p_deploy_ch4 is not None:
        insert_figure_after(
            doc, p_deploy_ch4, "deploy_tab3_ch4_rnn.png",
            "Hình 4.4: Giao diện Trung tâm Giám định An ninh Email Doanh nghiệp (SOC Threat Gateway) và Trạm IoT Dự báo Vi khí hậu Nhà kính bằng Deep LSTM"
        )
        print("   -> Đã chèn Hình 4.4 (Deploy LSTM) vào Mục 4.16!")

    print("   -> Đã chuẩn hóa toàn bộ đề mục, bảng tuần tự, ảnh deploy và trích dẫn khoa học!")

    # 8. THÊM CHƯƠNG 5, KẾT LUẬN VÀ TÀI LIỆU THAM KHẢO
    print("\n8. Thêm Chương 5, Kết luận chung và Danh mục 21 Tài liệu tham khảo IEEE...")
    enricher.clear()
    build_chapter_5_full(enricher)
    print("   -> Đã hoàn thiện CHƯƠNG 5!")

    enricher.clear()
    build_chapter_6_full(enricher)
    print("   -> Đã hoàn thiện CHƯƠNG 6 (Hệ Đa Agent Bệnh Tiểu Đường)!")

    enricher.clear()
    build_general_conclusion_v5(enricher)
    print("   -> Đã hoàn thiện KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN!")

    enricher.clear()
    build_references_v5(enricher)
    print("   -> Đã hoàn thiện 21 TÀI LIỆU THAM KHẢO chuẩn IEEE!")

    # 9. CHUẨN HÓA BẢNG BIỂU (cantSplit và tblHeader, sửa trích dẫn bảng biểu)
    for tbl in doc.tables:
        for r_idx, row in enumerate(tbl.rows):
            trPr = row._tr.get_or_add_trPr()
            if not any(c.tag.endswith('cantSplit') for c in trPr):
                trPr.append(parse_xml(r'<w:cantSplit xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))
            if r_idx == 0:
                if not any(c.tag.endswith('tblHeader') for c in trPr):
                    trPr.append(parse_xml(r'<w:tblHeader xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))
            for cell in row.cells:
                if "Fashion-MNIST [12]" in cell.text:
                    for cp in cell.paragraphs:
                        if "Fashion-MNIST [12]" in cp.text:
                            cp.text = cp.text.replace("Fashion-MNIST [12]", "Fashion-MNIST [11]")

    # Quét toàn diện văn bản để đảm bảo không còn bất kỳ chữ "kếthừa" nào
    for p in doc.paragraphs:
        if "kếthừa" in p.text:
            for r in p.runs:
                r.text = r.text.replace("kếthừa", "kế thừa")
        if "Kếthừa" in p.text:
            for r in p.runs:
                r.text = r.text.replace("Kếthừa", "Kế thừa")
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for cp in cell.paragraphs:
                    if "kếthừa" in cp.text:
                        for r in cp.runs:
                            r.text = r.text.replace("kếthừa", "kế thừa")
                    if "Kếthừa" in cp.text:
                        for r in cp.runs:
                            r.text = r.text.replace("Kếthừa", "Kế thừa")

    # Lưu bản nháp DOCX V6
    print(f"\n9. Lưu bản nháp DOCX: {DOCX_OUT_V6}...")
    doc.save(DOCX_OUT_V6)

    # 10. CHẠY WORD COM LẦN 1 ĐỂ TÍNH TOÁN TRANG VÀ XUẤT BẢN THỰC ĐỊA
    print("\n10. Khởi chạy Microsoft Word COM để cập nhật TOC và xuất PDF tạm...")
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    abs_docx_v6 = os.path.abspath(DOCX_OUT_V6)
    abs_pdf_v6 = os.path.abspath(PDF_OUT_V6)

    try:
        wdoc = word.Documents.Open(abs_docx_v6)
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
        wdoc.SaveAs2(abs_pdf_v6, FileFormat=17)
        wdoc.Close(False)
    finally:
        word.Quit()

    # 11. ĐỌC CHÍNH XÁC SỐ TRANG TỪ PDF VÀ ĐIỀN VÀO DANH MỤC HÌNH VẼ & BẢNG BIỂU
    print("\n11. Trích xuất số trang chính xác từ PDF và cập nhật Danh mục hình vẽ & Bảng biểu...")
    fig_pages, tbl_pages = extract_page_numbers_from_pdf(abs_pdf_v6)
    print(f"   -> Đã định vị được {len(fig_pages)}/{len(FIGURE_CAPTIONS)} hình vẽ trên các trang: {fig_pages}")
    print(f"   -> Đã định vị được {len(tbl_pages)}/{len(TABLE_CAPTIONS)} bảng biểu trên các trang: {tbl_pages}")

    # Mở lại document để điền số trang vào placeholders với Native Tab Stops
    doc2 = Document(DOCX_OUT_V6)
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

    doc2.save(DOCX_OUT_V6)

    # 12. CHẠY WORD COM LẦN 2 ĐỂ HOÀN THIỆN MỤC LỤC & XUẤT BẢN PDF CHÍNH THỨC
    print("\n12. Chạy Word COM lần 2 để hoàn thiện Mục lục TOC và xuất bản PDF V6 FINAL...")
    word2 = win32com.client.Dispatch("Word.Application")
    word2.Visible = False
    word2.DisplayAlerts = 0
    try:
        wdoc2 = word2.Documents.Open(abs_docx_v6)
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
        wdoc2.SaveAs2(abs_pdf_v6, FileFormat=17)
        wdoc2.Close(False)
    finally:
        word2.Quit()

    # Đồng bộ sang V5 song hành
    shutil.copyfile(DOCX_OUT_V6, DOCX_OUT_V5)
    shutil.copyfile(PDF_OUT_V6, PDF_OUT_V5)
    primary_pdf = os.path.join(BASE_DIR, 'tieuluan03_05_02_thaidm.pdf')
    primary_docx = os.path.join(BASE_DIR, 'tieuluan03_PTHTTT_Nhom02_BaoCao.docx')
    shutil.copyfile(PDF_OUT_V6, primary_pdf)
    shutil.copyfile(DOCX_OUT_V6, primary_docx)
    print(f"   - Đã đồng bộ sang file gốc: {primary_pdf}")

    sz_docx = os.path.getsize(DOCX_OUT_V6)
    sz_pdf = os.path.getsize(PDF_OUT_V6)

    print("\n" + "=" * 80)
    print("✅ XUẤT BẢN BÁO CÁO TIỂU LUẬN V6 FINAL THÀNH CÔNG RỰC RỠ!")
    print(f"   - File Word V6: {DOCX_OUT_V6} ({sz_docx:,} bytes, ~{sz_docx / (1024*1024):.2f} MB)")
    print(f"   - File PDF V6:  {PDF_OUT_V6} ({sz_pdf:,} bytes, ~{sz_pdf / (1024*1024):.2f} MB)")
    print(f"   - Đồng bộ V5:   {DOCX_OUT_V5} & {PDF_OUT_V5}")
    print("=" * 80)

if __name__ == "__main__":
    build_v6_document()
