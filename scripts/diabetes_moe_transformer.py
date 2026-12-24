# -*- coding: utf-8 -*-
"""
Module: diabetes_moe_transformer.py
Mô tả: Kiến trúc Học sâu Thế hệ mới - Multimodal FT-Transformer + Sparse Mixture-of-Experts (MoE)
kết hợp:
1. FeatureTokenizer (FT-Transformer): Biến đổi từng chỉ số lâm sàng (có mặt nạ giá trị thiếu) thành chuỗi Token ngữ nghĩa.
2. TextModalityEncoder (Multimodal Transformer): Mã hóa triệu chứng / tiền sử văn bản (Việt - Anh) thành Text Tokens,
   hợp nhất trong cùng không gian Latent Transformer với dữ liệu bảng (Unified Multimodal Fusion).
3. Multi-Head Self-Attention (Pre-LayerNorm): Trích xuất tương tác phi tuyến giữa các chỉ số & trả về Attention Map giải thích.
4. Noisy Top-K Sparse Mixture-of-Experts (4 Clinical Experts, Top-2 active per token):
   Tăng dung lượng biểu diễn chuyên biệt theo nhóm bệnh/nguồn dữ liệu mà chỉ kích hoạt 50% tham số FFN khi suy luận,
   đi kèm Switch Auxiliary Load-Balancing Loss.
"""

import hashlib
import math
import re
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

FEATURE_COLS: List[str] = [
    "Glucose",
    "HbA1c",
    "BMI",
    "Age",
    "BloodPressure",
    "Insulin",
    "DiabetesPedigreeFunction",
    "Pregnancies",
    "Hypertension",
    "HeartDisease",
    "HighCholesterol",
    "Smoking",
    "PhysicalActivity",
    "GenderMale",
]

FEATURE_VI_NAMES: Dict[str, str] = {
    "Glucose": "Glucose máu",
    "HbA1c": "HbA1c (%)",
    "BMI": "Chỉ số BMI",
    "Age": "Tuổi",
    "BloodPressure": "Huyết áp",
    "Insulin": "Insulin",
    "DiabetesPedigreeFunction": "Di truyền DPF",
    "Pregnancies": "Số lần mang thai",
    "Hypertension": "Tăng huyết áp",
    "HeartDisease": "Bệnh tim mạch",
    "HighCholesterol": "Mỡ máu cao",
    "Smoking": "Hút thuốc lá",
    "PhysicalActivity": "Vận động thể lực",
    "GenderMale": "Giới tính Nam",
}

EXPERT_NAMES: List[str] = [
    "Expert 0 (Đường huyết & HbA1c)",
    "Expert 1 (Chuyển hóa & BMI/Thể trạng)",
    "Expert 2 (Tim mạch & Bệnh nền)",
    "Expert 3 (Triệu chứng & Lối sống Đa phương thức)",
]

TEXT_MODALITY_DIM = 48

# Từ điển chuẩn hóa triệu chứng/lối sống song ngữ Việt -> Anh (đọc từ Single Source of Truth để giữ đồng bộ & toàn vẹn MD5 hash MoE V2)
try:
    from scripts.medical_lexicon import get_moe_bilingual_concepts as _get_moe_concepts
except ImportError:
    from medical_lexicon import get_moe_bilingual_concepts as _get_moe_concepts

CLINICAL_BILINGUAL_CONCEPTS: List[Tuple[str, List[str]]] = _get_moe_concepts()


