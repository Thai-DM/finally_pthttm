"""
Script: build_kgrag_dedicated_report.py
Mục đích: Xây dựng BÁO CÁO CHUYÊN ĐỀ ĐỘC LẬP CHUẨN MỰC HỌC VIỆN (PTIT):
"CHƯƠNG 4: KNOWLEDGE GRAPH VÀ RAG"
Chuẩn 100% theo dàn ý đề cương của Giảng viên viết trên bảng:
  4.1 Mở đầu
      4.1.1 KG và RAG: Lịch sử phát triển
      4.1.2 Vai trò, ý nghĩa trong AI
  4.2 Knowledge graph - KB
      4.2.1 Khái niệm và Định nghĩa Đồ thị Tri thức
      4.2.2 Cấu trúc biểu diễn bộ ba tri thức (Triples) và Đồ thị thuộc tính gán nhãn (LPG)
      4.2.3 Biểu diễn toán học của Đồ thị (Ma trận kề, Ma trận bậc, Ma trận Laplacian)
      4.2.4 Thuật toán Xếp hạng Đồ thị (PageRank & Personalized PageRank)
      4.2.5 Thuật toán Nhúng Đồ thị Tri thức TransE và Hàm mất mát Margin Ranking Loss
      4.2.6 Hệ quản trị Cơ sở dữ liệu Đồ thị Neo4j và Ngôn ngữ truy vấn Cypher
  4.3 RAG
      4.3.1 Bản chất toán học của LLM và Vấn đề Ảo giác tri thức (Hallucination)
      4.3.2 Kiến trúc Naive RAG và Các điểm nghẽn cố hữu
      4.3.3 Thuật toán Truy xuất từ vựng thưa Okapi BM25 (Robertson-Spärck Jones IDF)
      4.3.4 Thuật toán Truy xuất ngữ nghĩa vector dày đặc (Dense Vector Cosine Similarity)
      4.3.5 Thuật toán Hợp nhất xếp hạng nghịch đảo (Reciprocal Rank Fusion - RRF)
      4.3.6 Kiến trúc Graph RAG: Hợp nhất Đồ thị Tri thức và RAG
  4.4 KB và RAG cho Bệnh tiểu đường
      4.4.1 Tổng quan bài toán Y tế và Tập dữ liệu Bệnh Đái tháo đường
      4.4.2 Thiết kế Bản thể học (Ontology) và Lược đồ đồ thị Y tế trên Neo4j
      4.4.3 Cài đặt hệ thống thực nghiệm (Code Scratch & Output Logs)
      4.4.4 Phân tích ca kiểm thử suy luận nhân quả: Triệu chứng 4 nhiều, Biến chứng và Thuốc Metformin
  4.5 KB và RAG cho Chứng khoán / vàng / ...
      4.5.1 Bài toán và Thiết kế Bản thể học (Ontology) Cổ phiếu VN30 (HPG, FPT, VCB)
      4.5.2 Bài toán và Thiết kế Bản thể học (Ontology) Thị trường Vàng & Vĩ mô (SJC, XAU/USD, FED, DXY)
      4.5.3 Cài đặt hệ thống thực nghiệm (Code Scratch & Output Logs)
      4.5.4 Kết quả thực nghiệm và Bảng đối sánh Benchmark 3 phương pháp (Naive RAG vs KG-only vs Graph RAG)
  4.6 Deploy
      4.6.1 Kiến trúc triển khai Web tương tác Streamlit (deploy/app.py)
      4.6.2 Hướng dẫn cài đặt môi trường ảo env và vận hành hệ thống
      4.6.3 Minh họa giao diện thực tế và kịch bản demo trực tiếp (Y tế, Chứng khoán, Vàng)
      4.6.4 Đánh giá độ trễ (Latency), chi phí tài nguyên và khả năng mở rộng (Scalability)
  Tài liệu tham khảo (15 tài liệu quốc tế)

ĐẶC BIỆT: Định dạng toán học dùng 100% NATIVE WORD OMML (Office Math Markup Language)
qua MML2OMML.XSL của Microsoft Office kết hợp xử lý mfenced cho dấu ngoặc nhọn cases co giãn,
loại bỏ hoàn toàn viền đóng khung xám/xanh thô kệch, hiển thị phương trình và biến nội dòng chuẩn Cambria Math!
"""

import os
import sys
import io
import docx
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

if sys.platform == 'win32':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
    except Exception:
        pass

