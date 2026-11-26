"""Combine core + public data, dedupe, token-filter, split.

Input:  data/processed/core.jsonl, data/raw/*.jsonl
Output: data/processed/train.jsonl, data/processed/val.jsonl
"""
import json
import random
from pathlib import Path

random.seed(7)

HERE = Path(__file__).resolve().parent
MAX_TOKENS = 2048
MAX_ASSISTANT_CHARS = 2000


def load(p):
    if not p.exists():
        return []
    rows = []
    with p.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main():
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-1.5B-Instruct")

    rows = []
    rows += load(HERE / "processed" / "core.jsonl")
    rows += load(HERE / "processed" / "identity.jsonl")
    rows += load(HERE / "raw" / "opencode.jsonl")
    rows += load(HERE / "raw" / "xlam.jsonl")
    print("loaded:", len(rows))

    # structural filter
    kept = []
    for r in rows:
        msgs = r.get("messages") or []
        if len(msgs) < 2 or msgs[-1]["role"] != "assistant":
            continue
        if len(msgs[-1]["content"]) > MAX_ASSISTANT_CHARS:
            continue
        if any(m["role"] not in ("system", "user", "assistant") for m in msgs):
            continue
        kept.append(r)
    print("structurally ok:", len(kept))

    # dedupe on user content
    seen = set()
    deduped = []
    for r in kept:
        key = r["messages"][-2]["content"][:500]
        if r["task"] == "identity":
            deduped.append(r)  # duplicates intentional (oversampling)
            continue
        if key in seen:
            continue
        seen.add(key)
        deduped.append(r)
    print("after dedupe:", len(deduped))

    # token filter
    tok_rows = []
    for r in deduped:
        ids = tok.apply_chat_template(r["messages"], tokenize=True)
        if len(ids) <= MAX_TOKENS:
            r["_tokens"] = len(ids)
            tok_rows.append(r)
    print(f"within {MAX_TOKENS} tokens:", len(tok_rows))

    random.shuffle(tok_rows)
    n_val = max(1, int(len(tok_rows) * 0.05))
    val, train = tok_rows[:n_val], tok_rows[n_val:]

    for name, data in (("train", train), ("val", val)):
        out = HERE / "processed" / f"{name}.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for r in data:
                r.pop("_tokens", None)
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"{name}.jsonl: {len(data)} rows -> {out}")

    from collections import Counter
    print("train task mix:", dict(Counter(r["task"] for r in train)))
    print("val task mix:", dict(Counter(r["task"] for r in val)))


if __name__ == "__main__":
    main()
