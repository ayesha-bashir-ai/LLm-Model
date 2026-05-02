"""
Tests for Session Management and Get All Sessions functionality
"""

import pytest
import sys
import os
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from src.chat.session_manager import SessionManager


class TestSessionManager:

    def setup_method(self):
        """Setup before each test"""
        self.test_file = "test_sessions.json"
        self.manager = SessionManager(sessions_file=self.test_file)
        self.manager.clear_all_sessions()

    def teardown_method(self):
        """Cleanup after each test"""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    # -----------------------
    # CREATE SESSION
    # -----------------------
    def test_create_session(self):
        session_id = self.manager.create_session()

        assert session_id is not None
        assert session_id in self.manager.sessions
        assert len(session_id) == 8

    # -----------------------
    # EMPTY SESSIONS
    # -----------------------
    def test_get_all_sessions_empty(self):
        sessions = self.manager.get_all_sessions()

        assert isinstance(sessions, list)
        assert len(sessions) == 0

    # -----------------------
    # MULTIPLE SESSIONS
    # -----------------------
    def test_get_all_sessions_with_data(self):

        s1 = self.manager.create_session("Chat 1")
        s2 = self.manager.create_session("Chat 2")
        s3 = self.manager.create_session("Chat 3")

        self.manager.add_message(s1, "user", "Hello")
        self.manager.add_message(s1, "assistant", "Hi")

        sessions = self.manager.get_all_sessions()

        assert len(sessions) == 3

        # should include preview
        assert "preview" in sessions[0]

    # -----------------------
    # SUMMARY
    # -----------------------
    def test_get_sessions_summary(self):

        self.manager.create_session("A")
        self.manager.create_session("B")

        summary = self.manager.get_sessions_summary()

        assert len(summary) == 2
        assert "message_count" in summary[0]

    # -----------------------
    # SEARCH
    # -----------------------
    def test_search_sessions(self):

        self.manager.create_session("Courage Chat")
        self.manager.create_session("Fear Chat")

        results = self.manager.search_sessions("courage")

        assert len(results) == 1

    # -----------------------
    # DELETE
    # -----------------------
    def test_delete_session(self):

        sid = self.manager.create_session()

        assert self.manager.get_session(sid) is not None

        self.manager.delete_session(sid)

        assert self.manager.get_session(sid) is None

    # -----------------------
    # COUNT
    # -----------------------
    def test_session_count(self):

        assert self.manager.get_session_count() == 0

        self.manager.create_session()
        self.manager.create_session()

        assert self.manager.get_session_count() == 2


# -----------------------
# API TEST (SAFE VERSION)
# -----------------------
class TestSessionsAPI:

    def test_api_function_exists(self):
        """Only checks API function exists (safe test)"""
        from src.api.server import app
        assert app is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])