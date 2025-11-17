"""
Logging utility for the RAG Document Assistant.

FILE PURPOSE:
Provides structured logging with Loguru for better debugging and monitoring.
Replaces Python's standard logging with a more developer-friendly interface.

DESIGN DECISIONS:
- Loguru over standard logging: Better defaults, simpler API, automatic formatting
- Dual handlers: Console (colored, human-readable) + File (plain, machine-readable)
- Auto-rotation: 10MB files to prevent disk space issues
- Compression: Old logs compressed to .zip to save space
"""

import sys
from pathlib import Path
from typing import Optional

from loguru import logger

from src.config import settings


def setup_logger(
    log_file: Optional[str] = None,
    log_level: Optional[str] = None,
    rotation: str = "10 MB",
    retention: str = "1 week",
) -> None:
    """
    Configure the application logger with dual handlers.

    DESIGN RATIONALE:
    - Console handler: Human-readable with colors for development
    - File handler: Plain text for production log analysis
    - Auto-rotation: Prevents single log files from growing too large
    - Compression: Saves disk space for archived logs

    Args:
        log_file: Path to log file. If None, uses default logs/app.log
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        rotation: When to rotate log files (e.g., "10 MB", "1 day")
        retention: How long to keep log files (e.g., "1 week", "30 days")
    """
    # Remove default handler (Loguru adds one by default)
    logger.remove()

    # Use configured log level or default
    level = log_level or settings.log_level

    # Console handler with custom format
    logger.add(
        sys.stderr,
        level=level,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        ),
        colorize=True,
    )

    # File handler if log file specified
    if log_file or settings.log_level == "DEBUG":
        log_path = Path(log_file or "logs/app.log")
        log_path.parent.mkdir(exist_ok=True, parents=True)

        logger.add(
            str(log_path),
            level=level,
            format=(
                "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
                "{name}:{function}:{line} | {message}"
            ),
            rotation=rotation,
            retention=retention,
            compression="zip",
        )

    logger.info(f"Logger initialized with level: {level}")


# Initialize logger on module import
setup_logger()


def get_logger(name: str):
    """
    Get a logger instance for a specific module.

    Args:
        name: Name of the module (usually __name__)

    Returns:
        Logger instance
    """
    return logger.bind(name=name)


# Export logger for direct use
__all__ = ["logger", "get_logger", "setup_logger"]
