"""
Script: prepare_kg_rag_datasets.py
Mô tả: Khởi tạo và lưu trữ tập dữ liệu ngữ liệu văn bản (Corpus), các bộ ba tri thức (Triplets)
và bảng dữ liệu chỉ số (Tabular Metrics) cho 3 LOẠI DATA / 3 MIỀN DỮ LIỆU ĐỘC LẬP:
1. Bệnh tiểu đường (Diabetes Healthcare Dataset)
2. Thị trường Chứng khoán (Stock Market Dataset - VN30, FPT, HPG, VCB)
3. Thị trường Vàng & Hàng hóa (Gold Commodity Market Dataset - SJC, XAU, FED, DXY)
"""

import os
import sys
import json
import pandas as pd

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASETS_DIR = os.path.join(BASE_DIR, 'datasets')
KG_DATA_DIR = os.path.join(DATASETS_DIR, 'knowledge_graph')
os.makedirs(KG_DATA_DIR, exist_ok=True)

# ==============================================================================
# DATASET 1: BỆNH TIỂU ĐƯỜNG (DIABETES HEALTHCARE)
# ==============================================================================

diabetes_corpus = [
    {
        "id": "doc_dia_01",
        "title": "Tổng quan và Phân loại Bệnh Đái tháo đường",
        "category": "Classification",
        "domain": "Diabetes",
        "source": "Bộ Y tế Việt Nam & ADA 2024",
        "content": (
            "Đái tháo đường (Diabetes Mellitus) là một nhóm bệnh rối loạn chuyển hóa mạn tính đặc trưng bởi "
            "tình trạng tăng glucose huyết liên tục. Bệnh chia làm 3 thể chính: Đái tháo đường Type 1 (do tự miễn phá hủy "
            "tế bào beta đảo tụy dẫn đến thiếu hụt insulin tuyệt đối, thường gặp ở người trẻ), Đái tháo đường Type 2 "
            "(chiếm trên 90% số ca, do kháng insulin phối hợp với suy giảm bài tiết insulin tương đối, thường liên quan "
            "đến béo phì, ít vận động), và Đái tháo đường thai kỳ (Gestational Diabetes, xuất hiện trong tam cá nguyệt thứ 2 hoặc 3 của thai kỳ)."
        )
    },
    {
        "id": "doc_dia_02",
        "title": "Tiêu chuẩn chẩn đoán và Chỉ số xét nghiệm Đái tháo đường",
        "category": "Diagnosis",
        "domain": "Diabetes",
        "source": "ADA Guidelines 2024",
        "content": (
            "Chẩn đoán đái tháo đường dựa trên 1 trong 4 tiêu chuẩn lâm sàng sau: "
            "(1) HbA1c >= 6.5% (48 mmol/mol) được thực hiện tại phòng xét nghiệm chuẩn hóa theo NGSP; "
            "(2) Glucose huyết tương lúc đói (FPG, nhịn ăn ít nhất 8 giờ) >= 126 mg/dL (7.0 mmol/L); "
            "(3) Glucose huyết tương sau 2 giờ làm nghiệm pháp dung nạp glucose đường uống 75g (OGTT) >= 200 mg/dL (11.1 mmol/L); "
            "(4) Bệnh nhân có triệu chứng kinh điển của tăng glucose huyết kèm glucose huyết tương ngẫu nhiên >= 200 mg/dL (11.1 mmol/L). "
            "Giai đoạn tiền đái tháo đường (Prediabetes) được xác định khi HbA1c từ 5.7% đến 6.4%, hoặc FPG từ 100 đến 125 mg/dL."
        )
    },
    {
        "id": "doc_dia_03",
        "title": "Triệu chứng lâm sàng kinh điển và Cảnh báo sớm",
        "category": "Symptoms",
        "domain": "Diabetes",
        "source": "Cẩm nang Chẩn đoán Lâm sàng Nội tiết",
        "content": (
            "Triệu chứng kinh điển của đái tháo đường gồm hội chứng '4 nhiều': Ăn nhiều (Polyphagia - tế bào thiếu năng lượng kích thích trung tâm đói), "
            "Uống nhiều (Polydipsia - mất nước kích thích trung tâm khát), Tiểu nhiều (Polyuria - áp lực thẩm thấu niệu tăng do glucose vượt ngưỡng tái hấp thu thận > 180 mg/dL), "
            "và Sụt cân không rõ nguyên nhân (do phân giải mô cơ và mỡ thay thế glucose). "
            "Các dấu hiệu cảnh báo sớm khác bao gồm: Nhìn mờ tạm thời, Tê bì châm chích đầu chi (Dị cảm thần kinh ngoại biên), "
            "Mệt mỏi kiệt sức, và Các vết thương, trầy xước ở bàn chân cực kỳ lâu lành."
        )
    },
    {
        "id": "doc_dia_04",
        "title": "Biến chứng mạn tính và Cấp tính của Đái tháo đường",
        "category": "Complications",
        "domain": "Diabetes",
        "source": "Tạp chí Nội tiết & Hướng dẫn Cấp cứu",
        "content": (
            "Biến chứng mạch máu nhỏ: Bệnh võng mạc đái tháo đường (nguy cơ mù lòa), Bệnh thận đái tháo đường (tiểu đạm vi thể tiến triển suy thận mạn), "
            "Bệnh thần kinh đái tháo đường (mất cảm giác bảo vệ). Biến chứng mạch máu lớn: Xơ vữa động mạch vành (nhồi máu cơ tim tăng gấp 2-4 lần), "
            "Đột quỵ não, và Loét bàn chân đái tháo đường có nguy cơ hoại tử đoạn chi. "
            "Biến chứng cấp tính nguy hiểm: Nhiễm toan ceton (DKA - hơi thở mùi táo thối/acetone, thở nhanh Kussmaul, hôn mê) và "
            "Hội chứng tăng áp lực thẩm thấu (HHS - glucose máu > 600 mg/dL, mất nước nghiêm trọng)."
        )
    },
    {
        "id": "doc_dia_05",
        "title": "Phác đồ điều trị dùng thuốc và Dược lý học",
        "category": "Medication",
        "domain": "Diabetes",
        "source": "Dược thư Quốc gia & Hướng dẫn ADA 2024",
        "content": (
            "Metformin (nhóm Biguanide): Thuốc đầu tay cho Type 2; ức chế tân tạo glucose tại gan, tăng nhạy cảm insulin ngoại vi, không gây hạ đường huyết đơn độc. "
            "Chống chỉ định tuyệt đối khi eGFR < 30 mL/phút do nguy cơ toan acid lactic. "
            "Thuốc ức chế SGLT2 (Empagliflozin, Dapagliflozin): Tăng bài tiết glucose qua nước tiểu, có lợi ích vượt trội bảo vệ tim mạch, giảm suy tim và làm chậm suy thận. "
            "Thuốc đồng vận GLP-1 RA (Semaglutide): Kích thích tiết insulin phụ thuộc glucose, giảm cân mạnh mẽ và giảm đột quỵ tim mạch. "
            "Sulfonylurea (Gliclazide): Kích thích tụy tiết insulin, có tác dụng phụ nguy hiểm là hạ đường huyết cấp tính. "
            "Insulin: Liệu pháp sống còn bắt buộc cho Type 1 và khi Type 2 thất bại với thuốc viên."
        )
    }
]

