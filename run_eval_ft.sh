#!/usr/bin/env bash
set -euo pipefail
PROJ="/mnt/c/Users/dcuyl/Documents/opencode projects/nous-femto"
cd "$PROJ"
export PATH="$HOME/.local/bin:$PATH"
export HF_HOME="$PROJ/.hf"
# FINETUNED run
if [ ! -d train/lora-femto ]; then
  echo "train/lora-femto missing - train first" >&2
  exit 1
fi
.venv/bin/python eval/eval_heldout.py --model train/merged-femto --full --out eval/results_finetuned.json