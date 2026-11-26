#!/usr/bin/env bash
# Nous Femto - one-shot installer (Linux / macOS / WSL)
# Usage:  curl -fsSL https://raw.githubusercontent.com/SkorpioX22/nous-femto/main/deploy/install.sh | bash
set -euo pipefail

GGUF_URL="https://github.com/SkorpioX22/nous-femto/releases/download/v1.0/nous-femto-q4_k_m.gguf"
MOD_URL="https://raw.githubusercontent.com/SkorpioX22/nous-femto/main/deploy/Modelfile"
DIR="$(pwd)/nous-femto"

command -v ollama >/dev/null 2>&1 || {
    echo "Ollama not found. Install it first: https://ollama.com/download" >&2
    exit 1
}

mkdir -p "$DIR"

[ -f "$DIR/nous-femto-q4_k_m.gguf" ] || {
    echo "Downloading nous-femto-q4_k_m.gguf (941 MB)..."
    curl -L --retry 3 -o "$DIR/nous-femto-q4_k_m.gguf" "$GGUF_URL"
}
[ -f "$DIR/Modelfile" ] || {
    echo "Downloading Modelfile..."
    curl -L -o "$DIR/Modelfile" "$MOD_URL"
}

echo "Importing into Ollama..."
cd "$DIR"
ollama create nous-femto -f Modelfile

echo
echo "Done. Verify:  ollama show nous-femto   (System section must be present)"
echo "Run:           ollama run nous-femto"