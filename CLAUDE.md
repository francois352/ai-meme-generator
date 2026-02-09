# AI Meme Generator Agent

## Overview
AI-powered meme generator that uses browser automation agents to create memes on imgflip.com. Built with Streamlit, browser-use, and LangChain.

## Tech Stack
- Language: Python 3.11+
- Framework: Streamlit
- Browser Automation: browser-use + Playwright
- LLM Integration: LangChain (OpenAI, Anthropic, Deepseek)

## Commands
- `streamlit run src/app.py` - Start the application
- `python -m pytest tests/ -v` - Run unit tests
- `pip install -r requirements.txt` - Install dependencies
- `playwright install chromium` - Install browser for automation

## Architecture
```
src/
  app.py        - Streamlit entry point, UI orchestration
  config.py     - Dataclass configs, model registry
  generator.py  - Async meme generation + browser automation
  ui.py         - UI components (sidebar, CSS, history, results)
```

The app follows a modular architecture:
1. config.py defines all model and agent parameters as dataclasses
2. generator.py handles LLM creation, agent orchestration, and URL extraction
3. ui.py renders all Streamlit components
4. app.py ties everything together as the entry point

## Environment Variables
- ANTHROPIC_API_KEY - Required for Claude model
- OPENAI_API_KEY - Required for OpenAI model
- DEEPSEEK_API_KEY - Required for Deepseek model
