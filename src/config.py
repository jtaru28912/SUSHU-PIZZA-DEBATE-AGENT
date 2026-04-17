"""Configuration helpers for local and hosted deployments."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

APP_TITLE = "AutoGen Agent ChatBot"
APP_ICON = "🤖"
PAGE_LAYOUT = "wide"

DEFAULT_MODEL_OPTIONS = ["gpt-4o-mini", "gpt-4", "gpt-3.5-turbo"]
DEFAULT_MODEL_INDEX = 0
DEFAULT_MAX_ROUNDS = 5
ENV_API_KEY_NAME = "OPENAI_API_KEY"
LOG_LEVEL_NAME = "LOG_LEVEL"
DEFAULT_LOG_LEVEL = "INFO"
LOG_DIR = Path("logs")
LOG_FILE_NAME = "app.log"


def load_environment() -> None:
    """Load local environment variables without affecting hosted deployments."""
    env_path = Path(".env")
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)


def get_env_api_key() -> str:
    """Return the API key from the environment if one is available."""
    return os.getenv(ENV_API_KEY_NAME, "").strip()


def get_log_level() -> str:
    """Return the configured log level for the application logger."""
    return os.getenv(LOG_LEVEL_NAME, DEFAULT_LOG_LEVEL).strip().upper()


def is_hugging_face_space() -> bool:
    """Detect whether the app is running inside a Hugging Face Space."""
    return bool(os.getenv("SPACE_ID"))


def ensure_log_directory() -> Path:
    """Create the local log directory if it does not exist."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    return LOG_DIR
