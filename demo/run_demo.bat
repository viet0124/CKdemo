@echo off
cd /d "%~dp0\.."
set FLAGS=--client.toolbarMode=minimal --server.headless=false --theme.base=light --theme.backgroundColor=#F3F5F2 --theme.secondaryBackgroundColor=#FFFFFF --theme.primaryColor=#14532D --theme.textColor=#1F2937
if exist ".venv\Scripts\streamlit.exe" (
    .venv\Scripts\streamlit.exe run demo\app.py %FLAGS%
) else (
    streamlit run demo\app.py %FLAGS%
)
