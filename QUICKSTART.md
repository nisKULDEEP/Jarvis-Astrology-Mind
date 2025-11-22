# Jarvis - Vedic Astrology API

Quick start guide for running the service.

## 🚀 Quick Start

### Development Mode (with auto-reload)
```bash
# Option 1: Using the dev script
./dev.sh

# Option 2: Using make (like npm run dev)
make dev

# Option 3: Direct uvicorn command
uvicorn main:app --reload
```

### Production Mode
```bash
# Option 1: Using the start script
./start.sh

# Option 2: Using make
make start

# Option 3: Direct uvicorn command
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 📋 Available Commands

| Command | Description | Similar to |
|---------|-------------|------------|
| `make dev` | Start dev server with auto-reload | `npm run dev` |
| `make start` | Start production server | `npm start` |
| `make install` | Install all dependencies | `npm install` |
| `make clean` | Clean cache files | `npm run clean` |
| `make help` | Show all commands | - |

## 🔧 Installation

```bash
# 1. Install dependencies
make install

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Start development server
make dev
```

## 📚 API Documentation

Once the server is running:
- **API Docs (Swagger)**: http://localhost:8000/docs
- **Alternative Docs (ReDoc)**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🛠️ Development Workflow

```bash
# Start dev server (auto-reloads on code changes)
make dev

# In another terminal, test the API
curl http://localhost:8000/health

# View logs in the dev server terminal
```

## 📦 Project Structure

```
jarvis/
├── main.py              # FastAPI application
├── middleware.py        # Authentication middleware
├── dev.sh              # Development server script
├── start.sh            # Production server script
├── Makefile            # Command shortcuts
├── requirements.txt    # Python dependencies
├── .env                # Environment variables
└── astro/             # Astrology modules
    ├── core/          # Core utilities
    ├── chart/         # Chart generation
    ├── matching/      # Kundli matching
    └── ai/            # AI features
```

## 🔑 Environment Variables

Required in `.env`:
```bash
INTERNAL_API_KEY=your_secret_key
GEMINI_API_KEY=your_gemini_api_key
REDIS_URL=redis://localhost:6379
```

## 🎯 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/v1/get_panchang` | POST | Get Panchang details |
| `/v1/get_chart` | POST | Generate birth chart |
| `/v1/get_remedies` | POST | Get astrological remedies |
| `/v1/get_dasha` | POST | Get Dasha periods |
| `/v1/match` | POST | Kundli matching (Guna Milan) |
| `/v1/match/full` | POST | Complete matching with AI summary |

All endpoints (except `/health`) require authentication:
```bash
-H "x-internal-api-key: your_secret_key"
```
