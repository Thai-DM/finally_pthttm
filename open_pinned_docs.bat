@echo off
setlocal
set "ROOT=%~dp0"
set "IDE="

where antigravity-ide >nul 2>nul && set "IDE=antigravity-ide"
if not defined IDE if exist "%LOCALAPPDATA%\Programs\Antigravity IDE\bin\antigravity-ide.cmd" set "IDE=%LOCALAPPDATA%\Programs\Antigravity IDE\bin\antigravity-ide.cmd"
if not defined IDE if exist "D:\btlweb\Antigravity IDE\bin\antigravity-ide.cmd" set "IDE=D:\btlweb\Antigravity IDE\bin\antigravity-ide.cmd"
if not defined IDE where antigravity >nul 2>nul && set "IDE=antigravity"
if not defined IDE where code >nul 2>nul && set "IDE=code"

if not defined IDE (
    echo [ERROR] Khong tim thay Antigravity IDE hoac VS Code trong PATH.
    echo Hay mo IDE va keo 10 file trong docs/ va figures/ vao cua so editor.
    pause
    exit /b 1
)

echo Dang mo bo tai lieu va so do kien truc bang: "%IDE%"
call "%IDE%" -r "%ROOT%." ^
  "%ROOT%docs\TONG_HOP_DEEP_LEARNING_VA_DEEP_RL.md" ^
  "%ROOT%docs\TONG_HOP_6_AGENTS_CHUONG_6.md" ^
  "%ROOT%docs\TONG_HOP_DU_LIEU_TOOLS_GRAPHRAG_RULE_VA_APP.md" ^
  "%ROOT%figures\arch_6_agents_minh_hoa.png" ^
  "%ROOT%figures\arch_deeplearning_minh_hoa.png" ^
  "%ROOT%figures\arch_saferl_minh_hoa.png" ^
  "%ROOT%figures\arch_du_an_minh_hoa.png" ^
  "%ROOT%docs\TONG_HOP_SO_SANH_MO_HINH_DEEP_LEARNING.md" ^
  "%ROOT%figures\fig_dl_architectures_comparison.png" ^
  "%ROOT%docs\TONG_HOP_CHUAN_HOA_SONG_NGU_VA_KNOWLEDGE_GRAPH_NEO4J.md"

echo.
echo [DONE] Da mo du 10 tab. De ghim tab: nhan Ctrl+K roi Shift+Enter (hoac chuot phai vao tab -^> Pin).
endlocal