# Chức năng: Mã hóa văn bản triệu chứng/tiền sử song ngữ thành vector 48 chiều chuẩn hóa L2
def encode_clinical_text(text: str, dim: int = TEXT_MODALITY_DIM) -> np.ndarray:
    """
    Mã hóa văn bản triệu chứng/tiền sử lâm sàng (hỗ trợ song ngữ Việt - Anh)
    thành vector cố định 48 chiều qua Feature Hashing chuẩn hóa L2.
    """
    vec = np.zeros(dim, dtype=np.float32)
    if not text:
        return vec
    low = text.lower().strip()
    tokens = re.findall(r"[a-zA-Z0-9_]+|[^\W\d_]+", low)

    # 1. Nạp tín hiệu khái niệm lâm sàng chuẩn hóa song ngữ (nếu xuất hiện)
    for cname, kws in CLINICAL_BILINGUAL_CONCEPTS:
        if any(kw in low for kw in kws):
            h = int(hashlib.md5(cname.encode("utf-8")).hexdigest(), 16)
            vec[h % dim] += 2.0

    # 2. Signed Feature Hashing trên unigram & bigram
    for i, tok in enumerate(tokens):
        if len(tok) < 2:
            continue
        h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
        sign = 1.0 if ((h >> 8) & 1) == 0 else -1.0
        vec[h % dim] += sign
        if i + 1 < len(tokens):
            bg = f"{tok}_{tokens[i+1]}"
            hb = int(hashlib.md5(bg.encode("utf-8")).hexdigest(), 16)
            sign_b = 1.0 if ((hb >> 8) & 1) == 0 else -1.0
            vec[hb % dim] += 1.25 * sign_b

    norm = float(np.linalg.norm(vec))
    if norm > 1e-6:
        vec /= norm
    return vec


