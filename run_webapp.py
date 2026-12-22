# -*- coding: utf-8 -*-
"""
Launcher chạy Web App Kiến trúc Backend FastAPI + Frontend HTML/CSS/JS
Cách chạy:
  env\\Scripts\\python.exe run_webapp.py
Truy cập:
  - Giao diện chính : http://127.0.0.1:8000
  - API Docs (Swagger): http://127.0.0.1:8000/docs
"""

import os
import sys
import uvicorn

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

if __name__ == "__main__":
    print("=" * 72)
    print("KHỞI ĐỘNG HỆ THỐNG BÁC SĨ AI ĐA TÁC TỬ (FASTAPI + HTML/CSS/JS)")
    print(" -> Giao diện Frontend : http://127.0.0.1:8000")
    print(" -> Tài liệu REST API  : http://127.0.0.1:8000/docs")
    print("=" * 72)
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)

