"""
logger_setup.py — Logger factory.
Dual output: file handler (DEBUG) + console handler (INFO).
"""

import logging
import sys


_LOG_FILE = "automation_log.txt"
_FORMAT   = "%(asctime)s | %(levelname)-8s | %(message)s"
_DATEFMT  = "%Y-%m-%d %H:%M:%S"

# Keep track of loggers already configured to avoid duplicate handlers.
_configured: set[str] = set()


def get_logger(name: str) -> logging.Logger:
    """
    Create (or retrieve) a named logger with:
      • FileHandler  → automation_log.txt at DEBUG level
      • StreamHandler → stdout at INFO level
    """
    logger = logging.getLogger(name)

    if name in _configured:
        return logger

    logger.setLevel(logging.DEBUG)  # Capture everything; handlers filter by level.

    formatter = logging.Formatter(fmt=_FORMAT, datefmt=_DATEFMT)

    # --- File handler ---
    file_handler = logging.FileHandler(_LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # --- Console handler ---
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    # Prevent propagation to the root logger (avoids duplicate output).
    logger.propagate = False

    _configured.add(name)
    return logger