diabetes_triplets = [
    ["Dai_thao_duong_Type_1", "Disease", "CO_CO_CHE_BENH_SINH", "Tu_mien_pha_huy_te_bao_beta_tuy", "Pathology", "Tự miễn kháng thể phá hủy tế bào beta đảo tụy", "ADA 2024"],
    ["Dai_thao_duong_Type_1", "Disease", "DIEU_TRI_BAT_BUOC_BANG", "Insulin", "Medication", "Insulin là liệu pháp sống còn tuyệt đối cho Type 1", "ADA 2024"],
    ["Dai_thao_duong_Type_1", "Disease", "NGUY_CO_BIEN_CHUNG_CAP", "Nhiem_toan_ceton_DKA", "Complication", "Thiếu insulin dẫn tới nhiễm toan ceton cấp tính", "QĐ 5481/BYT"],
    ["Dai_thao_duong_Type_1", "Disease", "CO_TRIEU_CHUNG", "Sut_can_nhanh", "Symptom", "Sụt cân nhanh do cơ thể dị hóa lipid và protein", "Lâm sàng nội tiết"],
    ["Dai_thao_duong_Type_1", "Disease", "CO_TRIEU_CHUNG", "Tieu_nhieu", "Symptom", "Tăng áp lực thẩm thấu nước tiểu gây tiểu nhiều", "Lâm sàng nội tiết"],
    ["Dai_thao_duong_Type_1", "Disease", "CO_TRIEU_CHUNG", "Uong_nhieu", "Symptom", "Mất nước nội bào kích thích phản xạ khát liên tục", "Lâm sàng nội tiết"],

    ["Dai_thao_duong_Type_2", "Disease", "CO_CO_CHE_BENH_SINH", "Khang_insulin_va_suy_giam_tiet_insulin", "Pathology", "Kháng insulin ngoại biên kèm suy giảm tiết insulin", "ADA 2024"],
    ["Dai_thao_duong_Type_2", "Disease", "YEU_TO_NGUY_CO_CHINH", "Beo_phi_va_it_van_dong", "RiskFactor", "Thừa cân béo phì là yếu tố nguy cơ lớn nhất", "ADA 2024"],
    ["Dai_thao_duong_Type_2", "Disease", "THUOC_DIEU_TRI_DAU_TAY", "Metformin", "Medication", "Metformin là chỉ định đầu tay trừ khi chống chỉ định", "ADA 2024"],
    ["Dai_thao_duong_Type_2", "Disease", "DIEU_TRI_BO_SUNG_BANG", "Empagliflozin_SGLT2i", "Medication", "Thuốc ức chế SGLT2 bảo vệ thận và tim mạch", "ADA 2024"],
    ["Dai_thao_duong_Type_2", "Disease", "DIEU_TRI_BO_SUNG_BANG", "Semaglutide_GLP1RA", "Medication", "Đồng vận GLP-1 giảm cân và giảm biến cố tim mạch", "ADA 2024"],
    ["Dai_thao_duong_Type_2", "Disease", "DIEU_TRI_KET_HOP", "Gliclazide_Sulfonylurea", "Medication", "Sulfonylurea kích thích tụy tiết insulin", "Dược thư"],
    ["Dai_thao_duong_Type_2", "Disease", "NGUY_CO_BIEN_CHUNG_CAP", "Tang_ap_luc_tham_thau_HHS", "Complication", "Hội chứng tăng áp lực thẩm thấu khi glucose > 600 mg/dL", "QĐ 5481/BYT"],
    ["Dai_thao_duong_Type_2", "Disease", "CO_TRIEU_CHUNG", "Nhin_mo", "Symptom", "Rối loạn thẩm thấu dịch thể thủy tinh", "Lâm sàng"],
    ["Dai_thao_duong_Type_2", "Disease", "CO_TRIEU_CHUNG", "Te_bi_dau_chi", "Symptom", "Tổn thương sợi thần kinh cảm giác ngoại biên", "Lâm sàng"],
    ["Dai_thao_duong_Type_2", "Disease", "CO_TRIEU_CHUNG", "Vet_thuong_lau_lanh", "Symptom", "Tổn thương vi mạch và suy giảm miễn dịch", "Lâm sàng"],

    ["Dai_thao_duong", "Disease", "CHAN_DOAN_XAC_DINH_BOI", "Xet_nghiem_HbA1c", "DiagnosticTest", "HbA1c >= 6.5% xác định chẩn đoán đái tháo đường", "ADA 2024"],
    ["Dai_thao_duong", "Disease", "CHAN_DOAN_XAC_DINH_BOI", "Glucose_huyet_luc_doi_FPG", "DiagnosticTest", "FPG >= 126 mg/dL (7.0 mmol/L) sau nhịn đói 8 giờ", "ADA 2024"],
    ["Dai_thao_duong", "Disease", "CHAN_DOAN_XAC_DINH_BOI", "Nghiem_phap_OGTT_2h", "DiagnosticTest", "Glucose huyết sau 2h uống 75g glucose >= 200 mg/dL", "ADA 2024"],
    ["Dai_thao_duong", "Disease", "GAY_BIEN_CHUNG_MAN", "Benh_vong_mac_dai_thao_duong", "Complication", "Tổn thương mao mạch võng mạc gây giảm thị lực, mù lòa", "Bộ Y tế"],
    ["Dai_thao_duong", "Disease", "GAY_BIEN_CHUNG_MAN", "Benh_than_dai_thao_duong", "Complication", "Xơ hóa cầu thận gây tiểu đạm và suy thận mạn", "Bộ Y tế"],
    ["Dai_thao_duong", "Disease", "GAY_BIEN_CHUNG_MAN", "Benh_than_kinh_ngoai_bien", "Complication", "Mất cảm giác bảo vệ đau nhiệt ở bàn chân", "Bộ Y tế"],
    ["Dai_thao_duong", "Disease", "GAY_BIEN_CHUNG_MAN", "Loet_ban_chan_dai_thao_duong", "Complication", "Kết hợp tổn thương thần kinh và thiếu máu nuôi gây loét đoạn chi", "Ngoại khoa"],

    ["Metformin", "Medication", "CO_CHE_DUOC_LY", "Uc_che_tan_tao_glucose_gan", "Mechanism", "Giảm sản xuất glucose tại gan và tăng nhạy cảm insulin", "Dược thư"],
    ["Metformin", "Medication", "CHONG_CHI_DINH_KHI", "Suy_than_eGFR_duoi_30", "Contraindication", "Nguy cơ tích tụ gây nhiễm toan lactic tử vong", "Dược thư"],
    ["Empagliflozin_SGLT2i", "Medication", "CO_CHE_DUOC_LY", "Tang_bai_tiet_glucose_qua_than", "Mechanism", "Khóa SGLT2 ở thận thải 70g glucose/ngày qua nước tiểu", "Dược thư"],
    ["Empagliflozin_SGLT2i", "Medication", "LOI_ICH_DAC_BIET", "Bao_ve_tim_mach_va_than", "ClinicalBenefit", "Giảm tỷ lệ tử vong do tim mạch và giảm nhập viện vì suy tim", "EMPA-REG"],
    ["Gliclazide_Sulfonylurea", "Medication", "TAC_DUNG_PHU_NGUY_HIEM", "Ha_duong_huyet_cap", "SideEffect", "Kích thích tụy liên tục dễ gây hạ đường huyết nguy hiểm", "Dược thư"]
]

