#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
FLAGS="--client.toolbarMode=minimal --theme.base=light --theme.backgroundColor=#F3F5F2 --theme.secondaryBackgroundColor=#FFFFFF --theme.primaryColor=#14532D --theme.textColor=#1F2937"
if [ -x ".venv/bin/streamlit" ]; then
  .venv/bin/streamlit run demo/app.py $FLAGS
else
  streamlit run demo/app.py $FLAGS
fi
