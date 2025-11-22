#!/bin/bash

# Jarvis - Production server (no reload)

echo "🔮 Starting Jarvis Production Server..."
echo "📍 http://localhost:8000"
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Run uvicorn without reload, with 4 workers
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