# ==============================================================================
# DATASET 2: THỊ TRƯỜNG CHỨNG KHOÁN (STOCK MARKET)
# ==============================================================================

stock_corpus = [
    {
        "id": "doc_stk_01",
        "title": "Cổ phiếu Tập đoàn FPT - Đầu tàu Công nghệ thông tin và AI của Việt Nam",
        "category": "Stock_VN30",
        "domain": "Stock",
        "source": "Báo cáo thường niên FPT & SSI Research",
        "content": (
            "Công ty Cổ phần FPT (Mã: FPT, sàn HOSE) là tập đoàn công nghệ hàng đầu Việt Nam, hoạt động trên 3 trụ cột: "
            "Công nghệ (Xuất khẩu phần mềm, Chuyển đổi số, Bán dẫn, Trí tuệ Nhân tạo AI), Viễn thông (FPT Telecom, Data Center), "
            "và Giáo dục (Đại học FPT). Doanh thu xuất khẩu dịch vụ CNTT đạt mốc 1 tỷ USD, duy trì mức tăng trưởng lợi nhuận đều đặn 18-22%/năm, "
            "ROE luôn vượt ngưỡng 25-28%, tiền mặt dồi dào và đòn bẩy nợ vay thấp. FPT hưởng lợi lớn từ xu hướng đầu tư hạ tầng AI, "
            "hợp tác chiến lược với NVIDIA thành lập AI Factory và hưởng lợi khi tỷ giá USD/VND tăng do phần lớn doanh thu thu về bằng USD và JPY."
        )
    },
    {
        "id": "doc_stk_02",
        "title": "Cổ phiếu Tập đoàn Hòa Phát (HPG) - Vua Thép và Tính chu kỳ nền kinh tế",
        "category": "Stock_VN30",
        "domain": "Stock",
        "source": "VNDirect Research & BCTC Hòa Phát",
        "content": (
            "Công ty Cổ phần Tập đoàn Hòa Phát (Mã: HPG, sàn HOSE) là nhà sản xuất thép lớn nhất Đông Nam Á với công suất hơn 8.5 triệu tấn/năm, "
            "đang triển khai đại dự án Khu liên hợp Dung Quất 2. HPG là cổ phiếu chu kỳ điển hình (Cyclical Stock). "
            "Lợi nhuận của HPG phụ thuộc mật thiết vào: (1) Biên crack spread giữa giá thép xây dựng/HRC và giá quặng sắt, than mỡ coke nhập khẩu; "
            "(2) Chu kỳ phục hồi của thị trường bất động sản xây dựng và tiến độ giải ngân vốn đầu tư công hạ tầng (cao tốc, sân bay Long Thành); "
            "(3) Tỷ giá USD/VND và lãi suất vay vốn ngân hàng, do HPG nhập khẩu nguyên liệu bằng USD và có dư nợ vay tài trợ dự án lớn."
        )
    },
    {
        "id": "doc_stk_03",
        "title": "Cổ phiếu Ngân hàng TMCP Ngoại thương Việt Nam - Vietcombank (VCB)",
        "category": "Stock_VN30",
        "domain": "Stock",
        "source": "Báo cáo phân tích Chứng khoán Bản Việt (VCSC)",
        "content": (
            "Ngân hàng TMCP Ngoại thương Việt Nam (Mã: VCB, sàn HOSE) là định chế tài chính số 1 hệ thống về quy mô vốn hóa, uy tín và chất lượng tài sản. "
            "Lợi thế cạnh tranh con hào kinh tế (Economic Moat) của VCB: (1) Chiếm lĩnh vị thế độc tôn thanh toán quốc tế và kinh doanh ngoại hối; "
            "(2) Tỷ lệ tiền gửi không kỳ hạn (CASA) liên tục ở mức top đầu (~33-35%), giúp chi phí vốn huy động rẻ nhất hệ thống; "
            "(3) Tỷ lệ nợ xấu (NPL) được kiểm soát dưới 1.0%, đi kèm tỷ lệ trích lập bao phủ nợ xấu (LLR) vượt 250-300%. "
            "VCB đóng vai trò trụ đỡ chỉ số VN-Index, là lựa chọn số 1 của các quỹ ngoại khi đầu tư vào cổ phiếu tài chính Việt Nam."
        )
    },
    {
        "id": "doc_stk_04",
        "title": "Chính sách tiền tệ, Lãi suất điều hành và Thị trường Chứng khoán VN-Index",
        "category": "Macro_Policy",
        "domain": "Stock",
        "source": "Kinh tế học Tài chính Ngân hàng",
        "content": (
            "Lãi suất điều hành của Ngân hàng Nhà nước (SBV) và thị trường chứng khoán có tương quan nghịch chiều mạnh mẽ (Negative Correlation). "
            "Khi NHNN hạ lãi suất tái cấp vốn và trần lãi suất huy động, chi phí lãi vay của các doanh nghiệp niêm yết giảm xuống giúp cải thiện lợi nhuận (EPS tăng), "
            "đồng thời dòng tiền tiết kiệm cá nhân rút khỏi kênh ngân hàng để tìm kiếm tỷ suất sinh lời hấp dẫn hơn trên sàn chứng khoán, "
            "thúc đẩy thanh khoản và định giá P/E của toàn thị trường VN-Index mở rộng."
        )
    }
]

