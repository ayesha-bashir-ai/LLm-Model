"""
Pytest configuration
"""
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chat.session_manager import SessionManager
from src.responsible_ai.guardrails import ResponsibleAIGuard
from src.training.data_preparation import BookDataProcessor


# =========================
# SAMPLE DATA
# =========================
@pytest.fixture
def sample_book_text():
    return """
    Courage Is Calling by Ryan Holiday.
    Courage is the foundation of all virtues.
    Without courage, nothing else matters.
    """


# =========================
# SESSION FIXTURE
# =========================
@pytest.fixture
def session_manager():
    return SessionManager()


# =========================
# RESPONSIBLE AI FIXTURE
# =========================
@pytest.fixture
def ai_guard():
    return ResponsibleAIGuard()


# =========================
# DATA PROCESSOR FIXTURE
# =========================
@pytest.fixture
def data_processor(tmp_path):
    # create temporary test file
    file_path = tmp_path / "test_book.txt"
    file_path.write_text(
        "Courage is important. Courage builds character."
    )

    return BookDataProcessor(
        book_path=str(file_path),
        config={}
    )