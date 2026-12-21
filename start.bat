@echo off
REM Installs the packages if needed, then starts the web UI.
python -c "import streamlit, chromadb, fastembed" >nul 2>&1
if errorlevel 1 pip install -r requirements.txt
python run_frontend.py
pause