stock_triplets = [
    ["FPT", "Stock", "THUOC_NHOM_NGANH", "Cong_nghe_thong_tin", "Sector", "FPT đứng đầu nhóm ngành công nghệ phần mềm tại VN", "HOSE"],
    ["FPT", "Stock", "NIEM_YET_TREN_SAN", "HOSE_VN30", "StockExchange", "FPT nằm trong rổ chỉ số 30 cổ phiếu trụ cột VN30", "HOSE"],
    ["FPT", "Stock", "CO_DONG_LUC_TANG_TRUONG", "Xuat_khau_phan_mem_va_AI", "GrowthDriver", "Hợp tác NVIDIA phát triển AI Factory và chip bán dẫn", "SSI Research"],
    ["FPT", "Stock", "CO_CHI_SO_ROE", "ROE_tren_25_phan_tram", "FinancialMetric", "Tỷ suất sinh lời trên vốn chủ sở hữu cực cao và bền vững", "BCTC 2023"],
    ["FPT", "Stock", "HUONG_LOI_KHI", "Ty_gia_USD_VND_tang", "MacroImpact", "Doanh thu xuất khẩu nhận bằng USD nên hưởng chênh lệch tỷ giá", "VNDirect"],

    ["HPG", "Stock", "THUOC_NHOM_NGANH", "Thep_va_Vat_lieu_xay_dung", "Sector", "Hòa Phát là nhà sản xuất thép lớn nhất Việt Nam", "HOSE"],
    ["HPG", "Stock", "NIEM_YET_TREN_SAN", "HOSE_VN30", "StockExchange", "HPG là cổ phiếu thanh khoản hàng đầu rổ VN30", "HOSE"],
    ["HPG", "Stock", "CO_DAC_TINH_CO_PHIEU", "Co_phieu_chu_ky_Cyclical", "StockProperty", "Biến động lợi nhuận bám sát chu kỳ xây dựng bất động sản", "Báo cáo CTCK"],
    ["HPG", "Stock", "CO_DONG_LUC_TANG_TRUONG", "Dai_du_an_Dung_Quat_2", "GrowthDriver", "Tăng gấp đôi công suất HRC khi Dung Quất 2 vận hành", "HPG 2024"],
    ["HPG", "Stock", "HUONG_LOI_KHI", "Giai_ngan_dau_tu_cong_tang", "MacroImpact", "Xây dựng hạ tầng cao tốc làm tăng nhu cầu thép thanh", "Bộ Tài chính"],
    ["HPG", "Stock", "CHIU_RUI_RO_KHI", "Gia_quang_sat_va_than_coke_tang", "RiskFactor", "Chi phí nguyên liệu nhập khẩu làm co hẹp biên lợi nhuận gộp", "Báo cáo ngành"],

    ["VCB", "Stock", "THUOC_NHOM_NGANH", "Ngan_hang_tai_chinh", "Sector", "Vietcombank là ngân hàng có vốn hóa lớn nhất TTCK", "HOSE"],
    ["VCB", "Stock", "NIEM_YET_TREN_SAN", "HOSE_VN30", "StockExchange", "VCB có tỷ trọng vốn hóa chi phối lớn nhất VN-Index", "HOSE"],
    ["VCB", "Stock", "CO_LOI_THE_CANH_TRANH", "Ty_le_CASA_top_dau_he_thong", "FinancialMetric", "CASA cao giúp duy trì chi phí huy động vốn rẻ nhất", "VCSC"],
    ["VCB", "Stock", "CO_CHI_SO_AN_TOAN", "Ty_le_bao_phu_no_xau_LLR_cao", "FinancialMetric", "Tỷ lệ trích lập bao phủ nợ xấu vượt 250%", "BCTC VCB"],
    ["VCB", "Stock", "HUONG_LOI_KHI", "Tang_truong_tin_dung_on_dinh", "MacroImpact", "Mở rộng quy mô dư nợ cho vay với biên lãi ròng NIM tốt", "SBV"],

    ["Lai_suat_dieu_hanh", "MacroPolicy", "TAC_DONG_NGHICH_CHIEU_TOI", "Thi_truong_chung_khoan_VN_Index", "FinancialMarket", "Lãi suất hạ kích thích dòng tiền đổ vào chứng khoán", "Kinh tế học"],
    ["Lai_suat_dieu_hanh", "MacroPolicy", "TAC_DONG_DONG_PHA_TOI", "Chi_phi_von_doanh_nghiep", "FinancialMetric", "Lãi suất tăng đẩy chi phí vay của doanh nghiệp lên cao", "Lý thuyết tài chính"]
]

