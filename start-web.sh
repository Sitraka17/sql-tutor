#!/bin/bash

# Start backend and frontend concurrently

echo "🚀 Starting SQL Tutor Web Application..."

# Start backend
echo "📡 Starting FastAPI backend on port 8000..."
cd /workspaces/sql-tutor/backend
pip install -q -r requirements.txt
python main.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 2

# Start frontend
echo "🎨 Starting React frontend on port 3000..."
cd /workspaces/sql-tutor/frontend
npm install -q 2>/dev/null || true
npm run dev &
FRONTEND_PID=$!

echo ""
echo "✅ SQL Tutor is running!"
echo "  📱 Frontend: http://localhost:3000"
echo "  📡 Backend API: http://localhost:8000"
echo "  📚 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers..."

# Handle exit
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT INT TERM
wait
