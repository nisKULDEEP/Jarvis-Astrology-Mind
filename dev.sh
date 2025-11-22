#!/bin/bash

# Jarvis - Vedic Astrology API Service
# Development server with auto-reload

echo "🔮 Starting Jarvis Development Server..."
echo "📍 http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Run uvicorn with reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000
