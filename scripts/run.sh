#!/usr/bin/env bash
set -euo pipefail

# AI Meme Generator - Run Script
# Usage: ./scripts/run.sh

cd "$(dirname "$0")/.."
streamlit run src/app.py
