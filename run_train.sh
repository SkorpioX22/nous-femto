#!/usr/bin/env bash
set -euo pipefail
PROJ="/mnt/c/Users/dcuyl/Documents/opencode projects/nous-femto"
cd "$PROJ"
export PATH="$HOME/.local/bin:$PATH"
export HF_HOME="$PROJ/.hf"
export TOKENIZERS_PARALLELISM=false
.venv/bin/python -u train/train.py