# ==============================================================================
# DATASET 3: THỊ TRƯỜNG VÀNG & HÀNG HÓA (GOLD COMMODITY MARKET)
# ==============================================================================

gold_corpus = [
    {
        "id": "doc_gld_01",
        "title": "Cơ chế biến động Giá Vàng Thế giới XAU/USD và Quan hệ với Lãi suất FED",
        "category": "Gold_World",
        "domain": "Gold",
        "source": "World Gold Council & Bloomberg",
        "content": (
            "Vàng (Gold - ký hiệu XAU) là tài sản phòng hộ rủi ro (Safe Haven Asset) và hàng rào chống lạm phát kinh điển toàn cầu. "
            "Biến động giá vàng thế giới chịu tác động nghịch đảo mạnh nhất từ: "
            "(1) Lãi suất thực tế của Cục Dự trữ Liên bang Mỹ (FED) - Vì vàng là tài sản không sinh lãi suất (Non-yielding asset), "
            "khi FED tăng lãi suất, chi phí cơ hội nắm giữ vàng tăng cao, dòng vốn dịch chuyển sang trái phiếu kho bạc Mỹ kéo giá vàng giảm; "
            "ngược lại khi FED hạ lãi suất, vàng bùng nổ tăng giá. "
            "(2) Chỉ số đồng Đô la Mỹ (DXY) - Vàng được định giá bằng USD, khi DXY tăng, vàng trở nên đắt đỏ hơn với các đồng tiền khác, làm giảm lực cầu nhập khẩu."
        )
    },
    {
        "id": "doc_gld_02",
        "title": "Thị trường Vàng Việt Nam: Vàng miếng SJC và Vàng nhẫn 999.9",
        "category": "Gold_Vietnam",
        "domain": "Gold",
        "source": "Ngân hàng Nhà nước Việt Nam (SBV)",
        "content": (
            "Thị trường vàng trong nước gồm Vàng miếng SJC (Thương hiệu vàng quốc gia quản lý theo Nghị định 24/2012/NĐ-CP) "
            "và Vàng nhẫn tròn trơn 999.9 của các thương hiệu lớn. Giá vàng trong nước chịu ảnh hưởng bởi 3 động lực chính: "
            "(1) Giá vàng thế giới quy đổi theo tỷ giá USD/VND; "
            "(2) Nguồn cung hạn chế do NHNN không cấp phép nhập khẩu vàng nguyên liệu định kỳ dẫn tới chênh lệch giá (Premium) giữa SJC và thế giới có lúc lên tới 15-20 triệu đồng/lượng; "
            "(3) Tâm lý tích trữ phòng ngừa mất giá tiền tệ của người dân. "
            "Khi NHNN tổ chức can thiệp bán vàng bình ổn qua 4 ngân hàng quốc doanh (Big 4) và SJC, chênh lệch giá vàng SJC lập tức thu hẹp đáng kể."
        )
    },
    {
        "id": "doc_gld_03",
        "title": "Tác động của Lạm phát CPI, Bất ổn Địa chính trị và Tỷ giá USD/VND tới Giá Vàng",
        "category": "Gold_Macro_Risks",
        "domain": "Gold",
        "source": "Kinh tế học Hàng hóa Vĩ mô",
        "content": (
            "Vàng có mối tương quan thuận mạnh mẽ với các cú sốc rủi ro vĩ mô: "
            "(1) Khi lạm phát CPI toàn cầu vượt ngoài tầm kiểm soát, sức mua của tiền giấy suy giảm, thúc đẩy cả ngân hàng trung ương và nhà đầu tư cá nhân mua gom vàng tích trữ; "
            "(2) Trong các đợt căng thẳng địa chính trị, chiến tranh và khủng hoảng ngân hàng, dòng tiền tháo chạy khỏi các tài sản rủi ro (Risk-off) "
            "để tìm nơi trú ẩn an toàn tuyệt đối tại vàng; "
            "(3) Tại thị trường Việt Nam, tỷ giá USD/VND tăng nóng là động lực trực tiếp kéo giá vàng quy đổi nội địa tăng vọt, ngay cả khi giá vàng thế giới đứng yên."
        )
    }
]

