#!/usr/bin/env bash
set -euo pipefail
PROJ="/mnt/c/Users/dcuyl/Documents/opencode projects/nous-femto"
cd "$PROJ"
export PATH="$HOME/.local/bin:$PATH"
export HF_HOME="$PROJ/.hf"
# BASELINE run (base model, no LoRA)
.venv/bin/python eval/eval_heldout.py --out eval/results_base.json