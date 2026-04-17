"""Session state helpers."""

from __future__ import annotations

import streamlit as st


def initialize_session_state() -> None:
    """Ensure required session keys exist."""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "debate_active" not in st.session_state:
        st.session_state.debate_active = False


def reset_debate() -> None:
    """Clear the debate results and reset the app state."""
    st.session_state.chat_history = []
    st.session_state.debate_active = False
