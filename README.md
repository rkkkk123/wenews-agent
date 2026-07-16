# WeNews AI — Weather & News Intelligence Agent

> *"Where the Sky Meets the News"*

An agentic AI platform that delivers real-time weather forecasts and curated news briefings, powered by **Mistral Medium 3.5** with autonomous tool orchestration via LangChain.

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│  Frontend (HTML / CSS / JS)                         │
│  • Glassmorphic UI with sky + newspaper backgrounds │
│  • Rich markdown rendering                          │
│  • Session-based chat with typing indicators        │
├─────────────────────────────────────────────────────┤
│  FastAPI Server (main.py)                           │
│  • POST /chat — agent inference endpoint            │
│  • GET  /health — operational health probe          │
│  • Session-scoped chat history                      │
├─────────────────────────────────────────────────────┤
│  LangChain AgentExecutor                            │
│  • Mistral Medium 3.5 LLM                          │
│  • Tool-calling agent with guardrails               │
├─────────────┬───────────────────────────┤           │
│  Weather    │  News                     │           │
│  Tool       │  Tool                     │           │
│  (OWM API)  │  (Tavily Search)          │           │
└─────────────┴───────────────────────────┘
```

## Quick Start

### 1. Clone & Setup

```bash
git clone <repo-url>
cd wenews-agent
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file:

```env
MISTRAL_API_KEY="your-mistral-key"
OPENWEATHERMAP_API_KEY="your-owm-key"
TAVILY_API_KEY="your-tavily-key"
```

### 3. Run

```bash
uvicorn main:app --reload --port 8000
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

## API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serve frontend |
| `/chat` | POST | Send message to agent |
| `/health` | GET | Health check |

### POST `/chat`

**Request:**
```json
{
    "message": "What's the weather in Tokyo?",
    "session_id": "optional-uuid"
}
```

**Response:**
```json
{
    "output": "## ⛅ Weather in Tokyo, JP\n...",
    "session_id": "uuid",
    "timestamp": "2026-07-16T10:00:00Z"
}
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| LLM | Mistral Medium 3.5 |
| Agent Framework | LangChain |
| Backend | FastAPI + Uvicorn |
| Weather Data | OpenWeatherMap API |
| News Search | Tavily Search API |
| Frontend | Vanilla HTML/CSS/JS |

## License

MIT
