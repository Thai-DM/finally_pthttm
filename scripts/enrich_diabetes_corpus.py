# -*- coding: utf-8 -*-
"""
Script: enrich_diabetes_corpus.py
Mục đích: Xây dựng kho văn bản y khoa (Knowledge Base) chuẩn mực gồm 12 tài liệu chuyên khảo
về Bệnh Đái tháo đường từ ADA 2024 và QĐ 5481/BYT.
Lưu vào: datasets/knowledge_graph/diabetes_corpus.json
"""

import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS_PATH = os.path.join(BASE_DIR, 'datasets', 'knowledge_graph', 'diabetes_corpus.json')

DOCUMENTS = [
    {
        "id": "doc_dia_01",
        "title": "Tổng quan và Phân loại Bệnh Đái tháo đường (ADA & Bộ Y tế)",
        "category": "Classification",
        "domain": "Diabetes",
        "source": "Bộ Y tế Việt Nam & ADA 2024",
        "content": "Đái tháo đường (Diabetes Mellitus) là một nhóm bệnh rối loạn chuyển hóa mạn tính đặc trưng bởi tình trạng tăng glucose huyết liên tục. Bệnh chia làm 4 thể chính: (1) Đái tháo đường Type 1 do tự miễn kháng thể phá hủy tế bào beta đảo tụy dẫn đến thiếu hụt insulin tuyệt đối, thường phát hiện ở trẻ em và người trẻ tuổi; (2) Đái tháo đường Type 2 chiếm 90-95% số ca bệnh, sinh bệnh học do kháng insulin ngoại biên kết hợp suy giảm dần chức năng tiết insulin của tụy, liên quan chặt chẽ đến lối sống ít vận động và thừa cân béo phì; (3) Đái tháo đường thai kỳ phát hiện trong 3 tháng giữa hoặc cuối thai kỳ; (4) Các thể đái tháo đường đặc hiệu khác do khiếm khuyết di truyền, bệnh lý tụy ngoại tiết hoặc do thuốc (corticosteroid)."
    },
    {
        "id": "doc_dia_02",
        "title": "Tiêu chuẩn Vàng Chẩn đoán Đái tháo đường và Tiền đái tháo đường",
        "category": "Diagnosis",
        "domain": "Diabetes",
        "source": "ADA Standards of Care 2024",
        "content": "Chẩn đoán xác định đái tháo đường dựa trên 1 trong 4 tiêu chuẩn chuẩn hóa: (1) Glucose huyết tương lúc đói (FPG) >= 126 mg/dL (7.0 mmol/L) sau nhịn ăn ít nhất 8 giờ; (2) Glucose huyết tương sau 2 giờ làm nghiệm pháp dung nạp glucose đường uống 75g (OGTT 2h) >= 200 mg/dL (11.1 mmol/L); (3) Chỉ số HbA1c >= 6.5% (48 mmol/mol) đo bằng phương pháp chuẩn hóa NGSP; (4) Bệnh nhân có triệu chứng kinh điển của tăng đường huyết (tiểu nhiều, khát nhiều, ăn nhiều, sụt cân không rõ nguyên nhân) kèm nồng độ glucose huyết ngẫu nhiên >= 200 mg/dL (11.1 mmol/L). Tiền đái tháo đường được xác định khi HbA1c từ 5.7% đến 6.4%, hoặc glucose đói từ 100 đến 125 mg/dL (Rối loạn đường huyết lúc đói - IFG), hoặc OGTT 2h từ 140 đến 199 mg/dL (Rối loạn dung nạp glucose - IGT)."
    },
    {
        "id": "doc_dia_03",
        "title": "Mục tiêu Kiểm soát Lâm sàng Toàn diện cho Người bệnh Đái tháo đường",
        "category": "TargetGoals",
        "domain": "Diabetes",
        "source": "ADA 2024 & QĐ 5481/BYT",
        "content": "Mục tiêu điều trị chung cho đa số người trưởng thành không mang thai gồm: (1) HbA1c < 7.0% (53 mmol/mol) nhằm giảm thiểu tối đa biến chứng vi mạch; mục tiêu có thể nới lỏng < 8.0% ở người cao tuổi có nhiều bệnh lý nền kết hợp hoặc tiền sử hạ đường huyết nặng; (2) Đường huyết mao mạch trước ăn (lúc đói): 80 - 130 mg/dL (4.4 - 7.2 mmol/L); (3) Đỉnh đường huyết mao mạch sau ăn 1-2 giờ: < 180 mg/dL (10.0 mmol/L); (4) Huyết áp mục tiêu: < 130/80 mmHg nếu dung nạp tốt; (5) Lipid máu: Nồng độ LDL-Cholesterol < 70 mg/dL (< 1.8 mmol/L) ở bệnh nhân nguy cơ tim mạch cao, hoặc < 55 mg/dL ở người đã có biến cố tim mạch xơ vữa."
    },
    {
        "id": "doc_dia_04",
        "title": "Phác đồ Điều trị Dược lý Bằng Thuốc Uống và Tiêm cho Type 2",
        "category": "Pharmacology",
        "domain": "Diabetes",
        "source": "ADA 2024 Guidelines",
        "content": "Lựa chọn thuốc bước 1: Metformin (nhóm Biguanide) là thuốc đầu tay kinh điển giúp giảm đề kháng insulin và ức chế tạo glucose ở gan. Nếu bệnh nhân có kèm bệnh thận mạn tính (CKD) hoặc suy tim (HF), nhóm ức chế SGLT2 (Empagliflozin, Dapagliflozin) được ưu tiên hàng đầu nhờ cơ chế tăng thải đường niệu và bảo vệ cơ quan đích. Nếu bệnh nhân béo phì hoặc có bệnh tim mạch xơ vữa (ASCVD), nhóm đồng vận thụ thể GLP-1 (Semaglutide, Liraglutide) được khuyến cáo mạnh mẽ giúp giảm cân và giảm tử vong do tim mạch. Nhóm Sulfonylurea (Gliclazide MR) có hiệu quả hạ đường huyết nhanh nhưng cần chú ý nguy cơ hạ đường huyết ở người già. Nếu HbA1c ban đầu >= 9.0% hoặc glucose >= 300 mg/dL, cần khởi trị sớm bằng insulin phối hợp."
    },
    {
        "id": "doc_dia_05",
        "title": "Liệu pháp Insulin và Nguyên tắc Chuẩn liều trong Đái tháo đường",
        "category": "Pharmacology",
        "domain": "Diabetes",
        "source": "Bộ Y tế Việt Nam & Endocrine Society",
        "content": "Điều trị Insulin là bắt buộc đối với ĐTĐ Type 1 và cần thiết ở ĐTĐ Type 2 khi các thuốc uống không đạt mục tiêu kiểm soát. Phác đồ gồm: (1) Insulin nền (Basal insulin: Glargine, Detemir, Degludec) tiêm 1 lần mỗi ngày để kiểm soát glucose gan suốt 24 giờ, liều khởi đầu khuyến cáo 10 đơn vị/ngày hoặc 0.1 - 0.2 đơn vị/kg/ngày; (2) Insulin trước bữa ăn (Bolus insulin: Lispro, Aspart, Regular) tiêm ngay trước ăn 15 phút để kiểm soát đường sau ăn; (3) Phác đồ Basal-Bolus (tiêm nhiều mũi) mô phỏng chính xác nhất sinh lý bài tiết insulin tự nhiên của cơ thể. Bệnh nhân cần tự theo dõi đường huyết mao mạch (SMBG) tối thiểu 2-4 lần/ngày để chuẩn độ liều an toàn."
    },
    {
        "id": "doc_dia_06",
        "title": "Báo động Đỏ: Nhận biết và Cấp cứu Hạ đường huyết (Quy tắc 15-15)",
        "category": "EmergencyRule",
        "domain": "Diabetes",
        "source": "ADA Safety Guardrail & Phác đồ Cấp cứu BYT",
        "content": "Hạ đường huyết (Hypoglycemia) là biến chứng cấp tính nguy hiểm đe dọa tính mạng khi glucose huyết tương < 70 mg/dL (3.9 mmol/L). Triệu chứng báo động: vã mồ hôi lạnh, run rẩy tay chân, tim đập nhanh hồi hộp, đói cồn cào, chóng mặt, lú lẫn, mất ý thức. Xử trí ngay theo QUY TẮC 15-15: Bước 1: Cho bệnh nhân uống hoặc ăn ngay 15g carbohydrate hấp thu nhanh (1/2 lon nước ngọt có ga thông thường, 1/2 cốc nước ép trái cây, 3-4 viên kẹo đường hoặc 3 gói đường pha nước). Không dùng chocolate hay sữa vì chất béo làm chậm hấp thu đường. Bước 2: Nghỉ ngơi và đo lại đường huyết sau đúng 15 phút. Bước 3: Nếu đường huyết vẫn dưới 70 mg/dL, tiếp tục lặp lại 15g đường. Nếu bệnh nhân hôn mê bất tỉnh, tuyệt đối không đổ nước vào miệng tránh sặc phổi, tiêm ngay Glucagon 1mg bắp hoặc gọi cấp cứu 115 truyền Glucose 20-30% tĩnh mạch."
    },
    {
        "id": "doc_dia_07",
        "title": "Biến chứng Cấp tính Nguy kịch: Nhiễm toan Ceton (DKA) và HHS",
        "category": "EmergencyRule",
        "domain": "Diabetes",
        "source": "Hướng dẫn Chẩn đoán và Xử trí Cấp cứu Nội khoa",
        "content": "Nhiễm toan ceton do đái tháo đường (Diabetic Ketoacidosis - DKA) thường gặp ở Type 1 hoặc Type 2 khi stress nặng/nhiễm trùng. Đặc trưng bởi tam chứng: tăng đường huyết (> 250 mg/dL), toan chuyển hóa máu (pH < 7.3, Bicarbonate < 18 mEq/L) và ceton niệu/máu dương tính mạnh. Triệu chứng: buồn nôn, đau bụng dữ dội, thở nhanh sâu kiểu Kussmaul, hơi thở có mùi táo thối/axeton. Hội chứng tăng áp lực thẩm thấu do tăng đường huyết (HHS) thường gặp ở Type 2 cao tuổi với glucose > 600 mg/dL, áp lực thẩm thấu huyết tương > 320 mOsm/kg, mất nước sâu nhưng không có toan ceton. Cả hai đều là tình trạng cấp cứu khẩn cấp đòi hỏi hồi sức bù dịch tinh thể NaCl 0.9%, truyền insulin tĩnh mạch liên tục và điều chỉnh điện giải Kali."
    },
    {
        "id": "doc_dia_08",
        "title": "Chế độ Ăn uống, Chỉ số Đường huyết Thực phẩm (GI) và Tải đường (GL)",
        "category": "Nutrition",
        "domain": "Diabetes",
        "source": "Viện Dinh dưỡng Quốc gia & ADA Nutrition",
        "content": "Nguyên tắc dinh dưỡng cho người đái tháo đường: Không kiêng khem cực đoan mà cân đối tỷ lệ năng lượng: Carbohydrate 45-55%, Protein 15-20%, Lipid 25-30% (chất béo bão hòa < 7%). Ưu tiên thực phẩm có Chỉ số Đường huyết thấp (GI < 55) như gạo lứt, yến mạch nguyên cám, đậu đỗ, rau xanh họ cải. Chất xơ cần đạt 14g/1000 kcal (khoảng 25-35g/ngày) giúp tạo gel làm chậm quá trình tiêu hóa tinh bột và giảm hấp thu cholesterol. Hạn chế tối đa thực phẩm GI cao (> 70) như bánh mì trắng, khoai tây chiên, bánh kẹo ngọt, nước ngọt có ga. Sử dụng mô hình Đĩa thức ăn lành mạnh: 1/2 đĩa là rau củ không tinh bột, 1/4 đĩa là protein nạc (ức gà, cá, đậu phụ) và 1/4 đĩa là tinh bột nguyên cám phức hợp."
    },
    {
        "id": "doc_dia_09",
        "title": "Vận động Thể lực và Kế hoạch Tập luyện Khoa học",
        "category": "Lifestyle",
        "domain": "Diabetes",
        "source": "ACSM & ADA Exercise Position",
        "content": "Hoạt động thể lực làm tăng biểu hiện của thụ thể vận chuyển glucose GLUT4 lên bề mặt màng tế bào cơ vân, giúp tế bào tiếp nhận đường trực tiếp mà không phụ thuộc insulin. Khuyến nghị chuẩn: Tối thiểu 150 phút tập aerobic cường độ trung bình mỗi tuần (đi bộ nhanh, bơi lội, đạp xe, khiêu vũ), chia đều ít nhất 3-5 ngày/tuần, không nghỉ quá 2 ngày liên tiếp. Kết hợp tập kháng lực (tập tạ, dây đàn hồi) 2-3 buổi/tuần để tăng khối cơ bắp và đốt cháy năng lượng nền. Lưu ý an toàn: Kiểm tra đường huyết trước tập; nếu glucose < 100 mg/dL cần ăn nhẹ 15g carb trước khi tập; nếu glucose > 250 mg/dL kèm ceton máu thì hoãn tập luyện vì vận động có thể làm tăng tiết hormone đối kháng khiến toan ceton nặng thêm."
    },
    {
        "id": "doc_dia_10",
        "title": "Tầm soát và Phòng ngừa Các Biến chứng Mạn tính Đa Cơ quan",
        "category": "Complications",
        "domain": "Diabetes",
        "source": "KDIGO, ADA & IWGDF Guidelines",
        "content": "Biến chứng mạn tính gồm 2 nhóm: (1) Biến chứng mạch máu nhỏ: Bệnh võng mạc (soi đáy mắt định kỳ 1 năm/lần từ lúc chẩn đoán với Type 2 và sau 5 năm với Type 1), Bệnh thận đái tháo đường (xét nghiệm tỷ lệ Albumin/Creatinine niệu - UACR và ước tính eGFR hàng năm), Bệnh thần kinh ngoại biên (kiểm tra cảm giác bàn chân bằng monofilament 10g); (2) Biến chứng mạch máu lớn: Nhồi máu cơ tim, tai biến mạch máu não, xơ vữa động mạch chi dưới. Chăm sóc bàn chân hàng ngày: Rửa chân bằng nước ấm, lau khô kẽ ngón, thoa kem dưỡng ẩm tránh nứt nẻ, mang tất cotton mềm và giày dép êm ái, tuyệt đối không đi chân đất hay ngâm chân nước quá nóng gây bỏng mất cảm giác."
    },
    {
        "id": "doc_dia_11",
        "title": "Quy tắc Kiểm soát Thuốc và Chống chỉ định Tuyệt đối trong Thực hành",
        "category": "MedicalGuardrail",
        "domain": "Diabetes",
        "source": "Dược thư Quốc gia Việt Nam & FDA Guardrails",
        "content": "An toàn dược lâm sàng đòi hỏi tuân thủ nghiêm ngặt các quy tắc loại trừ: (1) Metformin chống chỉ định tuyệt đối khi eGFR < 30 mL/phút/1.73m2, suy tim ứ huyết mất bù, sốc nhiễm trùng, nghiện rượu nặng hoặc suy gan cấp do nguy cơ toan acid lactic tử vong cao; (2) Nhóm ức chế SGLT2 cần tạm ngừng trước các phẫu thuật lớn 3 ngày hoặc khi mắc bệnh cấp tính nặng để tránh toan ceton thể đường huyết bình thường (Euglycemic DKA); (3) Thuốc nhóm Thiazolidinedione (Pioglitazone) chống chỉ định ở người suy tim NYHA III-IV vì gây ứ dịch; (4) Thuốc đồng vận GLP-1 (Semaglutide) chống chỉ định ở người có tiền sử cá nhân hoặc gia đình mắc ung thư biểu mô tuyến giáp thể tủy (MTC) hoặc hội chứng đa u nội tiết MEN 2."
    },
    {
        "id": "doc_dia_12",
        "title": "Chiến lược Can thiệp Tiền Đái tháo đường và Dự phòng Bệnh cấp 1",
        "category": "Prevention",
        "domain": "Diabetes",
        "source": "Nghiên cứu DPP (Diabetes Prevention Program)",
        "content": "Thử nghiệm lâm sàng bước ngoặt DPP chứng minh thay đổi lối sống tích cực giúp giảm tới 58% nguy cơ tiến triển từ tiền đái tháo đường thành đái tháo đường Type 2 thực sự (hiệu quả vượt trội so với chỉ dùng Metformin đơn thuần giảm 31%). Mục tiêu can thiệp cốt lõi: Giảm tối thiểu 7% trọng lượng cơ thể ban đầu ở người thừa cân; duy trì chế độ ăn giảm năng lượng (giảm 500-750 kcal/ngày), cắt giảm chất béo bão hòa; duy trì vận động thể lực 150 phút/tuần. Ở người tiền đái tháo đường có BMI >= 35 kg/m2, tuổi < 60 hoặc phụ nữ có tiền sử đái tháo đường thai kỳ, có thể cân nhắc sử dụng Metformin dự phòng sớm."
    }
]

def main():
    with open(CORPUS_PATH, 'w', encoding='utf-8') as f:
        json.dump(DOCUMENTS, f, ensure_ascii=False, indent=2)
    print(f"-> Successfully enriched Knowledge Base: {len(DOCUMENTS)} documents written to {CORPUS_PATH}")

if __name__ == '__main__':
    main()

