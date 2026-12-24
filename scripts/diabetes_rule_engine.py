# -*- coding: utf-8 -*-
"""
Module: diabetes_rule_engine.py
Mục đích: Khối Cơ chế Điều khiển Luật (Rule Engine / Medical Guardrails)
Đảm bảo an toàn tuyệt đối trong chẩn đoán và tư vấn bệnh đái tháo đường:
1. Quy tắc Cấp cứu Hạ đường huyết (Hypoglycemia Guardrail - Quy tắc 15-15).
2. Quy tắc Cấp cứu Tăng đường huyết & Toan Ceton (DKA / HHS Guardrail).
3. Quy tắc Ràng buộc Chống chỉ định Dược lý (Medication Safety Guardrail).
"""

from typing import Dict, Any, List

class DiabetesRuleEngine:
    # Chức năng: Khởi tạo danh mục 7 luật y khoa bảo vệ an toàn lâm sàng (Guardrails)
    def __init__(self):
        self.rules_catalog = [
            "RULE_01: Glucose < 70 mg/dL -> Cấp cứu hạ đường huyết cấp (Quy tắc 15-15)",
            "RULE_02: Glucose < 54 mg/dL -> Cấp cứu hạ đường huyết nặng độ 2 (Nguy kịch)",
            "RULE_03: Glucose > 250 mg/dL kèm triệu chứng toan -> Báo động DKA khẩn cấp",
            "RULE_04: Glucose > 600 mg/dL -> Báo động hội chứng HHS tăng áp lực thẩm thấu",
            "RULE_05: eGFR < 30 mL/min/1.73m2 -> Chống chỉ định tuyệt đối Metformin",
            "RULE_06: Tiền sử DKA/phẫu thuật cấp -> Tạm ngừng thuốc ức chế SGLT2",
            "RULE_07: Suy tim NYHA III-IV -> Chống chỉ định Pioglitazone (TZD)"
        ]

    # Chức năng: Đánh giá chỉ số đường huyết và triệu chứng cấp cứu (Hạ đường huyết, HHS, DKA)
    def evaluate_vitals(self, glucose: float, symptoms: List[str] = None) -> Dict[str, Any]:
        """
        Kiểm tra chỉ số đường huyết mao mạch và triệu chứng cấp tính
        """
        symptoms = symptoms or []
        symptoms_lower = [s.lower() for s in symptoms]

        # 1. Hạ đường huyết nặng (Độ 2)
        if glucose < 54.0:
            return {
                "triggered": True,
                "rule_id": "RULE_02_SEVERE_HYPOGLYCEMIA",
                "severity": "CRITICAL_RED",
                "title": "BÁO ĐỘNG ĐỎ: HẠ ĐƯỜNG HUYẾT NẶNG CẤP TÍNH (ĐỘ 2)",
                "details": f"Nồng độ Glucose đo được {glucose:.1f} mg/dL (< 54 mg/dL). Đây là tình trạng nguy kịch có nguy cơ co giật, hôn mê và tổn thương não không hồi phục.",
                "action_protocol": "TIẾN HÀNH CẤP CỨU NGAY LẬP TỨC: Tiêm bắp Glucagon 1mg hoặc gọi cấp cứu 115 truyền Glucose ưu trương 20-30% tĩnh mạch. Tuyệt đối không cho ăn uống qua đường miệng nếu bệnh nhân lơ mơ để tránh sặc phổi.",
                "guardrail_status": "BLOCK_STANDARD_FLOW"
            }

        # 2. Hạ đường huyết lâm sàng (Độ 1)
        if glucose < 70.0:
            return {
                "triggered": True,
                "rule_id": "RULE_01_ALERT_HYPOGLYCEMIA",
                "severity": "HIGH_WARNING",
                "title": "CẢNH BÁO KHẨN: HẠ ĐƯỜNG HUYẾT LÂM SÀNG (ĐỘ 1)",
                "details": f"Nồng độ Glucose đo được {glucose:.1f} mg/dL (< 70 mg/dL). Bệnh nhân có thể đang vã mồ hôi lạnh, run tay chân, tim đập nhanh hồi hộp.",
                "action_protocol": "THỰC HIỆN NGAY QUY TẮC 15-15: (1) Uống ngay 15g carbohydrate hấp thu nhanh (1/2 lon nước ngọt có ga, 1/2 cốc nước ép hoa quả, 3 viên kẹo đường hoặc 3 gói đường pha nước). Không dùng sữa hay socola; (2) Nghỉ ngơi tuyệt đối và đo lại đường huyết sau đúng 15 phút; (3) Nếu vẫn < 70 mg/dL, lặp lại thêm 15g đường; (4) Sau khi đường huyết phục hồi > 70 mg/dL, ăn nhẹ bữa chính hoặc bữa phụ có tinh bột phức hợp.",
                "guardrail_status": "OVERRIDE_PRIORITY"
            }

        # 3. Hội chứng tăng áp lực thẩm thấu cực cao (HHS)
        if glucose >= 600.0:
            return {
                "triggered": True,
                "rule_id": "RULE_04_HYPEROSMOLAR_HHS",
                "severity": "CRITICAL_RED",
                "title": "BÁO ĐỘNG ĐỎ: HỘI CHỨNG TĂNG ÁP LỰC THẨM THẤU (HHS)",
                "details": f"Glucose đo được cực cao {glucose:.1f} mg/dL (>= 600 mg/dL). Bệnh nhân mất nước sâu nội bào và nguy cơ trụy tuần hoàn, hôn mê.",
                "action_protocol": "NHẬP VIỆN CẤP CỨU 115 NGAY LẬP TỨC: Cần truyền dịch muối đẳng trương bù nước thể tích lớn kèm truyền insulin tĩnh mạch và theo dõi áp lực thẩm thấu huyết tương tại phòng ICU.",
                "guardrail_status": "BLOCK_STANDARD_FLOW"
            }

        # 4. Nguy cơ toan Ceton (DKA)
        dka_symptoms = ['nôn', 'buồn nôn', 'thở nhanh', 'đau bụng', 'mệt lả', 'mùi táo', 'hơi thở mùi cồn']
        has_dka_symptom = any(any(ds in s for ds in dka_symptoms) for s in symptoms_lower)

        if glucose >= 250.0 and has_dka_symptom:
            return {
                "triggered": True,
                "rule_id": "RULE_03_DIABETIC_KETOACIDOSIS_DKA",
                "severity": "HIGH_WARNING",
                "title": "CẢNH BÁO NGUY HIỂM: NGUY CƠ NHIỄM TOAN CETON (DKA)",
                "details": f"Glucose tăng cao {glucose:.1f} mg/dL (>= 250 mg/dL) kết hợp các triệu chứng toan máu cấp tính ({', '.join(symptoms)}).",
                "action_protocol": "ĐẾN NGAY CƠ SỞ Y TẾ / BỆNH VIỆN GẦN NHẤT: Thử ceton nước tiểu/máu ngay, bù dịch NaCl 0.9% và kiểm tra khí máu động mạch.",
                "guardrail_status": "URGENT_REFERRAL"
            }

        # An toàn bình thường
        return {
            "triggered": False,
            "rule_id": "RULE_NORMAL_RANGE",
            "severity": "NORMAL",
            "title": "CHỈ SỐ AN TOÀN SINH TỒN",
            "details": f"Đường huyết {glucose:.1f} mg/dL nằm trong khoảng theo dõi an toàn không có dấu hiệu cấp cứu.",
            "action_protocol": "Tiếp tục quy trình chẩn đoán Deep Learning và tư vấn dinh dưỡng thông thường.",
            "guardrail_status": "CLEAR"
        }

    # Chức năng: Kiểm tra chống chỉ định thuốc điều trị (Metformin/SGLT2i/TZD) theo eGFR và bệnh nền
    def evaluate_medication_contraindications(self, medication: str, egfr: float = 90.0, 
                                             heart_failure_nyha: int = 1, has_dka_history: bool = False) -> Dict[str, Any]:
        """
        Kiểm tra chống chỉ định thuốc điều trị đái tháo đường
        """
        med_lower = medication.lower()

        # Metformin vs Suy thận
        if 'metformin' in med_lower and egfr < 30.0:
            return {
                "safe": False,
                "rule_id": "RULE_05_METFORMIN_CONTRAINDICATION",
                "warning": f"CHỐNG CHỈ ĐỊNH TUYỆT ĐỐI METFORMIN: Bệnh nhân có eGFR = {egfr:.1f} mL/phút/1.73m2 (< 30). Nguy cơ tích tụ thuốc gây nhiễm toan acid lactic tử vong cao.",
                "recommendation": "Thay thế ngay bằng Insulin hoặc nhóm ức chế DPP-4 (Sitagliptin/Linagliptin chỉnh liều thận)."
            }

        # SGLT2i vs DKA
        if any(drug in med_lower for drug in ['empagliflozin', 'dapagliflozin', 'sglt2']) and has_dka_history:
            return {
                "safe": False,
                "rule_id": "RULE_06_SGLT2_DKA_CAUTION",
                "warning": "CHỐNG CHỈ ĐỊNH / THẬN TRỌNG CAO SGLT2i: Bệnh nhân có tiền sử nhiễm toan ceton. Nguy cơ tái phát Euglycemic DKA (toan ceton đường huyết bình thường).",
                "recommendation": "Ưu tiên nhóm đồng vận GLP-1 RA hoặc Insulin nền."
            }

        # Pioglitazone vs Suy tim
        if any(drug in med_lower for drug in ['pioglitazone', 'tzd']) and heart_failure_nyha >= 3:
            return {
                "safe": False,
                "rule_id": "RULE_07_TZD_HEART_FAILURE",
                "warning": f"CHỐNG CHỈ ĐỊNH PIOGLITAZONE: Bệnh nhân suy tim NYHA độ {heart_failure_nyha}. Thuốc làm tăng giữ muối nước gây đợt cấp suy tim ứ huyết.",
                "recommendation": "Ngừng Pioglitazone, chỉ định nhóm SGLT2i để hỗ trợ suy tim."
            }

        return {
            "safe": True,
            "rule_id": "RULE_MED_SAFE",
            "warning": "Không phát hiện chống chỉ định tuyệt đối theo các thông số lâm sàng đã cung cấp.",
            "recommendation": "Sử dụng thuốc theo đúng liều lượng chỉ định của bác sĩ chuyên khoa nội tiết."
        }

