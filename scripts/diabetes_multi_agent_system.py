# -*- coding: utf-8 -*-
"""
Module: diabetes_multi_agent_system.py
Mục đích: Hệ Đa Agent Thông Minh cho Bệnh Tiểu Đường (Clinical Multi-Agent System)
Tích hợp chuyên sâu:
- Deep Learning (Deep MLP PyTorch: Phân loại nguy cơ & Dự đoán rủi ro biến chứng)
- Kho tri thức KB & Neo4j Aura Cloud GraphRAG (Instance c8f9f820 & 08029be7: 3.546 Nút, 16.275 Quan hệ)
- Cơ chế điều khiển: Rule Engine (Medical Guardrails) & Reinforcement Learning (Q-Learning)
- Lối sống & Dinh dưỡng (BMI chuẩn châu Á, BMR, TDEE, Thực đơn GI < 55)
- Bộ não điều phối hội thoại phong cách Bác sĩ Chuyên khoa Nội tiết thực thụ:
  * Trả lời TRỰC DIỆN, ĐÚNG TRỌNG TÂM câu hỏi của bệnh nhân.
  * Tự nhiên, súc tích, chuẩn y khoa ADA 2024 & Bộ Y tế, KHÔNG NÓI THỪA RẬP KHUÔN.
  * Tách biệt rõ ràng giữa Lời tư vấn hội thoại và Thẻ minh chứng kỹ thuật (Deep MLP, Neo4j Cypher).
"""

import os
import sys
import json
import time
import numpy as np
import torch
import torch.nn as nn
import joblib
from typing import Dict, Any, List, Optional, Tuple
try:
    import certifi
    if not os.environ.get("SSL_CERT_FILE"):
        os.environ["SSL_CERT_FILE"] = certifi.where()
except ImportError:
    pass

from neo4j import GraphDatabase

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(BASE_DIR, 'scripts')
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from diabetes_rule_engine import DiabetesRuleEngine
from diabetes_rl_agent import DiabetesRLAgent
from medical_lexicon import _load_local_kg_triplets, extract_medical_keywords_smart, get_semantic_kg_index
try:
    from rag_engine import HybridRAGRetriever
except ImportError:
    HybridRAGRetriever = None

MODELS_DIR = os.path.join(BASE_DIR, 'deploy', 'saved_models')
CORPUS_V2_PATH = os.path.join(BASE_DIR, 'datasets', 'knowledge_graph', 'diabetes_corpus_v2.json')
CORPUS_V1_PATH = os.path.join(BASE_DIR, 'datasets', 'knowledge_graph', 'diabetes_corpus.json')
CORPUS_PATH = CORPUS_V2_PATH if os.path.exists(CORPUS_V2_PATH) else CORPUS_V1_PATH

# Neo4j Aura Config (Live Instance 08029be7: 3,884 nodes | 17,139 relationships)
NEO4J_URI = os.environ.get("NEO4J_URI", "neo4j+s://08029be7.databases.neo4j.io")
NEO4J_USERNAME = os.environ.get("NEO4J_USERNAME", "08029be7")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "9kqx_kso4fhOQjEgjXRXFMMqI6SzfdW6if3_6NPstwE")
NEO4J_DATABASE = os.environ.get("NEO4J_DATABASE", "08029be7")


# ==============================================================================
# SUB-AGENT 1: TRIAGE & SAFETY AGENT (RULE GUARDRAIL)
# ==============================================================================
class TriageSafetyAgent:
    # Chức năng: Khởi tạo tác nhân sàng lọc cấp cứu và an toàn thuốc
    def __init__(self, rule_engine: DiabetesRuleEngine):
        self.name = "Triage & Safety Guardrail Agent"
        self.role = "Sàng lọc dấu hiệu sinh tồn khẩn cấp và kiểm tra luật chống chỉ định lâm sàng"
        self.rule_engine = rule_engine

    # Chức năng: Đánh giá dấu hiệu sinh tồn khẩn cấp và chống chỉ định thuốc theo eGFR
    def run(self, glucose: float, symptoms: List[str] = None, 
            medication: str = None, egfr: float = 90.0) -> Dict[str, Any]:
        vital_res = self.rule_engine.evaluate_vitals(glucose, symptoms)
        med_res = None
        if medication:
            med_res = self.rule_engine.evaluate_medication_contraindications(medication, egfr)

        return {
            "agent_name": self.name,
            "vital_evaluation": vital_res,
            "medication_evaluation": med_res,
            "is_emergency": vital_res["triggered"],
            "severity": vital_res["severity"]
        }


# ==============================================================================
# SUB-AGENT 2: DIAGNOSTIC & PROGNOSTIC AGENT (DEEP LEARNING PYTORCH)
# ==============================================================================
class DeepDiabetesMLP(nn.Module):
    # Chức năng: Khởi tạo mạng DeepDiabetesMLP (3 tầng ẩn + BatchNorm + Dropout) dự phòng
    def __init__(self, in_features=8):
        super(DeepDiabetesMLP, self).__init__()
        self.fc1 = nn.Linear(in_features, 64)
        self.bn1 = nn.BatchNorm1d(64)
        self.act1 = nn.LeakyReLU(0.1)
        self.drop1 = nn.Dropout(0.25)

        self.fc2 = nn.Linear(64, 32)
        self.bn2 = nn.BatchNorm1d(32)
        self.act2 = nn.LeakyReLU(0.1)
        self.drop2 = nn.Dropout(0.20)

        self.fc3 = nn.Linear(32, 16)
        self.bn3 = nn.BatchNorm1d(16)
        self.act3 = nn.LeakyReLU(0.1)

        self.fc_out = nn.Linear(16, 1)
        self.sigmoid = nn.Sigmoid()

    # Chức năng: Lan truyền xuôi qua mạng MLP trả về xác suất nguy cơ đái tháo đường
    def forward(self, x):
        x = self.drop1(self.act1(self.bn1(self.fc1(x))))
        x = self.drop2(self.act2(self.bn2(self.fc2(x))))
        feat = self.act3(self.bn3(self.fc3(x)))
        return self.sigmoid(self.fc_out(feat))

try:
    from diabetes_moe_transformer import (
        EXPERT_NAMES,
        FEATURE_COLS as MOE_FEATURE_COLS,
        FEATURE_VI_NAMES,
        TEXT_MODALITY_DIM,
        DiabetesMultimodalMoETransformer,
        encode_clinical_text,
    )
except ImportError:
    try:
        from scripts.diabetes_moe_transformer import (
            EXPERT_NAMES,
            FEATURE_COLS as MOE_FEATURE_COLS,
            FEATURE_VI_NAMES,
            TEXT_MODALITY_DIM,
            DiabetesMultimodalMoETransformer,
            encode_clinical_text,
        )
    except ImportError:
        DiabetesMultimodalMoETransformer = None
        MOE_FEATURE_COLS = []
        FEATURE_VI_NAMES = {}
        EXPERT_NAMES = []
        TEXT_MODALITY_DIM = 48
        encode_clinical_text = None


class DiagnosticAgent:
    # Chức năng: Khởi tạo tác nhân chẩn đoán, nạp mô hình Multimodal Sparse MoE V2 (hoặc MLP dự phòng)
    def __init__(self):
        self.name = "Diagnostic & Prognostic Agent"
        self.role = "Ứng dụng Multimodal FT-Transformer + Sparse MoE (4 Experts) phân loại nguy cơ và dự đoán biến chứng"

        # 1. Ưu tiên nạp kiến trúc Học sâu V2: Multimodal FT-Transformer + Sparse MoE
        self.use_moe = False
        self.moe_model = None
        self.moe_bundle = None
        moe_bundle_path = os.path.join(MODELS_DIR, 'diabetes_moe_bundle.pkl')
        moe_model_path = os.path.join(MODELS_DIR, 'diabetes_moe_transformer.pt')

        if DiabetesMultimodalMoETransformer is not None and os.path.exists(moe_bundle_path) and os.path.exists(moe_model_path):
            try:
                self.moe_bundle = joblib.load(moe_bundle_path)
                self.moe_model = DiabetesMultimodalMoETransformer(**self.moe_bundle['model_config'])
                self.moe_model.load_state_dict(torch.load(moe_model_path, map_location=torch.device('cpu'), weights_only=True))
                self.moe_model.eval()
                self.use_moe = True
            except Exception as exc:
                print(f"[DiagnosticAgent] Warning: không thể nạp MoE Transformer ({exc}), fallback về Deep MLP.")
                self.use_moe = False

        # 2. Fallback Legacy DeepDiabetesMLP (giữ tương thích ngược)
        bundle_path = os.path.join(MODELS_DIR, 'diabetes_scaler_bundle.pkl')
        model_path = os.path.join(MODELS_DIR, 'deep_diabetes_mlp.pt')

        if os.path.exists(bundle_path):
            self.bundle = joblib.load(bundle_path)
            self.scaler = self.bundle['scaler']
            self.feature_cols = self.bundle['feature_cols']
        else:
            self.bundle = None
            self.scaler = None
            self.feature_cols = ['Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness',
                                 'Insulin', 'BMI', 'DiabetesPedigreeFunction', 'Age']

        self.model = DeepDiabetesMLP(in_features=8)
        if os.path.exists(model_path):
            self.model.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
            self.model.eval()

    # Chức năng: Rút trích giá trị chỉ số lâm sàng từ nhiều tên khóa (aliases) và cờ thiếu dữ liệu
    @staticmethod
    def _extract_feature(metrics: Dict[str, Any], aliases: List[str], zero_is_missing: bool = False) -> Tuple[float, float]:
        for k in aliases:
            if k in metrics and metrics[k] is not None and metrics[k] != "":
                val = metrics[k]
                if isinstance(val, bool):
                    return (1.0 if val else 0.0), 1.0
                if isinstance(val, str):
                    s = val.strip().lower()
                    if s in ("male", "nam", "m", "yes", "có", "1", "true"):
                        return 1.0, 1.0
                    if s in ("female", "nữ", "nu", "f", "no", "không", "0", "false"):
                        return 0.0, 1.0
                try:
                    fval = float(val)
                except (TypeError, ValueError):
                    continue
                if zero_is_missing and fval <= 0.0:
                    return 0.0, 0.0
                return fval, 1.0
        return 0.0, 0.0

    # Chức năng: Chuẩn hóa 13 đặc trưng số, mặt nạ missing và vector văn bản 48 chiều cho MoE V2
    def _prepare_moe_inputs(self, patient_metrics: Dict[str, Any], query_text: str = "") -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        alias_map: Dict[str, Tuple[List[str], bool]] = {
            "Glucose": (["Glucose", "glucose", "blood_glucose_level"], True),
            "HbA1c": (["HbA1c", "hba1c", "HbA1c_level"], True),
            "BMI": (["BMI", "bmi"], True),
            "Age": (["Age", "age"], True),
            "BloodPressure": (["BloodPressure", "blood_pressure"], True),
            "Insulin": (["Insulin", "insulin"], True),
            "DiabetesPedigreeFunction": (["DiabetesPedigreeFunction", "dpf"], True),
            "Pregnancies": (["Pregnancies", "pregnancies"], False),
            "Hypertension": (["Hypertension", "hypertension", "HighBP"], False),
            "HeartDisease": (["HeartDisease", "heart_disease", "HeartDiseaseorAttack"], False),
            "HighCholesterol": (["HighCholesterol", "HighChol", "high_cholesterol"], False),
            "Smoking": (["Smoking", "Smoker", "smoking"], False),
            "PhysicalActivity": (["PhysicalActivity", "PhysActivity", "physical_activity"], False),
            "GenderMale": (["GenderMale", "gender_male", "Sex", "Gender", "gender"], False),
        }

        num_features = len(MOE_FEATURE_COLS)
        x_raw = np.zeros(num_features, dtype=np.float32)
        mask = np.zeros(num_features, dtype=np.float32)

        for idx, col in enumerate(MOE_FEATURE_COLS):
            aliases, zero_missing = alias_map.get(col, ([col], False))
            val, obs = self._extract_feature(patient_metrics, aliases, zero_is_missing=zero_missing)
            x_raw[idx] = val
            mask[idx] = obs

        means = np.asarray(self.moe_bundle["means"], dtype=np.float32)
        stds = np.asarray(self.moe_bundle["stds"], dtype=np.float32)
        scaled = (x_raw - means) / stds
        x_scaled = np.where(mask > 0.5, scaled, 0.0).astype(np.float32)

        symptoms = patient_metrics.get("symptoms", [])
        sym_str = " ".join(str(s) for s in symptoms) if isinstance(symptoms, (list, tuple)) else str(symptoms or "")
        med_str = str(patient_metrics.get("medication", "") or "")

        # Chỉ giữ lại các khái niệm lâm sàng đã chuẩn hóa từ query_text để tránh nhiễu hashing của câu chat tự nhiên
        extracted_concepts: List[str] = []
        if query_text:
            from diabetes_moe_transformer import CLINICAL_BILINGUAL_CONCEPTS
            q_low = query_text.lower()
            for cname, kws in CLINICAL_BILINGUAL_CONCEPTS:
                if cname != "concept_renal" and any(kw in q_low for kw in kws):
                    extracted_concepts.append(kws[0])

        combined_text = " ".join(part for part in (sym_str, " ".join(extracted_concepts), med_str) if part).strip()
        text_vec = encode_clinical_text(combined_text, dim=int(self.moe_bundle.get("text_dim", TEXT_MODALITY_DIM)))

        return (
            torch.from_numpy(x_scaled).unsqueeze(0),
            torch.from_numpy(mask).unsqueeze(0),
            torch.from_numpy(text_vec).unsqueeze(0),
        )

    # Chức năng: Chạy chẩn đoán nguy cơ, điểm biến chứng và tín hiệu XAI (tự điều chỉnh theo dữ liệu thiếu)
    def run(self, patient_metrics: Dict[str, Any], query_text: str = "") -> Dict[str, Any]:
        active_experts: List[str] = []
        top_attention_features: List[Dict[str, Any]] = []
        router_gates_list: List[float] = [0.25, 0.25, 0.25, 0.25]
        model_name = "Legacy DeepDiabetesMLP (4-Layer)"

        if self.use_moe and self.moe_model is not None and self.moe_bundle is not None:
            model_name = "Multimodal FT-Transformer + Sparse MoE (4 Experts, Top-2)"
            tensor_x, tensor_m, tensor_t = self._prepare_moe_inputs(patient_metrics, query_text=query_text)
            with torch.no_grad():
                logits, severity, _aux, info = self.moe_model(tensor_x, tensor_m, tensor_t)
                prob = float(torch.sigmoid(logits).item())
                complication_score = float(min(100.0, max(5.0, severity.item())))

                router_gates = info["router_gates"][0].cpu().numpy()
                router_gates_list = [round(float(g), 4) for g in router_gates]
                top2_idx = np.argsort(router_gates)[::-1][:2]
                active_experts = [
                    f"{EXPERT_NAMES[i]} ({router_gates[i] * 100:.1f}%)"
                    for i in top2_idx
                    if i < len(EXPERT_NAMES)
                ]

                token_labels = [FEATURE_VI_NAMES.get(c, c) for c in MOE_FEATURE_COLS] + [
                    "Text Triệu chứng [SYM]",
                    "Text Tiền sử [HIST]",
                ]
                attn_scores = info["cls_attention"][0].cpu().numpy()
                has_text_signal = bool(tensor_t.abs().sum().item() > 0)
                num_feat_len = len(MOE_FEATURE_COLS)
                observed_indices = [
                    i for i in np.argsort(attn_scores)[::-1]
                    if (i < num_feat_len and float(tensor_m[0, i].item()) > 0.5)
                    or (i >= num_feat_len and i < len(token_labels) and has_text_signal)
                ]
                top_attention_features = [
                    {"feature": token_labels[i], "weight": round(float(attn_scores[i]), 4)}
                    for i in observed_indices[:3]
                ]
        else:
            vals = []
            for col in self.feature_cols:
                val = float(patient_metrics.get(col, 0.0))
                if val == 0.0 and self.bundle and col in self.bundle['medians_0']:
                    val = self.bundle['medians_0'][col]
                vals.append(val)

            raw_vector = np.array(vals).reshape(1, -1)
            scaled_vector = self.scaler.transform(raw_vector) if self.scaler else raw_vector

            tensor_x = torch.tensor(scaled_vector, dtype=torch.float32)
            with torch.no_grad():
                prob = float(self.model(tensor_x).item())

            glucose_tmp = float(patient_metrics.get('Glucose', 120.0) or 120.0)
            bmi_tmp = float(patient_metrics.get('BMI', 25.0) or 25.0)
            complication_score = min(100.0, max(5.0, (prob * 60.0) + (glucose_tmp / 200.0 * 25.0) + (bmi_tmp / 35.0 * 15.0)))

        if prob < 0.30:
            risk_tier = "Nguy cơ thấp (An toàn)"
            clinical_status = "Đường huyết trong tầm kiểm soát tốt."
            risk_color = "#10B981"
        elif prob < 0.60:
            risk_tier = "Nguy cơ trung bình (Tiền đái tháo đường)"
            clinical_status = "Có dấu hiệu kháng insulin nhẹ hoặc rối loạn dung nạp glucose."
            risk_color = "#F59E0B"
        elif prob < 0.85:
            risk_tier = "Nguy cơ cao (Đái tháo đường Type 2)"
            clinical_status = "Khả năng cao mắc đái tháo đường Type 2, cần can thiệp y tế."
            risk_color = "#F97316"
        else:
            risk_tier = "Nguy cơ rất cao (Biến chứng cấp/mạn)"
            clinical_status = "Tình trạng đường huyết cao kéo dài, nguy cơ cao tổn thương đa cơ quan."
            risk_color = "#EF4444"

        glucose_val = float(patient_metrics.get('Glucose') or patient_metrics.get('blood_glucose_level') or 0.0)
        hba1c_val = float(patient_metrics.get('HbA1c') or patient_metrics.get('HbA1c_level') or 0.0)
        bmi_val = float(patient_metrics.get('BMI') or patient_metrics.get('bmi') or 0.0)
        bp_val = float(patient_metrics.get('BloodPressure') or 0.0)

        abnormal_flags = []
        if glucose_val >= 126.0:
            abnormal_flags.append(f"Glucose lúc đói {glucose_val} mg/dL vượt ngưỡng chẩn đoán đái tháo đường (chuẩn >= 126 mg/dL)")
        elif glucose_val >= 100.0:
            abnormal_flags.append(f"Glucose lúc đói {glucose_val} mg/dL ở mức tiền đái tháo đường (100 - 125 mg/dL)")
        if hba1c_val >= 6.5:
            abnormal_flags.append(f"HbA1c {hba1c_val}% vượt ngưỡng chẩn đoán đái tháo đường (chuẩn >= 6.5%)")
        elif hba1c_val >= 5.7:
            abnormal_flags.append(f"HbA1c {hba1c_val}% ở mức tiền đái tháo đường (5.7 - 6.4%)")
        if bmi_val >= 25.0:
            abnormal_flags.append(f"BMI {bmi_val} ở mức Béo phì theo chuẩn châu Á (>= 25.0)")
        elif bmi_val >= 23.0:
            abnormal_flags.append(f"BMI {bmi_val} ở mức Thừa cân (23.0 - 24.9)")
        if bp_val >= 130 or float(patient_metrics.get('Hypertension') or 0.0) >= 1.0:
            bp_disp = f"{bp_val} mmHg" if bp_val > 0 else "Tiền sử tăng huyết áp"
            abnormal_flags.append(f"Huyết áp cao: {bp_disp} (nguy cơ tim mạch)")

        return {
            "agent_name": self.name,
            "model_name": model_name,
            "probability": round(prob, 4),
            "probability_percent": f"{prob*100:.1f}%",
            "risk_tier": risk_tier,
            "risk_color": risk_color,
            "clinical_status": clinical_status,
            "complication_risk_score": round(complication_score, 1),
            "abnormal_findings": abnormal_flags,
            "active_experts": active_experts,
            "router_gates": router_gates_list,
            "top_attention_features": top_attention_features,
        }


