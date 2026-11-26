#!/usr/bin/env bash
set -euo pipefail

PROJ="/mnt/c/Users/dcuyl/Documents/opencode projects/nous-femto"
cd "$PROJ"
export PATH="$HOME/.local/bin:$PATH"
export UV_LINK_MODE=copy

uv pip install --python .venv/bin/python numpy "unsloth" 2>&1 | tail -20

.venv/bin/python - <<'EOF'
from unsloth import FastLanguageModel
import torch

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="Qwen/Qwen2.5-Coder-1.5B",
    max_seq_length=2048,
    load_in_4bit=True,
    load_in_8bit=False,
    full_finetuning=False,
)
model.print_trainable_parameters()

msgs = [{"role": "user", "content": "list all python files recursively"}]
inputs = tokenizer.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt").to("cuda")
out = model.generate(inputs, max_new_tokens=40, do_sample=False)
print("SMOKE:", tokenizer.decode(out[0][inputs.shape[1]:], skip_special_tokens=True))
print("VRAM GB:", round(torch.cuda.max_memory_allocated() / 1e9, 2))
EOF
