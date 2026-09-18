#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "=========================================================="
echo " Starting Healthcare RAG Backend Service (FastAPI)"
echo "=========================================================="

cd "${ROOT_DIR}"

if [ ! -d "backend/venv" ]; then
    echo "ERROR: Virtual environment backend/venv not found!"
    exit 1
fi

source backend/venv/bin/activate
export PYTHONPATH="${ROOT_DIR}/backend:${PYTHONPATH}"

echo "Checking Ollama connectivity at http://127.0.0.1:11434..."
if curl -s http://127.0.0.1:11434/api/tags | grep -q "qwen2.5:3b"; then
    echo "✓ Ollama server active with qwen2.5:3b loaded"
else
    echo "⚠ Warning: Ollama not reachable or qwen2.5:3b not found. Ensure ollama serve is running."
fi

echo "Launching FastAPI server on http://127.0.0.1:8000..."
exec uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --app-dir backend
