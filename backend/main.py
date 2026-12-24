# -*- coding: utf-8 -*-
"""
Backend REST API Server (FastAPI + Uvicorn)
Kiến trúc tách biệt hoàn toàn Backend <-> Frontend (HTML/CSS/JS):
- /api/health         : Trạng thái hệ thống (MoE Transformer V2, Safe Deep RL, Neo4j Aura 08029be7)
- /api/consult        : Chạy Hội chẩn Đa Tác Tử (Triage + MoE V2 + Safe Dueling DDQN + Neo4j GraphRAG + Nutrition)
- /api/feedback       : Cập nhật Online RL TD Gradient theo phản hồi bác sĩ/người dùng
- /api/neo4j/summary  : Thống kê thực tế số Node / Relationship trên Neo4j Aura 08029be7
- /api/neo4j/query    : Thực thi Cypher (chỉ đọc) trực tiếp tới Neo4j Aura 08029be7
- /api/benchmarks     : Trả về kết quả benchmark MoE Transformer V2, Safe Deep RL & GraphRAG
- /docs               : Tài liệu OpenAPI / Swagger UI tương tác
- /                   : Phục vụ Frontend SPA (frontend/index.html)
"""

import json
import os
import re
import sys
import time
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
import requests as http_requests
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
FIGURES_DIR = os.path.join(BASE_DIR, "figures")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

try:
    import certifi
    if not os.environ.get("SSL_CERT_FILE"):
        os.environ["SSL_CERT_FILE"] = certifi.where()
except ImportError:
    pass

from neo4j import GraphDatabase
from diabetes_multi_agent_system import (
    CORPUS_PATH,
    NEO4J_DATABASE,
    NEO4J_PASSWORD,
    NEO4J_URI,
    NEO4J_USERNAME,
    VIETNAMESE_FOOD_DB,
    DiabetesMultiAgentCoordinator,
    analyze_meal_plate,
    build_checkup_ics,
    build_daily_medication_schedule,
    build_goal_roadmap_and_menu,
    build_grocery_list_from_menu,
    build_ics_calendar,
    calculate_ckd_epi_egfr,
    extract_metrics_from_chat,
    menu_crawler_agent,
    nutrition_lookup_agent,
)
from backend.multi_domain_service import (
    answer_market_query,
    get_market_overview,
    predict_housing,
    predict_telco,
)

