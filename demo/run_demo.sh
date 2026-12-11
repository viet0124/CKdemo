#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -x ".venv/bin/streamlit" ]; then
  .venv/bin/streamlit run demo/app.py
else
  streamlit run demo/app.py
fi
