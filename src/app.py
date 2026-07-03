"""AI Meme Generator Agent - Streamlit Application.

Entry point for the Streamlit web app. Orchestrates the UI,
LLM selection, and browser-use agent for meme generation.
"""

from __future__ import annotations

import asyncio
import logging

import nest_asyncio
import streamlit as st
from dotenv import load_dotenv

from src.config import AgentConfig
from src.generator import generate_meme
from src.ui import inject_css, render_meme_history, render_meme_result, render_sidebar

# Patch asyncio to allow nested event loops (required for Streamlit)
nest_asyncio.apply()

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def main() -> None:
    """Main Streamlit application."""
    st.set_page_config(
        page_title="AI Meme Generator",
        page_icon="🥸",
        layout="centered",
    )

    inject_css()

    st.title("🥸 AI Meme Generator Agent")
    st.info(
        "This AI browser agent automates meme creation on imgflip.com. "
        "Select a model, enter your API key, describe your meme idea, "
        "and let the agent do the rest!"
    )

    # Render sidebar and get user selections
    model_choice, api_key, max_failures, max_steps, headless = render_sidebar()

    # Main content
    st.markdown(
        '<p class="header-text">Describe Your Meme Concept</p>',
        unsafe_allow_html=True,
    )

    query = st.text_input(
        "Meme Idea Input",
        placeholder=(
            "Example: 'Developers debugging at 3am while the bug was a "
            "missing semicolon'"
        ),
        label_visibility="collapsed",
    )

    if st.button("Generate Meme 🚀", type="primary"):
        if not api_key:
            st.warning(f"Please provide the {model_choice} API key.")
            st.stop()
        if not query:
            st.warning("Please enter a meme idea.")
            st.stop()

        agent_config = AgentConfig(
            max_failures=max_failures,
            max_steps=max_steps,
            headless=headless,
        )

        with st.status(
            f"Generating meme with {model_choice}...", expanded=True
        ) as status:
            st.write("Initializing browser and LLM...")

            try:
                st.write("Agent is browsing imgflip.com to create your meme...")
                meme_url = asyncio.run(
                    generate_meme(query, model_choice, api_key, agent_config)
                )

                if meme_url:
                    status.update(label="Meme generated!", state="complete")
                    render_meme_result(meme_url, query)
                else:
                    status.update(label="Generation failed", state="error")
                    st.error(
                        "Failed to generate meme. "
                        "Try a different prompt or check the logs."
                    )
            except Exception as e:
                status.update(label="Error occurred", state="error")
                st.error(f"Error: {e}")
                st.info(
                    "Tip: Ensure your API key is valid and you have access "
                    "to the selected model."
                )

    # Show history of previously generated memes
    render_meme_history()


if __name__ == "__main__":
    main()
