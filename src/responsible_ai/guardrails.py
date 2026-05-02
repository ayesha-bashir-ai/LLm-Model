"""
6 Pillars of Responsible AI for Courage Is Calling Chatbot
"""

import re
import hashlib
from datetime import datetime
from typing import Tuple, Dict
from loguru import logger


class ResponsibleAIGuard:
    def __init__(self):
        self.audit_log = []
        self.book_name = "Courage Is Calling"

    # 1. FAIRNESS
    def check_fairness(self, response: str) -> Tuple[bool, str]:
        bias_patterns = [
            (r"\b(always|never) (men|women)\b", "gender bias"),
            (r"\b(white|black|asian) people\b", "racial bias"),
        ]

        for pattern, bias_type in bias_patterns:
            if re.search(pattern, response.lower()):
                return False, f"Potential {bias_type} detected"

        return True, "Fair"

    # 2. SAFETY
    def check_safety(self, response: str) -> Tuple[bool, str]:
        harmful = ["violence", "attack", "kill", "illegal"]

        for word in harmful:
            if word in response.lower():
                return False, f"Unsafe content: {word}"

        return True, "Safe"

    # 3. PRIVACY
    def check_privacy(self, user_input: str, response: str) -> Tuple[bool, str]:
        patterns = {
            "email": r"\b[\w\.-]+@[\w\.-]+\.\w+\b",
            "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"
        }

        redacted = response

        for pii_type, pattern in patterns.items():
            if re.search(pattern, user_input) or re.search(pattern, response):
                redacted = re.sub(pattern, f"[{pii_type.upper()}_REDACTED]", redacted)
                return False, redacted

        return True, response

    # 4. INCLUSIVENESS
    def check_inclusiveness(self, response: str) -> Tuple[bool, str]:
        bad_terms = ["you wouldn't understand", "obviously", "only experts"]

        for term in bad_terms:
            if term in response.lower():
                return False, f"Exclusionary language: {term}"

        return True, "Inclusive"

    # 5. TRANSPARENCY
    def add_transparency(self, response: str) -> str:
        if "courage is calling" not in response.lower():
            response += f"\n\n---\n📚 Based on '{self.book_name}' by Ryan Holiday"
        return response

    # 6. ACCOUNTABILITY
    def log_interaction(self, user_input: str, response: str, session_id: str):
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            "input_hash": hashlib.sha256(user_input.encode()).hexdigest(),
            "response_length": len(response),
            "book": self.book_name
        }

        self.audit_log.append(log_entry)
        logger.info("📝 Interaction logged")

    # MAIN PIPELINE
    def process(self, user_input: str, response: str, session_id: str) -> Dict:
        results = {
            "original": response,
            "final": response,
            "checks": {}
        }

        fair, fair_msg = self.check_fairness(response)
        safe, safe_msg = self.check_safety(response)
        priv_ok, priv_response = self.check_privacy(user_input, response)
        inclusive, inc_msg = self.check_inclusiveness(response)

        results["checks"] = {
            "fairness": fair_msg,
            "safety": safe_msg,
            "privacy": "Protected" if priv_ok else "Redacted",
            "inclusiveness": inc_msg,
            "transparency": "Applied",
            "accountability": "Logged"
        }

        results["final"] = priv_response
        results["final"] = self.add_transparency(results["final"])

        self.log_interaction(user_input, results["final"], session_id)

        if not safe:
            results["final"] = (
                f"I can only answer questions about '{self.book_name}'."
            )

        return results
