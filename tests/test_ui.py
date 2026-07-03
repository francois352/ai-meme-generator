"""Tests for Streamlit UI helpers."""

from __future__ import annotations

import importlib
import sys
from types import SimpleNamespace

import requests


class _Column:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False


class _Context:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False


class _SessionState(dict):
    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError as exc:
            raise AttributeError(name) from exc

    def __setattr__(self, name, value):
        self[name] = value


class _FakeStreamlit(SimpleNamespace):
    def __init__(self):
        super().__init__(session_state=_SessionState(), sidebar=_Context())
        self.warnings: list[str] = []
        self.downloads: list[dict] = []

    def success(self, message):
        self.success_message = message

    def image(self, *args, **kwargs):
        self.last_image = (args, kwargs)

    def columns(self, count):
        return [_Column() for _ in range(count)]

    def markdown(self, message, **kwargs):
        self.last_markdown = message

    def download_button(self, **kwargs):
        self.downloads.append(kwargs)

    def warning(self, message):
        self.warnings.append(message)

    def selectbox(self, label, options, index=0, **kwargs):
        return options[index]

    def text_input(self, label, value="", **kwargs):
        return value

    def expander(self, label):
        return _Context()

    def slider(self, label, min_value, max_value, value, **kwargs):
        return value

    def checkbox(self, label, value=False, **kwargs):
        return value


def _load_ui_with_fake_streamlit(monkeypatch):
    fake_st = _FakeStreamlit()
    monkeypatch.setitem(sys.modules, "streamlit", fake_st)

    import src.ui as ui

    return importlib.reload(ui), fake_st


def test_render_meme_result_warns_when_download_fetch_fails(monkeypatch):
    ui, fake_st = _load_ui_with_fake_streamlit(monkeypatch)

    def raise_timeout(*args, **kwargs):
        raise requests.RequestException("timeout")

    monkeypatch.setattr(ui.requests, "get", raise_timeout)

    ui.render_meme_result("https://i.imgflip.com/abc123.jpg", "test meme")

    assert fake_st.warnings == [
        "Meme generated, but the download button could not be prepared. "
        "Use the ImgFlip link instead."
    ]
    assert fake_st.downloads == []


def test_render_sidebar_returns_configurable_max_steps(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    ui, _fake_st = _load_ui_with_fake_streamlit(monkeypatch)

    model_choice, api_key, max_failures, max_steps, headless = ui.render_sidebar()

    assert model_choice == "Claude"
    assert api_key == "test-key"
    assert max_failures == 5
    assert max_steps == 30
    assert headless is True
