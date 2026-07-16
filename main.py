"""
WeNews AI — FastAPI Application Server.

Serves the agent chat API and the static frontend.
Manages per-session chat history with automatic cleanup.
"""

import logging
import uuid
from datetime import datetime, timezone
from collections import defaultdict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage

from src.agent import create_wenews_agent

# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(name)-20s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("wenews")

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI(
    title="WeNews AI Platform",
    description="Real-time weather and news intelligence powered by Mistral Medium 3.5",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------
agent = create_wenews_agent()

# Session-based chat history: { session_id: [messages] }
_sessions: dict[str, list] = defaultdict(list)

MAX_HISTORY_LENGTH = 20  # Keep last N messages per session


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))


class ChatResponse(BaseModel):
    output: str
    session_id: str
    timestamp: str


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/health")
async def health_check():
    """Lightweight health probe for monitoring."""
    return {
        "status": "healthy",
        "service": "wenews-ai",
        "version": "2.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Process a user message through the WeNews agent.

    Maintains per-session conversation history for contextual follow-ups.
    """
    session_id = request.session_id
    chat_history = _sessions[session_id]

    logger.info(
        "Session %s │ User: %s",
        session_id[:8],
        request.message[:80],
    )

    try:
        response = agent.invoke({
            "input": request.message,
            "chat_history": chat_history,
        })

        output = response.get("output", "I wasn't able to generate a response. Please try again.")

        # Append to session history
        chat_history.append(HumanMessage(content=request.message))
        chat_history.append(AIMessage(content=output))

        # Trim history to prevent unbounded growth
        if len(chat_history) > MAX_HISTORY_LENGTH * 2:
            _sessions[session_id] = chat_history[-MAX_HISTORY_LENGTH * 2:]

        logger.info(
            "Session %s │ Agent responded (%d chars)",
            session_id[:8],
            len(output),
        )

        return ChatResponse(
            output=output,
            session_id=session_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

    except Exception as e:
        logger.exception("Agent error in session %s", session_id[:8])
        raise HTTPException(
            status_code=500,
            detail="The agent encountered an error processing your request. Please try again.",
        )


# ---------------------------------------------------------------------------
# Static frontend
# ---------------------------------------------------------------------------
app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/")
async def serve_frontend():
    """Serve the main frontend application."""
    return FileResponse("frontend/index.html")