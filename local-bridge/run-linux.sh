#!/bin/bash
cd "$(dirname "$0")"
echo "===================================="
echo "  local-bridge - Local LLM Ecosystem"
echo "===================================="
echo ""
echo "[1/3] Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 not found. Install: sudo apt install python3 python3-pip"
    exit 1
fi

echo "[2/3] Installing dependencies..."
cd backend
pip3 install -r requirements.txt

echo "[3/3] Starting local-bridge backend..."
export LLAMA_SERVER_BIN="./llama.cpp/llama-server"
python3 -m uvicorn app.main:app --reload --port 8000

