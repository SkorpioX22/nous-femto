#!/usr/bin/env bash
set -euo pipefail
PROJ="/mnt/c/Users/dcuyl/Documents/opencode projects/nous-femto"
GGUF_DIR="$PROJ/.llama.cpp"

# CPU-only build: llama-quantize does not need CUDA.
# Runtime inference goes through Windows Ollama (own GPU backend).
cmake -S "$GGUF_DIR" -B "$GGUF_DIR/build" -DGGML_CUDA=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build "$GGUF_DIR/build" --config Release -j"$(nproc)" --target llama-quantize
echo BUILD_OK
ls -la "$GGUF_DIR/build/bin/llama-quantize"