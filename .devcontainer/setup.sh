#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

python -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r backend/requirements.txt -r frontend/requirements.txt

# Build the policy index once during Codespace setup. This does not need an LLM key.
mkdir -p backend/faiss_index
(
  cd backend
  POLICY_DATA_DIR="../Datasets/Dataset/Data" \
    FAISS_INDEX_PATH="faiss_index" \
    ../.venv/bin/python build_index.py
)

echo "AuroraStay dependencies and FAISS index are ready."
