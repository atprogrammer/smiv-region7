#!/bin/bash
# ==============================================================================
# SVIRS Local Development Runner
# Starts both FastAPI Backend (port 8000) and Nuxt 3 Frontend (port 3000)
# ==============================================================================

echo "🚀 กำลังเริ่มระบบ SVIRS สำหรับการพัฒนาในเครื่อง (Local Dev)..."

# 1. Start FastAPI Backend in background
echo "📦 กำลังรัน FastAPI Backend บนพอร์ต 8000..."
export PYTHONPATH="$(pwd)/backend"
./backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload &
BACKEND_PID=$!

# Trap Ctrl+C to terminate both servers
trap "echo '🛑 กำลังหยุดระบบ...'; kill $BACKEND_PID 2>/dev/null; exit 0" SIGINT SIGTERM

sleep 2

# 2. Start Nuxt Frontend
echo "🌐 กำลังรัน Nuxt 3 Frontend บนพอร์ต 3000..."
cd frontend && npm run dev

# Wait for backend
wait $BACKEND_PID