# ==============================================================================
# SUB-AGENT 3: CLINICAL KNOWLEDGE & GRAPHRAG AGENT (NEO4J AURA CLOUD)
# ==============================================================================
class ClinicalKnowledgeAgent:
    # Chức năng: Khởi tạo tác nhân tri thức lâm sàng, kết nối Neo4j Aura và nạp kho bộ ba/PDF
    def __init__(self):
        self.name = "Clinical Knowledge & GraphRAG Agent"
        self.role = "Truy vấn Đồ thị Tri thức Neo4j Aura (08029be7) và Hybrid RAG từ 7 CSV + 5 CDC PDF + ADA 2024"

        self.corpus = []
        if os.path.exists(CORPUS_PATH):
            with open(CORPUS_PATH, 'r', encoding='utf-8') as f:
                self.corpus = json.load(f)

        self.local_triplets: List[Dict[str, Any]] = _load_local_kg_triplets()

        self.retriever = HybridRAGRetriever(self.corpus) if (HybridRAGRetriever is not None and self.corpus) else None

    # Chức năng: Bóc tách từ khóa và mã nút Neo4j từ SSOT kết hợp SemanticKGNodeIndex
    def extract_medical_keywords_with_nodes(self, text: str) -> Dict[str, Any]:
        """Bóc tách thực thể song ngữ từ Single Source of Truth + Semantic KG Node Index fallback."""
        return extract_medical_keywords_smart(text, semantic_index=get_semantic_kg_index())

    # Chức năng: Bóc tách danh sách từ khóa chuyên ngành y khoa từ câu hỏi người dùng
    def extract_medical_keywords(self, text: str) -> List[str]:
        """Bóc tách các thực thể và từ khóa chuyên ngành trong câu hỏi."""
        return self.extract_medical_keywords_with_nodes(text)["keywords"]

    # Chức năng: Truy vấn Neo4j Aura lấy bộ ba quan hệ phi-Patient và thống kê dữ liệu thực chứng Kaggle
    def query_neo4j_knowledge_and_stats(self, query_text: str) -> Dict[str, Any]:
        """Truy vấn trực tiếp Neo4j Aura Cloud: Lấy các bộ ba quan hệ và số liệu Kaggle"""
        kw_info = self.extract_medical_keywords_with_nodes(query_text)
        keywords = kw_info["keywords"]
        matched_node_ids = kw_info["node_ids"]
        match_source = kw_info["match_source"]
        primary_kw = keywords[0]

        facts = []
        kaggle_stats = None
        executed_cypher = ""
        latency_ms = 0.0

        t0 = time.time()
        try:
            driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
            with driver.session(database=NEO4J_DATABASE) as session:
                # 1. Truy vấn Bộ ba Tri thức Mở rộng (Neo theo node_ids từ Single Source of Truth / Semantic Index + CONTAINS)
                cypher_onto = """
                MATCH (h)-[r]->(t)
                WHERE NOT h:Patient AND NOT t:Patient
                  AND (
                    h.id IN $node_ids OR t.id IN $node_ids
                    OR toLower(coalesce(h.name, '')) CONTAINS $kw
                    OR toLower(coalesce(h.english_name, '')) CONTAINS $kw
                    OR toLower(coalesce(t.name, '')) CONTAINS $kw
                    OR toLower(coalesce(t.english_name, '')) CONTAINS $kw
                    OR toLower(type(r)) CONTAINS $kw
                    OR toLower(coalesce(r.description, '')) CONTAINS $kw
                  )
                RETURN coalesce(h.name, h.id) AS head, type(r) AS rel,
                       coalesce(t.name, t.id) AS tail, r.description AS desc, r.source AS src
                LIMIT 6
                """
                executed_cypher = (
                    cypher_onto.strip()
                    .replace("$kw", f"'{primary_kw}'")
                    .replace("$node_ids", json.dumps(matched_node_ids, ensure_ascii=False))
                )
                records = session.run(cypher_onto, kw=primary_kw, node_ids=matched_node_ids).data()

                if len(records) < 2 and len(keywords) > 1:
                    sec_records = session.run(cypher_onto, kw=keywords[1], node_ids=matched_node_ids).data()
                    records.extend(sec_records)

                if not records:
                    fallback_cypher = """
                    MATCH (h:MedicalKnowledgeEntity {id: 'KB_DIAB_TYPE2'})-[r]->(t:MedicalKnowledgeEntity)
                    RETURN h.name AS head, type(r) AS rel,
                           t.name AS tail, r.description AS desc, r.source AS src
                    LIMIT 3
                    """
                    records = session.run(fallback_cypher).data()
                    executed_cypher = fallback_cypher.strip()

                for rec in records[:4]:
                    facts.append({
                        "head": rec["head"],
                        "relation": rec["rel"],
                        "tail": rec["tail"],
                        "description": rec["desc"],
                        "source": rec["src"]
                    })

                # 2. Truy vấn Thống kê Thực chứng Bệnh nhân Kaggle
                med_search = None
                if any(w in query_text.lower() for w in ["metformin", "suy thận", "uống thuốc"]):
                    med_search = "Metformin"
                elif any(w in query_text.lower() for w in ["insulin", "tiêm"]):
                    med_search = "Insulin"

                if med_search:
                    cypher_stat = """
                    MATCH (p:Patient)-[:DUNG_THUOC]->(m:Medication)
                    WHERE toLower(m.id) CONTAINS toLower($med) OR toLower(m.name) CONTAINS toLower($med)
                    RETURN count(distinct p) AS total_patients, round(avg(p.time_in_hospital)*10)/10 AS avg_stay
                    """
                    stat_rec = session.run(cypher_stat, med=med_search).data()
                    if stat_rec and stat_rec[0]['total_patients'] > 0:
                        kaggle_stats = {
                            "medication": med_search,
                            "patient_count": stat_rec[0]['total_patients'],
                            "avg_stay_days": stat_rec[0]['avg_stay']
                        }
                else:
                    cypher_gen = """
                    MATCH (p:Patient)-[:MAC_BENH]->(d:Diagnosis)
                    WHERE d.code STARTS WITH '250'
                    RETURN count(distinct p) AS total_diab
                    LIMIT 1
                    """
                    stat_gen = session.run(cypher_gen).data()
                    if stat_gen and stat_gen[0]['total_diab'] > 0:
                        kaggle_stats = {
                            "category": "Bệnh nhân Đái tháo đường Type 2",
                            "patient_count": stat_gen[0]['total_diab'],
                            "dataset_source": "130 Bệnh viện Hoa Kỳ (Kaggle)"
                        }

            driver.close()
        except Exception:
            pass

        # Fallback cục bộ sang tri thức KG ngoại tuyến khi Neo4j Aura ngoại tuyến (ưu tiên khớp đúng node_ids trước)
        if not facts and self.local_triplets:
            node_set = set(matched_node_ids)
            node_hits = []
            kw_hits = []
            for t in self.local_triplets:
                if (t.get("head") in node_set) or (t.get("tail") in node_set):
                    node_hits.append(t)
                    continue
                blob = " ".join(
                    str(t.get(k, ""))
                    for k in ("head", "head_name", "relation", "tail", "tail_name", "description")
                ).lower()
                if any(kw in blob for kw in keywords):
                    kw_hits.append(t)
            for t in (node_hits + kw_hits)[:4]:
                facts.append({
                    "head": t.get("head_name", t.get("head")),
                    "relation": t.get("relation"),
                    "tail": t.get("tail_name", t.get("tail")),
                    "description": t.get("description", ""),
                    "source": t.get("source", "Local KG Triplets (Fallback)")
                })

        latency_ms = round((time.time() - t0) * 1000.0, 1)

        return {
            "facts": facts,
            "kaggle_stats": kaggle_stats,
            "executed_cypher": executed_cypher,
            "latency_ms": latency_ms,
            "primary_kw": primary_kw,
            "all_keywords": keywords,
            "node_ids": matched_node_ids,
            "match_source": match_source,
        }

    # Chức năng: Truy xuất Top-K đoạn văn bản y khoa liên quan từ kho tài liệu CDC/ADA
    def retrieve_corpus_evidence(self, query: str, top_k: int = 3) -> List[Dict[str, str]]:
        if self.retriever is not None:
            return self.retriever.search(query, top_k=top_k)
        tokens = query.lower().split()
        scored_docs = []
        for doc in self.corpus:
            content_lower = doc.get("content", "").lower()
            score = sum(content_lower.count(tok) for tok in tokens)
            if score > 0:
                scored_docs.append((score, doc))
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored_docs[:top_k]]

    # Chức năng: Tổng hợp bằng chứng đồ thị tri thức Neo4j và đoạn trích tài liệu cho câu hỏi
    def run(self, query: str) -> Dict[str, Any]:
        neo_res = self.query_neo4j_knowledge_and_stats(query)
        text_evidence = self.retrieve_corpus_evidence(query)
        return {
            "agent_name": self.name,
            "query_keyword": neo_res["primary_kw"],
            "all_keywords": neo_res["all_keywords"],
            "graph_triplets": neo_res["facts"],
            "kaggle_stats": neo_res["kaggle_stats"],
            "executed_cypher": neo_res["executed_cypher"],
            "latency_ms": neo_res["latency_ms"],
            "corpus_documents": text_evidence
        }


# ==============================================================================
# SUB-AGENT 4: LIFESTYLE & NUTRITION AGENT
# ==============================================================================
class LifestyleNutritionAgent:
    # Chức năng: Khởi tạo tác nhân tư vấn dinh dưỡng và lối sống cá nhân hóa
    def __init__(self):
        self.name = "Lifestyle & Nutrition Agent"
        self.role = "Tính toán chỉ số khối cơ thể, năng lượng tiêu hao và thiết kế thực đơn chỉ số GI thấp"

    # Chức năng: Tính BMI, BMR/TDEE, mục tiêu calo và thực đơn mẫu chỉ số GI thấp
    def run(self, weight_kg: float, height_cm: float, age: int,
            is_male: bool = True, activity_level: str = "moderate") -> Dict[str, Any]:
        height_m = height_cm / 100.0
        bmi = weight_kg / (height_m ** 2) if height_m > 0 else 24.0

        if bmi < 18.5:
            bmi_cat = "Thiếu cân (Gầy)"
        elif bmi < 23.0:
            bmi_cat = "Cân nặng chuẩn (Khuyến nghị châu Á)"
        elif bmi < 25.0:
            bmi_cat = "Thừa cân nhẹ"
        elif bmi < 30.0:
            bmi_cat = "Béo phì Độ I (Đề kháng insulin)"
        else:
            bmi_cat = "Béo phì Độ II"

        if is_male:
            bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
        else:
            bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161

        activity_multipliers = {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "active": 1.725}
        mult = activity_multipliers.get(activity_level.lower(), 1.4)
        tdee = bmr * mult
        target_calories = tdee - 450.0 if bmi >= 23.0 else tdee

        meal_plan = {
            "Sáng": "Cháo yến mạch ức gà + 1 quả trứng luộc (GI = 45, ~350 kcal)",
            "Trưa": "Cơm gạo lứt + 150g cá hồi hoặc thịt nạc + rau cải luộc (GI = 50, ~500 kcal)",
            "Chiều": "1 hộp sữa chua không đường + hạt óc chó/hạnh nhân (~120 kcal)",
            "Tối": "1 củ khoai lang nhỏ + 150g đậu phụ nhồi thịt nạc hấp + canh rau xanh (GI = 48, ~400 kcal)"
        }
        exercise_plan = "Đi bộ nhanh hoặc đạp xe 30-40 phút/ngày (150 phút/tuần) sau ăn 30 phút."

        return {
            "agent_name": self.name,
            "bmi": round(bmi, 2),
            "bmi_category": bmi_cat,
            "bmr_kcal": round(bmr, 0),
            "tdee_kcal": round(tdee, 0),
            "target_daily_calories": round(target_calories, 0),
            "meal_plan": meal_plan,
            "exercise_recommendation": exercise_plan
        }


# ==============================================================================
# CƠ SỞ DỮ LIỆU MÓN ĂN VIỆT NAM & BÓC CHỈ SỐ TỰ NHIÊN TỪ CHAT (PRODUCT FEATURES)
# ==============================================================================
VIETNAMESE_FOOD_DB: Dict[str, Dict[str, Any]] = {
    "pho bo": {
        "name": "Phở bò / Phở gà (1 tô vừa)",
        "aliases": ["phở", "pho", "phở bò", "pho bo", "phở gà", "pho ga"],
        "kcal": 430, "carb_g": 56, "gi": 62, "light": "🟡 Ăn chừng mực (GI trung bình)",
        "walk_mins": 25,
        "tips": "Xin **1/2 lượng bánh phở**, gọi **thêm đĩa giá trần / rau thơm ăn trước**, chọn thịt bò tái/gầu nạc và **tránh húp hết nước béo**.",
    },
    "bun bo": {
        "name": "Bún bò Huế (1 tô)",
        "aliases": ["bún bò", "bun bo", "bún bò huế", "bun bo hue"],
        "kcal": 520, "carb_g": 62, "gi": 64, "light": "🟡 Ăn chừng mực (GI trung bình - nhiều muối & béo)",
        "walk_mins": 30,
        "tips": "Xin **ít bún, nhiều rau sống/hoa chuối ăn trước**, bỏ giò heo mỡ và hạn chế húp nước dùng mặn để giữ huyết áp.",
    },
    "bun cha": {
        "name": "Bún chả Hà Nội (1 suất)",
        "aliases": ["bún chả", "bun cha"],
        "kcal": 540, "carb_g": 58, "gi": 66, "light": "🟡 Hạn chế nước chấm ngọt",
        "walk_mins": 30,
        "tips": "Nước chấm bún chả pha khá nhiều đường! Hãy **chấm nhẹ tay, ăn nhiều xà lách & dưa góp trước**, và chỉ ăn khoảng 2/3 phần bún.",
    },
    "com tam": {
        "name": "Cơm tấm sườn bì chả (1 đĩa)",
        "aliases": ["cơm tấm", "com tam", "sườn bì chả", "suon bi cha"],
        "kcal": 680, "carb_g": 78, "gi": 75, "light": "🔴 Dễ làm vọt đường sau ăn (GI cao)",
        "walk_mins": 40,
        "tips": "Nếu thèm, hãy **bỏ bớt 1/2 cơm trắng, không chan mỡ hành/nước mắm đường nhiều**, gọi thêm dưa leo/cà chua ăn trước và tránh ăn bì mỡ.",
    },
    "banh mi": {
        "name": "Bánh mì thịt / pate (1 ổ)",
        "aliases": ["bánh mì", "banh mi", "bánh mì thịt", "banh mi pate"],
        "kcal": 420, "carb_g": 54, "gi": 78, "light": "🔴 Dễ vọt đường (Vỏ bột mì tinh chế GI cao)",
        "walk_mins": 25,
        "tips": "Ưu tiên **bánh mì nguyên cám/đen**, hoặc ăn **1/2 ổ kẹp nhiều dưa leo, rau mùi, thịt nạc/trứng**, tránh pate béo và sốt bơ đường.",
    },
    "xoi": {
        "name": "Xôi xéo / Xôi trắng (1 gói vừa)",
        "aliases": ["xôi", "xoi", "xôi xéo", "xoi xeo", "xôi gấc"],
        "kcal": 460, "carb_g": 72, "gi": 86, "light": "🔴 Tránh / Rất dễ tăng vọt đường huyết (GI rất cao)",
        "walk_mins": 35,
        "tips": "Gạo nếp có **GI ~85–88** làm đường huyết tăng vọt rất nhanh! Chỉ nên nếm 2–3 thìa kèm nhiều chả nạc/trứng và rau, hoặc đổi sang cháo yến mạch.",
    },
    "banh cuon": {
        "name": "Bánh cuốn chả (1 đĩa)",
        "aliases": ["bánh cuốn", "banh cuon"],
        "kcal": 380, "carb_g": 48, "gi": 68, "light": "🟡 Ăn lượng vừa phải",
        "walk_mins": 22,
        "tips": "Xin **bớt lượng bánh, tăng chả nạc hoặc trứng**, ăn kèm thật nhiều giá trần và chấm nước mắm nhạt ít đường.",
    },
    "hu tieu": {
        "name": "Hủ tiếu / Bún riêu (1 tô)",
        "aliases": ["hủ tiếu", "hu tieu", "bún riêu", "bun rieu"],
        "kcal": 410, "carb_g": 52, "gi": 60, "light": "🟡 Ăn chừng mực (GI trung bình)",
        "walk_mins": 24,
        "tips": "Ăn kèm nhiều rau sống/giá đỗ trước, ăn hết thịt/tôm/đậu hũ trước rồi mới ăn khoảng 2/3 phần sợi bánh.",
    },
    "chao": {
        "name": "Cháo trắng / Cháo thịt (1 tô)",
        "aliases": ["cháo", "chao", "cháo trắng", "cháo thịt", "cháo lòng"],
        "kcal": 290, "carb_g": 45, "gi": 78, "light": "🔴 Cháo gạo trắng ninh nhừ hấp thu đường rất nhanh",
        "walk_mins": 20,
        "tips": "Cháo trắng ninh nhừ có **GI ~78**. Nên nấu **cháo yến mạch hoặc cháo gạo lứt**, thêm nhiều nấm/rau cải và ức gà/cá để làm chậm hấp thu.",
    },
    "mi tom": {
        "name": "Mì ăn liền / Mì tôm (1 gói + trứng)",
        "aliases": ["mì tôm", "mi tom", "mì gói", "mi goi", "mì ăn liền"],
        "kcal": 450, "carb_g": 55, "gi": 72, "light": "🔴 Nhiều tinh bột tinh chế, dầu bão hòa & muối",
        "walk_mins": 28,
        "tips": "Trần mì bỏ nước đầu, **chỉ dùng 1/2 gói gia vị**, bắt buộc **cho thêm 1 quả trứng + thật nhiều rau cải xanh** để hạ bớt đỉnh đường huyết.",
    },
    "tra sua": {
        "name": "Trà sữa trân châu (1 ly size M)",
        "aliases": ["trà sữa", "tra sua", "trân châu", "tran chau"],
        "kcal": 420, "carb_g": 65, "gi": 82, "light": "🔴 Cảnh báo: Đường lỏng + tinh bột trân châu làm vọt đường tức thì",
        "walk_mins": 40,
        "tips": "Nếu rất thèm, chỉ chọn **trà ô long / hồng trà 0% đường, bỏ trân châu & kem cheese**, hoặc chỉ uống 2–3 ngụm rồi chuyển sang nước lọc.",
    },
    "ca phe sua": {
        "name": "Cà phê sữa đá (1 ly)",
        "aliases": ["cà phê sữa", "ca phe sua", "bạc xỉu", "bac xiu"],
        "kcal": 180, "carb_g": 26, "gi": 72, "light": "🟡 Hạn chế sữa đặc có đường",
        "walk_mins": 15,
        "tips": "Chuyển sang **cà phê đen không đường** hoặc **cà phê với sữa tươi/sữa hạnh nhân không đường** kèm đường ăn kiêng Stevia.",
    },
    "che": {
        "name": "Chè ngọt / Sinh tố có đường (1 cốc)",
        "aliases": ["chè", "che", "sinh tố", "sinh to", "nước mía", "nuoc mia"],
        "kcal": 340, "carb_g": 58, "gi": 80, "light": "🔴 Tránh vì rất nhiều đường kính/sữa đặc",
        "walk_mins": 32,
        "tips": "Thay bằng **1 nắm tay trái cây nguyên múi ít ngọt** (ổi, bưởi, thanh long, táo) hoặc sữa chua không đường trộn hạt chia.",
    },
    "mien": {
        "name": "Miến gà / Miến dong (1 tô)",
        "aliases": ["miến", "mien", "miến gà", "mien ga"],
        "kcal": 350, "carb_g": 46, "gi": 48, "light": "🟢 Khá thân thiện với đường huyết (GI thấp ~45-50)",
        "walk_mins": 18,
        "tips": "Miến dong nguyên chất có GI thấp hơn cơm trắng, nhưng vẫn chỉ ăn **1 bát vừa**, ưu tiên thịt gà xé bỏ da và rau cải/măng.",
    },
}


# Chức năng: Tìm nhiều món ăn Việt Nam xuất hiện trong câu hỏi theo đúng thứ tự
def lookup_vietnamese_foods(q_both: str, max_items: int = 3) -> List[Dict[str, Any]]:
    """Tìm tất cả món ăn Việt Nam xuất hiện trong câu hỏi (giữ đúng thứ tự xuất hiện)."""
    import re as _re
    matches: List[Tuple[int, Dict[str, Any]]] = []
    for _key, info in VIETNAMESE_FOOD_DB.items():
        aliases_sorted = sorted(info["aliases"], key=len, reverse=True)
        earliest = None
        for alias in aliases_sorted:
            if " " in alias:
                idx = q_both.find(alias)
                if idx != -1:
                    earliest = idx if earliest is None else min(earliest, idx)
            else:
                m = _re.search(r"\b" + _re.escape(alias) + r"\b", q_both, _re.IGNORECASE)
                if m:
                    earliest = m.start() if earliest is None else min(earliest, m.start())
        if earliest is not None:
            matches.append((earliest, info))
    matches.sort(key=lambda item: item[0])
    return [item[1] for item in matches[:max_items]]


# Chức năng: Tra cứu nhanh thông tin dinh dưỡng và chỉ số GI của món ăn đầu tiên khớp
def lookup_vietnamese_food(q_both: str) -> Optional[Dict[str, Any]]:
    """Tra cứu nhanh thông tin dinh dưỡng & GI của món ăn Việt Nam đầu tiên khớp."""
    hits = lookup_vietnamese_foods(q_both, max_items=1)
    return hits[0] if hits else None


