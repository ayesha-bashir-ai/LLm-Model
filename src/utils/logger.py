"""
Logging configuration (robust version)
"""

import sys
from pathlib import Path
from loguru import logger


def setup_logging(log_level: str = "INFO"):
    """Configure logging for the application"""

    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    # ⚠ Prevent duplicate handlers (important fix)
    if logger._core.handlers:
        logger.remove()

    # -----------------------------
    # CONSOLE LOGGING
    # -----------------------------
    logger.add(
        sys.stdout,
        format=(
            "<green>{time:HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan> - "
            "<level>{message}</level>"
        ),
        level=log_level,
        colorize=True
    )

    # -----------------------------
    # FILE LOGGING
    # -----------------------------
    logger.add(
        log_dir / "courage_chatbot_{time:YYYY-MM-DD}.log",
        format=(
            "{time:YYYY-MM-DD HH:mm:ss} | "
            "{level} | "
            "{name}:{function}:{line} | "
            "{message}"
        ),
        level="DEBUG",
        rotation="1 day",
        retention="30 days",
        compression="zip",   # saves disk space
        enqueue=True         # async logging (better performance)
    )

    # -----------------------------
    # ERROR LOG FILE (SEPARATE)
    # -----------------------------
    logger.add(
        log_dir / "errors.log",
        level="ERROR",
        format="{time} | {level} | {message} | {exception}",
        rotation="1 week",
        retention="4 weeks"
    )

    logger.info("📋 Logging system initialized")