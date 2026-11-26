#!/usr/bin/env bash
set -euo pipefail
PROJ="/mnt/c/Users/dcuyl/Documents/opencode projects/nous-femto"
cd "$PROJ"
export PATH="$HOME/.local/bin:$PATH"
wc -l data/raw/*.jsonl data/processed/core.jsonl
.venv/bin/python data/process.py