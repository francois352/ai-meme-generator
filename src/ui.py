"""Streamlit UI components for the meme generator.

Separates presentation logic from business logic for cleaner architecture.
"""

from __future__ import annotations

import os
from datetime import datetime

import requests
import streamlit as st

from src.config import MODEL_REGISTRY


def inject_css() -> None:
    """Inject custom CSS styles into the Streamlit page."""
    st.markdown(
        """
        <style>
            .sidebar-header {
                font-size: 1.2rem;
                font-weight: 600;
                color: #FF4B4B;
                margin-bottom: 0.5rem;
            }
            .header-text {
                font-size: 1.1rem;
                font-weight: 500;
                margin-bottom: 0.3rem;
            }
            .meme-history-item {
                border: 1px solid #333;
                border-radius: 8px;
                padding: 0.5rem;
                margin-bottom: 0.5rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> tuple[str, str, int, int, bool]:
    """Render the sidebar with model selection and settings.

    Returns:
        Tuple of (model_choice, api_key, max_failures, max_steps, headless).
    """
    with st.sidebar:
        st.markdown(
            '<p class="sidebar-header">Model Configuration</p>',
            unsafe_allow_html=True,
        )

        model_choice = st.selectbox(
            "Select AI Model",
            list(MODEL_REGISTRY.keys()),
            index=0,
            help="Choose which LLM to use for meme generation",
        )

        config = MODEL_REGISTRY[model_choice]
        default_key = os.getenv(config.env_var_name, "")

        api_key = st.text_input(
            f"{model_choice} API Key",
            value=default_key,
            type="password",
            help=f"Set via {config.env_var_name} in .env or enter here",
        )

        with st.expander("Advanced Settings"):
            max_failures = st.slider(
                "Max retries on failure",
                min_value=1,
                max_value=15,
                value=5,
                help="How many times the agent retries before giving up",
            )
            max_steps = st.slider(
                "Max browser steps",
                min_value=5,
                max_value=100,
                value=30,
                help="Maximum number of browser steps per generation",
            )
            headless = st.checkbox(
                "Run browser headless",
                value=True,
                help="Uncheck to see the browser window (useful for debugging)",
            )

    return model_choice, api_key, max_failures, max_steps, headless


def render_meme_result(meme_url: str, query: str) -> None:
    """Display the generated meme with preview, link, and download button."""
    st.success("Meme Generated Successfully!")
    st.image(meme_url, caption="Generated Meme", use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"[Open in ImgFlip]({meme_url})")
    with col2:
        try:
            response = requests.get(meme_url, timeout=10)
            if response.status_code == 200:
                st.download_button(
                    label="Download Meme",
                    data=response.content,
                    file_name="meme.jpg",
                    mime="image/jpeg",
                )
        except requests.RequestException:
            st.warning(
                "Meme generated, but the download button could not be prepared. "
                "Use the ImgFlip link instead."
            )

    # Save to session history
    if "meme_history" not in st.session_state:
        st.session_state.meme_history = []

    st.session_state.meme_history.append(
        {
            "query": query,
            "url": meme_url,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
        }
    )


def render_meme_history() -> None:
    """Display previously generated memes from session state."""
    if "meme_history" not in st.session_state or not st.session_state.meme_history:
        return

    st.divider()
    st.subheader("Meme History")

    for item in reversed(st.session_state.meme_history):
        with st.expander(f"{item['timestamp']} - {item['query'][:60]}..."):
            st.image(item["url"], use_container_width=True)
            st.markdown(f"[Open in ImgFlip]({item['url']})")
