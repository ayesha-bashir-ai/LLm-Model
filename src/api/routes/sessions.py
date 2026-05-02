from fastapi import APIRouter
from src.chat.session_manager import SessionManager

router = APIRouter()
session_manager = SessionManager()

@router.get("/sessions")
def get_sessions():
    return session_manager.get_sessions_summary()

@router.get("/sessions/{session_id}")
def get_session(session_id: str):
    return session_manager.get_messages(session_id)

@router.post("/sessions/new")
def new_session():
    return {"session_id": session_manager.create_session()}