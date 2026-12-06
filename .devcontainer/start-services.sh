#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

mkdir -p /tmp/aurorastay-logs

if [[ -z "${OPENAI_API_KEY:-}" ]]; then
  echo "OPENAI_API_KEY is not set. Retrieval will work, but generated answers need the Codespaces secret."
fi

(
  cd backend
  nohup ../.venv/bin/gunicorn \
    --workers=1 \
    --timeout=120 \
    --bind=0.0.0.0:7860 \
    app:app \
    > /tmp/aurorastay-logs/backend.log 2>&1 < /dev/null &
)

BACKEND_URL="http://127.0.0.1:7860" \
  nohup .venv/bin/streamlit run frontend/app.py \
    --server.headless=true \
    --server.address=0.0.0.0 \
    --server.port=8501 \
    > /tmp/aurorastay-logs/frontend.log 2>&1 < /dev/null &

echo "AuroraStay backend and frontend are starting. Logs: /tmp/aurorastay-logs/"