app = FastAPI(
    title="Diabetes Multi-Agent Clinical AI API",
    description="Backend REST API tích hợp Multimodal FT-Transformer + Sparse MoE, Safe Dueling Double DQN & Neo4j Aura GraphRAG",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Chức năng: Middleware tắt cache trình duyệt cho trang chủ và các tệp tĩnh JS/CSS/HTML
@app.middleware("http")
async def disable_static_cache(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path == "/" or path.endswith(".js") or path.endswith(".css") or path.endswith(".html"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    return response

# Khởi tạo singleton Coordinator một lần khi nạp backend
coordinator = DiabetesMultiAgentCoordinator()

# Regex chặn lệnh ghi Cypher khi demo công khai trên web
WRITE_CYPHER_PATTERN = re.compile(
    r"\b(DELETE|DETACH|DROP|CREATE|MERGE|SET|REMOVE|LOAD\s+CSV)\b",
    re.IGNORECASE,
)


class PatientPayload(BaseModel):
    Glucose: float = Field(145.0, ge=20.0, le=800.0)
    HbA1c: Optional[float] = Field(None, ge=3.5, le=20.0)
    BMI: Optional[float] = Field(None, ge=10.0, le=70.0)
    Age: Optional[int] = Field(None, ge=1, le=120)
    BloodPressure: Optional[float] = Field(None, ge=40.0, le=260.0)
    SkinThickness: Optional[float] = Field(None, ge=0.0, le=100.0)
    Insulin: Optional[float] = Field(None, ge=0.0, le=900.0)
    DiabetesPedigreeFunction: Optional[float] = Field(None, ge=0.0, le=5.0)
    Pregnancies: Optional[int] = Field(None, ge=0, le=20)
    egfr: Optional[float] = Field(None, ge=5.0, le=150.0)
    weight_kg: Optional[float] = Field(None, ge=25.0, le=220.0)
    height_cm: Optional[float] = Field(None, ge=100.0, le=220.0)
    Hypertension: int = Field(0, ge=0, le=1)
    HeartDisease: int = Field(0, ge=0, le=1)
    HighCholesterol: Optional[int] = Field(None, ge=0, le=1)
    Smoking: int = Field(0, ge=0, le=1)
    PhysicalActivity: int = Field(1, ge=0, le=1)
    GenderMale: Optional[int] = Field(None, ge=0, le=1)
    medication: str = ""
    symptoms: List[str] = Field(default_factory=list)


class ConsultRequest(BaseModel):
    patient: PatientPayload
    query: str = Field(..., min_length=1, max_length=2000)


class FeedbackRequest(BaseModel):
    score: float = Field(..., ge=0.0, le=1.0)


class CypherRequest(BaseModel):
    cypher: str = Field(..., min_length=5, max_length=4000)


class HousingRequest(BaseModel):
    area: float = Field(75.0, ge=10.0, le=600.0)
    frontage: float = Field(5.0, ge=1.0, le=50.0)
    access_road: float = Field(5.0, ge=1.0, le=50.0)
    floors: float = Field(3.0, ge=1.0, le=20.0)
    bedrooms: float = Field(3.0, ge=0.0, le=20.0)
    bathrooms: float = Field(2.0, ge=0.0, le=20.0)
    house_direction: str = "Đông - Nam"
    balcony_direction: str = "Đông - Nam"
    legal_status: str = "Have certificate"
    furniture_state: str = "Full"


class MarketAskRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    category: str = "all"


class TelcoRequest(BaseModel):
    tenure: float = Field(12.0, ge=0.0, le=120.0)
    Contract: str = "Month-to-month"
    InternetService: str = "Fiber optic"
    PaymentMethod: str = "Electronic check"
    MonthlyCharges: float = Field(75.0, ge=10.0, le=200.0)
    OnlineSecurity: str = "No"
    TechSupport: str = "No"
    PaperlessBilling: str = "Yes"
    SeniorCitizen: int = Field(0, ge=0, le=1)
    Partner: str = "No"
    Dependents: str = "No"


class EgfrRequest(BaseModel):
    creatinine: float = Field(90.0, ge=0.2, le=2000.0)
    age: int = Field(48, ge=1, le=120)
    is_male: bool = True
    unit: str = "µmol/L"


class PrescribedMedItem(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    dose: str = Field("", max_length=80)
    time: str = Field("07:15", max_length=10)
    relation: str = Field("Trong hoặc ngay sau ăn", max_length=80)
    note: str = Field("", max_length=200)


class ScheduleRequest(BaseModel):
    medication: str = ""
    glucose: float = Field(145.0, ge=20.0, le=800.0)
    custom_meds: Optional[List[PrescribedMedItem]] = None
    profile_label: str = "Bản thân"


class SimulateRequest(BaseModel):
    patient: PatientPayload
    target_weight_kg: float = Field(65.0, ge=30.0, le=220.0)
    target_glucose: float = Field(115.0, ge=40.0, le=500.0)
    target_hba1c: Optional[float] = Field(6.5, ge=4.0, le=16.0)


class FoodLookupRequest(BaseModel):
    dish_name: str = Field(..., min_length=1, max_length=160)


class FoodCompareRequest(BaseModel):
    dish_a: str = Field(..., min_length=1, max_length=160)
    dish_b: str = Field(..., min_length=1, max_length=160)


class MealItemPayload(BaseModel):
    name: str = Field(..., min_length=1, max_length=160)
    portion: float = Field(1.0, ge=0.25, le=3.0)


class MealPlanRequest(BaseModel):
    items: List[MealItemPayload] = Field(default_factory=list)
    glucose: float = Field(145.0, ge=20.0, le=800.0)


class MenuRowPayload(BaseModel):
    day: str = ""
    breakfast: str = ""
    lunch: str = ""
    dinner: str = ""
    activity: str = ""


class GroceryListRequest(BaseModel):
    menu_rows: List[MenuRowPayload] = Field(default_factory=list)


class CheckupIcsItem(BaseModel):
    name: str
    next_date: str
    note: str = ""


class CheckupIcsRequest(BaseModel):
    checkups: List[CheckupIcsItem] = Field(default_factory=list)
    profile_label: str = "Bản thân"


class GenerateMenuRequest(BaseModel):
    patient: PatientPayload
    style: str = "all"
    exclude: List[str] = Field(default_factory=list)
    seed: int = Field(1, ge=1, le=9999)
    diet_tier: Optional[str] = None
    walk_mins: int = Field(30, ge=10, le=90)
    force_crawl: bool = True


# Chức năng: Endpoint GET /api/health kiểm tra trạng thái nạp mô hình AI và kho tri thức
@app.get("/api/health")
def health_check() -> Dict[str, Any]:
    return {
        "status": "ok",
        "models": {
            "moe_transformer_v2": bool(coordinator.diagnostic_agent.use_moe),
            "safe_dueling_ddqn_orchestrator": bool(coordinator.rl_agent.use_deep_rl),
            "safe_dueling_ddqn_treatment": bool(coordinator.rl_agent.treat_net is not None),
        },
        "knowledge_base": {
            "neo4j_uri": NEO4J_URI,
            "neo4j_database": NEO4J_DATABASE,
            "corpus_path": os.path.basename(CORPUS_PATH),
            "corpus_docs": len(coordinator.knowledge_agent.corpus),
        },
    }


# Chức năng: Endpoint POST /api/consult chạy quy trình hội chẩn đa tác nhân từ tin nhắn và chỉ số bệnh nhân
@app.post("/api/consult")
def run_consultation(req: ConsultRequest) -> Dict[str, Any]:
    t0 = time.time()
    p_dict = req.patient.model_dump()
    if p_dict.get("BMI") is None and p_dict.get("weight_kg") and p_dict.get("height_cm"):
        h_m = p_dict["height_cm"] / 100.0
        if h_m > 0:
            p_dict["BMI"] = round(p_dict["weight_kg"] / (h_m * h_m), 2)

    auto_extracted = extract_metrics_from_chat(req.query, only_self_report=True)
    notes: List[str] = []
    if auto_extracted:
        if "Glucose" in auto_extracted:
            p_dict["Glucose"] = float(auto_extracted["Glucose"])
            if "Glucose_mmol" in auto_extracted:
                notes.append(f"Glucose **{p_dict['Glucose']:.1f} mg/dL** ({auto_extracted['Glucose_mmol']} mmol/L)")
            else:
                notes.append(f"Glucose **{p_dict['Glucose']:.1f} mg/dL**")
        if "HbA1c" in auto_extracted:
            p_dict["HbA1c"] = float(auto_extracted["HbA1c"])
            notes.append(f"HbA1c **{p_dict['HbA1c']:.1f}%**")
        if "weight_kg" in auto_extracted:
            p_dict["weight_kg"] = float(auto_extracted["weight_kg"])
            h_m = (p_dict.get("height_cm") or 165.0) / 100.0
            if h_m > 0:
                p_dict["BMI"] = round(p_dict["weight_kg"] / (h_m * h_m), 2)
            notes.append(f"Cân nặng **{p_dict['weight_kg']:.1f} kg**")
        if "BloodPressure" in auto_extracted:
            p_dict["BloodPressure"] = float(auto_extracted["BloodPressure"])
            notes.append(f"Huyết áp **{p_dict['BloodPressure']:.0f} mmHg**")
        if "egfr" in auto_extracted:
            p_dict["egfr"] = float(auto_extracted["egfr"])
            notes.append(f"eGFR **{p_dict['egfr']:.0f} mL/phút**")

    for opt_k in (
        "HbA1c", "BMI", "Age", "BloodPressure", "SkinThickness", "Insulin",
        "DiabetesPedigreeFunction", "Pregnancies", "egfr", "weight_kg",
        "height_cm", "HighCholesterol", "GenderMale",
    ):
        if p_dict.get(opt_k) is None:
            p_dict.pop(opt_k, None)

    result = coordinator.consult(p_dict, req.query)
    if notes and result.get("doctor_response"):
        result["doctor_response"] = (
            f"🤖 *Đã tự động nhận diện từ tin nhắn: {', '.join(notes)}.*\n\n"
            + result["doctor_response"]
        )
    result["extracted_metrics"] = auto_extracted
    result["effective_patient"] = {
        "Glucose": p_dict.get("Glucose"),
        "HbA1c": p_dict.get("HbA1c"),
        "weight_kg": p_dict.get("weight_kg"),
        "BMI": p_dict.get("BMI"),
        "BloodPressure": p_dict.get("BloodPressure"),
        "egfr": p_dict.get("egfr"),
    }
    result["total_latency_ms"] = round((time.time() - t0) * 1000.0, 1)
    return result


# Chức năng: Endpoint POST /api/feedback nhận đánh giá người dùng để học tăng cường trực tuyến
@app.post("/api/feedback")
def submit_online_feedback(req: FeedbackRequest) -> Dict[str, Any]:
    loss = coordinator.submit_feedback(req.score)
    return {
        "status": "updated" if loss is not None else "skipped",
        "score": req.score,
        "online_td_loss": loss,
    }


# Chức năng: Endpoint GET /api/neo4j/summary thống kê số nút, cạnh và nhãn trên Neo4j Aura
@app.get("/api/neo4j/summary")
def neo4j_summary() -> Dict[str, Any]:
    try:
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
        with driver.session(database=NEO4J_DATABASE) as session:
            node_count = session.run("MATCH (n) RETURN count(n) AS c").single()["c"]
            rel_count = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
            labels = session.run(
                "MATCH (n) UNWIND labels(n) AS lbl RETURN lbl AS label, count(*) AS count ORDER BY count DESC LIMIT 12"
            ).data()
        driver.close()
        return {
            "connected": True,
            "instance": NEO4J_DATABASE,
            "uri": NEO4J_URI,
            "nodes": node_count,
            "relationships": rel_count,
            "label_breakdown": labels,
        }
    except Exception as exc:
        return {
            "connected": False,
            "instance": NEO4J_DATABASE,
            "error": str(exc),
        }


# Chức năng: Endpoint POST /api/neo4j/query thực thi truy vấn Cypher chỉ đọc phục vụ minh họa
@app.post("/api/neo4j/query")
def execute_cypher_query(req: CypherRequest) -> Dict[str, Any]:
    if WRITE_CYPHER_PATTERN.search(req.cypher):
        raise HTTPException(
            status_code=400,
            detail="Chỉ cho phép câu lệnh Cypher đọc (MATCH / RETURN) trên giao diện Demo.",
        )

    t0 = time.time()
    try:
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
        with driver.session(database=NEO4J_DATABASE) as session:
            rows = session.run(req.cypher).data()
        driver.close()
        columns = list(rows[0].keys()) if rows else []
        return {
            "success": True,
            "columns": columns,
            "rows": rows,
            "count": len(rows),
            "latency_ms": round((time.time() - t0) * 1000.0, 1),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Lỗi truy vấn Neo4j: {exc}")


# Chức năng: Endpoint GET /api/benchmarks tổng hợp kết quả đánh giá MoE, Safe RL, KG-RAG và biểu đồ
@app.get("/api/benchmarks")
def get_benchmarks() -> Dict[str, Any]:
    # Chức năng: Đọc tệp JSON kết quả benchmark từ thư mục gốc nếu tồn tại
    def _load(filename: str) -> Optional[Dict[str, Any]]:
        path = os.path.join(BASE_DIR, filename)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    figure_files = [
        "moe_transformer_benchmark.png",
        "moe_expert_routing_heatmap.png",
        "safe_rl_training_benchmark.png",
        "safe_rl_safety_comparison.png",
    ]
    available_figures = [
        f"/figures/{fn}"
        for fn in figure_files
        if os.path.exists(os.path.join(FIGURES_DIR, fn))
    ]

    return {
        "moe_transformer": _load("benchmark_results_moe_transformer.json"),
        "safe_rl": _load("benchmark_results_safe_rl.json"),
        "kg_rag": _load("benchmark_results_kgrag.json"),
        "figures": available_figures,
    }


# Chức năng: Endpoint POST /api/housing/predict dự báo giá bất động sản Việt Nam
@app.post("/api/housing/predict")
def housing_predict_endpoint(req: HousingRequest) -> Dict[str, Any]:
    return predict_housing(req.model_dump())


# Chức năng: Endpoint GET /api/market/overview trả về dữ liệu tổng quan chứng khoán VN30 và vàng
@app.get("/api/market/overview")
def market_overview_endpoint() -> Dict[str, Any]:
    return get_market_overview()


# Chức năng: Endpoint POST /api/market/ask giải đáp câu hỏi phân tích thị trường tài chính
@app.post("/api/market/ask")
def market_ask_endpoint(req: MarketAskRequest) -> Dict[str, Any]:
    return answer_market_query(req.query, category=req.category)


# Chức năng: Endpoint POST /api/telco/predict dự báo nguy cơ rời mạng khách hàng viễn thông
@app.post("/api/telco/predict")
def telco_predict_endpoint(req: TelcoRequest) -> Dict[str, Any]:
    return predict_telco(req.model_dump())


# Chức năng: Endpoint GET /api/diabetes/tools trả về danh mục món ăn Việt và thực đơn 7 ngày mặc định
@app.get("/api/diabetes/tools")
def diabetes_tools_metadata() -> Dict[str, Any]:
    plan = menu_crawler_agent.generate_weekly_menu({}, style="all", seed=1, force_crawl=False)
    return {
        "foods": VIETNAMESE_FOOD_DB,
        "weekly_menu": plan["menu_rows"],
        "menu_report": plan["report"],
    }


# Chức năng: Endpoint POST /api/diabetes/generate-menu sinh thực đơn 7 ngày và danh sách đi chợ cá nhân hóa
@app.post("/api/diabetes/generate-menu")
def diabetes_generate_menu_endpoint(req: GenerateMenuRequest) -> Dict[str, Any]:
    p_dict = req.patient.model_dump()
    res = menu_crawler_agent.generate_weekly_menu(
        p_dict,
        style=req.style,
        exclude=req.exclude,
        diet_tier=req.diet_tier,
        walk_mins=req.walk_mins,
        seed=req.seed,
        force_crawl=req.force_crawl,
    )
    res["grocery_groups"] = build_grocery_list_from_menu(res["menu_rows"])
    return res


# Chức năng: Endpoint POST /api/diabetes/food-lookup tra cứu dinh dưỡng và GI cho món ăn
@app.post("/api/diabetes/food-lookup")
def diabetes_food_lookup_endpoint(req: FoodLookupRequest) -> Dict[str, Any]:
    return {"food": nutrition_lookup_agent.lookup(req.dish_name)}


# Chức năng: Endpoint POST /api/diabetes/food-compare so sánh chỉ số GI/Carb/Calo giữa hai món ăn
@app.post("/api/diabetes/food-compare")
def diabetes_food_compare_endpoint(req: FoodCompareRequest) -> Dict[str, Any]:
    return nutrition_lookup_agent.compare(req.dish_a, req.dish_b)


# Chức năng: Endpoint POST /api/diabetes/meal-plan tính tổng tải lượng đường GL cho khẩu phần bữa ăn
@app.post("/api/diabetes/meal-plan")
def diabetes_meal_plan_endpoint(req: MealPlanRequest) -> Dict[str, Any]:
    return analyze_meal_plate([m.model_dump() for m in req.items], glucose=req.glucose)


# Chức năng: Endpoint POST /api/diabetes/grocery-list gom nhóm nguyên liệu đi chợ từ thực đơn 7 ngày
@app.post("/api/diabetes/grocery-list")
def diabetes_grocery_list_endpoint(req: GroceryListRequest) -> Dict[str, Any]:
    return {"groups": build_grocery_list_from_menu([r.model_dump() for r in req.menu_rows])}


# Chức năng: Endpoint POST /api/diabetes/checkup-ics xuất tệp lịch tái khám định kỳ dạng .ics
@app.post("/api/diabetes/checkup-ics")
def diabetes_checkup_ics_endpoint(req: CheckupIcsRequest) -> Dict[str, Any]:
    ics_text = build_checkup_ics([c.model_dump() for c in req.checkups], profile_label=req.profile_label or "Bản thân")
    return {"filename": "lich_tai_kham_tieu_duong.ics", "ics_content": ics_text}


class TtsRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=3000)


# Chức năng: Chia đoạn văn bản tiếng Việt và gọi TTS tổng hợp thành luồng âm thanh MP3
def _generate_vi_mp3(text: str) -> bytes:
    from concurrent.futures import ThreadPoolExecutor
    clean = re.sub(r"[*_`>#\r\n]+", " ", str(text or "")).strip()
    clean = re.sub(r"\s+", " ", clean)[:2400]
    if not clean:
        raise HTTPException(status_code=400, detail="Empty text")

    chunks: List[str] = []
    cur = clean
    while cur and len(chunks) < 15:
        if len(cur) <= 180:
            chunks.append(cur)
            break
        cut = cur.rfind(".", 0, 180)
        if cut < 60:
            cut = cur.rfind(",", 0, 180)
        if cut < 60:
            cut = cur.rfind(" ", 0, 180)
        if cut < 30:
            cut = 180
        chunks.append(cur[:cut + 1].strip())
        cur = cur[cut + 1:].strip()

    # Chức năng: Tải âm thanh MP3 cho từng đoạn văn bản ngắn từ dịch vụ Google Translate TTS
    def _fetch(part: str) -> bytes:
        try:
            r = http_requests.get(
                "https://translate.google.com/translate_tts",
                params={"ie": "UTF-8", "q": part, "tl": "vi", "client": "tw-ob"},
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=4.5,
            )
            if r.status_code == 200 and r.content:
                return r.content
        except Exception:
            pass
        return b""

    with ThreadPoolExecutor(max_workers=4) as pool:
        parts_bytes = list(pool.map(_fetch, chunks))

    audio_buf = b"".join(parts_bytes)
    if not audio_buf:
        raise HTTPException(status_code=503, detail="TTS unavailable")
    return audio_buf


# Chức năng: Endpoint GET /api/tts chuyển văn bản tiếng Việt ngắn thành giọng đọc MP3
@app.get("/api/tts")
def vietnamese_tts_endpoint(text: str) -> Response:
    """Chuyển văn bản tiếng Việt sang giọng đọc MP3 chuẩn Tiếng Việt."""
    return Response(content=_generate_vi_mp3(text), media_type="audio/mpeg", headers={"Cache-Control": "no-store"})


# Chức năng: Endpoint POST /api/tts chuyển văn bản tiếng Việt dài thành giọng đọc MP3
@app.post("/api/tts")
def vietnamese_tts_post_endpoint(req: TtsRequest) -> Response:
    """Phát giọng đọc MP3 Tiếng Việt không giới hạn độ dài URL."""
    return Response(content=_generate_vi_mp3(req.text), media_type="audio/mpeg", headers={"Cache-Control": "no-store"})


# Chức năng: Endpoint POST /api/diabetes/egfr tính độ lọc cầu thận eGFR và cảnh báo dùng Metformin
@app.post("/api/diabetes/egfr")
def diabetes_egfr_endpoint(req: EgfrRequest) -> Dict[str, Any]:
    egfr_val = calculate_ckd_epi_egfr(
        creatinine=req.creatinine,
        age=req.age,
        is_male=req.is_male,
        unit=req.unit,
    )
    if egfr_val < 30:
        status = "Suy thận nặng (G4–G5) — Tránh Metformin"
    elif egfr_val < 60:
        status = "Chức năng thận giảm (G3) — Cần theo dõi liều thuốc"
    else:
        status = "Chức năng thận bảo tồn an toàn (G1–G2)"
    return {
        "egfr": egfr_val,
        "status": status,
        "safe_metformin": egfr_val >= 30.0,
    }


# Chức năng: Endpoint POST /api/diabetes/schedule lập thời gian biểu uống thuốc và chăm sóc 24 giờ
@app.post("/api/diabetes/schedule")
def diabetes_schedule_endpoint(req: ScheduleRequest) -> Dict[str, Any]:
    meds_dicts = [m.model_dump() for m in req.custom_meds] if req.custom_meds else None
    med_label = ", ".join(m["name"] for m in meds_dicts) if meds_dicts else (req.medication or "Chưa dùng thuốc")
    return {
        "medication": med_label,
        "glucose": req.glucose,
        "schedule": build_daily_medication_schedule(req.medication, req.glucose, custom_meds=meds_dicts),
    }


# Chức năng: Endpoint POST /api/diabetes/calendar-ics xuất lịch uống thuốc 24 giờ ra tệp .ics
@app.post("/api/diabetes/calendar-ics")
def diabetes_calendar_ics_endpoint(req: ScheduleRequest) -> Dict[str, Any]:
    meds_dicts = [m.model_dump() for m in req.custom_meds] if req.custom_meds else None
    sched = build_daily_medication_schedule(req.medication, req.glucose, custom_meds=meds_dicts)
    ics_text = build_ics_calendar(sched, profile_label=req.profile_label or "Bản thân")
    return {
        "filename": "lich_tieu_duong_24h.ics",
        "events_count": len(sched),
        "ics_content": ics_text,
    }


# Chức năng: Endpoint POST /api/diabetes/simulate mô phỏng What-If thay đổi nguy cơ khi cải thiện chỉ số
@app.post("/api/diabetes/simulate")
def diabetes_simulate_endpoint(req: SimulateRequest) -> Dict[str, Any]:
    base_dict = req.patient.model_dump()
    h_cm = float(base_dict.get("height_cm") or 165.0)
    w_kg = float(base_dict.get("weight_kg") or 68.0)
    h_m = max(1.0, h_cm / 100.0)
    base_dict["height_cm"] = h_cm
    base_dict["weight_kg"] = w_kg
    if base_dict.get("BMI") is None:
        base_dict["BMI"] = round(w_kg / (h_m * h_m), 2)
    if base_dict.get("HbA1c") is None:
        base_dict.pop("HbA1c", None)

    sim_dict = dict(base_dict)
    sim_dict["weight_kg"] = float(req.target_weight_kg)
    sim_dict["BMI"] = round(float(req.target_weight_kg) / (h_m * h_m), 2)
    sim_dict["Glucose"] = float(req.target_glucose)
    if req.target_hba1c is not None:
        sim_dict["HbA1c"] = float(req.target_hba1c)

    base_diag = coordinator.diagnostic_agent.run(base_dict)
    sim_diag = coordinator.diagnostic_agent.run(sim_dict)

    base_prob = round(float(base_diag["probability"]) * 100.0, 1)
    sim_prob = round(float(sim_diag["probability"]) * 100.0, 1)
    base_comp = round(float(base_diag.get("complication_risk_score", 0.0)), 1)
    sim_comp = round(float(sim_diag.get("complication_risk_score", 0.0)), 1)
    roadmap = build_goal_roadmap_and_menu(
        base_dict,
        target_weight_kg=req.target_weight_kg,
        target_glucose=req.target_glucose,
        target_hba1c=req.target_hba1c,
    )

    return {
        "baseline": {
            "weight_kg": base_dict["weight_kg"],
            "bmi": base_dict["BMI"],
            "glucose": base_dict["Glucose"],
            "probability_pct": base_prob,
            "risk_tier": base_diag["risk_tier"],
            "complication_risk_score": base_comp,
        },
        "simulated": {
            "weight_kg": sim_dict["weight_kg"],
            "bmi": sim_dict["BMI"],
            "glucose": sim_dict["Glucose"],
            "probability_pct": sim_prob,
            "risk_tier": sim_diag["risk_tier"],
            "complication_risk_score": sim_comp,
        },
        "delta_prob_pct": round(sim_prob - base_prob, 1),
        "delta_comp_score": round(sim_comp - base_comp, 1),
        "roadmap": roadmap,
    }


# Mount static directories AFTER API routes
if os.path.isdir(FIGURES_DIR):
    app.mount("/figures", StaticFiles(directory=FIGURES_DIR), name="figures")

if os.path.isdir(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

