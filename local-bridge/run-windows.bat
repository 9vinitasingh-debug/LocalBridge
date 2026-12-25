@echo off
cd /d "%~dp0"
echo ====================================
echo   local-bridge - Local LLM Ecosystem
echo ====================================
echo.
echo [1/3] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install from https://python.org
    pause
    exit /b 1
)

echo [2/3] Installing dependencies...
cd backend
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo WARNING: pip install had issues, trying anyway...
)

echo [3/3] Starting local-bridge backend...
set LLAMA_SERVER_BIN=./llama.cpp/llama-server
python -m uvicorn app.main:app --reload --port 8000
pause

