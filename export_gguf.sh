#!/usr/bin/env bash
set -euo pipefail
PROJ="/mnt/c/Users/dcuyl/Documents/opencode projects/nous-femto"
cd "$PROJ"
export PATH="$HOME/.local/bin:$PATH"
export HF_HOME="$PROJ/.hf"

MERGED="$PROJ/train/merged-femto"
LORA="$PROJ/train/lora-femto"
OUT="$PROJ/deploy"
GGUF_DIR="$PROJ/.llama.cpp"

# 1. ensure merged fp16 model exists (fallback: load lora via training helper)
if [ ! -f "$MERGED/config.json" ]; then
  echo "merged model missing, merging now..."
  .venv/bin/python - <<'PYEOF'
from unsloth import FastLanguageModel
from pathlib import Path
PROJ = Path("/mnt/c/Users/dcuyl/Documents/opencode projects/nous-femto")
model, tok = FastLanguageModel.from_pretrained(
    model_name="Qwen/Qwen2.5-Coder-1.5B-Instruct",
    max_seq_length=2048, load_in_4bit=True, load_in_8bit=False, full_finetuning=False,
)
from peft import PeftModel
model = PeftModel.from_pretrained(model, str(PROJ / "train/lora-femto"))
model = model.merge_and_unload()
model.save_pretrained(str(PROJ / "train/merged-femto"))
tok.save_pretrained(str(PROJ / "train/merged-femto"))
print("merged saved")
PYEOF
fi

# 2. llama.cpp
if [ ! -d "$GGUF_DIR" ]; then
  git clone --depth 1 https://github.com/ggml-org/llama.cpp "$GGUF_DIR"
fi
bash "$PROJ/build_llamacpp.sh"
CONV="$GGUF_DIR/convert_hf_to_gguf.py"
QUANT="$GGUF_DIR/build/bin/llama-quantize"

# 3. convert + quantize
.venv/bin/python "$CONV" "$MERGED" --outfile "$OUT/nous-femto-f16.gguf" --outtype f16
"$QUANT" "$OUT/nous-femto-f16.gguf" "$OUT/nous-femto-q4_k_m.gguf" Q4_K_M
ls -lh "$OUT"/*.gguf

# 4. Ollama Modelfile - no TEMPLATE line: use GGUF-embedded Qwen chat template.
cat > "$OUT/Modelfile" <<'MEOF'
FROM ./nous-femto-q4_k_m.gguf

SYSTEM "You are Nous Femto, a compact model made by Intellinova. Output only what is asked: a command, a short note, corrected code, or JSON. No explanations."

PARAMETER temperature 0.0
PARAMETER top_p 0.8
PARAMETER top_k 20
PARAMETER num_ctx 2048
MEOF
echo "deploy ready: $OUT"