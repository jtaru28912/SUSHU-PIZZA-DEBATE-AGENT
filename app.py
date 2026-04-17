"""Primary application entrypoint for local and Hugging Face runs."""

from src.logger import configure_logging, get_logger
from src.ui import run_app

LOGGER = get_logger(__name__)


def main() -> None:
    """Start the Streamlit application."""
    configure_logging()
    LOGGER.info("Starting AutoGen Agent ChatBot application.")
    run_app()


if __name__ == "__main__":
    main()
