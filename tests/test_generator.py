"""Tests for async meme generation orchestration."""

from __future__ import annotations

import asyncio
import sys
from types import SimpleNamespace

from src.config import AgentConfig
from src.generator import generate_meme


class _FakeChatOpenAI:
    def __init__(self, **kwargs):
        self.kwargs = kwargs


class _FakeBrowser:
    def __init__(self, headless):
        self.headless = headless
        self.killed = False

    async def kill(self):
        self.killed = True


class _FakeHistory:
    def final_result(self):
        return "Generated: https://imgflip.com/i/abc123"

    def number_of_steps(self):
        return 3

    def has_errors(self):
        return False


class _FakeAgent:
    last_instance = None

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.run_max_steps = None
        _FakeAgent.last_instance = self

    async def run(self, max_steps=None):
        self.run_max_steps = max_steps
        return _FakeHistory()


def test_generate_meme_passes_configured_max_steps_to_browser_agent(monkeypatch):
    monkeypatch.setitem(
        sys.modules,
        "browser_use",
        SimpleNamespace(Agent=_FakeAgent, Browser=_FakeBrowser),
    )
    monkeypatch.setitem(
        sys.modules,
        "langchain_openai",
        SimpleNamespace(ChatOpenAI=_FakeChatOpenAI),
    )
    monkeypatch.setitem(
        sys.modules,
        "langchain_anthropic",
        SimpleNamespace(ChatAnthropic=_FakeChatOpenAI),
    )

    result = asyncio.run(
        generate_meme(
            query="debugging at 3am",
            model_choice="OpenAI",
            api_key="test-key",
            agent_config=AgentConfig(max_steps=7),
        )
    )

    assert result == "https://i.imgflip.com/abc123.jpg"
    assert _FakeAgent.last_instance.run_max_steps == 7
