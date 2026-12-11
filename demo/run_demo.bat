@echo off
cd /d "%~dp0\.."
if exist ".venv\Scripts\streamlit.exe" (
    .venv\Scripts\streamlit.exe run demo\app.py --server.headless false
) else (
    streamlit run demo\app.py --server.headless false
)
