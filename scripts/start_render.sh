#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8501}"

# Keep memory usage predictable on small cloud instances.
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export TOKENIZERS_PARALLELISM=false
export PYTORCH_ENABLE_MPS_FALLBACK=0

echo "Starting NovaLedger Finance Copilot on 0.0.0.0:${PORT}..."

exec streamlit run ui/app.py \
  --server.port="${PORT}" \
  --server.address=0.0.0.0 \
  --server.headless=true \
  --server.enableCORS=false \
  --server.enableXsrfProtection=false \
  --browser.serverAddress=0.0.0.0 \
  --browser.gatherUsageStats=false