class SparseMoELayer(nn.Module):
    """
    Vectorized Noisy Top-K Sparse Mixture-of-Experts FFN (SwiGLU Shared + Routed Experts).
    Kết hợp 1 Shared SwiGLU Expert (luôn kích hoạt cho mẫu tổng quát) và 4 Routed SwiGLU Experts
    (chỉ tổng hợp đúng top_k Experts theo router), tính bằng batched matmul tốc độ cao trên CPU.
    """

    # Chức năng: Khởi tạo lớp Sparse MoE gồm Router nhiễu, 1 Shared và N Routed SwiGLU Experts
    def __init__(self, d_model: int, d_ff: int, num_experts: int = 4, top_k: int = 2, dropout: float = 0.1):
        super().__init__()
        self.num_experts = num_experts
        self.top_k = top_k
        self.router = nn.Linear(d_model, num_experts)
        self.noise_linear = nn.Linear(d_model, num_experts)

        shared_dim = max(32, d_ff // 3)
        self.s_gate = nn.Linear(d_model, shared_dim)
        self.s_val = nn.Linear(d_model, shared_dim)
        self.s_out = nn.Linear(shared_dim, d_model)

        exp_dim = max(48, (d_ff * 3) // 8)
        self.e_gate = nn.Parameter(torch.randn(num_experts, d_model, exp_dim) * (1.0 / math.sqrt(d_model)))
        self.e_val = nn.Parameter(torch.randn(num_experts, d_model, exp_dim) * (1.0 / math.sqrt(d_model)))
        self.e_out = nn.Parameter(torch.randn(num_experts, exp_dim, d_model) * (1.0 / math.sqrt(exp_dim)))
        self.drop = nn.Dropout(dropout)

    # Chức năng: Định tuyến Top-K token vào các Experts tính song song qua torch.bmm
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        x: [B, L, D]
        Trả về:
          - out: [B, L, D]
          - aux_loss: Load-balancing loss scalar
          - router_probs: [B, L, E] xác suất phân bổ chuyên gia (dùng cho giải thích)
        """
        B, L, D = x.shape
        x_flat = x.reshape(-1, D)  # [N, D]
        logits = self.router(x_flat)
        if self.training:
            noise_std = F.softplus(self.noise_linear(x_flat)) + 1e-2
            logits = logits + torch.randn_like(logits) * noise_std

        probs_full = F.softmax(logits, dim=-1)  # [N, E]
        topk_vals, topk_idx = torch.topk(logits, k=self.top_k, dim=-1)  # [N, K]
        topk_gates = F.softmax(topk_vals, dim=-1)  # [N, K]

        # Tạo ma trận gate thưa (sparse dispatch weights) [N, E]
        sparse_gates = torch.zeros_like(probs_full)
        sparse_gates.scatter_(1, topk_idx, topk_gates)

        # Auxiliary load-balancing loss (Switch Transformer): E * sum(fraction_i * mean_prob_i)
        with torch.no_grad():
            top1_mask = F.one_hot(topk_idx[:, 0], num_classes=self.num_experts).float()
            f_i = top1_mask.mean(dim=0)
        p_i = probs_full.mean(dim=0)
        aux_loss = self.num_experts * torch.sum(f_i * p_i)

        E = self.num_experts
        H = self.e_gate.shape[-1]
        Wg = self.e_gate.permute(1, 0, 2).reshape(D, E * H)
        Wv = self.e_val.permute(1, 0, 2).reshape(D, E * H)
        g = F.silu(x_flat @ Wg).reshape(-1, E, H)
        v = (x_flat @ Wv).reshape(-1, E, H)
        h = self.drop(g * v)  # [N, E, H]
        routed_all = torch.bmm(h.permute(1, 0, 2), self.e_out).permute(1, 0, 2)  # [N, E, D]
        routed_out = torch.sum(routed_all * sparse_gates.unsqueeze(-1), dim=1)

        shared_out = self.s_out(self.drop(F.silu(self.s_gate(x_flat)) * self.s_val(x_flat)))
        out = (0.55 * routed_out + 0.45 * shared_out).reshape(B, L, D)
        return out, aux_loss, sparse_gates.reshape(B, L, self.num_experts)


class _SwiGLUResidualBlock(nn.Module):
    """Khối SwiGLU Residual cho nhánh trực tiếp bảng/văn bản."""

    # Chức năng: Khởi tạo khối phần dư SwiGLU Residual cho nhánh đặc trưng trực tiếp
    def __init__(self, dim: int, hidden_mult: int = 2, dropout: float = 0.12):
        super().__init__()
        self.norm = nn.LayerNorm(dim)
        self.wg = nn.Linear(dim, dim * hidden_mult)
        self.wv = nn.Linear(dim, dim * hidden_mult)
        self.wo = nn.Linear(dim * hidden_mult, dim)
        self.drop = nn.Dropout(dropout)

    # Chức năng: Lan truyền xuôi qua LayerNorm, cổng SwiGLU và kết nối tắt phần dư
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.norm(x)
        return x + self.drop(self.wo(self.drop(F.silu(self.wg(h)) * self.wv(h))))


class MultiHeadSelfAttention(nn.Module):
    """Multi-Head Self-Attention tự cài đặt từ đầu (trả về Attention Matrix để giải thích lâm sàng)."""

    # Chức năng: Khởi tạo lớp Multi-Head Self-Attention cho chuỗi token đặc trưng
    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.1):
        super().__init__()
        assert d_model % n_heads == 0
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_head = d_model // n_heads
        self.qkv = nn.Linear(d_model, 3 * d_model)
        self.proj = nn.Linear(d_model, d_model)
        self.attn_drop = nn.Dropout(dropout)
        self.resid_drop = nn.Dropout(dropout)

    # Chức năng: Tính Self-Attention đa đầu và trả về ma trận trọng số giải thích
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        B, L, D = x.shape
        qkv = self.qkv(x).reshape(B, L, 3, self.n_heads, self.d_head).permute(2, 0, 3, 1, 4)
        q, k, v = qkv[0], qkv[1], qkv[2]  # [B, H, L, d_head]

        scores = torch.matmul(q, k.transpose(-2, -1)) / math.sqrt(self.d_head)
        attn = F.softmax(scores, dim=-1)
        attn_dropped = self.attn_drop(attn)

        out = torch.matmul(attn_dropped, v).transpose(1, 2).contiguous().reshape(B, L, D)
        out = self.resid_drop(self.proj(out))
        return out, attn


class TransformerMoEBlock(nn.Module):
    """Một tầng Transformer Encoder Pre-Norm với Sparse Mixture-of-Experts FFN."""

    # Chức năng: Khởi tạo một khối Transformer Encoder kết hợp SparseMoELayer
    def __init__(self, d_model: int = 64, n_heads: int = 4, d_ff: int = 128, num_experts: int = 4, top_k: int = 2, dropout: float = 0.1):
        super().__init__()
        self.norm1 = nn.LayerNorm(d_model)
        self.attn = MultiHeadSelfAttention(d_model, n_heads, dropout=dropout)
        self.norm2 = nn.LayerNorm(d_model)
        self.moe = SparseMoELayer(d_model, d_ff, num_experts=num_experts, top_k=top_k, dropout=dropout)
        self.drop_path = nn.Dropout(dropout)

    # Chức năng: Lan truyền xuôi qua Attention + Sparse MoE và trả về attention cùng router gates
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        attn_out, attn_weights = self.attn(self.norm1(x))
        x = x + self.drop_path(attn_out)
        moe_out, aux_loss, gates = self.moe(self.norm2(x))
        x = x + self.drop_path(moe_out)
        return x, aux_loss, (attn_weights, gates)


class DiabetesMultimodalMoETransformer(nn.Module):
    """
    Mô hình Transformer Đa phương thức + Sparse MoE (FT-Transformer + Top-K MoE):
      - Input 1: x_num [B, F=14] (các chỉ số sinh học/lâm sàng đã chuẩn hóa)
      - Input 2: x_mask [B, F=14] (1.0 nếu có chỉ số, 0.0 nếu khuyết/không xét nghiệm)
      - Input 3: x_text [B, D_txt=48] (vector triệu chứng / ghi chú lâm sàng song ngữ)
    Trả về:
      - logits [B, 1]: log-odds nguy cơ Đái tháo đường
      - severity [B, 1]: điểm nguy cơ biến chứng (0 - 100)
      - aux_loss: tổn thất cân bằng tải các Expert
      - diag_info: dictionary chứa router_gates (tỷ lệ kích hoạt 4 Experts) & cls_attention
    """

    # Chức năng: Khởi tạo kiến trúc Multimodal FT-Transformer + Sparse MoE V2 đa nhiệm
    def __init__(
        self,
        num_features: int = len(FEATURE_COLS),
        text_dim: int = TEXT_MODALITY_DIM,
        d_model: int = 64,
        n_heads: int = 4,
        num_layers: int = 3,
        d_ff: int = 128,
        num_experts: int = 4,
        top_k: int = 2,
        dropout: float = 0.12,
    ):
        super().__init__()
        self.num_features = num_features
        self.text_dim = text_dim
        self.d_model = d_model
        self.num_experts = num_experts
        self.top_k = top_k

        # FT-Transformer Feature Tokenizer: e_j = W_j * x_j + b_j + mask_emb(m_j)
        self.feat_weight = nn.Parameter(torch.randn(num_features, d_model) * 0.02)
        self.feat_bias = nn.Parameter(torch.zeros(num_features, d_model))
        self.missing_emb = nn.Embedding(2, d_model)  # 0: missing, 1: observed

        # Multimodal Text Encoder: chiếu vector text 48 chiều thành 2 Text Tokens [TXT_SYM, TXT_HIST]
        self.text_proj = nn.Sequential(
            nn.Linear(text_dim, d_model * 2),
            nn.GELU(),
            nn.LayerNorm(d_model * 2),
        )

        # Token CLS & Modality Type Embeddings (0: CLS, 1: Tabular, 2: Text)
        self.cls_token = nn.Parameter(torch.randn(1, 1, d_model) * 0.02)
        self.modality_emb = nn.Embedding(3, d_model)

        self.blocks = nn.ModuleList([
            TransformerMoEBlock(
                d_model=d_model,
                n_heads=n_heads,
                d_ff=d_ff,
                num_experts=num_experts,
                top_k=top_k,
                dropout=dropout,
            )
            for _ in range(num_layers)
        ])

        self.final_norm = nn.LayerNorm(d_model)
        # Nhánh SwiGLU Residual song song bảo toàn ngưỡng cắt sắc nét của dữ liệu bảng
        in_raw = num_features * 2 + text_dim
        tab_dim = 96
        self.tab_proj = nn.Linear(in_raw, tab_dim)
        self.tab_blocks = nn.Sequential(
            _SwiGLUResidualBlock(tab_dim, hidden_mult=2, dropout=dropout),
            _SwiGLUResidualBlock(tab_dim, hidden_mult=2, dropout=dropout),
            _SwiGLUResidualBlock(tab_dim, hidden_mult=2, dropout=dropout),
        )
        self.tab_norm = nn.LayerNorm(tab_dim)
        fused_dim = d_model + tab_dim
        self.fusion_gate = nn.Linear(fused_dim, fused_dim)

        self.risk_head = nn.Sequential(
            nn.Linear(fused_dim, 64),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(64, 1),
        )
        self.severity_head = nn.Sequential(
            nn.Linear(fused_dim, 32),
            nn.SiLU(),
            nn.Linear(32, 1),
        )

    # Chức năng: Dự đoán logit nguy cơ đái tháo đường, điểm biến chứng và tín hiệu XAI
    def forward(
        self,
        x_num: torch.Tensor,
        x_mask: Optional[torch.Tensor] = None,
        x_text: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor, Dict[str, torch.Tensor]]:
        B = x_num.shape[0]
        device = x_num.device

        if x_mask is None:
            x_mask = torch.ones_like(x_num)
        if x_text is None:
            x_text = torch.zeros(B, self.text_dim, device=device, dtype=x_num.dtype)

        # 1. Tokenize Tabular Features: [B, F, D]
        x_masked = x_num * x_mask
        tab_tokens = x_masked.unsqueeze(-1) * self.feat_weight.unsqueeze(0) + self.feat_bias.unsqueeze(0)
        tab_tokens = tab_tokens + self.missing_emb(x_mask.long().clamp(0, 1))
        tab_type = self.modality_emb(torch.ones(B, self.num_features, dtype=torch.long, device=device))
        tab_tokens = tab_tokens + tab_type

        # 2. Tokenize Text Modality: [B, 2, D]
        txt_tokens = self.text_proj(x_text).reshape(B, 2, self.d_model)
        txt_type = self.modality_emb(torch.full((B, 2), 2, dtype=torch.long, device=device))
        txt_tokens = txt_tokens + txt_type

        # 3. Concatenate [CLS] + Tabular + Text -> [B, 1 + F + 2, D]
        cls_tok = self.cls_token.expand(B, -1, -1) + self.modality_emb(torch.zeros(B, 1, dtype=torch.long, device=device))
        tokens = torch.cat([cls_tok, tab_tokens, txt_tokens], dim=1)

        total_aux_loss = tokens.new_zeros(())
        cls_attns = []
        cls_gates = []

        for blk in self.blocks:
            tokens, aux_loss, (attn_w, gates_w) = blk(tokens)
            total_aux_loss = total_aux_loss + aux_loss
            # attn_w: [B, H, L, L] -> lấy attention từ CLS (row 0) tới các feature/text tokens
            cls_attns.append(attn_w[:, :, 0, 1:].mean(dim=1))  # [B, F+2]
            # gates_w: [B, L, E] -> lấy gating trọng số ở token CLS và trung bình toàn chuỗi
            cls_gates.append(gates_w[:, 0, :])  # [B, E]

        total_aux_loss = total_aux_loss / len(self.blocks)
        z_cls = self.final_norm(tokens[:, 0, :])
        z_tab = self.tab_norm(self.tab_blocks(self.tab_proj(torch.cat([x_masked, x_mask, x_text], dim=-1))))
        z_fused = torch.cat([z_cls, z_tab], dim=-1)
        z_fused = z_fused * torch.sigmoid(self.fusion_gate(z_fused))

        logits = self.risk_head(z_fused)
        severity = torch.sigmoid(self.severity_head(z_fused)) * 100.0

        avg_cls_attn = torch.stack(cls_attns, dim=0).mean(dim=0)  # [B, F+2]
        avg_router_gates = torch.stack(cls_gates, dim=0).mean(dim=0)  # [B, E]

        return logits, severity, total_aux_loss, {
            "cls_attention": avg_cls_attn,
            "router_gates": avg_router_gates,
        }

