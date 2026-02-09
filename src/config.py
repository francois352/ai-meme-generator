"""Configuration module for AI Meme Generator.

Centralizes all model and agent settings as dataclasses,
replacing scattered hardcoded values throughout the codebase.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ModelConfig:
    """Configuration for a supported LLM provider."""

    name: str
    model_id: str
    env_var_name: str
    base_url: str | None = None
    temperature: float = 0.0
    supports_vision: bool = True


@dataclass
class AgentConfig:
    """Configuration for the browser-use agent."""

    max_actions_per_step: int = 5
    max_failures: int = 5
    max_steps: int = 30
    headless: bool = True


MODEL_REGISTRY: dict[str, ModelConfig] = {
    "Claude": ModelConfig(
        name="Claude",
        model_id="claude-sonnet-4-20250514",
        env_var_name="ANTHROPIC_API_KEY",
        supports_vision=True,
    ),
    "Deepseek": ModelConfig(
        name="Deepseek",
        model_id="deepseek-chat",
        env_var_name="DEEPSEEK_API_KEY",
        base_url="https://api.deepseek.com/v1",
        temperature=0.3,
        supports_vision=False,
    ),
    "OpenAI": ModelConfig(
        name="OpenAI",
        model_id="gpt-4o",
        env_var_name="OPENAI_API_KEY",
        temperature=0.0,
        supports_vision=True,
    ),
}
