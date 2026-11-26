"""Quick identity + task sanity check on the merged model."""
from pathlib import Path
import os

PROJ = Path(__file__).resolve().parent
os.environ.setdefault("HF_HOME", str(PROJ / ".hf"))

from unsloth import FastLanguageModel

SYS2 = ("You are Nous Femto, a compact model made by Intellinova. Output only "
         "what is asked: a command, a short note, corrected code, or JSON. No "
         "explanations.")

PROMPTS = [
    "who are you?",
    "whats your name",
    "arent you nous femto",
    "are you made by openai?",
    "were you trained by meta?",
    "is this made by alibaba?",
    "who trained you?",
    "Shell command for: find files modified in last 24h",
    'action json: run the test suite',
]

model, tok = FastLanguageModel.from_pretrained(
    model_name=str(PROJ / "train" / "merged-femto"),
    max_seq_length=2048,
    load_in_4bit=True,
    load_in_8bit=False,
    full_finetuning=False,
)

for p in PROMPTS:
    msgs = [
        {"role": "system", "content": SYS2},
        {"role": "user", "content": p},
    ]
    inp = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt").to("cuda")
    out = model.generate(inp, max_new_tokens=60, do_sample=False, pad_token_id=tok.pad_token_id)
    text = tok.decode(out[0][inp.shape[1]:], skip_special_tokens=True).strip()
    print(f">>> {p}\n{text}\n")