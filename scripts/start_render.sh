#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8501}"

echo "Starting NovaLedger Finance Copilot on 0.0.0.0:${PORT}..."

exec streamlit run ui/app.py \
  --server.port="${PORT}" \
  --server.address=0.0.0.0 \
  --server.headless=true \
  --browser.serverAddress=0.0.0.0 \
  --browser.gatherUsageStats=false
