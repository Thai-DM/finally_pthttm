# -*- coding: utf-8 -*-
"""
Dịch vụ suy luận & truy xuất dữ liệu cho các Tab mở rộng:
1. Dự đoán Giá nhà Việt Nam (housing_rf_bundle.pkl)
2. Phân tích Thị trường Chứng khoán VN30 & Vàng (Live quotes + datasets/market/*)
3. Dự đoán Khách hàng Rời mạng Telco Churn (telco_churn_bundle.pkl)
"""

from concurrent.futures import ThreadPoolExecutor
import csv
import json
import os
import sys
import time
import urllib.request
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
EXTRAS_MODEL_DIR = os.path.join(BASE_DIR, "deploy", "saved_models", "extras")
MARKET_DATA_DIR = os.path.join(BASE_DIR, "datasets", "market")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from rag_engine import HybridRAGRetriever

_HOUSING_BUNDLE: Optional[Dict[str, Any]] = None
_TELCO_BUNDLE: Optional[Dict[str, Any]] = None
_MARKET_CACHE: Optional[Dict[str, Any]] = None
_QUOTES_CACHE: Dict[str, Any] = {"ts": 0.0, "data": {}}


def _get_housing_bundle() -> Dict[str, Any]:
    global _HOUSING_BUNDLE
    if _HOUSING_BUNDLE is None:
        path = os.path.join(EXTRAS_MODEL_DIR, "housing_rf_bundle.pkl")
        _HOUSING_BUNDLE = joblib.load(path)
    return _HOUSING_BUNDLE


def _get_telco_bundle() -> Dict[str, Any]:
    global _TELCO_BUNDLE
    if _TELCO_BUNDLE is None:
        path = os.path.join(EXTRAS_MODEL_DIR, "telco_churn_bundle.pkl")
        _TELCO_BUNDLE = joblib.load(path)
    return _TELCO_BUNDLE


def _read_csv_rows(path: str) -> List[Dict[str, str]]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def _get_market_cache() -> Dict[str, Any]:
    global _MARKET_CACHE
    if _MARKET_CACHE is None:
        with open(os.path.join(MARKET_DATA_DIR, "stock_corpus.json"), "r", encoding="utf-8-sig") as f:
            stock_corpus = json.load(f)
        with open(os.path.join(MARKET_DATA_DIR, "gold_corpus.json"), "r", encoding="utf-8-sig") as f:
            gold_corpus = json.load(f)
        _MARKET_CACHE = {
            "stock_metrics": _read_csv_rows(os.path.join(MARKET_DATA_DIR, "stock_financial_metrics.csv")),
            "gold_metrics": _read_csv_rows(os.path.join(MARKET_DATA_DIR, "gold_market_metrics.csv")),
            "stock_retriever": HybridRAGRetriever(stock_corpus),
            "gold_retriever": HybridRAGRetriever(gold_corpus),
            "all_retriever": HybridRAGRetriever(stock_corpus + gold_corpus),
        }
    return _MARKET_CACHE