# Thêm thư mục hiện tại vào sys.path để import các module con
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from report_builder.context import ReportContext
from report_builder.part1_preamble import build_preamble
from report_builder.part2_ch4_intro_kb import build_section_4_1_and_4_2
from report_builder.part3_ch4_rag import build_section_4_3
from report_builder.part4_ch4_diabetes import build_section_4_4
from report_builder.part5_ch4_finance_gold import build_section_4_5
from report_builder.part6_ch4_deploy_refs import build_section_4_6_and_refs

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE_DIR, 'figures')
DOCX_OUT = os.path.join(BASE_DIR, 'tieuluan_GraphRAG_BaoCaoChuyenDe.docx')
PDF_OUT = os.path.join(BASE_DIR, 'tieuluan_GraphRAG_BaoCaoChuyenDe.pdf')
MD_OUT = os.path.join(BASE_DIR, 'tieuluan_GraphRAG_BaoCaoChuyenDe.md')

print("================================================================================")
print("KHỞI TẠO TÀI LIỆU WORD CHUYÊN ĐỀ CHƯƠNG 4: KNOWLEDGE GRAPH VÀ RAG")
print("================================================================================")

doc = Document()

# Thiết lập lề chuẩn học thuật Việt Nam: Top 2.5cm, Bottom 2.5cm, Left 3.0cm, Right 2.0cm
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)
    section.different_first_page_header_footer = True

def add_page_number_to_section(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.text = "Trang "
    run = p.add_run()
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = "PAGE"
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

def add_header_to_section(section, text):
    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(8.5)
    run.font.italic = True
    run.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

body_section = doc.sections[0]
add_header_to_section(body_section, "Học viện Công nghệ Bưu chính Viễn thông - Chuyên đề: Chương 4 Knowledge Graph và RAG")
add_page_number_to_section(body_section)

md_lines = []
ctx = ReportContext(doc, md_lines, FIG_DIR)

print("[1/6] Đang xây dựng Phần mở đầu (Trang bìa, Cam đoan, Cảm ơn, Abstract, Mục lục)...")
build_preamble(ctx)

print("[2/6] Đang xây dựng Mục 4.1 Mở đầu và Mục 4.2 Knowledge Graph - KB...")
build_section_4_1_and_4_2(ctx)

print("[3/6] Đang xây dựng Mục 4.3 RAG (Retrieval-Augmented Generation)...")
build_section_4_3(ctx)

print("[4/6] Đang xây dựng Mục 4.4 KB và RAG cho Bệnh tiểu đường...")
build_section_4_4(ctx)

print("[5/6] Đang xây dựng Mục 4.5 KB và RAG cho Chứng khoán / Vàng / ...")
build_section_4_5(ctx)

print("[6/6] Đang xây dựng Mục 4.6 Deploy và Tài liệu tham khảo...")
build_section_4_6_and_refs(ctx)

print(f"\nĐang lưu tài liệu DOCX tại: {DOCX_OUT}...")
doc.save(DOCX_OUT)
print("Đã lưu DOCX thành công!")

print(f"Đang lưu tài liệu Markdown tại: {MD_OUT}...")
with open(MD_OUT, 'w', encoding='utf-8') as f:
    f.writelines(md_lines)
print("Đã lưu Markdown thành công!")

print(f"Đang xuất bản PDF qua Word COM tại: {PDF_OUT}...")
try:
    import win32com.client
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    wdoc = word.Documents.Open(os.path.abspath(DOCX_OUT))
    wdoc.SaveAs(os.path.abspath(PDF_OUT), FileFormat=17) # 17 = wdFormatPDF
    page_count = wdoc.ComputeStatistics(2) # 2 = wdStatisticPages
    wdoc.Close()
    word.Quit()
    print(f"XUẤT BẢN THÀNH CÔNG! Tổng số trang tài liệu: {page_count} trang.")
except Exception as e:
    print(f"Lỗi xuất bản PDF qua Word COM: {e}")

# Đồng bộ hóa sang ổ D: nếu tồn tại và khác thư mục hiện tại
d_dir = r"D:\PHAT-TRIEN-HE-THONG-THONG-MINH\baitaptieuluan"
if os.path.exists(d_dir):
    try:
        if not os.path.samefile(d_dir, BASE_DIR):
            import shutil
            for out_f in [DOCX_OUT, MD_OUT, PDF_OUT]:
                if os.path.exists(out_f):
                    shutil.copy2(out_f, os.path.join(d_dir, os.path.basename(out_f)))
                    print(f"Đã đồng bộ sang {d_dir}: {os.path.basename(out_f)}")
    except Exception:
        pass

print("================================================================================")
print("HOÀN TẤT TOÀN DIỆN BÁO CÁO CHUYÊN ĐỀ CHƯƠNG 4 KNOWLEDGE GRAPH VÀ RAG!")
print("================================================================================")
