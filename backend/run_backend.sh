#!/bin/bash
# Backend startup script

echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "Starting FastAPI backend on http://localhost:8000"
echo "API documentation available at http://localhost:8000/docs"
echo "Alternative docs at http://localhost:8000/redoc"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