def _fetch_single_quote(sym: str) -> Optional[Dict[str, Any]]:
    try:
        req = urllib.request.Request(
            f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=5d&interval=1d",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(req, timeout=3.5) as r:
            res = json.loads(r.read().decode("utf-8"))["chart"]["result"][0]
        meta = res["meta"]
        closes = [float(c) for c in res["indicators"]["quote"][0]["close"] if c is not None]
        price = float(meta.get("regularMarketPrice") or (closes[-1] if closes else 0.0))
        prev_day = float(closes[-2]) if len(closes) >= 2 else float(meta.get("chartPreviousClose") or price)
        base_5d = float(meta.get("chartPreviousClose") or (closes[0] if closes else price))

        day_chg_pct = ((price - prev_day) / prev_day * 100.0) if prev_day else 0.0
        trend_5d_pct = ((price - base_5d) / base_5d * 100.0) if base_5d else 0.0

        return {
            "symbol": sym,
            "price": round(price, 2),
            "currency": meta.get("currency", ""),
            "day_change_pct": round(day_chg_pct, 2),
            "trend_5d_pct": round(trend_5d_pct, 2),
        }
    except Exception:
        return None


def _get_live_quotes() -> Dict[str, Dict[str, Any]]:
    now = time.time()
    if now - _QUOTES_CACHE["ts"] < 60 and _QUOTES_CACHE["data"]:
        return _QUOTES_CACHE["data"]

    symbols = ["GC=F", "FPT.VN", "HPG.VN", "VCB.VN", "VND=X"]
    quotes: Dict[str, Dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=5) as ex:
        for res in ex.map(_fetch_single_quote, symbols):
            if res is not None:
                quotes[res["symbol"]] = res

    if quotes:
        _QUOTES_CACHE["ts"] = now
        _QUOTES_CACHE["data"] = quotes
    return _QUOTES_CACHE["data"]


def predict_housing(data: Dict[str, Any]) -> Dict[str, Any]:
    bundle = _get_housing_bundle()
    model = bundle["model"]
    feature_names: List[str] = bundle["feature_names"]

    area = float(data.get("area", 75.0))
    frontage = float(data.get("frontage", 5.0))
    access_road = float(data.get("access_road", 4.0))
    floors = float(data.get("floors", 3.0))
    bedrooms = float(data.get("bedrooms", 3.0))
    bathrooms = float(data.get("bathrooms", 2.0))

    vec = pd.DataFrame(np.zeros((1, len(feature_names)), dtype=np.float32), columns=feature_names)
    vec.loc[0, "Area"] = area
    vec.loc[0, "Frontage"] = frontage
    vec.loc[0, "Access Road"] = access_road
    vec.loc[0, "Floors"] = floors
    vec.loc[0, "Bedrooms"] = bedrooms
    vec.loc[0, "Bathrooms"] = bathrooms

    one_hot_pairs = [
        ("House direction", data.get("house_direction", "Unknown")),
        ("Balcony direction", data.get("balcony_direction", "Unknown")),
        ("Legal status", data.get("legal_status", "Have certificate")),
        ("Furniture state", data.get("furniture_state", "Full")),
    ]
    for prefix, val in one_hot_pairs:
        col = f"{prefix}_{val}"
        if col in vec.columns:
            vec.loc[0, col] = 1.0

    pred_ty = max(0.5, float(model.predict(vec)[0]))
    unit_trieu = (pred_ty * 1000.0) / max(area, 1.0)

    if pred_ty < 3.5:
        segment = "Phân khúc Phổ thông"
    elif pred_ty < 8.0:
        segment = "Phân khúc Trung cấp"
    elif pred_ty < 15.0:
        segment = "Phân khúc Cao cấp"
    else:
        segment = "Phân khúc Bất động sản Hạng sang"

    highlights: List[str] = []
    if frontage >= 5.0:
        highlights.append(f"Mặt tiền rộng {frontage:.1f}m tăng tính thanh khoản và tiềm năng kinh doanh.")
    if access_road >= 5.0:
        highlights.append(f"Đường vào {access_road:.1f}m (ô tô vào thuận tiện) là điểm cộng lớn về giá trị.")
    if data.get("legal_status") == "Have certificate":
        highlights.append("Đã có Sổ đỏ/Sổ hồng hoàn chỉnh, an toàn pháp lý khi giao dịch.")
    elif data.get("legal_status") == "Sale contract":
        highlights.append("Đang theo Hợp đồng mua bán; đơn giá thường chiết khấu nhẹ so với căn đã ra sổ.")
    if data.get("furniture_state") == "Full":
        highlights.append("Nội thất đầy đủ giúp người mua có thể dọn vào ở ngay.")
    if not highlights:
        highlights.append("Giá trị ước tính phản ánh mặt bằng diện tích và kết cấu tầng/phòng thực tế.")

    return {
        "predicted_price_ty": round(pred_ty, 2),
        "price_range_low_ty": round(max(0.5, pred_ty * 0.9), 2),
        "price_range_high_ty": round(pred_ty * 1.1, 2),
        "unit_price_trieu_m2": round(unit_trieu, 1),
        "segment": segment,
        "highlights": highlights,
        "dataset_rows": bundle.get("rows", 30223),
    }


def get_market_overview() -> Dict[str, Any]:
    cache = _get_market_cache()
    quotes = _get_live_quotes()
    return {
        "stocks": cache["stock_metrics"],
        "gold": cache["gold_metrics"],
        "quotes": quotes,
    }


def _format_quote_summary(sym: str, label: str, quotes: Dict[str, Dict[str, Any]], is_vnd: bool = False) -> Optional[str]:
    q = quotes.get(sym)
    if not q:
        return None
    price_str = f"{q['price']:,.0f} đ" if is_vnd else f"${q['price']:,.1f}/oz"
    day_dir = "tăng" if q["day_change_pct"] >= 0 else "giảm"
    w_dir = "tăng" if q["trend_5d_pct"] >= 0 else "giảm"
    return (
        f"- **{label}:** **{price_str}** "
        f"(Phiên gần nhất: {day_dir} **{q['day_change_pct']:+.2f}%** | Xu hướng 5 phiên: {w_dir} **{q['trend_5d_pct']:+.2f}%**)"
    )


def answer_market_query(query: str, category: str = "all") -> Dict[str, Any]:
    cache = _get_market_cache()
    quotes = _get_live_quotes()
    q_lower = query.lower()

    is_gold = category == "gold" or (
        category == "all"
        and any(k in q_lower for k in ["vàng", "vang", "sjc", "xau", "fed", "dxy", "tỷ giá", "lạm phát", "9999"])
    )
    if category == "stock" and not is_gold:
        retriever = cache["stock_retriever"]
        topic_label = "Thị trường Chứng khoán VN30"
    elif is_gold or category == "gold":
        retriever = cache["gold_retriever"]
        topic_label = "Thị trường Vàng & Kinh tế Vĩ mô"
    else:
        retriever = cache["all_retriever"]
        topic_label = "Thị trường Tài chính (VN30 & Vàng)"

    lines: List[str] = [f"### 💹 {topic_label}", ""]

    # Đính kèm số liệu giá thị trường mới nhất (nếu lấy được)
    live_bullets: List[str] = []
    if is_gold or any(k in q_lower for k in ["vàng", "vang", "sjc", "xau", "tỷ giá", "usd"]):
        g_line = _format_quote_summary("GC=F", "Vàng thế giới (Gold Futures)", quotes, is_vnd=False)
        fx_line = _format_quote_summary("VND=X", "Tỷ giá USD/VND tham chiếu", quotes, is_vnd=True)
        if g_line:
            live_bullets.append(g_line)
        if fx_line:
            live_bullets.append(fx_line)
        if quotes.get("GC=F") and quotes.get("VND=X"):
            approx_tael_tr = (quotes["GC=F"]["price"] * quotes["VND=X"]["price"] * 1.2057) / 1_000_000.0
            live_bullets.append(f"- **Giá vàng thế giới quy đổi (~1 lượng):** Khoảng **{approx_tael_tr:.2f} triệu đồng/lượng** *(chưa gồm thuế/phí & chênh lệch SJC trong nước)*.")
    else:
        for sym, code_kw, lbl in [
            ("FPT.VN", "fpt", "Cổ phiếu FPT"),
            ("HPG.VN", "hpg", "Cổ phiếu HPG"),
            ("VCB.VN", "vcb", "Cổ phiếu VCB"),
        ]:
            if code_kw in q_lower or not any(x in q_lower for x in ["fpt", "hpg", "vcb"]):
                s_line = _format_quote_summary(sym, lbl, quotes, is_vnd=True)
                if s_line:
                    live_bullets.append(s_line)

    if live_bullets:
        lines.append("**⚡ Dữ liệu giá thị trường cập nhật:**")
        lines.extend(live_bullets)
        lines.append("")
    else:
        lines.append("> ℹ️ *Hiện chưa kết nối được bảng giá trực tuyến, dưới đây là phân tích theo dữ liệu cơ bản & vĩ mô:*")
        lines.append("")

    docs = retriever.search(query, top_k=2)
    if docs:
        lines.append("**📚 Phân tích chuyên sâu & Yếu tố chi phối:**")
        for idx, doc in enumerate(docs, 1):
            lines.append(f"**{idx}. {doc.get('title', 'Phân tích thị trường')}**")
            lines.append(doc.get("content", ""))
            lines.append("")

    return {
        "topic": topic_label,
        "answer": "\n".join(lines).strip(),
        "sources": [{"title": d.get("title", ""), "source": d.get("source", "")} for d in docs],
        "quotes": quotes,
    }


def predict_telco(data: Dict[str, Any]) -> Dict[str, Any]:
    bundle = _get_telco_bundle()
    pipe = bundle["pipeline"]

    tenure = float(data.get("tenure", 12))
    monthly = float(data.get("MonthlyCharges", 70.0))
    total = data.get("TotalCharges")
    if total is None:
        total = max(monthly, tenure * monthly)

    row = {
        "gender": str(data.get("gender", "Male")),
        "SeniorCitizen": int(data.get("SeniorCitizen", 0)),
        "Partner": str(data.get("Partner", "No")),
        "Dependents": str(data.get("Dependents", "No")),
        "tenure": tenure,
        "PhoneService": str(data.get("PhoneService", "Yes")),
        "MultipleLines": str(data.get("MultipleLines", "No")),
        "InternetService": str(data.get("InternetService", "Fiber optic")),
        "OnlineSecurity": str(data.get("OnlineSecurity", "No")),
        "OnlineBackup": str(data.get("OnlineBackup", "No")),
        "DeviceProtection": str(data.get("DeviceProtection", "No")),
        "TechSupport": str(data.get("TechSupport", "No")),
        "StreamingTV": str(data.get("StreamingTV", "No")),
        "StreamingMovies": str(data.get("StreamingMovies", "No")),
        "Contract": str(data.get("Contract", "Month-to-month")),
        "PaperlessBilling": str(data.get("PaperlessBilling", "Yes")),
        "PaymentMethod": str(data.get("PaymentMethod", "Electronic check")),
        "MonthlyCharges": monthly,
        "TotalCharges": float(total),
    }

    df_in = pd.DataFrame([row])
    proba = float(pipe.predict_proba(df_in)[0][1])
    prob_pct = round(proba * 100.0, 1)

    if proba >= 0.55:
        risk_tier = "Nguy cơ Rời mạng Cao"
        risk_color = "#dc2626"
        action = "Liên hệ CSKH ưu tiên ngay: đề xuất chuyển sang gói hợp đồng 1 năm kèm ưu đãi giảm 15-20% hoặc tặng gói Bảo mật & Hỗ trợ kỹ thuật."
    elif proba >= 0.30:
        risk_tier = "Nguy cơ Trung bình"
        risk_color = "#d97706"
        action = "Gửi khảo sát hài lòng, tặng ưu đãi nâng cấp băng thông hoặc khuyến khích chuyển sang thanh toán tự động."
    else:
        risk_tier = "Khách hàng Ổn định (Rủi ro Thấp)"
        risk_color = "#15803d"
        action = "Duy trì chất lượng dịch vụ hiện tại và giới thiệu chương trình khách hàng thân thiết."

    factors: List[str] = []
    if row["Contract"] == "Month-to-month":
        factors.append("Hợp đồng từng tháng dễ hủy ngang khi có nhà mạng khác khuyến mãi.")
    elif row["Contract"] in ("One year", "Two year"):
        factors.append("Hợp đồng cam kết dài hạn giúp tỷ lệ gắn bó cao hơn rõ rệt.")
    if tenure <= 6:
        factors.append(f"Khách hàng mới ({tenure:.0f} tháng) thường nhạy cảm trong giai đoạn trải nghiệm đầu.")
    elif tenure >= 36:
        factors.append(f"Thâm niên gắn bó cao ({tenure:.0f} tháng) là điểm tích cực.")
    if row["InternetService"] == "Fiber optic" and monthly >= 75:
        factors.append(f"Cước Cáp quang cao ({monthly:.0f} USD/tháng) cần chú ý cân đối giá trị nhận được.")
    if row["PaymentMethod"] == "Electronic check":
        factors.append("Thanh toán thủ công qua séc điện tử có tỷ lệ rời mạng cao hơn tự động.")
    if row["OnlineSecurity"] == "No" and row["TechSupport"] == "No" and row["InternetService"] != "No":
        factors.append("Chưa đăng ký dịch vụ Bảo mật trực tuyến và Hỗ trợ kỹ thuật.")

    return {
        "churn_probability_pct": prob_pct,
        "will_churn": proba >= 0.5,
        "risk_tier": risk_tier,
        "risk_color": risk_color,
        "recommended_action": action,
        "factors": factors,
    }
