# -*- coding: utf-8 -*-
"""
Script: generate_code_figures.py
Mục đích: Tạo ảnh code sắc nét (giao diện Jupyter Notebook syntax-highlighted qua Pygments + Edge headless)
cho:
1. Toàn bộ 9 bảng mã nguồn thô trong tieuluan_v5 (Chương 2, 3, 4: ScratchMLPBinary, ScratchCNNMini, ScratchRNNText, Keras/PyTorch).
2. 3 khối mã nguồn nâng cấp mới ở Chương 6 (MoE Transformer V2, Safe Dueling Double DQN, FastAPI 4-Tab).
"""

import os
import sys
import docx

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(BASE_DIR, "figures")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from generate_notebook_screenshots import build_jupyter_html, render_jupyter_to_png

CODE_TABLE_META = {
    19: ("Chuong2_MLP_Scratch.ipynb", "Cài đặt Mạng MLP từ đầu (ScratchMLPBinary) bằng NumPy"),
    21: ("Chuong2_MLP_Keras.ipynb", "Cài đặt MLP bằng TensorFlow / Keras"),
    23: ("Chuong2_MLP_PyTorch.ipynb", "Cài đặt MLP bằng PyTorch"),
    40: ("Chuong3_CNN_Scratch.ipynb", "Cài đặt CNN từ đầu (ScratchCNNMini) bằng NumPy"),
    42: ("Chuong3_CNN_Keras.ipynb", "Cài đặt CNN 2D bằng TensorFlow / Keras"),
    44: ("Chuong3_CNN_PyTorch.ipynb", "Cài đặt CNN 2D bằng PyTorch"),
    67: ("Chuong4_RNN_Scratch.ipynb", "Cài đặt RNN từ đầu (ScratchRNNText) bằng NumPy"),
    69: ("Chuong4_LSTM_Keras.ipynb", "Cài đặt LSTM bằng TensorFlow / Keras"),
    71: ("Chuong4_LSTM_PyTorch.ipynb", "Cài đặt LSTM bằng PyTorch"),
}


def _extract_lines(rel_path: str, start_line: int, end_line: int) -> str:
    full = os.path.join(BASE_DIR, rel_path)
    with open(full, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    return "\n".join(lines[start_line - 1 : end_line])


def render_code_card(nb_name: str, title: str, code_str: str, out_filename: str):
    out_path = os.path.join(FIG_DIR, out_filename)
    cells = [
        {"type": "markdown", "title": title},
        {"type": "code", "in_num": 1, "code": code_str, "active": True},
    ]
    n_lines = max(12, len(code_str.splitlines()))
    win_h = max(720, 420 + n_lines * 21)
    html = build_jupyter_html(nb_name, cells, checkpoint="saved", width=1060)
    render_jupyter_to_png(html, out_path, width=1060, height=win_h)
    return out_path


def main():
    v5_path = os.path.join(BASE_DIR, "scripts", "report_builders", "tieuluan_v5_baseline.docx")
    doc = docx.Document(v5_path)

    for ti, (nb_name, title) in CODE_TABLE_META.items():
        code_txt = doc.tables[ti].rows[0].cells[0].text.strip()
        render_code_card(nb_name, title, code_txt, f"code_tbl_{ti}.png")

    # 3 ảnh code cho các phần mới ở Chương 6 (trích nguyên văn từ mã nguồn dự án)
    moe_code = _extract_lines("scripts/diabetes_moe_transformer.py", 236, 295)
    render_code_card(
        "scripts_diabetes_moe_transformer.py",
        "Kiến trúc Multimodal FT-Transformer + Sparse MoE (diabetes_moe_transformer.py)",
        moe_code,
        "code_moe_transformer_v2.png",
    )

    rl_code = _extract_lines("scripts/diabetes_safe_dqn_rl.py", 51, 71) + "\n\n" + _extract_lines("scripts/diabetes_safe_dqn_rl.py", 164, 204)
    render_code_card(
        "scripts_diabetes_safe_dqn_rl.py",
        "Safe Dueling Double DQN & Safety Action Masking (diabetes_safe_dqn_rl.py)",
        rl_code,
        "code_safe_dueling_ddqn.png",
    )

    api_code = _extract_lines("backend/main.py", 168, 180) + "\n\n" + _extract_lines("backend/main.py", 275, 292)
    render_code_card(
        "backend_main_fastapi.py",
        "FastAPI REST Endpoints 4 Tab (backend/main.py)",
        api_code,
        "code_fastapi_4tabs.png",
    )


if __name__ == "__main__":
    main()
