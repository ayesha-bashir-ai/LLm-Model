"""
Independent chat session manager - no cross-chat history like ChatGPT
"""
import json
import uuid
from datetime import datetime
from typing import Dict, List
from pathlib import Path
from loguru import logger


class SessionManager:
    def __init__(self):
        self.sessions_file = Path("logs/chat_sessions.json")
        self.sessions_file.parent.mkdir(parents=True, exist_ok=True)
        self.sessions: Dict[str, dict] = self._load_sessions()

    def _load_sessions(self) -> Dict:
        if self.sessions_file.exists():
            try:
                with open(self.sessions_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {}
        return {}

    def _save_sessions(self):
        with open(self.sessions_file, "w", encoding="utf-8") as f:
            json.dump(self.sessions, f, indent=2)

    def create_session(self) -> str:
        """Create a completely new independent session"""
        session_id = str(uuid.uuid4())[:8]

        self.sessions[session_id] = {
            "id": session_id,
            "name": f"Chat {datetime.now().strftime('%H:%M')}",
            "created": datetime.now().isoformat(),
            "messages": []
        }

        self._save_sessions()
        logger.info(f"✨ Created new session: {session_id}")
        return session_id

    def add_message(self, session_id: str, role: str, content: str):
        """Add message to specific session only"""
        if session_id in self.sessions:
            self.sessions[session_id]["messages"].append({
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat()
            })
            self._save_sessions()

    def get_messages(self, session_id: str) -> List[dict]:
        """Get messages for a session"""
        return self.sessions.get(session_id, {}).get("messages", [])

    def get_all_sessions(self) -> List[dict]:
        """Sidebar session list"""
        sessions = list(self.sessions.values())
        sessions.sort(key=lambda x: x["created"], reverse=True)
        return sessions

    def delete_session(self, session_id: str):
        """Delete a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            self._save_sessions()
