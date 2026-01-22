#!/bin/bash
set -e

echo "================================================"
echo "Running QuizBuilder Pro Test Suite"
echo "================================================"

echo ""
echo "→ Running backend tests (mocked AI)..."
cd backend
source venv/bin/activate
pytest --cov=app --cov-report=term-missing --cov-report=html
coverage report --fail-under=85
cd ..

echo ""
echo "→ Running frontend type check..."
cd frontend
npm run type-check
cd ..

echo ""
echo "→ Running frontend unit tests..."
cd frontend
npm test -- --run
cd ..

echo ""
echo "================================================"
echo "✅ All tests passed!"
echo "================================================"
echo "Coverage report: backend/htmlcov/index.html"
