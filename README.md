# AIStockSelection

**TradingHive AI** — A Multi-Agent Consensus Engine for Indian Equity Markets.

## Overview

This project uses a **6-agent LangGraph architecture** where specialized AI agents debate and cross-question each other to produce a final stock trading recommendation (BUY / SELL / HOLD) with conviction scores, entry zones, targets, and stop-losses.

**Live market data** is fetched from **Google Finance** so agents always work with real, current stock prices — no hallucinated numbers.

## Architecture

| Agent | Role | Responsibility |
|-------|------|----------------|
| Agent 1 | Results Fetcher | Quarterly/annual earnings analysis |
| Agent 2 | Analyst Rater | Weighted conviction scoring (0-10) |
| Agent 3 | Institutions | Institutional research aggregation |
| Agent 4 | Macro Intel | Geopolitical & macro risk assessment |
| Agent 5 | Orchestrator | Debate moderator & final verdict |
| Agent 6 | Executor | Pre-trade revalidation & mock broker execution |

## Tech Stack

- **Frontend**: React + Vite (SSE streaming, real-time agent visualisation)
- **Backend**: FastAPI + LangGraph + NVIDIA LLM (OpenAI-compatible)
- **Market Data**: Google Finance (real-time scraping)

## Setup

### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# Add your NVIDIA API key to .env
uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** to use the app.

## Environment Variables

Create `backend/.env`:
```
NVIDIA_API_KEY=your_nvidia_api_key_here
```

## License

MIT
