"""Evaluate Nous Femto on held-out val set.

Usage:
  eval_heldout.py                 # base model only
  eval_heldout.py --lora train/lora-femto   # base + LoRA
  eval_heldout.py --model train/merged-femto  # standalone merged model
Metrics: exact match (shell/fix/note), JSON validity (tool), avg output tokens, parse rate.
"""
import argparse
import json
import os
import random
from collections import defaultdict
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
random.seed(11)

BANNER = "<" + "|im_start|>"


def load_val(limit_per_task=60):
    by_task = defaultdict(list)
    with open(PROJ / "data" / "processed" / "val.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            by_task[r["task"]].append(r["messages"])
    sampled = {}
    for t, rows in by_task.items():
        random.shuffle(rows)
        sampled[t] = rows[:limit_per_task]
    return sampled


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen2.5-Coder-1.5B-Instruct")
    ap.add_argument("--lora", default=None)
    ap.add_argument("--full", action="store_true",
                    help="load model in 16-bit instead of 4-bit (for merged standalone models)")
    ap.add_argument("--per-task", type=int, default=60)
    ap.add_argument("--out", default=str(PROJ / "eval" / "results.json"))
    args = ap.parse_args()

    os.environ.setdefault("HF_HOME", str(PROJ / ".hf"))
    import torch
    from unsloth import FastLanguageModel

    model, tok = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=2048,
        load_in_4bit=not args.full,
        load_in_8bit=False,
        full_finetuning=False,
    )
    if args.lora:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, args.lora)
        model = model.merge_and_unload()
    model.eval()

    data = load_val(args.per_task)
    stats = {t: {"n": 0, "exact": 0, "json_ok": 0, "tokens": []} for t in data}

    for task, rows in data.items():
        for msgs in rows:
            prompt = tok.apply_chat_template(msgs[:-1], add_generation_prompt=True, return_tensors="pt").to("cuda")
            ref = msgs[-1]["content"].strip()
            with torch.no_grad():
                out = model.generate(
                    prompt, max_new_tokens=256, do_sample=False,
                    pad_token_id=tok.pad_token_id,
                )
            text = tok.decode(out[0][prompt.shape[1]:], skip_special_tokens=True).strip()
            s = stats[task]
            s["n"] += 1
            s["tokens"].append(len(tok.encode(text)))
            if task == "tool":
                try:
                    json.loads(text.split(BANNER)[0].strip())
                    s["json_ok"] += 1
                except Exception:
                    pass
            else:
                pred = text.split(BANNER)[0].strip()
                if pred == ref:
                    s["exact"] += 1

    results = {}
    for t, s in stats.items():
        results[t] = {
            "n": s["n"],
            "exact_match": round(s["exact"] / s["n"], 3),
            "json_valid": round(s["json_ok"] / s["n"], 3) if t == "tool" else None,
            "avg_output_tokens": round(sum(s["tokens"]) / s["n"], 1),
        }
    report = {"model": args.model, "lora": args.lora, "results": results}
    print(json.dumps(report, indent=2))
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("saved:", args.out)


if __name__ == "__main__":
    main()