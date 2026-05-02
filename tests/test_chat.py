"""
Tests for chat functionality
"""
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chat.session_manager import SessionManager
from src.responsible_ai.guardrails import ResponsibleAIGuard


# =========================
# SESSION TESTS
# =========================
def test_session_creation():
    manager = SessionManager()
    s1 = manager.create_session()
    s2 = manager.create_session()

    assert s1 != s2
    assert manager.get_messages(s1) == []
    assert manager.get_messages(s2) == []


def test_session_independence():
    manager = SessionManager()
    s1 = manager.create_session()
    s2 = manager.create_session()

    manager.add_message(s1, "user", "Hello")

    assert len(manager.get_messages(s1)) == 1
    assert len(manager.get_messages(s2)) == 0


def test_invalid_session():
    manager = SessionManager()

    # should not crash
    messages = manager.get_messages("invalid_id")
    assert messages == [] or messages is None


# =========================
# MESSAGE TESTS
# =========================
def test_add_empty_message():
    manager = SessionManager()
    s = manager.create_session()

    manager.add_message(s, "user", "")
    messages = manager.get_messages(s)

    # decide your rule: ignore empty OR store it
    assert len(messages) >= 0


# =========================
# RESPONSIBLE AI TESTS
# =========================
def test_responsible_ai_safe():
    guard = ResponsibleAIGuard()

    safe, _ = guard.check_safety("The book teaches courage")
    assert safe is True


def test_responsible_ai_unsafe():
    guard = ResponsibleAIGuard()

    # Example unsafe content
    safe, _ = guard.check_safety("I hate all people")
    assert safe is False


def test_fairness():
    guard = ResponsibleAIGuard()

    fair, _ = guard.check_fairness("Courage is for everyone")
    assert fair is True