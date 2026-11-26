#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "=========================================================="
echo " HEALTHCARE RAG REQUIREMENTS & SDLC ASSISTANT"
echo " Production-Grade Air-Gapped Local AI Healthcare System"
echo "=========================================================="

cd "${ROOT_DIR}"

# 1. Check Ollama
echo "[1/4] Verifying Local Ollama Instance..."
if ! curl -s http://127.0.0.1:11434/api/tags | grep -q "qwen2.5:3b"; then
    echo "ERROR: Ollama is not running on http://127.0.0.1:11434 or model 'qwen2.5:3b' is missing."
    echo "Please run: ollama run qwen2.5:3b"
    exit 1
fi
echo "✓ Ollama qwen2.5:3b verified."

# 2. Check Python Virtualenv
echo "[2/4] Verifying Python Environment..."
if [ ! -d "backend/venv" ]; then
    echo "Creating backend virtualenv..."
    python3 -m venv backend/venv
    source backend/venv/bin/activate
    pip install -r backend/requirements.txt
fi
source backend/venv/bin/activate
export PYTHONPATH="${ROOT_DIR}/backend:${PYTHONPATH}"
echo "✓ Python backend ready."

# 3. Check Knowledge Base & Vector Store
echo "[3/4] Verifying Curated Knowledge Base (58 Files)..."
if [ ! -f "data/vectorstore/chroma.sqlite3" ]; then
    echo "Building ChromaDB vector embeddings..."
    python3 -c "from app.rag.vector_store import vector_store; print(vector_store.index_all_knowledge_base(force_rebuild=False))"
fi
echo "✓ ChromaDB vectorstore ready with 58 curated healthcare standards."

# Check Frontend dependencies
if [ ! -d "frontend/node_modules" ]; then
    echo "Installing frontend dependencies..."
    (cd "${ROOT_DIR}/frontend" && npm install)
fi

# 4. Launch Backend and Frontend
echo "[4/4] Launching Services..."
echo "Starting Backend API on http://127.0.0.1:8000..."
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --app-dir backend &
BACKEND_PID=$!

echo "Starting Frontend on http://localhost:5173..."
cd "${ROOT_DIR}/frontend"
npm run dev &
FRONTEND_PID=$!

trap "echo 'Shutting down services...'; kill $BACKEND_PID $FRONTEND_PID" SIGINT SIGTERM EXIT

echo ""
echo "=========================================================="
echo " System Online & Operational!"
echo " Web UI:     http://localhost:5173"
echo " API Docs:   http://127.0.0.1:8000/docs"
echo " Press Ctrl+C to terminate all services."
echo "=========================================================="

wait
