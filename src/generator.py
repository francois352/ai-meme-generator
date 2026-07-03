"""Core meme generation logic.

Handles LLM initialization, browser-use agent orchestration,
and meme URL extraction from agent results.
"""

from __future__ import annotations

import logging
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from langchain_anthropic import ChatAnthropic
    from langchain_openai import ChatOpenAI

from src.config import MODEL_REGISTRY, AgentConfig

logger = logging.getLogger("meme_generator")


def create_llm(
    model_choice: str,
    api_key: str,
) -> ChatOpenAI | ChatAnthropic:
    """Create the appropriate LangChain LLM based on the selected model."""
    from langchain_anthropic import ChatAnthropic
    from langchain_openai import ChatOpenAI

    config = MODEL_REGISTRY[model_choice]

    if model_choice == "Claude":
        return ChatAnthropic(
            model=config.model_id,
            api_key=api_key,
        )

    kwargs: dict = {
        "model": config.model_id,
        "api_key": api_key,
        "temperature": config.temperature,
    }
    if config.base_url:
        kwargs["base_url"] = config.base_url

    return ChatOpenAI(**kwargs)


def extract_meme_image_url(text: str | None) -> str | None:
    """Extract a meme image URL from agent output text.

    Handles two imgflip URL formats:
      - Direct image: https://i.imgflip.com/abc123.jpg
      - Page URL:     https://imgflip.com/i/abc123 (converted to image URL)
    """
    if not text:
        return None

    # Try direct image URL first
    direct_match = re.search(r"https://i\.imgflip\.com/(\w+)\.\w+", text)
    if direct_match:
        return direct_match.group(0)

    # Try page URL and convert to image URL
    page_match = re.search(r"https://(?:www\.)?imgflip\.com/i/(\w+)", text)
    if page_match:
        meme_id = page_match.group(1)
        return f"https://i.imgflip.com/{meme_id}.jpg"

    return None


TASK_TEMPLATE = (
    "You are a meme generator expert. Generate a meme for the following idea.\n"
    "1. Go to https://imgflip.com/memetemplates\n"
    "2. Click the Search bar and search for ONE MAIN ACTION VERB "
    "(like 'bully', 'laugh', 'cry') from this query: '{query}'\n"
    "3. Choose a meme template that metaphorically fits: '{query}'\n"
    "   by clicking the 'Add Caption' button below it\n"
    "4. Write a Top Text (setup/context) and Bottom Text (punchline/outcome) "
    "related to '{query}'.\n"
    "5. Check the preview - make sure it is funny and meaningful. "
    "Adjust text directly if needed.\n"
    "6. If the meme text does not make sense, retry with different text.\n"
    "7. Click the 'Generate Meme' button to generate the meme.\n"
    "8. Copy the image link and return it as your final output.\n"
)


async def generate_meme(
    query: str,
    model_choice: str,
    api_key: str,
    agent_config: AgentConfig | None = None,
) -> str | None:
    """Generate a meme by orchestrating a browser-use agent.

    Returns the direct image URL on success, or None on failure.
    """
    if agent_config is None:
        agent_config = AgentConfig()

    logger.info("Starting meme generation | model=%s | query=%s", model_choice, query)

    from browser_use import Agent, Browser

    llm = create_llm(model_choice, api_key)
    config = MODEL_REGISTRY[model_choice]
    task_description = TASK_TEMPLATE.format(query=query)

    browser = Browser(headless=agent_config.headless)

    agent = Agent(
        task=task_description,
        llm=llm,
        browser=browser,
        max_actions_per_step=agent_config.max_actions_per_step,
        max_failures=agent_config.max_failures,
        use_vision=config.supports_vision,
    )

    try:
        history = await agent.run(max_steps=agent_config.max_steps)

        final_result = history.final_result()
        logger.info(
            "Agent completed | steps=%d | has_errors=%s",
            history.number_of_steps(),
            history.has_errors(),
        )

        meme_url = extract_meme_image_url(final_result)
        if meme_url:
            logger.info("Meme generated successfully | url=%s", meme_url)
        else:
            logger.warning("Could not extract meme URL from agent result")
        return meme_url
    except Exception:
        logger.exception("Meme generation failed")
        raise
    finally:
        await browser.kill()
