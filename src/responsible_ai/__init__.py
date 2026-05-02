"""
Responsible AI module - 6 Pillars for Courage Is Calling chatbot
"""

from src.responsible_ai.guardrails import ResponsibleAIGuard

# Core export
__all__ = ["ResponsibleAIGuard"]

# Optional metadata (useful for logging/debugging)
__version__ = "1.0.0"
__pillars__ = [
    "Fairness",
    "Reliability",
    "Transparency",
    "Safety",
    "Privacy",
    "Accountability"
]