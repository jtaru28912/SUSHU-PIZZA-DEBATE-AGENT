"""Streamlit UI for the AutoGen debate demo."""

from __future__ import annotations

import streamlit as st

from src.agents import start_debate
from src.config import (
    APP_ICON,
    APP_TITLE,
    DEFAULT_MAX_ROUNDS,
    DEFAULT_MODEL_INDEX,
    DEFAULT_MODEL_OPTIONS,
    PAGE_LAYOUT,
    get_env_api_key,
    is_hugging_face_space,
    load_environment,
)
from src.logger import get_logger
from src.state import initialize_session_state, reset_debate

LOGGER = get_logger(__name__)


def _apply_styles() -> None:
    """Apply a lightweight custom theme to improve the app presentation."""
    st.markdown(
        """
<style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(255, 184, 77, 0.14), transparent 28%),
            radial-gradient(circle at top right, rgba(54, 162, 235, 0.12), transparent 30%),
            linear-gradient(180deg, #fffdf8 0%, #fff7f0 100%);
    }
    .hero-card, .panel-card {
        border: 1px solid rgba(28, 28, 28, 0.08);
        border-radius: 18px;
        padding: 1rem 1.1rem;
        background: rgba(255, 255, 255, 0.82);
        box-shadow: 0 10px 30px rgba(37, 41, 46, 0.08);
        backdrop-filter: blur(6px);
    }
    .speaker-card {
        border-radius: 16px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.8rem;
        background: #ffffff;
        border-left: 6px solid #f97316;
        box-shadow: 0 8px 22px rgba(15, 23, 42, 0.06);
    }
    .speaker-card.sushi {
        border-left-color: #0891b2;
    }
    .speaker-card.judge {
        border-left-color: #475569;
    }
    .speaker-name {
        font-weight: 700;
        margin-bottom: 0.35rem;
    }
    .caption-chip {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        background: #fff1e6;
        border: 1px solid rgba(249, 115, 22, 0.18);
        font-size: 0.85rem;
        margin-right: 0.45rem;
    }
</style>
        """,
        unsafe_allow_html=True,
    )


def _render_header() -> None:
    """Render the page title and application description."""
    st.markdown('<div class="hero-card">', unsafe_allow_html=True)
    st.title(f"{APP_ICON} {APP_TITLE}")
    st.markdown(
        """
Welcome to the AutoGen Agent ChatBot! This application creates a debate between
two agents on a given topic:

- **Pizza Lover**: Passionate advocate for pizza
- **Sushi Lover**: Passionate advocate for sushi
- **Judge Agent**: Facilitator who decides the winner

Watch as these agents engage in an intelligent conversation about which food is superior!
"""
    )
    environment_label = "Hugging Face Space" if is_hugging_face_space() else "Local environment"
    st.markdown(
        f'<span class="caption-chip">{environment_label}</span>'
        '<span class="caption-chip">Streamlit UI</span>'
        '<span class="caption-chip">AutoGen debate</span>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)


def _render_sidebar() -> tuple[str, str, int]:
    """Render the sidebar controls and return the selected configuration."""
    st.sidebar.header("Agent Configuration")

    env_api_key = get_env_api_key()
    entered_api_key = st.sidebar.text_input(
        "OpenAI API Key",
        type="password",
        help=(
            "Enter your OpenAI API key to enable the agents to communicate. "
            "On Hugging Face, you can also provide OPENAI_API_KEY as a Space Secret."
        ),
    )
    api_key = entered_api_key.strip() or env_api_key

    selected_model = st.sidebar.selectbox(
        "Select Model",
        DEFAULT_MODEL_OPTIONS,
        index=DEFAULT_MODEL_INDEX,
        help="Choose the language model for the agents to use in their conversation.",
    )

    max_rounds = st.sidebar.slider(
        "Maximum Debate Rounds",
        min_value=1,
        max_value=10,
        value=DEFAULT_MAX_ROUNDS,
        help="Set the maximum number of conversation rounds between the agents.",
    )

    if env_api_key and not entered_api_key.strip():
        st.sidebar.caption("Using OPENAI_API_KEY from the environment because the UI field is empty.")

    return api_key, selected_model, max_rounds


def _render_controls(api_key: str, model_name: str, max_rounds: int) -> None:
    """Render the debate control panel."""
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("Debate Controls")
    st.caption("Start the debate, inspect the transcript, and reset the state when needed.")

    if st.button(
        "Start Debate",
        type="primary",
        disabled=not api_key or st.session_state.debate_active,
    ):
        with st.spinner("Starting the debate... This may take a moment."):
            try:
                LOGGER.info(
                    "UI requested debate start with model=%s and max_rounds=%s.",
                    model_name,
                    max_rounds,
                )
                st.session_state.chat_history = start_debate(
                    api_key=api_key,
                    model_name=model_name,
                    max_rounds=max_rounds,
                )
                st.session_state.debate_active = True
                st.success("Debate completed successfully.")
            except Exception as exc:
                st.session_state.debate_active = False
                LOGGER.exception("UI failed to start the debate.")
                st.error("The debate could not be completed. Check the logs for more details.")
                st.exception(exc)

    if st.button(
        "Reset Debate",
        type="secondary",
        disabled=not st.session_state.debate_active,
    ):
        LOGGER.info("UI requested debate reset.")
        reset_debate()
        st.rerun()

    st.subheader("Agent Information")
    st.markdown(
        """
- **Pizza Lover**: Advocates for pizza, highlighting its versatility, flavors, and cultural significance
- **Sushi Lover**: Advocates for sushi, highlighting its freshness, craftsmanship, and culinary artistry
- **Judge Agent**: Oversees the debate, evaluating arguments and determining the superior food based on the points presented
"""
    )
    st.markdown("</div>", unsafe_allow_html=True)


def _render_chat_history() -> None:
    """Render the debate transcript using simple speaker labels."""
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("Debate Conversation")

    if not st.session_state.chat_history:
        st.info("Click 'Start Debate' to see the agents engage in a conversation about which food is superior!")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    speaker_labels = {
        "Pizza_Lover": "Pizza Lover",
        "Sushi_Lover": "Sushi Lover",
        "Judge_Agent": "Judge Agent",
    }
    speaker_styles = {
        "Pizza_Lover": "speaker-card",
        "Sushi_Lover": "speaker-card sushi",
        "Judge_Agent": "speaker-card judge",
    }

    for message in st.session_state.chat_history:
        speaker = message.get("name", "Unknown")
        content = message.get("content", "")
        label = speaker_labels.get(speaker, speaker)
        card_class = speaker_styles.get(speaker, "speaker-card")
        st.markdown(
            f"""
<div class="{card_class}">
    <div class="speaker-name">{label}</div>
    <div>{content}</div>
</div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)


def _render_footer(api_key: str) -> None:
    """Render footer content and API key reminder."""
    st.markdown("---")
    st.markdown("Made with AutoGen and Streamlit.")

    if not api_key:
        st.warning(
            "Please enter your OpenAI API key in the sidebar or set "
            "OPENAI_API_KEY in your environment to start the debate."
        )


def run_app() -> None:
    """Run the Streamlit application."""
    load_environment()
    st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout=PAGE_LAYOUT)
    initialize_session_state()
    _apply_styles()

    _render_header()
    api_key, model_name, max_rounds = _render_sidebar()

    controls_column, conversation_column = st.columns([1, 2])
    with controls_column:
        _render_controls(api_key=api_key, model_name=model_name, max_rounds=max_rounds)
    with conversation_column:
        _render_chat_history()

    _render_footer(api_key=api_key)