gold_triplets = [
    ["Gia_Vang_The_Gioi_XAU", "Commodity", "DINH_GIA_BANG", "Dong_Do_la_My_USD", "Currency", "Vàng được giao dịch và thanh toán quốc tế bằng USD", "WGC"],
    ["Gia_Vang_The_Gioi_XAU", "Commodity", "CO_TINH_CHAT_TAI_SAN", "Phong_ho_lam_phat_va_rui_ro", "AssetProperty", "Tài sản trú ẩn an toàn khi có khủng hoảng địa chính trị", "Bloomberg"],
    ["Gia_Vang_The_Gioi_XAU", "Commodity", "BI_AP_LUC_GIAM_KHI", "FED_tang_lai_suat_dieu_hanh", "MacroPolicy", "Lãi suất tăng làm tăng chi phí cơ hội nắm giữ vàng", "Kinh tế học"],
    ["Gia_Vang_The_Gioi_XAU", "Commodity", "BI_AP_LUC_GIAM_KHI", "Chi_so_DXY_tang_manh", "MacroIndicator", "Đồng USD mạnh lên làm vàng trở nên đắt đỏ với các nước khác", "Reuters"],
    ["Gia_Vang_The_Gioi_XAU", "Commodity", "BUNG_NO_TANG_GIA_KHI", "Cang_thang_dia_chinh_tri_va_chien_tranh", "MacroRisk", "Nhu cầu trú ẩn vốn của các ngân hàng trung ương toàn cầu", "WGC Report"],

    ["Gia_Vang_Mieng_SJC", "Commodity", "CHU_TRI_QUAN_LY_BOI", "Ngan_hang_Nha_nuoc_Viet_Nam", "RegulatoryAgency", "Thương hiệu vàng quốc gia quản lý theo Nghị định 24", "Nghị định 24"],
    ["Gia_Vang_Mieng_SJC", "Commodity", "CHIU_TAC_DONG_TRUC_TIEP_TU", "Gia_Vang_The_Gioi_XAU", "Commodity", "Quy đổi tương ứng qua tỷ giá USD/VND thị trường", "SBV"],
    ["Gia_Vang_Mieng_SJC", "Commodity", "CO_HIEN_TUONG_CHENH_LECH", "Chenh_lech_gia_Premium_cao", "MarketAnomaly", "Cung khan hiếm khiến giá SJC cao hơn thế giới 10-18 triệu/lượng", "Báo Đầu tư"],
    ["Gia_Vang_Mieng_SJC", "Commodity", "BI_THU_HEP_CHENH_LECH_KHI", "NHNN_ban_vang_can_thiep_Big4", "PolicyAction", "Biện pháp bán vàng bình ổn qua 4 NHTM và SJC", "SBV 2024"],

    ["Ty_gia_USD_VND", "MacroIndicator", "TAC_DONG_TRUC_TIEP_TOI", "Gia_Vang_trong_nuoc", "Commodity", "Tỷ giá tăng đẩy giá vàng quy đổi trong nước tăng theo", "SBV"],
    ["Lam_phat_CPI_cao", "MacroIndicator", "THUC_DAY_DONG_TIEN_TOI", "Tich_tru_Vang_va_Bat_dong_san", "AssetClass", "Người dân tìm kênh bảo toàn sức mua của đồng tiền", "Thực tiễn VN"]
]

