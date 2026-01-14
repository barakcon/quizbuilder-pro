#!/bin/bash
set -e

echo "🚀 Starting QuizBuilder Pro on http://localhost:8000"
echo ""

# Navigate to project root
cd "$(dirname "$0")"

# Build frontend
echo "📦 Building frontend..."
cd frontend
if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install
fi
npm run build
echo "✅ Frontend built successfully"
echo ""

# Start backend
echo "🔧 Starting backend server..."
cd ../backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

echo ""
echo "✅ Server running at http://localhost:8000"
echo "📚 API docs at http://localhost:8000/api/docs"