class NutritionLookupAgent:
    """
    Agent tự động tra cứu & phân tích dinh dưỡng trực tiếp cho BẤT KỲ món ăn nào (0 API Key):
    Tầng 1: Khớp DB chuẩn 14 món Việt (nếu không có modifier chế biến riêng)
    Tầng 2: Tìm kiếm trực tiếp Wikipedia Tiếng Việt & OpenFoodFacts (JSON API nhẹ)
    Tầng 3: Bộ phân rã nguyên liệu & phương pháp chế biến tiếng Việt để suy luận kcal, Carb, GI, walk_mins & mẹo ăn
    """

    # Chức năng: Khởi tạo tác nhân tra cứu dinh dưỡng 3 tầng (Kho chuẩn, Web, Phân rã nguyên liệu)
    def __init__(self) -> None:
        self.name = "Nutrition Lookup Agent (Zero-Key Live Web + Ingredient Analyzer)"

    # Chức năng: Loại bỏ dấu tiếng Việt và chuyển chữ thường để so khớp tên món ăn
    @staticmethod
    def _strip_accents(text: str) -> str:
        import unicodedata as _ud
        s = _ud.normalize("NFKD", (text or "").strip().lower())
        return "".join(c for c in s if not _ud.combining(c)).replace("đ", "d").replace("Đ", "D")

    # Chức năng: Chuẩn hóa tên món ăn thành chuỗi chữ cái thường không dấu gọn sạch
    def _norm_key(self, text: str) -> str:
        import re as _re
        clean = self._strip_accents(text)
        clean = _re.sub(r"[^a-z0-9\s]", " ", clean)
        return _re.sub(r"\s+", " ", clean).strip()

    # Chức năng: Tìm nhanh tiêu đề và tóm tắt nguyên liệu món ăn trên Wikipedia Tiếng Việt
    @staticmethod
    def _query_wikipedia_vi(dish_name: str) -> Optional[Tuple[str, str]]:
        """Tìm nhanh tiêu đề + đoạn tóm tắt nguyên liệu món ăn trên Wikipedia Tiếng Việt."""
        try:
            import requests as _req
            headers = {"User-Agent": "DiabetesCareAssistant/2.0 (Educational Clinical AI)"}
            resp = _req.get(
                "https://vi.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "list": "search",
                    "srsearch": dish_name,
                    "srlimit": 3,
                    "utf8": 1,
                    "format": "json",
                },
                headers=headers,
                timeout=2.5,
            )
            if resp.status_code != 200:
                return None
            results = resp.json().get("query", {}).get("search", [])
            if not results:
                return None

            dish_norm = NutritionLookupAgent._strip_accents(dish_name)
            dish_words = [w for w in dish_norm.split() if len(w) >= 2]
            carb_carriers = {"bun", "pho", "com", "chao", "mi", "mien", "banh", "xoi", "che", "tra"}

            chosen = None
            for cand in results:
                title = cand.get("title", "")
                title_norm = NutritionLookupAgent._strip_accents(title)
                title_words = set(title_norm.split())
                # Không cho phép bài viết nhét thêm nhóm tinh bột khác (VD: "thịt rang" không được match "Bún thịt nướng")
                extra_carbs = (title_words & carb_carriers) - set(dish_words)
                if extra_carbs:
                    continue
                if dish_norm and dish_norm in title_norm:
                    chosen = cand
                    break
                matched_cnt = sum(1 for w in dish_words if w in title_words)
                if dish_words and (
                    matched_cnt == len(dish_words)
                    or (len(dish_words) >= 3 and matched_cnt >= len(dish_words) - 1)
                ):
                    chosen = cand
                    break

            if not chosen:
                return None

            page_id = chosen.get("pageid")
            title = chosen.get("title", "")
            ext_resp = _req.get(
                "https://vi.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "prop": "extracts",
                    "exintro": 1,
                    "explaintext": 1,
                    "exsentences": 3,
                    "pageids": page_id,
                    "format": "json",
                },
                headers=headers,
                timeout=2.5,
            )
            if ext_resp.status_code != 200:
                return None
            pages = ext_resp.json().get("query", {}).get("pages", {})
            extract = pages.get(str(page_id), {}).get("extract", "").strip()
            food_cues = ["món ăn", "ẩm thực", "thức uống", "đặc sản", "nấu", "bánh", "bún", "phở", "cơm", "thịt", "cá", "rau", "đường", "bột", "gạo"]
            combo = (title + " " + extract).lower()
            if extract and any(w in combo for w in food_cues):
                clean_ext = extract[:240]
                if len(extract) > 240 and "." in clean_ext:
                    clean_ext = clean_ext[:clean_ext.rfind(".") + 1]
                return title, clean_ext
        except Exception:
            pass
        return None

    # Chức năng: Tra cứu thông tin năng lượng và carbohydrate sản phẩm từ OpenFoodFacts API
    @staticmethod
    def _query_openfoodfacts(dish_name: str) -> Optional[Dict[str, Any]]:
        """Tra OpenFoodFacts (hữu ích cho sữa, ngũ cốc, đồ uống đóng hộp, bánh kẹo)."""
        try:
            import requests as _req
            resp = _req.get(
                "https://world.openfoodfacts.org/cgi/search.pl",
                params={
                    "search_terms": dish_name,
                    "search_simple": 1,
                    "action": "process",
                    "json": 1,
                    "page_size": 3,
                },
                headers={"User-Agent": "DiabetesCareAssistant/2.0"},
                timeout=2.5,
            )
            if resp.status_code != 200:
                return None
            for prod in resp.json().get("products", []):
                nut = prod.get("nutriments", {})
                kcal = nut.get("energy-kcal_100g") or nut.get("energy-kcal_serving")
                carb = nut.get("carbohydrates_100g") or nut.get("carbohydrates_serving")
                if kcal is not None and carb is not None and float(kcal) > 0:
                    return {
                        "product_name": prod.get("product_name") or dish_name,
                        "kcal": int(round(float(kcal) * 2.0)),  # quy đổi khẩu phần thực tế ~200g/ml
                        "carb_g": int(round(float(carb) * 2.0)),
                    }
        except Exception:
            pass
        return None

    # Chức năng: Phân rã tên món và nguyên liệu để ước lượng GI, Carb, Calo và mẹo ăn
    def _estimate_by_ingredients(self, dish_name: str, wiki_extract: str = "", off_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Phân rã tên món + mô tả thành phần để ước lượng GI, Carb, Calo và mẹo ăn chuẩn tiểu đường."""
        name_raw = dish_name.strip().lower()
        name_only = f"{name_raw} {self._strip_accents(name_raw)}"
        combo_raw = f"{dish_name} {wiki_extract}".strip().lower()
        combo = f"{combo_raw} {self._strip_accents(combo_raw)}"

        # Bảng nền tinh bột / đồ uống phổ biến (lưu bản có dấu để tránh "miền"->"miến", "chế biến"->"chè")
        base_rules = [
            (["bánh chưng", "bánh tét"], 620, 68, 80, "Nếp + đỗ xanh + thịt mỡ rất giàu năng lượng và làm tăng đường huyết nhanh."),
            (["xôi"], 460, 65, 85, "Gạo nếp có GI rất cao (~85), dễ đẩy đường huyết sau ăn lên đỉnh nhanh."),
            (["bún đậu mắm tôm", "bún đậu"], 540, 48, 58, "Bún tươi có GI trung bình, nhưng đậu rán, chả cốm và thịt luộc cung cấp nhiều calo và đạm/mỡ."),
            (["bánh xèo", "bánh khọt"], 490, 46, 66, "Vỏ bột gạo chiên nhiều dầu làm tăng cả đường huyết lẫn mỡ máu."),
            (["bánh cuốn", "bánh ướt"], 360, 46, 65, "Bánh tráng từ bột gạo tinh chế hấp thu nhanh, cần tăng chả nạc và rau giá."),
            (["bún bò", "bún riêu", "bún chả", "bún thịt nướng", "bún mọc", "bún cá"], 450, 48, 56, "Bún có GI trung bình (~55–58); ăn rau sống và thịt/chả trước giúp hãm đỉnh đường huyết."),
            (["hủ tiếu", "bánh canh"], 420, 50, 62, "Sợi bột gạo/lọc dễ làm tăng đường sau ăn nếu ăn hết toàn bộ sợi."),
            (["phở"], 440, 48, 56, "Nước dùng và thịt giúp làm chậm phần nào hấp thu bánh phở."),
            (["bún"], 410, 46, 56, "Nên giảm 1/3 lượng bún và ăn kèm thật nhiều rau sống."),
            (["cơm tấm", "cơm sườn", "cơm chiên", "cơm rang"], 580, 62, 74, "Cơm gạo trắng + đồ chiên/nướng tẩm đường dễ làm tăng đường sau ăn."),
            (["cơm gạo lứt", "gạo lứt"], 330, 36, 48, "Tinh bột nguyên cám giàu chất xơ giúp đường huyết tăng rất êm."),
            (["cơm"], 480, 56, 72, "Cơm trắng có GI cao (~72), nên giảm còn 1/2–2/3 bát và ăn sau rau."),
            (["bánh mì"], 390, 46, 74, "Vỏ bánh mì trắng có GI cao (~74); ưu tiên bánh mì nguyên cám hoặc ăn 1/2 ổ nhiều rau."),
            (["mì tôm", "mì gói", "mì ăn liền", "mì xào"], 460, 54, 72, "Mì tinh chế chiên dầu có GI khá cao và giàu chất béo bão hòa."),
            (["miến"], 350, 44, 48, "Miến dong nguyên chất có GI thấp (~48) nếu không cho nhiều dầu mỡ."),
            (["cháo"], 300, 42, 78, "Cháo ninh nhừ làm tinh bột hồ hóa hoàn toàn, đường vào máu rất nhanh (GI ~78)."),
            (["trà sữa", "trân châu"], 410, 62, 82, "Đường lỏng và trân châu tinh bột hấp thu siêu nhanh, dễ gây vọt đường huyết tức thì."),
            (["nước mía", "nước ngọt", "coca", "pepsi", "trà chanh", "trà đào"], 190, 42, 85, "Đường lỏng tinh luyện hấp thu thẳng vào máu chỉ sau 10–15 phút."),
            (["chè "], 350, 56, 80, "Chè chứa rất nhiều đường kính/nước cốt dừa, không có lợi cho đường huyết."),
            (["sinh tố"], 240, 34, 62, "Trái cây xay nhuyễn mất một phần cấu trúc chất xơ, lại thường thêm sữa đặc."),
            (["nước ép"], 150, 30, 68, "Nước ép bỏ bã mất chất xơ nên đường hấp thu nhanh hơn ăn trái cây nguyên quả."),
            (["cà phê sữa", "bạc xỉu"], 175, 24, 68, "Sữa đặc chứa lượng đường rất cao, nên đổi sang sữa tươi không đường."),
            (["cà phê đen", "trà không đường", "trà đá", "trà xanh"], 10, 1, 5, "Đồ uống hầu như không chứa đường, rất an toàn (tránh thêm đường kính)."),
            (["khoai lang", "khoai"], 165, 32, 48, "Tinh bột chậm giàu chất xơ hòa tan (GI ~48), thích hợp thay một phần cơm."),
            (["ngô", "bắp"], 170, 31, 52, "Ngô luộc có chất xơ giúp hấp thu đường từ từ (GI ~52)."),
            (["yến mạch"], 180, 28, 45, "Giàu beta-glucan làm chậm hấp thu glucose sau ăn rất tốt."),
        ]

        import re as _re
        # Chức năng: Kiểm tra sự xuất hiện của cụm từ khóa nguyên liệu theo biên từ
        def _has_phrase(txt: str, phrases: List[str]) -> bool:
            return any(_re.search(r"(?:^|\s)" + _re.escape(p) + r"(?:\s|$)", txt) for p in phrases)

        # Pass 1: Phân loại ĐẦY ĐỦ theo CHÍNH tên món người dùng nhập (trước khi đọc wiki_extract)
        matched_base = None
        base_note = ""
        is_protein_or_veg = False

        for keys, kcal_b, carb_b, gi_b, note in base_rules:
            keys_norm = [self._strip_accents(k.strip()) for k in keys]
            if any(_re.search(r"(?:^|\s)" + _re.escape(k) + r"(?:\s|$)", name_only) for k in keys_norm):
                matched_base = (kcal_b, carb_b, gi_b)
                base_note = note
                break

        if matched_base is not None:
            kcal, carb_g, gi = matched_base
        elif _has_phrase(name_only, ["salad", "nom", "goi", "rau", "canh chua", "canh bi", "lau"]):
            kcal, carb_g, gi = 220, 14, 25
            base_note = "Giàu chất xơ và vitamin từ rau củ, ít tinh bột, rất thân thiện với đường huyết."
            is_protein_or_veg = True
        elif _has_phrase(name_only, ["thit", "ga", "vit", "bo", "lon", "heo", "ca", "tom", "muc", "hai san", "trung", "dau hu", "dau phu", "cha", "suon", "ba chi", "xuc xich", "gio", "lap xuong", "nem"]):
            kcal, carb_g, gi = 270, 4, 8
            base_note = "Chủ yếu là đạm và chất béo tự nhiên với GI rất thấp (~0–10), hầu như không làm vọt đường huyết trực tiếp."
            is_protein_or_veg = True
        elif _has_phrase(name_only, ["banh", "kem", "keo", "snack", "bim bim", "ngot", "socola", "chocolate"]):
            kcal, carb_g, gi = 370, 50, 75
            base_note = "Nhóm bánh/đồ ăn vặt thường dùng bột tinh chế và đường, dễ tăng đường sau ăn."
        else:
            # Pass 2: Chỉ khi tên món chưa khớp gì, mới tra wiki_extract CÓ DẤU (tránh "miền"->"miến", "chế biến"->"chè")
            for keys, kcal_b, carb_b, gi_b, note in base_rules:
                if any(_re.search(r"(?:^|\s)" + _re.escape(k.strip()) + r"(?:\s|$)", combo_raw) for k in keys):
                    matched_base = (kcal_b, carb_b, gi_b)
                    base_note = note
                    break
            if matched_base is not None:
                kcal, carb_g, gi = matched_base
            elif _has_phrase(combo_raw, ["salad", "nộm", "gỏi", "rau", "canh chua", "canh bí", "lẩu"]):
                kcal, carb_g, gi = 220, 14, 25
                base_note = "Giàu chất xơ và vitamin từ rau củ, ít tinh bột, rất thân thiện với đường huyết."
                is_protein_or_veg = True
            elif _has_phrase(combo_raw, ["thịt", "gà", "vịt", "bò", "lợn", "heo", "cá", "tôm", "mực", "hải sản", "trứng", "đậu hũ", "đậu phụ", "chả", "xúc xích"]):
                kcal, carb_g, gi = 270, 4, 8
                base_note = "Chủ yếu là đạm và chất béo với GI rất thấp, ít làm tăng đường huyết trực tiếp."
                is_protein_or_veg = True
            else:
                kcal, carb_g, gi = 320, 32, 55
                base_note = "Ước lượng theo khẩu phần món phổ thông Việt Nam (~1 đĩa/phần vừa)."

        # Áp dụng dữ liệu thực từ OpenFoodFacts nếu có (ưu tiên cho thực phẩm đóng gói/đồ uống)
        if off_data:
            kcal = max(10, min(950, int(off_data["kcal"])))
            carb_g = max(0, min(120, int(off_data["carb_g"])))
            if carb_g <= 5:
                gi = min(gi, 20)

        # Điều chỉnh theo cách chế biến & biến thể trong CHÍNH tên món (dùng ranh giới từ \b để "trắng/trang" không khớp nhầm "ran")
        extra_tips: List[str] = [base_note]
        if is_protein_or_veg and _has_phrase(name_only, ["rang", "rim", "kho", "chay canh", "sot", "nuong"]):
            kcal += 35
            carb_g = max(carb_g, 5)
            extra_tips.append("Món mặn rang/rim/kho có thể nêm một ít đường thắng nước hàng — chọn phần thịt nạc, hạn chế chan nước kho vào cơm và ăn kèm rau luộc.")
        is_fried_or_rich = (
            _has_phrase(name_raw, ["chiên", "rán", "quay", "xào nhiều dầu", "cốt dừa", "nước cốt dừa", "phô mai", "bơ", "đặc biệt", "thập cẩm"])
            or _has_phrase(name_only, ["chien", "ran", "quay", "xao nhieu dau", "cot dua", "pho mai", "dac biet", "thap cam"])
        )
        is_processed_meat = _has_phrase(name_only, ["xuc xich", "lap xuong", "thit nguoi", "ba chi"])

        if is_fried_or_rich:
            kcal += 110
            if is_protein_or_veg and _has_phrase(name_only, ["chien", "ran"]) and _has_phrase(name_only, ["ga", "ca", "tom", "muc"]):
                carb_g = max(carb_g, 12)
                gi = max(gi, 28)
                extra_tips[0] = "Phần thịt đạm ít làm tăng đường trực tiếp, nhưng lớp vỏ bột chiên giòn làm tăng tinh bột (~12g) và chỉ số đường lên ~28."
                extra_tips.append("Món có chiên/rán nhiều dầu mỡ bão hòa — nên bỏ bớt da/vỏ giòn, thấm dầu và ăn kèm nhiều rau xanh.")
            else:
                extra_tips.append("Món có chiên/rán/nước cốt béo làm tăng năng lượng và mỡ bão hòa — nên thấm bớt dầu hoặc dùng ít sốt.")
        if _has_phrase(name_only, ["luoc", "hap", "ap chao"]):
            kcal = max(20, kcal - 40)
            extra_tips.append("Chế biến luộc/hấp ít dầu mỡ, có lợi cho cả đường huyết và tim mạch.")
        if any(p in name_only for p in ["it duong", "giam duong"]):
            carb_g = max(2, carb_g - 15)
            kcal = max(15, kcal - 60)
            gi = max(10, gi - 8)
            extra_tips.append("Phiên bản ít đường giúp giảm tải đường hấp thu nhanh đáng kể.")
        if any(p in name_only for p in ["khong duong", "0 duong", "0% duong"]):
            carb_g = max(0, min(carb_g, 8))
            kcal = max(5, kcal - 120)
            gi = min(gi, 25)
            extra_tips.append("Không đường thêm giúp tránh đỉnh đường huyết vọt sau uống.")
        if any(p in name_only for p in ["gao lut", "nguyen cam", "nhieu rau"]):
            carb_g = max(5, carb_g - 8)
            gi = max(15, gi - 12)
            extra_tips.append("Bổ sung chất xơ nguyên cám/rau xanh giúp hãm tốc độ tăng đường.")

        # Thứ tự ăn khuyến nghị chung (ngắn gọn, sạch, dễ đọc)
        if gi >= 68 and carb_g >= 35:
            extra_tips.append("Thứ tự ăn: Ăn rau luộc + đạm (thịt/cá/đậu) **trước**, chỉ ăn **1/2 – 2/3 phần tinh bột** sau cùng.")
        elif gi >= 50 and carb_g >= 20:
            extra_tips.append("Thứ tự ăn: Nên ăn rau và đạm trước tinh bột để giữ đường huyết ổn định.")

        if (gi <= 50 and carb_g <= 40 or carb_g <= 15) and not is_fried_or_rich and not is_processed_meat:
            light = "🟢 Thân thiện (Phù hợp cho người tiểu đường)"
        elif gi <= 69 and carb_g <= 55:
            if is_fried_or_rich or is_processed_meat:
                light = "🟡 Trung bình (Ít tăng đường ngay nhưng nhiều dầu mỡ/muối — ăn vừa phải)"
            else:
                light = "🟡 Trung bình (Ăn lượng vừa phải, kết hợp nhiều rau)"
        else:
            light = "🔴 Dễ làm tăng đường huyết (Nên hạn chế tối đa hoặc giảm 1/2 khẩu phần)"

        walk_mins = max(5, min(60, round((kcal * 0.24 + carb_g * 0.55) / 5.2)))
        pretty_name = dish_name.strip()[:1].upper() + dish_name.strip()[1:]
        return {
            "name": pretty_name,
            "kcal": int(kcal),
            "carb_g": int(carb_g),
            "gi": int(gi),
            "light": light,
            "walk_mins": int(walk_mins),
            "tips": " ".join(extra_tips),
        }

    # Chức năng: Chạy quy trình 3 tầng tra cứu thông tin dinh dưỡng và vết suy luận cho một món ăn
    def lookup(self, dish_name: str) -> Dict[str, Any]:
        """Tự động chạy 3 tầng để trả về đầy đủ thông tin dinh dưỡng & vết suy luận của Agent."""
        clean_name = (dish_name or "").strip()
        if not clean_name:
            return {
                "name": "Chưa nhập tên món",
                "kcal": 0, "carb_g": 0, "gi": 0,
                "light": "⚪ Vui lòng nhập tên món ăn",
                "walk_mins": 0,
                "tips": "Hãy gõ tên món ăn (VD: Bún đậu mắm tôm, Xôi xéo, Bánh cuốn...).",
                "source": "Hệ thống",
                "steps": ["Chờ nhập tên món ăn"],
            }

        steps: List[str] = []
        norm_key = self._norm_key(clean_name)

        # Tầng 1a: Kho 14 món chuẩn
        q_both = f"{clean_name.lower()} {norm_key}"
        db_hit = lookup_vietnamese_food(q_both)
        # Chỉ trả về hit từ 14 món nếu user không thêm biến thể đặc biệt như "ít đường" / "chiên" làm sai nghĩa, hoặc tên khá khớp
        has_modifier = any(m in q_both for m in ["it duong", "khong duong", "0 duong", "chien", "ran", "xao"])
        if db_hit and not has_modifier:
            steps.append(f"1. Khớp trực tiếp trong Kho dữ liệu chuẩn: {db_hit['name']}")
            res = dict(db_hit)
            res["source"] = "Kho dữ liệu chuẩn (14 món Việt)"
            res["steps"] = steps
            return res

        steps.append("1. Chưa có trong kho 14 món mặc định → Kích hoạt Agent tự tìm kiếm trực tiếp")

        # Tầng 2: Web search nhẹ (Wikipedia Tiếng Việt + OpenFoodFacts)
        wiki_res = self._query_wikipedia_vi(clean_name)
        wiki_extract = ""
        wiki_title = ""
        if wiki_res:
            wiki_title, wiki_extract = wiki_res
            steps.append(f"2. Tìm thấy bài Wikipedia Tiếng Việt: \"{wiki_title}\" → Đã đọc tóm tắt nguyên liệu")
        else:
            steps.append("2. Wikipedia không có bài chi tiết → Thử tra OpenFoodFacts & Phân rã từ khóa")

        off_data = None
        if any(w in q_both for w in ["sua", "yogurt", "yến mạch", "yen mach", "coca", "pepsi", "banh quy", "socola", "tra xanh", "bot "]):
            off_data = self._query_openfoodfacts(clean_name)
            if off_data:
                steps.append(f"2b. OpenFoodFacts trả về số liệu chuẩn sản phẩm: {off_data['product_name']}")

        # Tầng 3: Phân rã nguyên liệu & Tính GI/Carb/Calo/Mẹo
        est = self._estimate_by_ingredients(clean_name, wiki_extract=wiki_extract, off_data=off_data)
        steps.append(f"3. Phân tích cấu trúc tinh bột & chế biến → GI≈{est['gi']}, Carb≈{est['carb_g']}g, ~{est['kcal']} kcal")

        if off_data:
            est["source"] = "Agent tra OpenFoodFacts + Phân tích tiểu đường"
        elif wiki_res:
            est["source"] = f"Agent tìm Wikipedia ({wiki_title}) + Phân tích thành phần"
        else:
            est["source"] = "Agent phân tích thành phần & chế biến món Việt (Offline)"
        est["steps"] = steps
        if wiki_extract:
            est["wiki_hint"] = wiki_extract

        return est

    # Chức năng: So sánh song song hai món ăn để chọn món thân thiện đường huyết hơn
    def compare(self, dish_a: str, dish_b: str) -> Dict[str, Any]:
        """Chạy song song 2 luồng tìm kiếm món A và B rồi chấm điểm lựa chọn tốt hơn."""
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=2) as pool:
            fut_a = pool.submit(self.lookup, dish_a)
            fut_b = pool.submit(self.lookup, dish_b)
            fa = fut_a.result()
            fb = fut_b.result()

        score_a = (fa.get("gi", 99), fa.get("carb_g", 999), fa.get("kcal", 9999))
        score_b = (fb.get("gi", 99), fb.get("carb_g", 999), fb.get("kcal", 9999))
        winner_side = "A" if score_a <= score_b else "B"
        w = fa if winner_side == "A" else fb
        l = fb if winner_side == "A" else fa
        summary = (
            f"{w['name']} thân thiện với đường huyết hơn ({w['gi']} GI, {w['carb_g']}g Carb) "
            f"so với {l['name']} ({l['gi']} GI, {l['carb_g']}g Carb)."
        )
        return {
            "dish_a": fa,
            "dish_b": fb,
            "winner": winner_side,
            "summary": summary,
        }


nutrition_lookup_agent = NutritionLookupAgent()


# Chức năng: Tính mức lọc cầu thận ước lượng eGFR theo công thức CKD-EPI 2021
def calculate_ckd_epi_egfr(creatinine: float, age: int, is_male: bool, unit: str = "mg/dL") -> float:
    """Tính độ lọc cầu thận ước lượng eGFR theo công thức CKD-EPI 2021 (không phân biệt chủng tộc)."""
    scr = float(creatinine)
    if unit.lower().startswith("µmol") or unit.lower().startswith("umol"):
        scr = scr / 88.4
    scr = max(0.2, scr)
    kappa = 0.9 if is_male else 0.7
    alpha = -0.302 if is_male else -0.241
    sex_mult = 1.0 if is_male else 1.012
    egfr = 142.0 * (min(scr / kappa, 1.0) ** alpha) * (max(scr / kappa, 1.0) ** -1.200) * (0.9938 ** int(age)) * sex_mult
    return round(float(max(5.0, min(140.0, egfr))), 1)


# Chức năng: Sinh lịch uống thuốc, đo đường huyết và vận động 24 giờ cá nhân hóa
def build_daily_medication_schedule(
    medication: str,
    glucose: float = 145.0,
    custom_meds: Optional[List[Dict[str, str]]] = None,
) -> List[Dict[str, str]]:
    """Sinh thời gian biểu 24 giờ cá nhân hóa theo đơn thuốc bác sĩ kê (hoặc mặc định) & chỉ số đường huyết."""
    post_check_note = (
        "Mục tiêu < 180 mg/dL (hiện tại khá cao, chú ý khẩu phần)."
        if glucose >= 180
        else "Mục tiêu chuẩn ADA 2024: < 180 mg/dL."
    )
    care_rows: List[Dict[str, str]] = [
        {"Khung giờ": "06:30", "Hoạt động": "🩸 Đo đường huyết lúc đói", "Lưu ý": "Đo trước khi ăn sáng (Mục tiêu 80–130 mg/dL).", "Loại": "care"},
        {"Khung giờ": "09:15", "Hoạt động": "🩸 Đo đường huyết sau ăn 2 giờ", "Lưu ý": post_check_note, "Loại": "care"},
        {"Khung giờ": "12:00", "Hoạt động": "🍱 Bữa trưa cân đối (Rau → Đạm → Cơm lứt)", "Lưu ý": "Thứ tự ăn giúp giảm đỉnh đường huyết sau ăn.", "Loại": "care"},
        {"Khung giờ": "15:30", "Hoạt động": "🍏 Bữa phụ nhẹ (nếu đói)", "Lưu ý": "1 hộp sữa chua không đường hoặc 1 nắm hạt / ổi / bưởi.", "Loại": "care"},
        {"Khung giờ": "19:30", "Hoạt động": "🚶 Đi bộ nhanh 30 phút sau ăn", "Lưu ý": "Giúp cơ bắp tiêu thụ glucose tự nhiên, hạ đường huyết ban đêm.", "Loại": "care"},
        {"Khung giờ": "21:45", "Hoạt động": "🦶 Kiểm tra bàn chân & Thư giãn", "Lưu ý": "Soi kẽ ngón chân tránh vết xước; ngủ đủ 7–8 giờ.", "Loại": "care"},
    ]

    med_rows: List[Dict[str, str]] = []
    if custom_meds:
        for item in custom_meds:
            m_name = str(item.get("name") or "").strip()
            if not m_name:
                continue
            m_dose = str(item.get("dose") or "").strip()
            m_time = str(item.get("time") or "07:15").strip()
            m_rel = str(item.get("relation") or "Theo hướng dẫn bác sĩ").strip()
            m_note = str(item.get("note") or "").strip()
            title = f"💊 {m_name}" + (f" ({m_dose})" if m_dose else "")
            desc = m_rel + (f" — {m_note}" if m_note else "")
            med_rows.append({"Khung giờ": m_time, "Hoạt động": title, "Lưu ý": desc, "Loại": "med"})
    else:
        med_low = (medication or "").lower()
        if "metformin" in med_low:
            med_rows.append({"Khung giờ": "07:15", "Hoạt động": "💊 Uống Metformin (liều sáng)", "Lưu ý": "Uống TRONG hoặc NGAY SAU bữa sáng để giảm cồn cào dạ dày.", "Loại": "med"})
            med_rows.append({"Khung giờ": "19:00", "Hoạt động": "💊 Uống Metformin (liều tối)", "Lưu ý": "Uống ngay sau bữa tối (nếu bác sĩ kê 2 lần/ngày).", "Loại": "med"})
        elif "empagliflozin" in med_low or "sglt2" in med_low:
            med_rows.append({"Khung giờ": "07:00", "Hoạt động": "💊 Uống Empagliflozin (SGLT2i)", "Lưu ý": "Uống buổi sáng kèm 1 cốc nước đầy (~250 mL); uống đủ 2L nước cả ngày.", "Loại": "med"})
            med_rows.append({"Khung giờ": "18:30", "Hoạt động": "💧 Bù nước & Theo dõi", "Lưu ý": "Không dùng thêm SGLT2i buổi tối; giữ vệ sinh đường tiết niệu.", "Loại": "care"})
        elif "gliclazide" in med_low or "sulfonylurea" in med_low:
            med_rows.append({"Khung giờ": "06:40", "Hoạt động": "💊 Uống Gliclazide (TRƯỚC ĂN 20 PHÚT)", "Lưu ý": "Bắt buộc ăn sáng đầy đủ sau 20 phút, tuyệt đối không bỏ bữa tránh hạ đường huyết.", "Loại": "med"})
            med_rows.append({"Khung giờ": "18:30", "Hoạt động": "🍽️ Ăn tối đúng giờ", "Lưu ý": "Tránh ăn quá muộn gây dao động đường huyết ban đêm.", "Loại": "care"})
        elif "insulin" in med_low:
            med_rows.append({"Khung giờ": "06:45", "Hoạt động": "💉 Tiêm Insulin (theo cữ sáng)", "Lưu ý": "Luân phiên vị trí tiêm vùng bụng/đùi; kiểm tra đường huyết trước tiêm.", "Loại": "med"})
            med_rows.append({"Khung giờ": "21:30", "Hoạt động": "💉 Theo dõi / Insulin nền tối", "Lưu ý": "Đo đường huyết trước ngủ; chuẩn bị sẵn 15g đường nhanh phòng tụt đường đêm.", "Loại": "med"})
        else:
            med_rows.append({"Khung giờ": "07:00", "Hoạt động": "🥗 Ăn sáng chuẩn GI thấp", "Lưu ý": "Chưa dùng thuốc: tập trung ăn rau trước, đạm vừa, tinh bột nguyên cám.", "Loại": "care"})
            med_rows.append({"Khung giờ": "18:30", "Hoạt động": "🥗 Ăn tối nhẹ tinh bột", "Lưu ý": "Giảm cơm trắng buổi tối để ổn định đường huyết sáng hôm sau.", "Loại": "care"})

    all_rows = care_rows + med_rows
    all_rows.sort(key=lambda r: r.get("Khung giờ", "99:99"))
    return all_rows


# Chức năng: Tạo nội dung tệp lịch iCalendar (.ics) lặp lại hằng ngày kèm nhắc nhở
def build_ics_calendar(schedule: List[Dict[str, str]], profile_label: str = "Bản thân") -> str:
    """Tạo file lịch iCalendar (.ics) chuẩn Google Calendar / Apple Calendar lặp lại hằng ngày kèm báo thức trước 10 phút."""
    from datetime import datetime as _dt
    today = _dt.now().strftime("%Y%m%d")
    stamp = _dt.utcnow().strftime("%Y%m%dT%H%M%SZ")

    # Chức năng: Escape ký tự đặc biệt theo chuẩn định dạng iCalendar (.ics)
    def _esc(val: str) -> str:
        return str(val or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//NexusAI Diabetes Care//Medication & Care Schedule//VI",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{_esc('Lịch Tiểu đường - ' + profile_label)}",
    ]
    for idx, row in enumerate(schedule):
        t_str = str(row.get("Khung giờ", "07:00")).strip()
        parts = t_str.split(":")
        hh = int(parts[0]) if len(parts) == 2 and parts[0].isdigit() else 7
        mm = int(parts[1]) if len(parts) == 2 and parts[1].isdigit() else 0
        dt_start = f"{today}T{hh:02d}{mm:02d}00"
        summary = _esc(row.get("Hoạt động", "Nhắc nhở sức khỏe"))
        desc = _esc(f"[{profile_label}] " + str(row.get("Lưu ý", "")))
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:nexusai-{today}-{idx}-{hh:02d}{mm:02d}@local",
            f"DTSTAMP:{stamp}",
            f"DTSTART:{dt_start}",
            "DURATION:PT15M",
            "RRULE:FREQ=DAILY",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:{desc}",
            "BEGIN:VALARM",
            "TRIGGER:-PT10M",
            "ACTION:DISPLAY",
            f"DESCRIPTION:Sap den gio: {summary}",
            "END:VALARM",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


class MenuCrawlerAgent:
    """
    Agent Cào Dữ liệu & Sàng lọc Thực đơn 7 ngày Cá nhân hóa:
    1. Cào ứng viên món ăn Việt từ Wikipedia Tiếng Việt (Thể loại Ẩm thực/Món canh/Món ăn Việt Nam) + Kho món đa vùng miền + Cache món an toàn.
    2. Dùng NutritionLookupAgent đánh giá GI/Carb từng món mới cào được và loại bỏ món có hại (GI > 62, đồ ngọt, chiên ngập dầu).
    3. Sàng lọc Y khoa theo hồ sơ (eGFR < 60 giảm thịt đỏ/mặn, Tăng huyết áp bỏ đồ mặn) & khẩu vị người dùng (Bắc/Nam/Thanh đạm/Nhanh gọn, kiêng hải sản/bò/đồ nước).
    4. Xếp thành thực đơn 7 ngày đa dạng không trùng lặp.
    """

    CRAWL_CACHE_PATH = os.path.join(BASE_DIR, "datasets", "menu_crawler_cache.json")

    BREAKFAST_POOL = [
        {"title": "Yến mạch nấu nước + 1 quả trứng luộc + sữa hạt không đường", "gi": 45, "salt": "low", "protein": "veg", "region": "all", "quick": True, "noodle": False},
        {"title": "1 củ khoai lang luộc + 1 hộp sữa chua không đường", "gi": 48, "salt": "low", "protein": "veg", "region": "all", "quick": True, "noodle": False},
        {"title": "Bánh mì đen kẹp trứng ốp la ít dầu + dưa leo", "gi": 49, "salt": "low", "protein": "veg", "region": "all", "quick": True, "noodle": False},
        {"title": "Phở bò (1/2 bánh phở, nhiều thịt nạc & hành trần)", "gi": 55, "salt": "med", "protein": "beef", "region": "north", "quick": False, "noodle": True},
        {"title": "Miến gà ta ít sợi + nhiều thịt ức bỏ da & rau cải", "gi": 48, "salt": "low", "protein": "poultry", "region": "north", "quick": True, "noodle": True},
        {"title": "Cháo yến mạch thịt nạc bằm + nấm hương & rau thơm", "gi": 46, "salt": "low", "protein": "pork", "region": "all", "quick": True, "noodle": False},
        {"title": "2 quả trứng gà luộc + 1 quả ổi ít hạt + trà xanh", "gi": 32, "salt": "low", "protein": "veg", "region": "all", "quick": True, "noodle": False},
        {"title": "Hủ tiếu nam vang ít sợi (nhiều tôm luộc, thịt nạc & giá hẹ)", "gi": 56, "salt": "med", "protein": "seafood", "region": "south", "quick": False, "noodle": True},
        {"title": "Bún gạo lứt trộn thịt ức gà xé + rau sống & mè rang", "gi": 50, "salt": "low", "protein": "poultry", "region": "all", "quick": True, "noodle": True},
        {"title": "Sữa đậu nành không đường + 1/2 bắp ngô nếp luộc + trứng luộc", "gi": 50, "salt": "low", "protein": "veg", "region": "all", "quick": True, "noodle": False},
        {"title": "Bún mọc ít bún (nhiều mộc nấm hương, thịt nạc & dọc mùng)", "gi": 54, "salt": "med", "protein": "pork", "region": "north", "quick": False, "noodle": True},
        {"title": "Đậu hũ non chưng nấm & trứng + 1 lát bánh mì nguyên cám", "gi": 44, "salt": "low", "protein": "veg", "region": "south", "quick": True, "noodle": False},
        {"title": "Cháo đậu xanh yến mạch + chà bông ức gà tự làm", "gi": 47, "salt": "low", "protein": "poultry", "region": "all", "quick": True, "noodle": False},
        {"title": "Gỏi cuốn tôm thịt (2 cuốn ít bún, nhiều rau xà lách)", "gi": 50, "salt": "low", "protein": "seafood", "region": "south", "quick": True, "noodle": True},
    ]

    MAIN_POOL = [
        {"title": "Ức gà hấp lá chanh (bỏ da)", "gi": 12, "salt": "low", "protein": "poultry", "region": "all", "quick": True, "noodle": False},
        {"title": "Cá hồi áp chảo chanh tỏi", "gi": 8, "salt": "low", "protein": "fish", "region": "all", "quick": True, "noodle": False},
        {"title": "Cá thu kho nhạt (không chan nước kho)", "gi": 10, "salt": "high", "protein": "fish", "region": "north", "quick": False, "noodle": False},
        {"title": "Cá lóc hấp bầu ít muối", "gi": 10, "salt": "low", "protein": "fish", "region": "south", "quick": False, "noodle": False},
        {"title": "Cá diêu hồng hấp gừng hành", "gi": 10, "salt": "low", "protein": "fish", "region": "south", "quick": True, "noodle": False},
        {"title": "Thịt lợn thăn luộc thái mỏng", "gi": 8, "salt": "low", "protein": "pork", "region": "north", "quick": True, "noodle": False},
        {"title": "Đậu hũ sốt cà chua ít dầu", "gi": 18, "salt": "low", "protein": "veg", "region": "all", "quick": True, "noodle": False},
        {"title": "Tôm sú hấp sả gừng", "gi": 8, "salt": "low", "protein": "seafood", "region": "south", "quick": True, "noodle": False},
        {"title": "Thịt bò xào hoa thiên lý (ít dầu)", "gi": 14, "salt": "low", "protein": "beef", "region": "north", "quick": True, "noodle": False},
        {"title": "Mướp đắng nhồi thịt nạc & nấm mèo", "gi": 16, "salt": "low", "protein": "pork", "region": "south", "quick": False, "noodle": False},
        {"title": "Nộm gà xé phay bắp cải ít đường", "gi": 22, "salt": "low", "protein": "poultry", "region": "north", "quick": True, "noodle": False},
        {"title": "Cá basa phi lê nướng giấy bạc", "gi": 10, "salt": "low", "protein": "fish", "region": "south", "quick": True, "noodle": False},
        {"title": "Chả cá thì là áp chảo (ít dầu)", "gi": 18, "salt": "med", "protein": "fish", "region": "north", "quick": False, "noodle": False},
        {"title": "Đậu phụ luộc chấm xì dầu nhạt & vừng", "gi": 15, "salt": "low", "protein": "veg", "region": "all", "quick": True, "noodle": False},
        {"title": "Canh chua cá lóc nấu dọc mùng ít đường", "gi": 18, "salt": "med", "protein": "fish", "region": "south", "quick": False, "noodle": False},
        {"title": "Thịt bò lúc lắc ớt chuông (ít sốt)", "gi": 16, "salt": "med", "protein": "beef", "region": "south", "quick": True, "noodle": False},
        {"title": "Trứng hấp vân nấm đông cô & đậu hũ non", "gi": 14, "salt": "low", "protein": "veg", "region": "all", "quick": True, "noodle": False},
        {"title": "Mực hấp gừng hành lá", "gi": 8, "salt": "low", "protein": "seafood", "region": "all", "quick": True, "noodle": False},
    ]

    VEG_POOL = [
        {"title": "Bông cải xanh luộc", "salt": "low", "region": "all"},
        {"title": "Rau muống luộc đánh sấu nhạt", "salt": "low", "region": "north"},
        {"title": "Đậu bắp luộc chấm chao/xì dầu loãng", "salt": "low", "region": "south"},
        {"title": "Rau cải chíp luộc nấm đông cô", "salt": "low", "region": "all"},
        {"title": "Canh bí xanh nấu tôm băm nhạt", "salt": "low", "region": "all"},
        {"title": "Canh rau dền đỏ nấu thịt nạc", "salt": "low", "region": "all"},
        {"title": "Canh khổ qua thanh mát", "salt": "low", "region": "south"},
        {"title": "Canh rau ngót nấu thịt băm", "salt": "low", "region": "north"},
        {"title": "Cà tím nướng mỡ hành ít dầu", "salt": "low", "region": "all"},
        {"title": "Rau lang luộc", "salt": "low", "region": "all"},
        {"title": "Canh cua mồng tơi (nấu nhạt)", "salt": "med", "region": "north"},
        {"title": "Salad xà lách cà chua bi dầu giấm", "salt": "low", "region": "all"},
        {"title": "Rau cải bó xôi xào tỏi ít dầu", "salt": "low", "region": "all"},
        {"title": "Su hào cà rốt luộc & muối vừng nhạt", "salt": "low", "region": "north"},
    ]

    # Chức năng: Khởi tạo tác nhân cào và sàng lọc thực đơn Việt an toàn đường huyết
    def __init__(self) -> None:
        self.name = "Menu Crawler & Clinical Diet Filter Agent"
        self._crawled_pool: List[Dict[str, Any]] = self._load_crawl_cache()

    # Chức năng: Đọc danh sách món ăn đã cào từ tệp bộ nhớ đệm JSON cục bộ
    def _load_crawl_cache(self) -> List[Dict[str, Any]]:
        if os.path.exists(self.CRAWL_CACHE_PATH):
            try:
                with open(self.CRAWL_CACHE_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    return data
            except Exception:
                pass
        return []

    # Chức năng: Lưu tối đa 40 món ăn vừa cào được vào tệp cache JSON
    def _save_crawl_cache(self) -> None:
        try:
            os.makedirs(os.path.dirname(self.CRAWL_CACHE_PATH), exist_ok=True)
            with open(self.CRAWL_CACHE_PATH, "w", encoding="utf-8") as f:
                json.dump(self._crawled_pool[:40], f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    # Chức năng: Cào món ăn Việt từ Wikipedia Tiếng Việt và lọc bỏ món không phù hợp tiểu đường
    def _crawl_wikipedia_dishes(self, seed: int = 1, max_keep: int = 6) -> Tuple[int, List[Dict[str, Any]]]:
        """Cào danh sách món Việt từ Wikipedia Tiếng Việt (Categories) và sàng lọc chỉ giữ món an toàn đường huyết."""
        discovered: List[Dict[str, Any]] = []
        raw_titles: List[str] = []
        search_topics = [
            "món canh Việt Nam",
            "món cá hấp kho Việt Nam",
            "gỏi nộm Việt Nam",
            "bún phở miến Việt Nam",
            "món ăn chay đậu phụ Việt Nam",
        ]
        topic_pick = search_topics[(seed - 1) % len(search_topics)]
        try:
            import requests as _req
            headers = {"User-Agent": "DiabetesCareAssistant/2.0 (MenuCrawlerAgent)"}
            resp_cat = _req.get(
                "https://vi.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "list": "categorymembers",
                    "cmtitle": "Thể loại:Món ăn Việt Nam",
                    "cmtype": "page",
                    "cmlimit": 40,
                    "format": "json",
                },
                headers=headers,
                timeout=2.5,
            )
            if resp_cat.status_code == 200:
                raw_titles.extend(
                    m.get("title", "") for m in resp_cat.json().get("query", {}).get("categorymembers", []) if m.get("title")
                )
            resp_sr = _req.get(
                "https://vi.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "list": "search",
                    "srsearch": topic_pick,
                    "srlimit": 20,
                    "utf8": 1,
                    "format": "json",
                },
                headers=headers,
                timeout=2.5,
            )
            if resp_sr.status_code == 200:
                raw_titles.extend(
                    m.get("title", "") for m in resp_sr.json().get("query", {}).get("search", []) if m.get("title")
                )
            raw_titles = list(dict.fromkeys(raw_titles))
        except Exception:
            pass

        if not raw_titles:
            return 0, self._crawled_pool[:max_keep]

        import random as _rnd
        rng = _rnd.Random(seed + 17)
        rng.shuffle(raw_titles)

        banned_words = [
            "ẩm thực", "lịch sử", "rượu", "bia", "chè", "bánh kẹo", "mứt", "kem",
            "xôi", "cháo trắng", "trà sữa", "nước mắm", "tương", "gia vị", "lễ hội",
            "việt nam", "danh sách", "bữa ăn", "thực phẩm", "văn hóa", "miền ", "người ", "tỉnh ",
            "chuột", "chó", "mèo", "rắn", "tiết canh", "đuông", "dế", "nhộng", "côn trùng",
            "dồi", "lòng", "óc ", "mắm tôm", "mắm ruốc", "chỉ vàng", "thòi lòi", "bánh xèo", "chiên giòn",
        ]
        cooked_dish_cues = [
            "canh ", "lẩu ", "gỏi ", "nộm ", "bún ", "phở ", "miến ", "cháo ", "súp ",
            "hấp", "luộc", "nướng", "xào", "nhồi", "cuốn", "trộn", "nấu", "om", "chả ",
        ]
        already_titles = {x.get("title", "").lower() for x in self._crawled_pool}
        scanned = 0

        for title in raw_titles:
            if len(discovered) >= max_keep:
                break
            low = title.lower()
            if len(title) > 36 or "(" in title or len(title.split()) < 2 or len(title.split()) > 6 or any(bw in low for bw in banned_words):
                continue
            if not any(dc in (low + " ") for dc in cooked_dish_cues):
                continue
            scanned += 1
            if low in already_titles:
                continue

            # Chấm điểm qua NutritionLookupAgent (Offline/Fast check hoặc Web)
            est = nutrition_lookup_agent._estimate_by_ingredients(title)
            gi = int(est.get("gi", 60))
            carb = int(est.get("carb_g", 40))
            if gi > 60 or carb > 48:
                continue

            is_bfast = any(k in low for k in ["phở", "bún", "miến", "hủ tiếu", "bánh mì", "cháo", "gỏi cuốn"])
            salt = "high" if any(k in low for k in ["kho", "mắm", "muối", "nướng mặn"]) else "low"
            if any(k in low for k in ["cá", "lươn", "chạch"]):
                prot = "fish"
            elif any(k in low for k in ["tôm", "cua", "mực", "hến", "nghêu", "ốc"]):
                prot = "seafood"
            elif any(k in low for k in ["bò", "trâu"]):
                prot = "beef"
            elif any(k in low for k in ["gà", "vịt", "ngan"]):
                prot = "poultry"
            elif any(k in low for k in ["đậu", "nấm", "rau", "canh chua", "bí", "bầu", "khổ qua", "gỏi", "nộm"]):
                prot = "veg"
            else:
                prot = "pork"

            entry = {
                "title": f"{title} (nấu nhạt, ít đường)",
                "gi": gi,
                "salt": salt,
                "protein": prot,
                "region": "all",
                "quick": False,
                "noodle": is_bfast and any(k in low for k in ["phở", "bún", "miến", "hủ tiếu"]),
                "meal_slot": "breakfast" if is_bfast else "main",
                "crawled": True,
            }
            discovered.append(entry)
            self._crawled_pool.insert(0, entry)
            already_titles.add(low)

        if discovered:
            self._save_crawl_cache()
        return scanned, (discovered if discovered else self._crawled_pool[:max_keep])

    # Chức năng: Sinh thực đơn 7 ngày cá nhân hóa theo đường huyết, huyết áp, eGFR và kiêng khem
    def generate_weekly_menu(
        self,
        patient_dict: Dict[str, Any],
        style: str = "all",
        exclude: Optional[List[str]] = None,
        diet_tier: Optional[str] = None,
        walk_mins: int = 30,
        seed: int = 1,
        force_crawl: bool = True,
    ) -> Dict[str, Any]:
        """Sinh thực đơn 7 ngày linh hoạt sau khi Agent cào & lọc y khoa theo eGFR, huyết áp, đường huyết & khẩu vị."""
        import random as _rnd

        rng = _rnd.Random(seed * 97 + 13)
        excl_set = set(exclude or [])
        glucose = float(patient_dict.get("Glucose") if patient_dict.get("Glucose") is not None else 145.0)
        egfr = float(patient_dict.get("egfr") if patient_dict.get("egfr") is not None else 75.0)
        bp = float(patient_dict.get("BloodPressure") if patient_dict.get("BloodPressure") is not None else 126.0)
        has_htn = bool(patient_dict.get("Hypertension", 0)) or bp >= 140.0
        renal_caution = egfr < 60.0

        if not diet_tier:
            diet_tier = "strict" if glucose >= 165 else "balanced"

        rice_portion = "1/2 bát cơm gạo lứt" if diet_tier == "strict" else ("1 bát cơm gạo lứt" if diet_tier == "gain" else "2/3 bát cơm gạo lứt")

        crawled_scanned = 0
        crawled_items: List[Dict[str, Any]] = []
        if force_crawl:
            crawled_scanned, crawled_items = self._crawl_wikipedia_dishes(seed=seed, max_keep=6)
        elif self._crawled_pool:
            crawled_items = self._crawled_pool[:4]

        # Ghép món cào được + món từ kho chuẩn
        bfast_candidates = [dict(x) for x in self.BREAKFAST_POOL]
        main_candidates = [dict(x) for x in self.MAIN_POOL]
        veg_candidates = [dict(x) for x in self.VEG_POOL]

        for ci in crawled_items:
            if ci.get("meal_slot") == "breakfast":
                bfast_candidates.append(dict(ci))
            else:
                main_candidates.append(dict(ci))

        filtered_out = 0
        filter_reasons: List[str] = []

        if has_htn:
            filter_reasons.append(f"Lọc món kho mặn/nhiều muối (Huyết áp {bp:.0f} mmHg)")
        if renal_caution:
            filter_reasons.append(f"Ưu tiên cá nạc/đậu phụ, hạn chế thịt đỏ nặng đạm (eGFR {egfr:.0f})")
        if diet_tier == "strict":
            filter_reasons.append("Siết tinh bột GI thấp (1/2 bát cơm lứt/bữa)")
        if excl_set:
            label_map = {"seafood": "Hải sản", "beef": "Thịt bò", "noodle": "Món nước/bún phở"}
            filter_reasons.append("Kiêng: " + ", ".join(label_map.get(e, e) for e in excl_set))

        # Chức năng: Lọc danh sách ứng viên món ăn theo kiêng khem, huyết áp, GI và phong cách
        def _filter_pool(pool: List[Dict[str, Any]], is_veg: bool = False) -> List[Dict[str, Any]]:
            nonlocal filtered_out
            kept: List[Dict[str, Any]] = []
            for item in pool:
                if has_htn and item.get("salt") == "high":
                    filtered_out += 1
                    continue
                if "seafood" in excl_set and item.get("protein") == "seafood":
                    filtered_out += 1
                    continue
                if "beef" in excl_set and item.get("protein") == "beef":
                    filtered_out += 1
                    continue
                if "noodle" in excl_set and item.get("noodle"):
                    filtered_out += 1
                    continue
                if style == "light_veg" and not is_veg and item.get("protein") not in ("veg", "fish"):
                    filtered_out += 1
                    continue
                if style == "quick" and not is_veg and not item.get("quick", True):
                    continue
                if not is_veg and diet_tier == "strict" and item.get("gi", 20) > 58:
                    filtered_out += 1
                    continue
                if renal_caution and not is_veg and item.get("protein") == "beef":
                    filtered_out += 1
                    continue
                kept.append(item)

            if style in ("north", "south"):
                preferred = [x for x in kept if x.get("region") in (style, "all")]
                if len(preferred) >= 5:
                    kept = preferred
            return kept if kept else pool[:5]

        b_pool = _filter_pool(bfast_candidates)
        m_pool = _filter_pool(main_candidates)
        v_pool = _filter_pool(veg_candidates, is_veg=True)

        rng.shuffle(b_pool)
        rng.shuffle(m_pool)
        rng.shuffle(v_pool)

        # Đưa món cào được lên ưu tiên trộn xen kẽ để người dùng thấy rõ món mới!
        crawled_mains = [x for x in m_pool if x.get("crawled")]
        normal_mains = [x for x in m_pool if not x.get("crawled")]
        ordered_mains = []
        for idx in range(max(len(crawled_mains), len(normal_mains))):
            if idx < len(crawled_mains):
                ordered_mains.append(crawled_mains[idx])
            if idx < len(normal_mains):
                ordered_mains.append(normal_mains[idx])
        m_pool = ordered_mains or m_pool

        days = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"]
        act_notes = [
            f"🚶 Đi bộ {walk_mins}p sau tối • 🩸 Đo đói sáng",
            f"🚶 Đi bộ {walk_mins}p + giãn cơ nhẹ",
            f"🚶 Đi bộ {walk_mins}p • 🩸 Đo sau ăn trưa 2h",
            f"🚶 Đi bộ nhanh {walk_mins}p sau ăn tối",
            f"🚶 Đi bộ {walk_mins}p • 💧 Đủ 2L nước",
            f"🚶 Đi bộ {walk_mins}p • 🩸 Đo đường trước ngủ",
            f"🚶 Đi bộ {walk_mins}p • Cân kiểm tra tuần",
        ]

        menu_rows: List[Dict[str, str]] = []
        crawled_used_titles: List[str] = []
        for i, day_name in enumerate(days):
            b_item = b_pool[i % len(b_pool)]
            l_main = m_pool[(i * 2) % len(m_pool)]
            d_main = m_pool[(i * 2 + 1) % len(m_pool)]
            l_veg = v_pool[(i * 2) % len(v_pool)]
            d_veg = v_pool[(i * 2 + 1) % len(v_pool)]

            if l_main.get("crawled"):
                crawled_used_titles.append(l_main["title"])
            if d_main.get("crawled"):
                crawled_used_titles.append(d_main["title"])

            menu_rows.append({
                "day": day_name,
                "breakfast": b_item["title"],
                "lunch": f"{rice_portion} + {l_main['title']} + {l_veg['title']}",
                "dinner": f"{d_main['title']} + {d_veg['title']}",
                "activity": act_notes[i],
            })

        style_labels = {
            "all": "Đa dạng 3 miền",
            "north": "Phong cách Miền Bắc",
            "south": "Phong cách Miền Nam",
            "light_veg": "Thanh đạm (Cá & Đậu/Rau)",
            "quick": "Nấu nhanh 15 phút",
        }
        return {
            "menu_rows": menu_rows,
            "report": {
                "style_label": style_labels.get(style, "Đa dạng"),
                "total_candidates": len(bfast_candidates) + len(main_candidates) + len(veg_candidates),
                "crawled_scanned": crawled_scanned,
                "crawled_used": list(dict.fromkeys(crawled_used_titles))[:4],
                "filtered_out_count": filtered_out,
                "filter_reasons": filter_reasons,
            },
        }


menu_crawler_agent = MenuCrawlerAgent()


# Chức năng: Xây dựng lộ trình What-If giảm cân/HbA1c theo tuần và định mức dinh dưỡng
def build_goal_roadmap_and_menu(
    patient_dict: Dict[str, Any],
    target_weight_kg: float,
    target_glucose: float,
    target_hba1c: Optional[float] = 6.5,
) -> Dict[str, Any]:
    """Kết hợp mục tiêu What-If (Cân nặng, Glucose, HbA1c) thành Lộ trình từng tuần, Định mức Calo/Carb & Thực đơn 7 ngày cá nhân hóa."""
    import math as _math
    cur_w = float(patient_dict.get("weight_kg") or 68.0)
    cur_h = float(patient_dict.get("height_cm") or 165.0)
    age = int(patient_dict.get("Age") or 48)
    cur_g = float(patient_dict.get("Glucose") if patient_dict.get("Glucose") is not None else 145.0)
    cur_a1c = float(patient_dict.get("HbA1c") or round((cur_g + 46.7) / 28.7, 1))
    tgt_w = float(target_weight_kg)
    tgt_g = float(target_glucose)
    tgt_a1c = float(target_hba1c if target_hba1c is not None else round((tgt_g + 46.7) / 28.7, 1))

    is_active = bool(patient_dict.get("PhysicalActivity", 1))
    bmr = 10.0 * cur_w + 6.25 * cur_h - 5.0 * age - 50.0
    tdee = bmr * (1.42 if is_active else 1.25)

    w_diff = round(cur_w - tgt_w, 1)
    g_diff = round(cur_g - tgt_g, 1)

    if w_diff > 0.5:
        weeks_w = _math.ceil(w_diff / 0.45)
        target_kcal = max(1250, int(round(tdee - 400, -1)))
        kcal_note = f"Thâm hụt ~400 kcal/ngày (giảm ~0.4–0.5 kg/tuần)"
    elif w_diff < -0.5:
        weeks_w = _math.ceil(abs(w_diff) / 0.35)
        target_kcal = min(2500, int(round(tdee + 280, -1)))
        kcal_note = f"Tăng nhẹ +280 kcal/ngày giàu đạm nạc & tinh bột chậm"
    else:
        weeks_w = 4
        target_kcal = max(1350, int(round(tdee, -1)))
        kcal_note = f"Giữ cân ổn định quanh mức {target_kcal} kcal/ngày"

    weeks_g = max(2, _math.ceil(max(0.0, g_diff) / 14.0))
    weeks_needed = max(3, min(24, max(weeks_w, weeks_g)))
    if (cur_a1c - tgt_a1c) >= 0.7:
        weeks_needed = max(8, weeks_needed)

    if w_diff >= 3.0 or g_diff >= 35 or tgt_g <= 115:
        tier = "strict"
        carb_rule = "Siết tinh bột GI thấp: 1/2 bát cơm gạo lứt/bữa (~35g Carb), 50% đĩa là rau xanh"
        walk_mins = 40
        rice_lunch = "1/2 bát cơm gạo lứt"
        snack = "1 hộp sữa chua không đường"
    elif w_diff < -0.5:
        tier = "gain"
        carb_rule = "Đủ năng lượng sạch: 2/3–1 bát cơm gạo lứt/bữa + tăng cá/trứng/đậu (~50g Carb)"
        walk_mins = 25
        rice_lunch = "1 bát cơm gạo lứt"
        snack = "1 nắm hạt óc chó/hạnh nhân + sữa đậu nành không đường"
    else:
        tier = "balanced"
        carb_rule = "Cân bằng Low-GI: 2/3 bát cơm gạo lứt hoặc khoai/miến/bữa (~45g Carb)"
        walk_mins = 30
        rice_lunch = "2/3 bát cơm gạo lứt"
        snack = "1 quả ổi nhỏ hoặc 1 hộp sữa chua không đường"

    # Tạo 4 cột mốc lộ trình từ Tuần 1 đến Tuần đích
    step_weeks = sorted(list({1, max(2, weeks_needed // 3), max(3, (2 * weeks_needed) // 3), weeks_needed}))
    focus_pool = [
        f"Cắt đồ ngọt/nước ngọt, áp dụng thứ tự ăn Rau → Đạm → {rice_lunch}",
        f"Duy trì đi bộ {walk_mins} phút sau bữa tối & đo đường lúc đói đều đặn",
        f"Ổn định khẩu phần {target_kcal} kcal/ngày, chuẩn hóa giờ uống thuốc",
        f"Đánh giá lại đường huyết đói (~{tgt_g:.0f} mg/dL) và xét nghiệm HbA1c kiểm chứng",
    ]
    milestones: List[Dict[str, Any]] = []
    for idx, wk in enumerate(step_weeks):
        ratio = wk / float(weeks_needed)
        exp_w = round(cur_w + (tgt_w - cur_w) * ratio, 1)
        exp_g = round(cur_g + (tgt_g - cur_g) * ratio, 0)
        milestones.append({
            "week_label": f"Tuần {wk}" if wk < weeks_needed else f"Tuần {wk} (Đạt mục tiêu)",
            "expected_weight": exp_w,
            "expected_glucose": int(exp_g),
            "focus": focus_pool[min(idx, len(focus_pool) - 1)],
        })

    tailored_plan = menu_crawler_agent.generate_weekly_menu(
        patient_dict,
        style="all",
        exclude=[],
        diet_tier=tier,
        walk_mins=walk_mins,
        seed=1,
        force_crawl=False,
    )

    return {
        "weeks_needed": weeks_needed,
        "target_kcal": target_kcal,
        "kcal_note": kcal_note,
        "carb_rule": carb_rule,
        "walk_mins_day": walk_mins,
        "diet_tier": tier,
        "milestones": milestones,
        "tailored_menu": tailored_plan["menu_rows"],
        "menu_report": tailored_plan["report"],
    }


# Chức năng: Gộp nhiều món ăn trong một bữa để tính tổng Calo, Carb, tải lượng đường GL và lời khuyên
def analyze_meal_plate(items: List[Dict[str, Any]], glucose: float = 145.0) -> Dict[str, Any]:
    """Gộp nhiều món ăn trong 1 bữa theo khẩu phần để tính Tổng Calo, Tổng Carb, Glycemic Load (GL) và lời khuyên điều chỉnh."""
    resolved: List[Dict[str, Any]] = []
    total_kcal = 0.0
    total_carb = 0.0
    total_gl = 0.0

    for item in items:
        raw_name = str(item.get("name") or "").strip()
        if not raw_name:
            continue
        portion = max(0.25, min(3.0, float(item.get("portion", 1.0) or 1.0)))
        info = nutrition_lookup_agent.lookup(raw_name)
        item_kcal = round(float(info.get("kcal", 0)) * portion)
        item_carb = round(float(info.get("carb_g", 0)) * portion, 1)
        item_gi = int(info.get("gi", 50))
        item_gl = round((item_gi * item_carb) / 100.0, 1)

        total_kcal += item_kcal
        total_carb += item_carb
        total_gl += item_gl
        resolved.append({
            "name": info.get("name", raw_name),
            "portion": portion,
            "kcal": int(item_kcal),
            "carb_g": round(item_carb, 1),
            "gi": item_gi,
            "gl": item_gl,
            "source": info.get("source", "Agent"),
        })

    total_kcal_i = int(round(total_kcal))
    total_carb_r = round(total_carb, 1)
    total_gl_r = round(total_gl, 1)
    walk_mins = max(10, min(75, round((total_kcal_i * 0.22 + total_carb_r * 0.55) / 5.2))) if resolved else 0

    carb_limit = 40.0 if glucose >= 180 else 48.0
    if not resolved:
        status = "⚪ Chưa có món nào trong mâm"
        advice = "Hãy thêm ít nhất 1 món ăn vào mâm cơm để phân tích tổng tải đường."
    elif total_carb_r <= carb_limit and total_gl_r <= 22.0:
        status = "🟢 Mâm cơm Cân bằng (Thân thiện đường huyết)"
        advice = f"Tổng tinh bột {total_carb_r}g nằm trong ngưỡng an toàn cho 1 bữa (≤ {carb_limit:.0f}g). Hãy ăn rau và đạm trước rồi mới ăn tinh bột."
    elif total_carb_r <= 65.0 and total_gl_r <= 34.0:
        heaviest = max(resolved, key=lambda x: x["gl"])
        status = "🟡 Tinh bột hơi nhiều (Cần điều chỉnh nhẹ)"
        advice = (
            f"Tổng {total_carb_r}g Carb (GL ≈ {total_gl_r}). Gợi ý giảm 1/3 khẩu phần món '{heaviest['name']}' "
            f"(đang chiếm {heaviest['carb_g']}g Carb) và đi bộ ~{walk_mins} phút sau bữa 30 phút."
        )
    else:
        heaviest = max(resolved, key=lambda x: x["gl"])
        status = "🔴 Cảnh báo Vượt ngưỡng Đường huyết bữa ăn!"
        advice = (
            f"Bữa này nạp tới {total_carb_r}g Carb (GL ≈ {total_gl_r}), rất dễ làm đường huyết sau ăn tăng vọt! "
            f"Nên bỏ bớt đồ ngọt hoặc giảm 1/2 phần '{heaviest['name']}', tăng gấp đôi rau xanh."
        )

    return {
        "items": resolved,
        "total_kcal": total_kcal_i,
        "total_carb_g": total_carb_r,
        "total_gl": total_gl_r,
        "carb_budget_g": carb_limit,
        "walk_mins": walk_mins,
        "status": status,
        "advice": advice,
    }


# Chức năng: Tự động rút trích danh sách nguyên liệu đi chợ từ thực đơn 7 ngày
def build_grocery_list_from_menu(menu_rows: List[Dict[str, str]]) -> Dict[str, List[str]]:
    """Tự động trích xuất Danh sách Đi chợ chia theo 3 nhóm từ Thực đơn 7 ngày hiện tại."""
    blob = " ".join(
        f"{r.get('breakfast', '')} {r.get('lunch', '')} {r.get('dinner', '')}"
        for r in (menu_rows or [])
    ).lower()

    rules = {
        "protein": [
            ("ức gà", "Ức gà tươi (bỏ da)"),
            ("gà ta", "Thịt gà ta (lọc bỏ da)"),
            ("gà xé", "Thịt ức gà nạc"),
            ("cá hồi", "Cá hồi phi lê"),
            ("cá thu", "Cá thu tươi"),
            ("cá lóc", "Cá lóc / cá quả tươi"),
            ("cá diêu hồng", "Cá diêu hồng tươi"),
            ("cá basa", "Cá basa phi lê"),
            ("cá chép", "Cá chép / cá trắm tươi"),
            ("chả cá", "Chả cá nạc (ít tinh bột)"),
            ("lẩu cá", "Cá tươi nấu lẩu & rau nhúng"),
            ("canh chua cá", "Cá tươi nấu canh chua"),
            ("tôm", "Tôm tươi bóc vỏ"),
            ("mực", "Mực tươi"),
            ("thịt bò", "Thịt bò nạc"),
            ("thịt lợn", "Thịt lợn thăn / nạc vai"),
            ("thịt nạc", "Thịt nạc thăn / nạc vai"),
            ("trứng", "Trứng gà (1 vỉ 10 quả)"),
            ("đậu hũ", "Đậu hũ non / đậu phụ trắng"),
            ("đậu phụ", "Đậu phụ trắng"),
            ("cua", "Cua đồng nấu canh"),
        ],
        "veggies": [
            ("bông cải", "Bông cải xanh (súp lơ)"),
            ("súp lơ", "Súp lơ xanh / trắng"),
            ("bí xanh", "Bí xanh"),
            ("rau muống", "Rau muống"),
            ("đậu bắp", "Đậu bắp tươi"),
            ("cải chíp", "Rau cải chíp / cải xanh"),
            ("cải bó xôi", "Rau cải bó xôi (bina)"),
            ("cải thìa", "Rau cải thìa"),
            ("rau dền", "Rau dền đỏ"),
            ("khổ qua", "Khổ qua (mướp đắng)"),
            ("mướp đắng", "Mướp đắng"),
            ("dưa leo", "Dưa leo (dưa chuột)"),
            ("bắp cải", "Bắp cải & rau thơm"),
            ("rau ngót", "Rau ngót"),
            ("cà tím", "Cà tím"),
            ("bầu", "Quả bầu tươi"),
            ("thiên lý", "Hoa thiên lý"),
            ("rau lang", "Rau khoai lang"),
            ("mồng tơi", "Rau mồng tơi"),
            ("nấm", "Nấm hương / nấm rơm tươi"),
            ("đậu cô ve", "Đậu cô ve"),
            ("su hào", "Su hào / cà rốt"),
            ("salad", "Xà lách / rau trộn salad"),
            ("ổi", "Ổi tươi ít ngọt"),
            ("bưởi", "Bưởi da xanh / bưởi Diễn"),
            ("thanh long", "Thanh long ít ngọt"),
        ],
        "carbs_dairy": [
            ("gạo lứt", "Gạo lứt dẻo (túi 1–2 kg)"),
            ("bún gạo lứt", "Bún gạo lứt khô"),
            ("yến mạch", "Yến mạch cán dẹt nguyên chất"),
            ("khoai lang", "Khoai lang ruột vàng/tím"),
            ("bánh mì đen", "Bánh mì đen / nguyên cám"),
            ("sữa chua không đường", "Sữa chua không đường (1–2 lốc)"),
            ("sữa hạt", "Sữa hạt không đường"),
            ("sữa đậu nành", "Sữa đậu nành không đường"),
            ("phở", "Bánh phở tươi (ăn nửa phần)"),
            ("bún", "Bún tươi + rau sống ăn kèm"),
            ("miến", "Miến dong nguyên chất"),
            ("hủ tiếu", "Sợi hủ tiếu (ăn ít sợi)"),
        ],
    }

    grouped: Dict[str, List[str]] = {"protein": [], "veggies": [], "carbs_dairy": []}
    for cat, pairs in rules.items():
        seen = set()
        for kw, label in pairs:
            if kw in blob and label not in seen:
                seen.add(label)
                grouped[cat].append(label)

    if not any(grouped.values()):
        grouped["protein"] = ["Ức gà / Cá nạc", "Trứng gà", "Đậu phụ"]
        grouped["veggies"] = ["Bông cải xanh", "Rau cải xanh", "Ổi / Bưởi"]
        grouped["carbs_dairy"] = ["Gạo lứt", "Yến mạch nguyên chất", "Sữa chua không đường"]
    return grouped


# Chức năng: Tạo tệp lịch iCalendar (.ics) nhắc lịch tái khám và xét nghiệm định kỳ
def build_checkup_ics(checkups: List[Dict[str, str]], profile_label: str = "Bản thân") -> str:
    """Tạo file lịch iCalendar (.ics) nhắc ngày tái khám & xét nghiệm định kỳ (báo trước 3 ngày)."""
    from datetime import datetime as _dt
    stamp = _dt.utcnow().strftime("%Y%m%dT%H%M%SZ")

    # Chức năng: Escape ký tự đặc biệt cho chuỗi sự kiện tái khám trong tệp .ics
    def _esc(val: str) -> str:
        return str(val or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//NexusAI Diabetes Care//Follow-up Checkups//VI",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{_esc('Lịch Tái khám - ' + profile_label)}",
    ]
    for idx, c in enumerate(checkups):
        next_date = str(c.get("next_date") or "").replace("-", "").strip()
        if len(next_date) != 8 or not next_date.isdigit():
            continue
        title = _esc(c.get("name") or "Tái khám định kỳ")
        desc = _esc(f"[{profile_label}] " + str(c.get("note") or "Kiểm tra định kỳ tiểu đường theo lịch hẹn."))
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:nexusai-checkup-{idx}-{next_date}@local",
            f"DTSTAMP:{stamp}",
            f"DTSTART:{next_date}T080000",
            "DURATION:PT1H",
            f"SUMMARY:{title}",
            f"DESCRIPTION:{desc}",
            "BEGIN:VALARM",
            "TRIGGER:-P3D",
            "ACTION:DISPLAY",
            f"DESCRIPTION:Sap den han tai kham sau 3 ngay: {title}",
            "END:VALARM",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


# Chức năng: Tự động nhận diện chỉ số sinh trắc học (Glucose, HbA1c, cân nặng, eGFR) từ tin nhắn chat
def extract_metrics_from_chat(text: str, only_self_report: bool = True) -> Dict[str, Any]:
    """
    Trích xuất tự động chỉ số sức khỏe khi người dùng nhắn tự nhiên trong khung chat.
    Hỗ trợ cả đơn vị đường huyết mg/dL và mmol/L (tự nhân 18.018).
    """
    import re as _re
    if not text:
        return {}
    low = text.lower().strip()
    if only_self_report:
        is_hypothetical = any(w in low for w in ["bệnh nhân", "benh nhan", "người bị", "nguoi bi", "có được uống", "co duoc uong"])
        has_self_cue = any(w in low for w in [
            "tôi", "toi", "mình", "minh", "của tôi", "cua toi",
            "hôm nay", "hom nay", "sáng nay", "sang nay", "mới đo", "moi do", "vừa đo", "vua do", "cân", "nặng",
        ])
        if is_hypothetical and not has_self_cue:
            return {}

    extracted: Dict[str, Any] = {}

    # Ưu tiên bắt đường huyết theo đơn vị mmol/L (phổ biến tại Việt Nam: 4.0 - 30.0 mmol/L)
    m_mmol = _re.search(r"(?:đường huyết|duong huyet|glucose|đo đường|do duong|mới đo|vừa đo|là|la)?\s*(\d{1,2}(?:[.,]\d+)?)\s*mmol(?:/l)?", low)
    if m_mmol:
        try:
            mmol_val = float(m_mmol.group(1).replace(",", "."))
            if 1.5 <= mmol_val <= 35.0:
                extracted["Glucose"] = round(mmol_val * 18.018, 1)
                extracted["Glucose_mmol"] = round(mmol_val, 1)
        except ValueError:
            pass

    patterns = [
        ("Glucose", r"(?:đường huyết|duong huyet|glucose|đo đường|do duong)\s*(?:là|la|lúc đói|luc doi|đo được|còn|=|:)?\s*(\d{2,3}(?:[.,]\d+)?)", 30.0, 500.0),
        ("HbA1c", r"(?:hba1c|a1c)\s*(?:là|la|của tôi|=|:)?\s*(\d{1,2}(?:[.,]\d+)?)", 3.5, 18.0),
        ("weight_kg", r"(?:cân nặng|can nang|cân|nặng|nang)\s*(?:là|la|=|:)?\s*(\d{2,3}(?:[.,]\d+)?)\s*(?:kg)?", 30.0, 180.0),
        ("height_cm", r"(?:chiều cao|chieu cao|cao)\s*(?:là|la|=|:)?\s*(\d{3}(?:[.,]\d+)?)\s*(?:cm)?", 120.0, 215.0),
        ("Age", r"(?:tuổi|tuoi)\s*(?:là|la|=|:)?\s*(\d{2})", 18.0, 95.0),
        ("egfr", r"(?:egfr|lọc cầu thận|loc cau than)\s*(?:là|la|=|:)?\s*(\d{2,3}(?:[.,]\d+)?)", 5.0, 130.0),
    ]
    for field, pat, vmin, vmax in patterns:
        if field in extracted:
            continue
        m = _re.search(pat, low)
        if m:
            try:
                val = float(m.group(1).replace(",", "."))
                if vmin <= val <= vmax:
                    extracted[field] = int(round(val)) if field == "Age" else round(val, 1)
            except ValueError:
                pass

    # Nhận diện cân nặng dạng '74kg' đứng độc lập
    if "weight_kg" not in extracted:
        mw = _re.search(r"\b(\d{2,3}(?:[.,]\d+)?)\s*kg\b", low)
        if mw:
            val = float(mw.group(1).replace(",", "."))
            if 30.0 <= val <= 180.0:
                extracted["weight_kg"] = round(val, 1)

    med_hits = [
        ("Metformin", ["metformin", "glucophage"]),
        ("Empagliflozin (SGLT2i)", ["empagliflozin", "jardiance", "dapagliflozin", "sglt2"]),
        ("Gliclazide (Sulfonylurea)", ["gliclazide", "diamicron", "glimepiride"]),
        ("Insulin", ["insulin", "lantus", "novorapid"]),
    ]
    if any(w in low for w in ["đang uống", "dang uong", "đang dùng", "dang dung", "tiêm", "tiem", "mới đổi sang"]):
        for med_label, kws in med_hits:
            if any(kw in low for kw in kws):
                extracted["medication"] = med_label
                break

    return extracted


# ==============================================================================
# MASTER COORDINATOR AGENT: CLINICAL DOCTOR CONSULTATION GENERATOR
# ==============================================================================
class DiabetesMultiAgentCoordinator:
    # Chức năng: Khởi tạo điều phối viên trung tâm cùng 4 tác nhân chuyên trách và Safe Deep RL Agent
    def __init__(self):
        self.rule_engine = DiabetesRuleEngine()
        self.rl_agent = DiabetesRLAgent()
        self.triage_agent = TriageSafetyAgent(self.rule_engine)
        self.diagnostic_agent = DiagnosticAgent()
        self.knowledge_agent = ClinicalKnowledgeAgent()
        self.nutrition_agent = LifestyleNutritionAgent()

    # Chức năng: Chuyển phản hồi người dùng tới Deep RL Agent để cập nhật Online TD Learning
    def submit_feedback(self, score: float) -> Any:
        """Nhận phản hồi thực tế (0.0 -> 1.0) để cập nhật Online Deep RL Policy."""
        reward = (float(score) - 0.5) * 20.0
        return self.rl_agent.record_online_feedback(reward)

    # Chức năng: Điều phối hội chẩn đa tác nhân End-to-End và tổng hợp câu trả lời y khoa theo ngữ cảnh
    def consult(self, patient_data: Dict[str, Any], user_query: str) -> Dict[str, Any]:
        """
        Xử lý hội thoại thực tế của Bác sĩ Lâm sàng (Conversational Doctor Interaction)
        được điều phối trực tiếp bởi Safe Dueling Double DQN (PyTorch) + Action Masking.
        """
        glucose = float(patient_data.get('Glucose', 120.0))
        hba1c = float(patient_data.get('HbA1c') or patient_data.get('HbA1c_level') or 0.0)
        raw_symptoms = patient_data.get('symptoms', [])
        symptoms = list(raw_symptoms) if isinstance(raw_symptoms, (list, tuple)) else ([str(raw_symptoms)] if raw_symptoms else [])
        if patient_data.get('Ketone_Symptom') or patient_data.get('has_ketone_symptoms'):
            if not any("ketone" in str(s).lower() or "ceton" in str(s).lower() for s in symptoms):
                symptoms.append("ketone buồn nôn thở nhanh")
        medication = patient_data.get('medication', '')
        raw_egfr = patient_data.get('egfr') if patient_data.get('egfr') is not None else patient_data.get('eGFR')
        has_egfr = raw_egfr is not None
        egfr = float(raw_egfr if has_egfr else 75.0)
        raw_bp = patient_data.get('BloodPressure') if patient_data.get('BloodPressure') is not None else patient_data.get('blood_pressure')
        has_bp = raw_bp is not None
        has_bmi = bool(patient_data.get('BMI') is not None or (patient_data.get('weight_kg') is not None and patient_data.get('height_cm') is not None))
        height = float(patient_data.get('height_cm') or 165.0)
        if 'weight_kg' in patient_data and patient_data.get('weight_kg'):
            weight = float(patient_data['weight_kg'])
            bmi_est = float(patient_data.get('BMI') or (weight / ((height / 100.0) ** 2)))
        elif patient_data.get('BMI'):
            bmi_est = float(patient_data['BMI'])
            weight = round(bmi_est * ((height / 100.0) ** 2), 1)
        else:
            weight = 68.0
            bmi_est = weight / ((height / 100.0) ** 2)
        age = int(patient_data.get('Age') or 48)
        cv_risk = float(
            1.0 if (
                float(patient_data.get('HeartDisease', 0) or 0) >= 1
                or float(patient_data.get('Hypertension', 0) or 0) >= 1
                or float(raw_bp or 80) >= 140
            ) else 0.0
        )

        # 1. Chạy Triage an toàn & MoE Transformer Encoder làm đầu vào trạng thái liên tục cho Safe Deep RL
        triage_out = self.triage_agent.run(glucose=glucose, symptoms=symptoms, medication=medication, egfr=egfr)
        diag_out = self.diagnostic_agent.run(patient_data, query_text=user_query)

        is_emergency = triage_out["is_emergency"]
        vital_eval = triage_out["vital_evaluation"]

        # 2. Xác định ngữ cảnh & mức thiếu xét nghiệm -> Safe Dueling Double DQN chọn hành động điều phối
        q_low = user_query.lower()
        if any(w in q_low for w in ['thuốc', 'metformin', 'egfr', 'insulin', 'suy thận', 'acarbose', 'glimepiride', 'sglt2', 'gliclazide']):
            domain = 'medication'
        elif any(w in q_low for w in ['biến chứng', 'mắt', 'tim', 'tê', 'bàn chân']):
            domain = 'complication'
        elif any(w in q_low for w in ['ăn', 'thực đơn', 'món', 'uống', 'thịt', 'cơm', 'gạo', 'hoa quả', 'sữa', 'tập', 'thể dục']):
            domain = 'nutrition'
        else:
            domain = 'general'

        missing_count = (1 if hba1c <= 0 else 0) + (0 if has_egfr else 1) + (0 if has_bp else 1)
        missing_labs_ratio = round(missing_count / 3.0, 2)

        rl_expl = self.rl_agent.select_orchestrator_action(
            is_emergency=is_emergency,
            moe_prob=float(diag_out.get("probability", 0.5)),
            complication_score=float(diag_out.get("complication_risk_score", 25.0)),
            router_gates=diag_out.get("router_gates"),
            glucose=glucose,
            hba1c=hba1c,
            bmi=bmi_est,
            egfr=egfr,
            has_medication=bool(medication),
            missing_labs_ratio=missing_labs_ratio,
            domain=domain,
        )
        rl_action_name = rl_expl["chosen_action_name"]

        # Chạy Clinical Treatment Safe Dueling DDQN đề xuất phác đồ cá nhân hóa (chỉ gợi ý nếu đủ bối cảnh hoặc khẩn cấp)
        treatment_rl = self.rl_agent.recommend_treatment_policy(
            glucose=glucose,
            hba1c=hba1c,
            bmi=bmi_est,
            egfr=egfr,
            age=age,
            cv_risk=cv_risk,
        )

        # 3. Điều phối có điều kiện (RL Policy quyết định kích hoạt Tác tử nào thay vì chạy cứng tất cả)
        is_comprehensive_eval = any(
            w in q_low for w in ['đánh giá', 'toàn diện', 'chỉ số của tôi', 'bệnh án', 'khám tổng thể']
        )
        run_kg = rl_action_name in ("QUERY_NEO4J_GRAPHRAG", "ORCHESTRATE_HYBRID_RESPONSE")
        run_nutri = (
            has_bmi
            and (
                is_comprehensive_eval
                or rl_action_name in ("GENERATE_LIFESTYLE_PLAN", "ORCHESTRATE_HYBRID_RESPONSE", "CALL_MOE_TRANSFORMER_DIAGNOSIS", "ASK_MISSING_BIOMARKERS")
            )
            and not is_emergency
        )

        named_drugs = (
            "metformin", "glucophage", "insulin", "sglt2", "empagliflozin", "dapagliflozin",
            "jardiance", "gliclazide", "glimepiride", "diamicron", "sulfonylurea",
            "acarbose", "glucobay", "pioglitazone", "rosiglitazone", "repaglinide",
            "sitagliptin", "semaglutide", "liraglutide", "ozempic",
        )
        has_named_drug = any(d in q_low for d in named_drugs)
        kg_query = (
            f"{user_query} {medication}"
            if (domain == "medication" and medication and not has_named_drug and any(w in q_low for w in ["đang uống", "đang dùng", "tôi", "mình", "thuốc này"]))
            else user_query
        )
        if run_kg and not is_emergency:
            kg_out = self.knowledge_agent.run(kg_query)
        else:
            kg_out = {
                "agent_name": self.knowledge_agent.name,
                "skipped_by_rl": True,
                "reason": f"Safe Deep RL chọn chiến lược {rl_action_name} để tối ưu độ trễ.",
                "matched_knowledge_entities": [],
                "graph_rag_context": "",
            }

        if run_nutri:
            nutrition_out = self.nutrition_agent.run(weight_kg=weight, height_cm=height, age=age)
        else:
            nutrition_out = {
                "agent_name": self.nutrition_agent.name,
                "skipped_by_rl": True,
                "bmi": round(bmi_est, 2),
                "bmi_category": "N/A",
                "target_daily_calories": 1600.0,
            }

        # -------------------------------------------------------------
        # TÌNH HUỐNG 1: CẤP CỨU KHẨN CẤP (Đường huyết < 70 hoặc DKA/HHS)
        # -------------------------------------------------------------
        if is_emergency:
            doctor_response = (
                f"🚨 **CẢNH BÁO KHẨN CẤP: {vital_eval['title']}**\n\n"
                f"Đường huyết của bạn hiện đang ở mức nguy hiểm: **{glucose:.1f} mg/dL**!\n\n"
                f"👉 **HƯỚNG DẪN XỬ TRÍ NGAY THEO QUY TẮC 15 (ADA 2024):**\n"
                f"{vital_eval['action_protocol']}\n\n"
                f"> ⚠️ **Lưu ý:** Hãy nhờ người thân túc trực bên cạnh. Nếu vẫn thấy run rẩy, vã mồ hôi hoặc lơ mơ sau 15 phút, hãy gọi ngay cấp cứu **115**!"
            )
            return {
                "is_emergency": True,
                "doctor_response": doctor_response,
                "triage_out": triage_out,
                "diag_out": diag_out,
                "kg_out": kg_out,
                "nutrition_out": nutrition_out,
                "rl_expl": rl_expl,
                "treatment_rl": treatment_rl,
            }

        # -------------------------------------------------------------
        # TÌNH HUỐNG 2: TƯ VẤN LÂM SÀNG TỰ NHIÊN, TRÚNG TRỌNG TÂM CÂU HỎI
        # -------------------------------------------------------------
        import re
        import unicodedata
        q = user_query.strip().lower()
        q_no_acc = "".join([c for c in unicodedata.normalize('NFKD', q) if not unicodedata.combining(c)]).replace('đ', 'd').replace('Đ', 'D')
        # Chuẩn hóa một số lỗi gõ Telex phổ biến (vd: uoogns -> uong, thuooscs -> thuoc)
        q_clean_typo = re.sub(r"\bu+o+n*g+n*s+\b", "uong", q_no_acc)
        q_both = q + " " + q_no_acc + " " + q_clean_typo
        parts = []
        suppress_missing_prompt = False

        # Chức năng: Kiểm tra câu hỏi người dùng có chứa cụm từ khóa thuộc một nhóm chủ đề không
        def contains_term(text: str, terms: List[str]) -> bool:
            for t in terms:
                if ' ' in t:
                    if t in text:
                        return True
                else:
                    if re.search(r'\b' + re.escape(t) + r'\b', text, re.IGNORECASE):
                        return True
            return False

        has_self_ref = contains_term(q_both, ["tôi", "toi", "mình", "minh", "em", "chỉ số này", "chi so nay", "hồ sơ", "ho so"])
        has_third_party_cue = contains_term(q_both, [
            "thầy", "thay", "cô", "co", "bố", "bo", "mẹ", "me", "ông", "ong", "bà", "ba",
            "anh", "chị", "chi", "chú", "chu", "bác", "bac", "người thân", "nguoi than", "bạn ấy", "ban ay",
        ])
        has_inline_metrics = bool(
            re.search(r"\b\d{2,3}(?:[.,]\d+)?\s*(?:mg/dl|mmol/l|%)\b", q_both)
            or any(w in q_both for w in [
                "buồn nôn", "buon non", "nôn", "non", "lơ mơ", "lo mo", "ngất", "ngat",
                "sốt", "sot", "đau ngực", "dau nguc", "khó thở", "kho tho", "loét", "loet", "tụt đường", "tut duong",
            ])
        )
        is_unspecified_third_party = bool(has_third_party_cue and not has_self_ref and not has_inline_metrics)

        # --- CHỐT CHẶN ĐỐI TƯỢNG NGƯỜI THỨ 3 CHƯA CÓ HỒ SƠ (VÍ DỤ: "thầy quế cần uống thuốc gì", "thầy quế có cần đi viện ko") ---
        if is_unspecified_third_party and contains_term(q_both, [
            "đi viện", "di vien", "nhập viện", "nhap vien", "vào viện", "vao vien",
            "bệnh viện", "benh vien", "cấp cứu", "cap cuu", "đi khám", "di kham",
            "nguy hiểm không", "nguy hiem khong", "có sao không", "co sao khong",
        ]):
            suppress_missing_prompt = True
            parts.append(
                f"🏥 **CHƯA ĐỦ DỮ LIỆU ĐỂ KẾT LUẬN CÓ CẦN ĐI VIỆN CHO NGƯỜI ĐƯỢC HỎI:**\n\n"
                f"- Hệ thống hiện **chưa có chỉ số đường huyết, HbA1c, eGFR hay triệu chứng thực tế** của người bạn vừa nhắc tên *(bảng bên trái đang hiển thị hồ sơ mặc định trên màn hình, không phải của người đó)*.\n\n"
                f"🚨 **4 DẤU HIỆU BẮT BUỘC ĐI VIỆN / GỌI CẤP CỨU 115 NGAY (ADA 2024):**\n"
                f"1. **Hạ đường huyết nặng (`< 70 mg/dL` hoặc `< 54 mg/dL`):** Vã mồ hôi lạnh, run tay chân, lơ mơ, co giật hoặc không tỉnh táo để tự uống nước đường.\n"
                f"2. **Tăng đường huyết cấp (`≥ 250 mg/dL` kèm buồn nôn, nôn ói, đau bụng, thở nhanh sâu, hơi thở mùi trái cây):** Nghi *Nhiễm toan Ceton (DKA)*, hoặc đường huyết **≥ 600 mg/dL** (*Tăng áp lực thẩm thấu HHS*).\n"
                f"3. **Biến chứng / Nhiễm trùng cấp:** Đau thắt ngực, khó thở, yếu liệt nửa người, sốt cao mất nước hoặc vết loét bàn chân sưng tấy, chảy mủ lan rộng.\n"
                f"4. **Nếu không có triệu chứng trên** và đường huyết đo được ở vùng an toàn (`80–180 mg/dL`): có thể theo dõi tại nhà và đặt lịch khám chuyên khoa định kỳ.\n\n"
                f"👉 *Gợi ý:* Hãy nhập chỉ số của người cần hỏi vào bảng bên trái (hoặc nhắn kèm số đo/triệu chứng như: `\"Đường huyết 280 mg/dL, buồn nôn có cần đi viện không?\"`) để bác sĩ AI đánh giá chính xác ngay."
            )

        elif is_unspecified_third_party and contains_term(q_both, [
            "thuốc", "thuoc", "uống gì", "uong gi", "uong thuoc", "phác đồ", "phac do", "chữa", "chua", "điều trị", "dieu tri",
        ]):
            suppress_missing_prompt = True
            parts.append(
                f"💊 **CHƯA ĐỦ CHỈ SỐ ĐỂ CHỈ ĐỊNH THUỐC CỤ THỂ CHO NGƯỜI ĐƯỢC HỎI:**\n\n"
                f"- Hệ thống **không dùng chỉ số hồ sơ đang mở trên màn hình** để gợi ý thuốc cho người bạn vừa nhắc tên, vì chưa biết **Đường huyết, HbA1c, chức năng thận (eGFR) và bệnh nền tim mạch** của người đó.\n\n"
                f"📋 **NGUYÊN TẮC CHỌN THUỐC ĐÁI THÁO ĐƯỜNG CHUẨN ADA 2024 / BỘ Y TẾ:**\n"
                f"1. **Đái tháo đường Type 2 mới phát hiện (`eGFR ≥ 30 mL/phút`):** Thuốc nền tảng đầu tay thường là **Metformin** (uống trong/sau bữa ăn), kết hợp ăn GI thấp và vận động 150 phút/tuần.\n"
                f"2. **Có bệnh tim mạch, suy tim hoặc suy thận (`eGFR 30–60`):** Bác sĩ thường ưu tiên phối hợp thêm nhóm bảo vệ tim–thận **SGLT2i** (Empagliflozin / Dapagliflozin) hoặc **GLP-1 RA**.\n"
                f"3. **Suy thận nặng (`eGFR < 30 mL/phút`):** **Chống chỉ định tuyệt đối Metformin**, chuyển sang liệu pháp an toàn cho thận như **Insulin** hoặc nhóm ức chế **DPP-4** chỉnh liều.\n"
                f"4. **Đường huyết quá cao (`HbA1c ≥ 9–10%` hoặc `Glucose ≥ 250–300 mg/dL`):** Cần **Insulin** khởi trị sớm để hạ độc tính đường huyết.\n\n"
                f"👉 *Lưu ý an toàn:* Không tự ý mua thuốc uống theo đơn người khác. Hãy nhập **Đường huyết, HbA1c và eGFR** của người cần tư vấn (hoặc nhắn trực tiếp vào khung chat) để hệ thống **Safe Dueling DDQN** gợi ý phác đồ phù hợp!"
            )

        # --- ƯU TIÊN 1: THUỐC ĐẶC HIỆU (INSULIN, SGLT2i, SULFONYLUREA, METFORMIN & EGFR) ---
        elif contains_term(q_both, ["insulin", "tiêm insulin", "tiem insulin", "lantus", "novorapid"]):
            parts.append(
                f"💉 **HƯỚNG DẪN DÙNG INSULIN AN TOÀN:**\n\n"
                f"- **Vị trí tiêm & Luân phiên:** Nên tiêm vùng bụng (cách rốn ít nhất 5 cm), mặt ngoài đùi hoặc mặt sau cánh tay; **luân chuyển điểm tiêm mỗi ngày** để tránh loạn dưỡng mỡ dưới da.\n"
                f"- **Bảo quản:** Bút chưa mở để ngăn mát tủ lạnh (2–8°C, **tuyệt đối không để ngăn đá**); bút đang dùng có thể giữ ở nhiệt độ phòng mát (< 25–30°C) tối đa 4 tuần.\n"
                f"- **Phòng tụt đường huyết:** Không bỏ bữa sau khi tiêm insulin nhanh và luôn dự phòng 3 viên kẹo/đường 15g cạnh giường nếu thấy vã mồ hôi ban đêm."
            )
        elif contains_term(q_both, ["sglt2", "empagliflozin", "dapagliflozin", "jardiance", "forxiga"]):
            parts.append(
                f"🫀 **VỀ NHÓM THUỐC ỨC CHẾ SGLT2 (Empagliflozin / Dapagliflozin):**\n\n"
                f"- **Lợi ích nổi bật:** Ngoài hạ đường huyết qua đường nước tiểu, thuốc giúp **bảo vệ tim mạch và làm chậm suy thận** (theo ADA 2024).\n"
                f"- **Lưu ý khi dùng:** Uống **vào buổi sáng** cùng nhiều nước lọc, giữ vệ sinh vùng kín sạch sẽ (do thuốc thải đường qua nước tiểu dễ gây viêm tiết niệu/nấm).\n"
                f"- **Cảnh báo an toàn:** Tạm ngưng thuốc và hỏi bác sĩ ngay nếu bị ốm nặng, nôn ói, tiêu chảy nhiều hoặc chuẩn bị phẫu thuật để phòng nguy cơ nhiễm toan ceton."
            )
        elif contains_term(q_both, ["gliclazide", "diamicron", "sulfonylurea", "glimepiride"]):
            parts.append(
                f"💊 **VỀ NHÓM THUỐC SULFONYLUREA (Gliclazide / Glimepiride):**\n\n"
                f"- **Cách uống đúng:** Thường uống **trước bữa ăn sáng 15–30 phút** (hoặc ngay trước ăn với dạng phóng thích chậm MR).\n"
                f"- **Cảnh báo quan trọng:** Thuốc kích thích tụy tiết insulin mạnh nên **tuyệt đối không bỏ bữa** sau khi đã uống thuốc để tránh tụt đường huyết đột ngột (< 70 mg/dL)."
            )
        elif contains_term(q_both, ["metformin", "glucophage", "biguanide", "suy thận", "suy than", "egfr", "chống chỉ định", "chong chi dinh", "lactic"]):
            if not has_egfr:
                parts.append(
                    f"⚠️ **CHƯA CÓ CHỈ SỐ CHỨC NĂNG THẬN (eGFR) ĐỂ ĐÁNH GIÁ AN TOÀN METFORMIN:**\n\n"
                    f"- Bạn đang bỏ trống **eGFR thận**, nên hệ thống **không tự suy đoán chức năng thận bình thường**.\n"
                    f"- **Quy tắc an toàn ADA 2024 / Bộ Y tế:** Metformin là thuốc đầu tay, nhưng **chống chỉ định tuyệt đối khi eGFR < 30 mL/phút** và phải giảm liều tối đa 1.000 mg/ngày khi eGFR 30–44 mL/phút.\n"
                    f"- 👉 Hãy nhập chỉ số **eGFR** (hoặc dùng mục *Tính eGFR từ Creatinine* bên trái) để bác sĩ kiểm tra chính xác an toàn dùng thuốc cho bạn."
                )
            elif egfr < 30.0:
                parts.append(
                    f"⛔ **CẢNH BÁO AN TOÀN QUAN TRỌNG VỀ THUỐC:**\n"
                    f"Với chỉ số độ lọc cầu thận hiện tại của bạn là **eGFR = {egfr:.0f} mL/phút** (< 30 mL/phút):\n\n"
                    f"- **CHỐNG CHỈ ĐỊNH TUYỆT ĐỐI:** Bạn **tuyệt đối KHÔNG ĐƯỢC uống Metformin**!\n"
                    f"- **Lý do y khoa:** Thận suy nặng không thể đào thải thuốc, dẫn tới nguy cơ tích tụ thuốc gây **Nhiễm toan Acid Lactic (Lactic Acidosis)** — biến chứng ngộ độc cấp nguy hiểm với tỷ lệ tử vong trên 50%.\n"
                    f"- **Hướng xử trí:** Bác sĩ nội tiết sẽ chuyển bạn sang liệu pháp an toàn cho thận như **Insulin** tiêm hoặc các thuốc ức chế DPP-4 được hiệu chỉnh liều phù hợp."
                )
            elif egfr < 45.0:
                parts.append(
                    f"⚠️ **LƯU Ý HIỆU CHỈNH LIỀU METFORMIN:**\n"
                    f"Với mức lọc cầu thận **eGFR = {egfr:.0f} mL/phút** (Suy thận giai đoạn 3b: 30 - 44 mL/phút):\n\n"
                    f"- Theo khuyến nghị của Bộ Y tế & ADA 2024, liều Metformin tối đa cho phép là **1.000 mg/ngày** (giảm 50% liều thông thường).\n"
                    f"- Cần xét nghiệm lại chức năng thận định kỳ mỗi **3 tháng/lần** để giám sát diễn biến eGFR."
                )
            else:
                parts.append(
                    f"💊 **VỀ THUỐC METFORMIN (eGFR = {egfr:.0f} mL/phút - An toàn):**\n\n"
                    f"- Chức năng thận của bạn hiện ở mức an toàn. **Metformin** là thuốc nền tảng đầu tay (First-line) chuẩn mực theo phác đồ ADA 2024.\n"
                    f"- **Thời điểm uống tốt nhất:** Nên uống **trong hoặc ngay sau bữa ăn chính** để giảm thiểu tối đa cảm giác cồn cào hoặc khó chịu đường tiêu hóa.\n"
                    f"- Thuốc không gây hạ đường huyết khi dùng đơn độc và hỗ trợ kiểm soát cân nặng rất tốt."
                )

        # --- ƯU TIÊN 1B: HỎI CHUNG VỀ THUỐC / PHÁC ĐỒ ("uống thuốc gì", "dùng thuốc nào") -> DÙNG SAFE RL + GRAPHRAG ---
        elif contains_term(q_both, ["thuốc", "thuoc", "uống gì", "uong gi", "uống thuốc", "uong thuoc", "phác đồ", "phac do", "điều trị", "dieu tri"]) and not any(
            w in q_both for w in ["acarbose", "pioglitazone", "rosiglitazone", "repaglinide", "sitagliptin", "dpp-4", "dpp4", "semaglutide", "ozempic"]
        ):
            if kg_out.get("skipped_by_rl"):
                kg_out = self.knowledge_agent.run(user_query)
            egfr_summary = f"**{egfr:.0f} mL/phút**" if has_egfr else "**Chưa nhập** *(cần xét nghiệm Creatinine/eGFR trước khi kê Metformin)*"
            blocked = treatment_rl.get("blocked_unsafe_actions", []) if treatment_rl else []
            blocked_line = (
                f"\n- **Nhóm thuốc cần tránh / khóa an toàn:** `{', '.join(blocked)}`."
                if blocked else ""
            )
            kg_facts = kg_out.get("graph_triplets", []) or []
            kg_bullets = "\n".join(
                f"  * `{ft['head']}` ──[**{ft['relation']}**]──> `{ft['tail']}`"
                + (f": *{ft['description']}*" if ft.get("description") else "")
                for ft in kg_facts[:3]
            )
            parts.append(
                f"💊 **GỢI Ý PHÁC ĐỒ ĐIỀU TRỊ CÁ NHÂN HÓA (SAFE DEEP RL + NEO4J KG):**\n\n"
                f"- **Chỉ số hồ sơ hiện tại:** Đường huyết **{glucose:.1f} mg/dL**"
                + (f", HbA1c **{hba1c:.1f}%**" if hba1c > 0 else "")
                + f", eGFR {egfr_summary}"
                + (f", đang dùng **{medication}**" if medication else "") + ".\n"
                f"- **Khuyến nghị từ Safe Dueling DDQN:** **{treatment_rl['recommended_description_vi']}**"
                f"{blocked_line}\n"
                + (f"\n🔗 **Căn cứ tri thức từ Đồ thị Neo4j:**\n{kg_bullets}\n" if kg_bullets else "")
                + f"\n> ⚠️ *Mọi thay đổi liều lượng hoặc thêm thuốc mới cần được bác sĩ chuyên khoa Nội tiết thăm khám và kê đơn trực tiếp.*"
            )

        # --- ƯU TIÊN 2: BIẾN CHỨNG (MẮT, THẬN, BÀN CHÂN, TIM MẠCH) ---
        elif contains_term(q_both, ["biến chứng", "bien chung", "mắt", "mat", "võng mạc", "vong mac", "tê chân", "te chan", "bàn chân", "ban chan", "tim", "suy tim"]):
            parts.append(
                f"⚠️ **CẢNH BÁO & PHÒNG NGỪA BIẾN CHỨNG ĐÁI THÁO ĐƯỜNG:**\n\n"
                f"- **1. Biến chứng mắt:** Khám đáy mắt định kỳ mỗi năm 1 lần để phát hiện sớm bệnh võng mạc đái tháo đường trước khi giảm thị lực.\n"
                f"- **2. Biến chứng thận:** Xét nghiệm Microalbumin niệu và chỉ số eGFR mỗi 6 tháng để bảo vệ màng lọc cầu thận.\n"
                f"- **3. Biến chứng bàn chân:** Kiểm tra kẽ ngón chân hàng ngày xem có vết xước, chai sạn hay vết loét nào không; tuyệt đối không đi chân đất.\n"
                f"- **4. Biến chứng tim mạch:** Duy trì huyết áp dưới 130/80 mmHg và kiểm soát mỡ máu LDL-C dưới 1.8 mmol/L."
            )

        # --- ƯU TIÊN 2B: NHU CẦU ĐI VIỆN / NHẬP VIỆN / CẤP CỨU / ĐI KHÁM ---
        elif contains_term(q_both, [
            "đi viện", "di vien", "nhập viện", "nhap vien", "vào viện", "vao vien",
            "bệnh viện", "benh vien", "cấp cứu", "cap cuu", "đi khám", "di kham",
            "nguy hiểm không", "nguy hiem khong", "có sao không", "co sao khong",
        ]):
            has_self_ref = contains_term(q_both, ["tôi", "toi", "mình", "minh", "em", "chỉ số này", "chi so nay", "hồ sơ", "ho so"])
            has_third_party_cue = contains_term(q_both, [
                "thầy", "thay", "cô", "co", "bố", "bo", "mẹ", "me", "ông", "ong", "bà", "ba",
                "anh", "chị", "chi", "chú", "chu", "bác", "bac", "người thân", "nguoi than", "bạn ấy", "ban ay",
            ])
            has_inline_metrics = bool(re.search(r"\b\d{2,3}(?:[.,]\d+)?\s*(?:mg/dl|mmol/l|%)\b", q_both) or any(
                w in q_both for w in ["buồn nôn", "buon non", "nôn", "non", "lơ mơ", "lo mo", "ngất", "ngat", "sốt", "sot", "đau ngực", "dau nguc", "khó thở", "kho tho", "loét", "loet", "tụt đường", "tut duong"]
            ))

            if has_third_party_cue and not has_self_ref and not has_inline_metrics:
                suppress_missing_prompt = True
                parts.append(
                    f"🏥 **CHƯA ĐỦ DỮ LIỆU ĐỂ KẾT LUẬN CÓ CẦN ĐI VIỆN CHO NGƯỜI ĐƯỢC HỎI:**\n\n"
                    f"- Hệ thống hiện **chưa có chỉ số đường huyết, HbA1c, eGFR hay triệu chứng thực tế** của người bạn vừa nhắc tên *(bảng bên trái đang hiển thị hồ sơ mặc định trên màn hình, không phải của người đó)*.\n\n"
                    f"🚨 **4 DẤU HIỆU BẮT BUỘC ĐI VIỆN / GỌI CẤP CỨU 115 NGAY (ADA 2024):**\n"
                    f"1. **Hạ đường huyết nặng (`< 70 mg/dL` hoặc `< 54 mg/dL`):** Vã mồ hôi lạnh, run tay chân, lơ mơ, co giật hoặc không tỉnh táo để tự uống nước đường.\n"
                    f"2. **Tăng đường huyết cấp (`≥ 250 mg/dL` kèm buồn nôn, nôn ói, đau bụng, thở nhanh sâu, hơi thở mùi trái cây):** Nghi *Nhiễm toan Ceton (DKA)*, hoặc đường huyết **≥ 600 mg/dL** (*Tăng áp lực thẩm thấu HHS*).\n"
                    f"3. **Biến chứng / Nhiễm trùng cấp:** Đau thắt ngực, khó thở, yếu liệt nửa người, sốt cao mất nước hoặc vết loét bàn chân sưng tấy, chảy mủ lan rộng.\n"
                    f"4. **Nếu không có triệu chứng trên** và đường huyết đo được ở vùng an toàn (`80–180 mg/dL`): có thể theo dõi tại nhà và đặt lịch khám chuyên khoa định kỳ.\n\n"
                    f"👉 *Gợi ý:* Hãy nhập chỉ số của người cần hỏi vào bảng bên trái (hoặc nhắn kèm số đo/triệu chứng như: `\"Đường huyết 280 mg/dL, buồn nôn có cần đi viện không?\"`) để bác sĩ AI đánh giá chính xác ngay."
                )
            else:
                egfr_note = f", eGFR **{egfr:.0f} mL/phút**" if has_egfr else ""
                need_hosp_warn = (
                    (has_egfr and egfr < 30.0)
                    or glucose >= 250.0
                    or glucose < 70.0
                    or any(w in " ".join(symptoms).lower() for w in ["ceton", "ketone", "buồn nôn", "thở nhanh", "lơ mơ"])
                )
                status_line = (
                    "⚠️ Với chỉ số hiện tại trên hồ sơ, bạn **NÊN ĐI KHÁM / ĐẾN CƠ SỞ Y TẾ SỚM** để bác sĩ kiểm tra trực tiếp và điều chỉnh phác đồ an toàn."
                    if need_hosp_warn
                    else f"✅ Với đường huyết hiện ghi nhận trên hồ sơ là **{glucose:.1f} mg/dL**{egfr_note} (chưa thấy ngưỡng cấp cứu `< 70` hay `≥ 250 mg/dL`), bạn chưa có dấu hiệu phải nhập viện cấp cứu khẩn — tuy nhiên hãy theo dõi thêm các dấu hiệu cảnh báo dưới đây."
                )
                parts.append(
                    f"🏥 **ĐÁNH GIÁ CHỈ ĐỊNH ĐI VIỆN / KHÁM CẤP CỨU (ADA 2024):**\n\n"
                    f"{status_line}\n\n"
                    f"🚨 **Cần đi bệnh viện / gọi cấp cứu 115 NGAY nếu xuất hiện 1 trong các dấu hiệu sau:**\n"
                    f"- Đường huyết **< 70 mg/dL** (đặc biệt `< 54 mg/dL`), run rẩy, vã mồ hôi, lơ mơ không tự ăn uống được.\n"
                    f"- Đường huyết **≥ 250 mg/dL** kèm buồn nôn, nôn ói, đau bụng, thở nhanh, khát dữ dội (nghi nhiễm toan Ceton DKA) hoặc **≥ 600 mg/dL**.\n"
                    f"- Đau tức ngực, khó thở, chóng mặt đột ngột, sốt cao hoặc vết loét chân nhiễm trùng lan rộng."
                )

        # --- ƯU TIÊN 3: ĐÁNH GIÁ CHỈ SỐ TOÀN DIỆN CỦA BỆNH NHÂN ---
        elif contains_term(q_both, ["đánh giá", "danh gia", "toàn diện", "toan dien", "chỉ số của tôi", "chi so cua toi", "bệnh án", "benh an", "khám tổng thể", "kham tong the"]):
            glu_status = (
                "đang **vượt ngưỡng mục tiêu an toàn lúc đói (80-130 mg/dL)**"
                if glucose >= 130 else "nằm trong giới hạn kiểm soát khá tốt"
            )
            kidney_line = (
                f"**{egfr:.0f} mL/phút** ({'Bảo tồn an toàn' if egfr >= 60 else ('Suy giảm nhẹ đến vừa (Giai đoạn 3)' if egfr >= 30 else 'Suy thận nặng - Chống chỉ định Metformin')})"
                if has_egfr
                else "**Chưa nhập kết quả** — Cần bổ sung eGFR hoặc tính từ Creatinine để kiểm tra an toàn dùng Metformin"
            )
            bp_line = (
                f"\n- Huyết áp tâm thu: **{float(raw_bp):.0f} mmHg** ({'Cao — cần theo dõi mục tiêu < 130/80 mmHg' if float(raw_bp) >= 130 else 'Trong giới hạn kiểm soát'})."
                if has_bp
                else "\n- Huyết áp tâm thu: **Chưa nhập kết quả**."
            )
            hba1c_line = (
                f"\n- HbA1c ghi nhận: **{hba1c:.1f}%** ({'Đạt mục tiêu < 7.0%' if hba1c < 7.0 else 'Cao hơn mục tiêu < 7.0%'})."
                if hba1c > 0
                else "\n- HbA1c: **Chưa có kết quả** (cần xét nghiệm để đánh giá đường huyết trung bình 3 tháng)."
            )
            bmi_block = (
                f"- BMI: **{nutrition_out['bmi']} kg/m²** ({nutrition_out['bmi_category']}).\n"
                f"- Nhu cầu năng lượng hàng ngày: **{nutrition_out['target_daily_calories']} kcal/ngày**."
                if has_bmi and not nutrition_out.get("skipped_by_rl")
                else "- **Chưa nhập đủ Cân nặng / Chiều cao** để tính BMI và nhu cầu năng lượng (kcal/ngày)."
            )
            risk_focus_str = ", ".join(
                re.sub(r"Expert\s*\d+\s*\(([^)]+)\)", r"\1", str(e))
                for e in diag_out.get("active_experts", [])
            )
            key_factors_map = {
                "Text Triệu chứng [SYM]": "Triệu chứng lâm sàng",
                "Text Tiền sử [HIST]": "Tiền sử bệnh lý",
            }
            key_factors_str = ", ".join(
                key_factors_map.get(f["feature"], f["feature"])
                for f in diag_out.get("top_attention_features", [])
            )
            caution_map = {
                "METFORMIN_MONOTHERAPY": "Tránh khởi trị/duy trì Metformin khi chức năng thận suy giảm",
                "INTENSIFY_METFORMIN": "Tránh tăng liều Metformin",
            }
            cautions = [
                caution_map[a]
                for a in (treatment_rl.get("blocked_unsafe_actions", []) if treatment_rl else [])
                if a in caution_map
            ]

            parts.append(
                f"📋 **BÁO CÁO ĐÁNH GIÁ SỨC KHỎE TIỂU ĐƯỜNG (ADA 2024):**\n\n"
                f"📊 **1. Kiểm soát Đường huyết & Huyết áp:**\n"
                f"- Glucose đo được: **{glucose:.1f} mg/dL** ({glu_status})."
                f"{hba1c_line}"
                f"{bp_line}\n"
                f"- Mục tiêu khuyến nghị: Đường huyết đói **80 - 130 mg/dL**, sau ăn 2h **< 180 mg/dL**.\n\n"
                f"⚖️ **2. Thể trạng & Nhu cầu Năng lượng:**\n"
                f"{bmi_block}\n\n"
                f"🫘 **3. Chức năng Thận & An toàn Thuốc:**\n"
                f"- Mức lọc cầu thận (eGFR): {kidney_line}.\n\n"
                f"🔮 **4. Dự báo Nguy cơ Bệnh & Biến chứng:**\n"
                f"- Phân tầng rủi ro: **{diag_out['risk_tier']}** (Ước lượng nguy cơ: **{diag_out.get('probability_percent', 'N/A')}**).\n"
                f"- Chỉ số nguy cơ biến chứng đa cơ quan: **{diag_out.get('complication_risk_score', 0.0):.1f}/100**."
                + (f"\n- Nhóm nguy cơ nổi bật: {risk_focus_str}." if risk_focus_str else "")
                + (f"\n- Các yếu tố ảnh hưởng chính: {key_factors_str}." if key_factors_str else "")
                + (
                    f"\n\n💊 **5. Hướng Điều trị & Theo dõi Gợi ý:**\n"
                    f"- Hướng xử trí phù hợp: **{treatment_rl['recommended_description_vi']}**."
                    + (
                        f"\n- Lưu ý an toàn thuốc: {'; '.join(cautions)}."
                        if cautions else ""
                    )
                    if treatment_rl else ""
                )
            )

        # --- ƯU TIÊN 3B: TRA CỨU & SO SÁNH MÓN ĂN VIỆT NAM (1 MÓN HOẶC 2 MÓN A vs B) ---
        elif len(lookup_vietnamese_foods(q_both, max_items=3)) >= 2:
            food_hits = lookup_vietnamese_foods(q_both, max_items=2)
            fa, fb = food_hits[0], food_hits[1]
            winner = fa if (fa["gi"], fa["carb_g"]) <= (fb["gi"], fb["carb_g"]) else fb
            parts.append(
                f"⚖️ **SO SÁNH TRỰC DIỆN 2 MÓN ĂN VIỆT NAM:**\n\n"
                f"- **1️⃣ {fa['name']}:** {fa['light']} — **GI ≈ {fa['gi']}** | **{fa['kcal']} kcal** | **{fa['carb_g']}g Carb** *(cần đi bộ ~{fa['walk_mins']} phút)*.\n"
                f"- **2️⃣ {fb['name']}:** {fb['light']} — **GI ≈ {fb['gi']}** | **{fb['kcal']} kcal** | **{fb['carb_g']}g Carb** *(cần đi bộ ~{fb['walk_mins']} phút)*.\n\n"
                f"🏆 **Gợi ý nên chọn:** **{winner['name']}** thân thiện hơn với đường huyết lúc này!\n"
                f"- *Mẹo ăn thông minh:* {winner['tips']}"
            )

        elif lookup_vietnamese_food(q_both) is not None:
            food_info = lookup_vietnamese_food(q_both)
            parts.append(
                f"🍜 **PHÂN TÍCH MÓN ĂN: {food_info['name'].upper()}**\n\n"
                f"- **Mức độ thân thiện đường huyết:** {food_info['light']}\n"
                f"- **Ước lượng dinh dưỡng 1 phần:** Khoảng **{food_info['kcal']} kcal** | Tinh bột **{food_info['carb_g']}g Carb** | Chỉ số đường huyết **GI ≈ {food_info['gi']}**.\n"
                f"- **Mẹo ăn tại quán để không vọt đường:** {food_info['tips']}\n"
                f"- **Vận động bù trừ gợi ý:** Nếu ăn 1 phần đầy đủ, nên đi bộ nhẹ nhàng khoảng **{food_info['walk_mins']} phút** sau ăn 30 phút."
            )

        # --- ƯU TIÊN 4: CÂU HỎI VỀ ĐƯỜNG HUYẾT CAO / THẤP / HBA1C ---
        elif contains_term(q_both, ["đường huyết", "duong huyet", "chỉ số", "chi so", "hba1c", "cao không", "cao khong", "145", "168", "200", "tiêu chuẩn", "tieu chuan"]):
            parts.append(
                f"📊 **ĐÁNH GIÁ CHỈ SỐ ĐƯỜNG HUYẾT CỦA BẠN:**\n\n"
                f"- **Chỉ số ghi nhận:** Nồng độ glucose máu hiện tại của bạn là **{glucose:.1f} mg/dL**.\n"
                f"- **Đối chiếu theo tiêu chuẩn ADA 2024:**\n"
                f"  * Đường huyết lúc đói mục tiêu: **80 - 130 mg/dL**.\n"
                f"  * Đường huyết sau ăn 2 giờ mục tiêu: **< 180 mg/dL**.\n"
                f"- **Nhận định:** Chỉ số **{glucose:.1f} mg/dL** "
                + (f"đang **vượt ngưỡng mục tiêu an toàn lúc đói**. Cần theo dõi biểu đồ 3 - 5 ngày liên tiếp và rà soát lại khẩu phần tinh bột bữa tối." if glucose >= 130 else "nằm trong giới hạn kiểm soát khá tốt.")
            )

        # --- ƯU TIÊN 5: CÂU HỎI VỀ ĂN THỊT / ĐẠM / PROTEIN ---
        elif contains_term(q_both, ["thịt", "thit", "ăn thịt", "an thit", "thịt lợn", "thit lon", "thịt bò", "thit bo", "thịt gà", "thit ga", "đạm", "dam", "protein", "ăn cá", "an ca"]):
            parts.append(
                f"Người bệnh đái tháo đường hoàn toàn **CÓ THỂ VÀ NÊN ĂN THỊT**, vì thịt là nguồn cung cấp protein thiết yếu "
                f"có **chỉ số đường huyết GI = 0** (không chuyển hóa trực tiếp thành glucose làm vọt đường huyết). "
                f"Tuy nhiên, bạn cần lựa chọn đúng loại thịt và cách chế biến như sau:\n\n"
                f"🍗 **1. Các loại thịt NÊN ƯU TIÊN:**\n"
                f"- **Thịt trắng:** Ức gà bỏ da, thịt vịt/ngan nạc (ít chất béo bão hòa, dễ tiêu hóa).\n"
                f"- **Cá:** Cá hồi, cá thu, cá nạc (dồi dào acid béo Omega-3 giúp giảm mỡ máu và bảo vệ mạch vành).\n"
                f"- **Thịt nạc đỏ:** Thịt lợn thăn, thịt bò nạc (chỉ nên ăn 2 - 3 bữa/tuần, khoảng 100 - 150g/bữa).\n\n"
                f"⚠️ **2. Các loại thịt NÊN HẠN CHẾ:**\n"
                f"- Tránh ăn **thịt mỡ**, **da gia cầm**, **nước hầm xương béo** và đặc biệt là **thịt chế biến sẵn** (xúc xích, lạp xưởng, giò chả nhiều mỡ) "
                f"vì chứa chất béo bão hòa cao làm tăng đề kháng insulin và xơ vữa động mạch.\n\n"
                f"🍳 **3. Nguyên tắc chế biến & Thứ tự ăn thông minh:**\n"
                f"- Ưu tiên luộc, hấp, áp chảo hoặc nướng không dầu. Tránh chiên rán ngập mỡ hoặc tẩm ướp nhiều đường/mật ong.\n"
                f"- *Mẹo vàng:* Hãy **ăn một đĩa rau xanh trước, sau đó ăn thịt, và ăn cơm (tinh bột) sau cùng**. "
                f"Thứ tự này giúp làm chậm quá trình hấp thu đường vào máu rất hiệu quả!"
            )

        # --- ƯU TIÊN 6: CÂU HỎI VỀ TINH BỘT, GẠO LỨT, KHOAI ---
        elif contains_term(q_both, ["cơm", "com", "gạo", "gao", "gạo lứt", "gao lut", "bánh mì", "banh mi", "phở", "pho", "bún", "bun", "khoai", "tinh bột", "tinh bot", "carb"]):
            parts.append(
                f"Về chế độ tinh bột, nguyên tắc cốt lõi là ưu tiên nhóm có **Chỉ số đường huyết thấp (GI < 55)**:\n\n"
                f"🍚 **1. Thay thế tinh bột thông minh:**\n"
                f"- **Nên chọn:** Cơm gạo lứt (GI = 50), yến mạch nguyên cám (GI = 45), khoai lang luộc (GI = 48). "
                f"Lớp vỏ cám và chất xơ hòa tan giúp đường phóng thích từ từ vào máu, không gây vọt đỉnh glucose sau ăn.\n"
                f"- **Nên kiêng/giảm:** Cơm trắng (GI = 75), bánh mì trắng, xôi nếp (GI = 85), bánh kẹo ngọt và nước ngọt có gas.\n\n"
                f"🥣 **2. Khẩu phần khuyến nghị mỗi bữa:**\n"
                f"- Khoảng 1 bát con cơm gạo lứt hoặc 1 củ khoai lang cỡ vừa (khoảng 150g).\n"
                f"- Luôn kết hợp ăn cùng nhiều rau xanh để tạo màng lưới chất xơ làm chậm quá trình hấp thu đường."
            )

        # --- ƯU TIÊN 7: HOA QUẢ, TRÁI CÂY & ĐỒ TRÁNG MIỆNG ---
        elif contains_term(q_both, ["hoa quả", "hoa qua", "trái cây", "trai cay", "chuối", "chuoi", "táo", "tao", "quả ổi", "qua oi", "cam", "bưởi", "buoi", "dưa hấu", "dua hau", "đồ ngọt", "do ngot"]):
            parts.append(
                f"Người đái tháo đường hoàn toàn có thể thưởng thức hoa quả nếu chọn đúng loại và ăn đúng cách:\n\n"
                f"🍏 **1. Hoa quả NÊN ĂN (GI thấp < 55, giàu chất xơ & Vitamin C):**\n"
                f"- **Ổi, bưởi, cam, táo, lê, thanh long, dâu tây:** Giúp làm chậm tiêu hóa và kiểm soát đường huyết rất tốt.\n"
                f"- **Khẩu phần:** Khoảng 1 nắm tay (150 - 200g)/lần.\n\n"
                f"⚠️ **2. Hoa quả NÊN HẠN CHẾ (Hàm lượng đường fructose cao):**\n"
                f"- Sầu riêng, mít, nhãn, vải, xoài chín ngọt, dưa hấu, nho ngọt, trái cây sấy khô.\n\n"
                f"⏰ **3. Thời điểm ăn tốt nhất:**\n"
                f"- Nên ăn vào các **bữa phụ** (cách bữa chính 1.5 - 2 tiếng), tránh ăn ngay sau bữa chính để không làm cộng dồn đỉnh đường huyết."
            )

        # --- ƯU TIÊN 8: SỮA, CÀ PHÊ & ĐỒ UỐNG ---
        elif contains_term(q_both, ["sữa", "sua", "uống sữa", "uong sua", "cà phê", "ca phe", "nước ngọt", "nuoc ngot", "bia", "rượu", "ruou"]):
            parts.append(
                f"Về đồ uống và sữa cho người bệnh đái tháo đường:\n\n"
                f"🥛 **1. Lựa chọn Sữa phù hợp:**\n"
                f"- **Nên dùng:** Sữa hạt không đường (hạnh nhân, óc chó, đậu nành), sữa tươi không đường tách béo, hoặc sữa công thức chuyên biệt cho người tiểu đường (Glucerna, Diabetcare) có hệ bột đường giải phóng chậm Isomaltulose.\n"
                f"- **Tuyệt đối tránh:** Sữa đặc có đường, sữa tươi có đường, sữa béo nguyên kem.\n\n"
                f"☕ **2. Cà phê & Trà:**\n"
                f"- Có thể uống cà phê đen hoặc trà xanh nguyên chất (không đường, không sữa đặc). Có thể dùng chất tạo ngọt ăn kiêng (Stevia, Isomalt) nếu thích vị ngọt.\n\n"
                f"🍺 **3. Rượu bia:**\n"
                f"- Hạn chế tối đa rượu bia vì làm ức chế gan tân tạo glucose, gây nguy cơ **hạ đường huyết muộn nguy hiểm** vào ban đêm khi đang dùng thuốc."
            )

        # --- ƯU TIÊN 9: THỂ DỤC / VẬN ĐỘNG ---
        elif contains_term(q_both, ["thể dục", "the duc", "vận động", "van dong", "tập gì", "tap gi", "đi bộ", "di bo", "thể thao", "the thao"]):
            parts.append(
                f"🏃 **KHUYẾN NGHỊ VẬN ĐỘNG AN TOÀN CHO NGƯỜI ĐÁI THÁO ĐƯỜNG:**\n\n"
                f"- **Thời lượng:** Duy trì tối thiểu **150 phút/tuần** (khoảng 30 phút mỗi ngày, 5 ngày/tuần).\n"
                f"- **Môn tập phù hợp:** Đi bộ nhanh, đạp xe nhẹ nhàng, bơi lội hoặc tập yoga.\n"
                f"- **Thời điểm vàng:** Nên đi bộ **30 phút sau bữa ăn chính** để cơ bắp tiêu thụ đường trực tiếp từ máu mà không phụ thuộc insulin.\n"
                f"- **Lưu ý an toàn:** Luôn mang giày êm vừa vặn để tránh trầy xước chân và mang theo vài viên kẹo ngọt phòng ngừa tụt đường huyết khi tập."
            )

        # --- ƯU TIÊN 10: TRI THỨC GRAPHRAG TRỰC TIẾP HOẶC SCOPE GUARDRAIL (CHỐNG TRẢ LỜI LẠC ĐỀ) ---
        else:
            kw_info = self.knowledge_agent.extract_medical_keywords_with_nodes(user_query)
            match_src = kw_info.get("match_source", "minimal_default")
            medical_cue_words = [
                "tiểu đường", "tieu duong", "đái tháo đường", "dai thao duong", "diabetes",
                "bệnh", "benh", "thuốc", "thuoc", "triệu chứng", "trieu chung", "xét nghiệm", "xet nghiem",
                "sức khỏe", "suc khoe", "khám", "kham", "bác sĩ", "bac si", "đau", "dau", "mệt", "met",
                "sốt", "sot", "chóng mặt", "chong mat", "cứng cơ", "cung co", "ngứa", "ngua",
                "tê", "te", "khát", "khat", "sụt cân", "sut can", "mờ mắt", "mo mat",
                "huyết áp", "huyet ap", "mỡ máu", "mo mau", "cholesterol", "thận", "than", "gan", "tim",
                "insulin", "metformin", "acarbose", "glimepiride", "sglt2", "dka", "ceton", "bmi", "egfr",
            ]
            has_medical_intent = (
                match_src == "unified_lexicon"
                or bool(kw_info.get("semantic_hits"))
                or contains_term(q_both, medical_cue_words)
            )

            if not has_medical_intent:
                suppress_missing_prompt = True
                parts.append(
                    f"🩺 **Câu hỏi nằm ngoài chuyên khoa Nội tiết – Đái tháo đường (hoặc thiếu ngữ cảnh sức khỏe cụ thể):**\n\n"
                    f"Mình là **Trợ lý AI Tư vấn Bệnh Đái tháo đường**, chỉ hỗ trợ trả lời chính xác dựa trên **chỉ số sinh hóa, triệu chứng lâm sàng, thuốc điều trị và dinh dưỡng**. "
                    f"Mình sẽ **không tự gán chỉ số hồ sơ hiện tại** để trả lời cho câu hỏi chưa rõ đối tượng hoặc ngoài phạm vi y khoa.\n\n"
                    f"👉 Bạn có thể hỏi các nội dung như:\n"
                    f"- *Đánh giá toàn diện* hồ sơ chỉ số bên trái.\n"
                    f"- *Thuốc & an toàn:* `Uống Metformin lúc nào?`, `Acarbose là thuốc gì?`, `Suy thận eGFR 25 dùng thuốc gì?`\n"
                    f"- *Triệu chứng & cấp cứu:* `Khi nào cần đi viện?`, `Tôi bị cứng cơ bắp / tê bì chân tay là sao?`\n"
                    f"- *Dinh dưỡng:* `Ăn thịt được không?`, `Phở bò vs Cơm tấm?`"
                )
            else:
                if kg_out.get("skipped_by_rl"):
                    kg_out = self.knowledge_agent.run(kg_query)
                kg_facts = kg_out.get("graph_triplets", []) or []
                docs = kg_out.get("corpus_documents", []) or []
                if kg_facts or docs:
                    kg_lines = []
                    for ft in kg_facts[:4]:
                        desc = f" — *{ft['description']}*" if ft.get("description") else ""
                        kg_lines.append(f"- `{ft['head']}` ──[**{ft['relation']}**]──> `{ft['tail']}`{desc}")
                    doc_lines = []
                    for d in docs[:2]:
                        snippet = str(d.get("content", "")).strip().replace("\n", " ")[:220]
                        if snippet:
                            doc_lines.append(f"- **{d.get('title', 'Tài liệu')}** *({d.get('source', 'ADA/CDC')})*: \"{snippet}...\"")
                    parts.append(
                        f"📚 **TRA CỨU TRI THỨC Y KHOA CHUYÊN SÂU (NEO4J KG + HYBRID RAG):**\n\n"
                        + ("**1. Liên kết tri thức từ Đồ thị Neo4j:**\n" + "\n".join(kg_lines) + "\n\n" if kg_lines else "")
                        + ("**2. Dẫn chứng từ tài liệu ADA / CDC:**\n" + "\n".join(doc_lines) if doc_lines else "")
                    )
                else:
                    bmi_disp = f"**{nutrition_out['bmi']}**" if has_bmi else "**Chưa nhập**"
                    egfr_disp = f"**{egfr:.0f} mL/phút**" if has_egfr else "**Chưa nhập**"
                    parts.append(
                        f"Dựa trên các chỉ số sức khỏe của bạn hiện tại "
                        f"(Đường huyết: **{glucose:.1f} mg/dL**, BMI: {bmi_disp}, eGFR: {egfr_disp}"
                        + (f", Thuốc: **{medication}**" if medication else "")
                        + f"), bác sĩ xin tư vấn như sau:\n\n"
                        f"- **Về kiểm soát đường huyết:** Đường huyết của bạn cần được duy trì ổn định dưới 130 mg/dL lúc đói và dưới 180 mg/dL sau ăn.\n"
                        f"- **Về dinh dưỡng:** Áp dụng chế độ ăn giàu chất xơ, giảm tinh bột tinh chế và ưu tiên thực phẩm có chỉ số GI thấp.\n"
                        f"- **Về theo dõi sức khỏe:** Nếu có các triệu chứng bất thường như nhìn mờ, tê bì chân tay hoặc mệt mỏi kéo dài, hãy đi khám chuyên khoa Nội tiết để được hiệu chỉnh phác đồ phù hợp."
                    )

        # Nếu có chỉ số xét nghiệm/sinh hiệu quan trọng còn trống hoặc Safe Deep RL kích hoạt Multi-turn (`ASK_MISSING_BIOMARKERS`)
        missing_labels = []
        if hba1c <= 0:
            missing_labels.append("chỉ số HbA1c 3 tháng")
        if not has_egfr:
            missing_labels.append("chỉ số chức năng thận eGFR")
        if not has_bp:
            missing_labels.append("chỉ số Huyết áp tâm thu")
        if not has_bmi:
            missing_labels.append("Cân nặng / Chiều cao")

        if not suppress_missing_prompt and missing_labels and (rl_action_name == "ASK_MISSING_BIOMARKERS" or is_comprehensive_eval):
            parts.append(
                f"🔍 **Đề xuất bổ sung chỉ số còn thiếu:** Hồ sơ hiện tại chưa có **{', '.join(missing_labels)}**. "
                f"Mô hình MoE V2 vẫn ước lượng an toàn nhờ cơ chế *Missingness Embedding*, nhưng nếu có các kết quả này bạn hãy điền thêm để hệ thống tư vấn chính xác hơn nhé!"
            )

        # Lời dặn ngắn gọn của bác sĩ ở cuối dạng blockquote y tế đẹp mắt
        parts.append(
            f"> 💡 **Lời khuyên từ Bác sĩ:** Bạn hãy tiếp tục theo dõi đường huyết đều đặn và chia sẻ thêm cho tôi nếu có bất kỳ thắc mắc nào nhé!"
        )

        doctor_response = "\n\n".join(parts)

        return {
            "is_emergency": False,
            "doctor_response": doctor_response,
            "triage_out": triage_out,
            "diag_out": diag_out,
            "kg_out": kg_out,
            "nutrition_out": nutrition_out,
            "rl_expl": rl_expl,
            "treatment_rl": treatment_rl,
        }
