"""
FastAPI server for Courage Is Calling Chatbot (Jarvis API)
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import yaml
import os

from src.chat.chat_engine import ChatEngine


# =========================
# LOAD CONFIG SAFELY
# =========================
CONFIG_PATH = os.path.join("config", "config.yaml")

if not os.path.exists(CONFIG_PATH):
    raise FileNotFoundError(f"Config not found at {CONFIG_PATH}")

with open(CONFIG_PATH, "r") as f:
    config = yaml.safe_load(f)


# =========================
# INIT APP
# =========================
app = FastAPI(
    title="Courage Is Calling API",
    description="Jarvis-compatible chatbot API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# LAZY CHAT ENGINE
# =========================
chat_engine = None


def get_engine():
    global chat_engine
    if chat_engine is None:
        chat_engine = ChatEngine(
            model_path=config["training"]["output_dir"],
            base_model=config["model"]["name"]
        )
    return chat_engine


# =========================
# REQUEST MODELS
# =========================
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str
    book: str


# =========================
# CHAT ENDPOINT
# =========================
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    try:
        engine = get_engine()

        session_id = request.session_id

        if not session_id:
            session_id = engine.session_manager.create_session()

        result = engine.generate_response(
            session_id=session_id,
            user_input=request.message
        )

        return ChatResponse(
            response=result["response"],
            session_id=session_id,
            book="courage_is_calling"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Chat error: {str(e)}"
        )


# =========================
# SESSION HISTORY
# =========================
@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    try:
        engine = get_engine()
        return {
            "session_id": session_id,
            "messages": engine.session_manager.get_messages(session_id)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {
        "message": "Courage Is Calling Chatbot API is running",
        "routes": ["/chat", "/health", "/sessions/{session_id}"]
    }
# =========================
# HEALTH CHECK
# =========================
@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "model": "LoRA + Qwen",
        "book": "courage_is_calling"
    }


# =========================
# RUN SERVER (FIXED)
# =========================
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=config["api"]["host"],
        port=config["api"]["port"]
    )