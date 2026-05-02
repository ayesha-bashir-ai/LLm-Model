"""
Utility module for Courage Is Calling chatbot
Handles logging, configuration, and shared helpers
"""

from src.utils.logger import setup_logging
from src.utils.config import ConfigManager

# Public API
__all__ = ["setup_logging", "ConfigManager"]

# Metadata
__version__ = "1.0.0"
__components__ = ["logging", "configuration"]