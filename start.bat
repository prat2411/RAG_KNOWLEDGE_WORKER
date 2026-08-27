@echo off
REM Quick startup script for RAG Knowledge Worker

echo.
echo ================================================
echo    RAG Knowledge Worker - Streamlit Frontend
echo ================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo ✓ Python found
echo.

REM Check if streamlit is installed
python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo ✓ Dependencies installed
    echo.
)

REM Check if rag_store.json exists
if not exist "rag_store.json" (
    echo Building knowledge store...
    python ingest.py
    echo ✓ Knowledge store built
    echo.
)

REM Start the app
echo Starting Streamlit app on http://localhost:8501
echo Press Ctrl+C to stop
echo.

python -m streamlit run frontend/app.py --server.port 8501

pause
