# Jarvis - Vedic Astrology API
# Quick command reference (like npm scripts)

.PHONY: help dev start install test clean

help:
	@echo "🔮 Jarvis - Vedic Astrology API"
	@echo ""
	@echo "Available commands:"
	@echo "  make dev      - Start development server (auto-reload)"
	@echo "  make start    - Start production server"
	@echo "  make install  - Install all dependencies"
	@echo "  make test     - Run tests"
	@echo "  make clean    - Clean cache and temp files"
	@echo ""

dev:
	@echo "🔮 Starting Jarvis Development Server..."
	@echo "📍 http://localhost:8000"
	@echo "📚 API Docs: http://localhost:8000/docs"
	@echo ""
	@./dev.sh

start:
	@./start.sh

install:
	@echo "📦 Installing dependencies..."
	@pip install -r requirements.txt
	@pip install google-genai
	@echo "✅ Dependencies installed!"

test:
	@echo "🧪 Running tests..."
	@pytest tests/ -v

clean:
	@echo "🧹 Cleaning cache files..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "✅ Clean complete!"
