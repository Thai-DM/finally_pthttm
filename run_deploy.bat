@echo off
cd /d "%~dp0"
echo ========================================================
echo KHOI DONG WEB APP DU DOAN & TU VAN THONG MINH (4 TAB)
echo Giao dien: http://127.0.0.1:8000
echo ========================================================

.\env\Scripts\python.exe run_webapp.py

pause