# ==============================================================================
# BẢNG DỮ LIỆU ĐỊNH LƯỢNG (TABULAR METRICS CSV CHO CẢ 3 LOẠI DATA)
# ==============================================================================

tabular_diabetes = pd.DataFrame([
    {"Chi_So": "HbA1c_Nguoi_Binh_Thuong", "Gia_Tri_Nguong": "< 5.7%", "Don_Vi": "%", "Y_Nghia": "Đường huyết trung bình 3 tháng bình thường"},
    {"Chi_So": "HbA1c_Tien_Dai_Thao_Duong", "Gia_Tri_Nguong": "5.7% - 6.4%", "Don_Vi": "%", "Y_Nghia": "Rối loạn dung nạp glucose, nguy cơ cao"},
    {"Chi_So": "HbA1c_Chan_Doan_Tieu_Duong", "Gia_Tri_Nguong": ">= 6.5%", "Don_Vi": "%", "Y_Nghia": "Xác định mắc đái tháo đường (chuẩn hóa NGSP)"},
    {"Chi_So": "Glucose_Huyet_Luc_Doi_FPG", "Gia_Tri_Nguong": ">= 126 mg/dL", "Don_Vi": "mg/dL (7.0 mmol/L)", "Y_Nghia": "Nhịn ăn ít nhất 8 giờ"},
    {"Chi_So": "Nghiem_Phap_OGTT_2h", "Gia_Tri_Nguong": ">= 200 mg/dL", "Don_Vi": "mg/dL (11.1 mmol/L)", "Y_Nghia": "Sau uống 75g glucose đường uống"}
])

