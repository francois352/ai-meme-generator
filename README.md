# AI Meme Generator Agent

An AI-powered meme generator that uses browser automation to create memes on imgflip.com. Select your preferred LLM, describe a meme concept, and watch the agent browse, search templates, add captions, and deliver a finished meme.

## Features

- **Multi-model support** - Claude, GPT-4o, and Deepseek
- **Browser automation** - Agent navigates imgflip.com autonomously
- **Session history** - Previously generated memes persist across reruns
- **Download button** - Save memes directly to your device
- **Advanced settings** - Configure retries, headless mode, and more
- **Environment variables** - API keys via .env file or sidebar input

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/francois352/ai-meme-generator.git
cd ai-meme-generator
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure API keys

```bash
cp .env.example .env
# Edit .env and add your API keys
```

### 3. Run the app

```bash
streamlit run src/app.py
```

## Supported Models

| Model | Provider | Vision | Notes |
|-------|----------|--------|-------|
| Claude Sonnet 4 | Anthropic | Yes | Best quality |
| GPT-4o | OpenAI | Yes | Good balance |
| Deepseek Chat | Deepseek | No | Budget option |

## How It Works

1. You describe a meme concept in natural language
2. The agent extracts action verbs from your description
3. It navigates to imgflip.com and searches for matching templates
4. It selects a template and writes top/bottom caption text
5. It generates the meme and extracts the image URL
6. The meme is displayed with a download button

## Docker

```bash
docker build -t ai-meme-generator .
docker run -p 8501:8501 --env-file .env ai-meme-generator
```

## Project Structure

```
src/
  app.py        - Streamlit entry point
  config.py     - Model and agent configuration
  generator.py  - Core meme generation logic
  ui.py         - UI components
tests/
  test_config.py
  test_url_extraction.py
  test_generator.py
  test_ui.py
```

## Development

```bash
# Run tests
pip install -e ".[dev]"
python -m pytest tests/ -v

# Run lint and format checks
python -m ruff check src tests
python -m ruff format --check src tests

# Run with visible browser (for debugging)
# Uncheck "Run browser headless" in Advanced Settings
```

## Credits

Inspired by [awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps) by Shubhamsaboo. Rebuilt with improved architecture, bug fixes, and modern best practices.
