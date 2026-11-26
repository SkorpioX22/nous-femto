#!/usr/bin/env bash
set -euo pipefail

# Phase 0: WSL2 env for Nous Femto (RTX 5060 Ti, sm_120)
PROJ="/mnt/c/Users/dcuyl/Documents/opencode projects/nous-femto"
cd "$PROJ"

if [ ! -x "$HOME/.local/bin/uv" ]; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi
export PATH="$HOME/.local/bin:$PATH"

if [ ! -x ".venv/bin/python" ]; then
  uv venv --python 3.11 .venv
fi

.venv/bin/python --version
uv pip install --python .venv/bin/python torch --index-url https://download.pytorch.org/whl/cu128
.venv/bin/python - <<'EOF'
import torch
print("torch", torch.__version__, "cuda", torch.version.cuda)
print("available", torch.cuda.is_available())
print("capability", torch.cuda.get_device_capability(0) if torch.cuda.is_available() else None)
print("name", torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)
EOF
