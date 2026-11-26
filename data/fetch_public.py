"""Fetch public datasets for Nous Femto.

Outputs data/raw/:
  opencode.jsonl  - chat rows from bigcode/open-code-instruct (sampled)
  xlam.jsonl      - converted single-tool rows from Salesforce/xlam-function-calling-60k
"""
import json
import random
from pathlib import Path

random.seed(42)
RAW = Path(__file__).resolve().parent / "raw"
RAW.mkdir(parents=True, exist_ok=True)

SYS = "You are Nous Femto, a tiny assistant. Output only what is asked: a command, a short note, corrected code, or JSON. No explanations."

OPENCODE_N = 15000
XLAM_N = 4000


def fetch_opencode():
    if (RAW / "opencode.jsonl").exists():
        print("opencode.jsonl exists, skip")
        return
    from datasets import load_dataset

    ds = load_dataset("nvidia/OpenCodeInstruct", split="train", streaming=True)
    print("opencode columns:", ds.column_names)
    out = (RAW / "opencode.jsonl").open("w", encoding="utf-8")
    n = 0
    seen = set()
    for row in ds:
        if n >= OPENCODE_N:
            break
        q = row.get("input")
        a = row.get("output")
        if not isinstance(q, str) or not isinstance(a, str):
            continue
        q, a = q.strip(), a.strip()
        if not q or not a:
            continue
        key = q[:400]
        if key in seen:
            continue
        seen.add(key)
        msgs = [
            {"role": "system", "content": SYS},
            {"role": "user", "content": q},
            {"role": "assistant", "content": a},
        ]
        out.write(json.dumps({"task": "opencode", "messages": msgs}, ensure_ascii=False) + "\n")
        n += 1
    out.close()
    print(f"opencode: {n} rows")


def fetch_xlam():
    if (RAW / "xlam.jsonl").exists():
        print("xlam.jsonl exists, skip")
        return
    from datasets import load_dataset

    ds = load_dataset("AymanTarig/function-calling-v0.2-with-r1-cot", split="train", streaming=True)
    print("xlam columns:", ds.column_names)
    out = (RAW / "xlam.jsonl").open("w", encoding="utf-8")
    n = 0
    seen = set()
    for row in ds:
        if n >= XLAM_N:
            break
        query = row.get("query", "")
        answers = row.get("answers", "[]")
        if not query or not isinstance(answers, str):
            continue
        try:
            tools = json.loads(answers)
        except json.JSONDecodeError:
            continue
        if not isinstance(tools, list) or len(tools) != 1:
            continue
        t = tools[0]
        name = t.get("name")
        args = t.get("arguments", {})
        if not name or not isinstance(args, dict):
            continue
        key = query[:300]
        if key in seen:
            continue
        seen.add(key)
        action = json.dumps({"action": name, "args": args}, ensure_ascii=False, separators=(",", ":"))
        msgs = [
            {"role": "system", "content": SYS},
            {"role": "user", "content": f"As an agent, emit the JSON action to {query}."},
            {"role": "assistant", "content": action},
        ]
        out.write(json.dumps({"task": "tool", "messages": msgs}, ensure_ascii=False) + "\n")
        n += 1
    out.close()
    print(f"xlam: {n} rows")


if __name__ == "__main__":
    fetch_opencode()
    fetch_xlam()
