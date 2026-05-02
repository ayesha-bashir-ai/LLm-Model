from fastapi import APIRouter
from src.chat.session_manager import SessionManager

router = APIRouter()
session_manager = SessionManager()

@router.post("/chat")
def chat(data: dict):
    message = data["message"]
    session_id = data.get("session_id")

    # create session if not exists
    if not session_id:
        session_id = session_manager.create_session()

    # store user message
    session_manager.add_message(session_id, "user", message)

    # fake AI response (later replace with your model)
    response = f"AI (Courage Book): {message}"

    # store AI response
    session_manager.add_message(session_id, "assistant", response)

    return {
        "response": response,
        "session_id": session_id,
        "status": "success"
    }