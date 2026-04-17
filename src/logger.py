"""Application logging helpers."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from src.config import LOG_FILE_NAME, ensure_log_directory, get_log_level

LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def configure_logging() -> None:
    """Configure console and file logging once per process."""
    root_logger = logging.getLogger()
    if root_logger.handlers:
        return

    log_directory = ensure_log_directory()
    log_path = log_directory / LOG_FILE_NAME
    log_level_name = get_log_level()
    log_level = getattr(logging, log_level_name, logging.INFO)

    formatter = logging.Formatter(LOG_FORMAT)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    root_logger.setLevel(log_level)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """Return a named application logger."""
    return logging.getLogger(name)