tabular_stock = pd.DataFrame([
    {"Ma_CP": "FPT", "Nganh": "Cong_nghe_AI", "San": "HOSE_VN30", "ROE": "28.5%", "PE": "22.4", "Dong_Luc": "Xuat khau phan mem, hop tac NVIDIA AI Factory"},
    {"Ma_CP": "HPG", "Nganh": "Thep_Xay_dung", "San": "HOSE_VN30", "ROE": "14.2%", "PE": "13.8", "Dong_Luc": "Dai du an Dung Quat 2, dau tu cong ha tang"},
    {"Ma_CP": "VCB", "Nganh": "Ngan_hang_Tai_chinh", "San": "HOSE_VN30", "ROE": "21.6%", "PE": "15.2", "Dong_Luc": "CASA top dau he thong, ty le bao phu no xau > 250%"}
])

tabular_gold = pd.DataFrame([
    {"Loai_Vang": "Vang_The_Gioi_XAU", "Don_Vi_Tinh": "USD/Ounce", "Yeu_To_Chi_Phoi_1": "Lai suat FED (nghich chieu)", "Yeu_To_Chi_Phoi_2": "Chi so DXY dong USD"},
    {"Loai_Vang": "Vang_Mieng_SJC", "Don_Vi_Tinh": "Trieu dong/Luong", "Yeu_To_Chi_Phoi_1": "Gia the gioi quy doi Ty gia USD/VND", "Yeu_To_Chi_Phoi_2": "Cung khan hiem Nghi dinh 24"},
    {"Loai_Vang": "Vang_Nhan_9999", "Don_Vi_Tinh": "Trieu dong/Luong", "Yeu_To_Chi_Phoi_1": "Sat gia the gioi hon SJC", "Yeu_To_Chi_Phoi_2": "Nhu cau tich luy tieu dung"}
])

def main():
    print("=" * 70)
    print("KHỞI TẠO ĐẦY ĐỦ 3 LOẠI DATASET: TIỂU ĐƯỜNG, CHỨNG KHOÁN, GIÁ VÀNG")
    print("=" * 70)

    # 1. Lưu Dataset 1: Tiểu đường
    with open(os.path.join(KG_DATA_DIR, "diabetes_corpus.json"), "w", encoding="utf-8") as f:
        json.dump(diabetes_corpus, f, ensure_ascii=False, indent=2)
    df_dia_triplets = pd.DataFrame(diabetes_triplets, columns=["head", "head_type", "relation", "tail", "tail_type", "description", "source"])
    df_dia_triplets.to_csv(os.path.join(KG_DATA_DIR, "diabetes_triplets.csv"), index=False, encoding="utf-8-sig")
    tabular_diabetes.to_csv(os.path.join(KG_DATA_DIR, "diabetes_clinical_metrics.csv"), index=False, encoding="utf-8-sig")
    print(f"[Dataset 1] Đái tháo đường: {len(diabetes_corpus)} docs, {len(df_dia_triplets)} triplets, Tabular CSV ready.")

    # 2. Lưu Dataset 2: Chứng khoán
    with open(os.path.join(KG_DATA_DIR, "stock_corpus.json"), "w", encoding="utf-8") as f:
        json.dump(stock_corpus, f, ensure_ascii=False, indent=2)
    df_stock_triplets = pd.DataFrame(stock_triplets, columns=["head", "head_type", "relation", "tail", "tail_type", "description", "source"])
    df_stock_triplets.to_csv(os.path.join(KG_DATA_DIR, "stock_triplets.csv"), index=False, encoding="utf-8-sig")
    tabular_stock.to_csv(os.path.join(KG_DATA_DIR, "stock_financial_metrics.csv"), index=False, encoding="utf-8-sig")
    print(f"[Dataset 2] Chứng khoán: {len(stock_corpus)} docs, {len(df_stock_triplets)} triplets, Tabular CSV ready.")

    # 3. Lưu Dataset 3: Giá Vàng
    with open(os.path.join(KG_DATA_DIR, "gold_corpus.json"), "w", encoding="utf-8") as f:
        json.dump(gold_corpus, f, ensure_ascii=False, indent=2)
    df_gold_triplets = pd.DataFrame(gold_triplets, columns=["head", "head_type", "relation", "tail", "tail_type", "description", "source"])
    df_gold_triplets.to_csv(os.path.join(KG_DATA_DIR, "gold_triplets.csv"), index=False, encoding="utf-8-sig")
    tabular_gold.to_csv(os.path.join(KG_DATA_DIR, "gold_market_metrics.csv"), index=False, encoding="utf-8-sig")
    print(f"[Dataset 3] Thị trường Vàng: {len(gold_corpus)} docs, {len(df_gold_triplets)} triplets, Tabular CSV ready.")

    print("\nHoàn tất khởi tạo 3 tập dữ liệu độc lập!")

if __name__ == "__main__":
    main()
