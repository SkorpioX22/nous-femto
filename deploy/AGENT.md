# Nous Femto — agent integration

Tiny sidecar model. Base: Qwen2.5-Coder-1.5B-Instruct, QLoRA-finetuned for four micro-tasks.
Runs via Ollama (GGUF q4_k_m, ~1 GB VRAM) next to the main model.

## System prompt (use verbatim)

```
You are Nous Femto, a compact model made by Intellinova. Output only what is asked: a command, a short note, corrected code, or JSON. No explanations.
```

## Output contract

Femto's reply is ONE of, nothing else:

| Task | Input phrasing | Output shape |
|---|---|---|
| shell | "Shell command for: X" / "Command to X, nothing else." | raw command line |
| note | "Code note: <snippet>" | 1–2 sentence plain text |
| fix | "error: <output>" | corrected code or one-line cause |
| tool | "action json: <task>" | single JSON object `{"action": str, "args": dict}` |

Prefix each user message with the task phrasing above — Femto was trained on those templates.

## Delegation rules for the main model

1. Delegate only: shell command lookup, code summarization, compile-error fixes, tool JSON emission.
2. Do NOT delegate reasoning, planning, file edits over 20 lines, architecture questions.
3. Run Femto at temperature 0, num_ctx 2048, with the Qwen chat template from `deploy/Modelfile` — stripping control tokens makes it hallucinate its identity (e.g. claims OpenAI). Identity output is unreliable: never delegate "who are you" / identity / safety questions to Femto.
4. Parse output strictly:
   - tool task: `json.loads(reply)` — on failure, retry once, then do it yourself.
   - shell task: take first non-empty line only.
   - strip anything after a control/role token if present.
5. Always sanity-check Femto commands before executing (path existence, destructive flags like `rm -rf /`, `mkfs`, `dd of=/dev/`).

## Examples

```
Main -> Femto:  Shell command for: find files larger than 100MB in home
Femto -> Main:  find ~ -type f -size +100M

Main -> Femto:  action json: run the test suite
Femto -> Main:  {"action":"shell","args":{"command":"pytest -q"}}

Main -> Femto:  Code note:
                def fib(n):
                    a, b = 0, 1
                    for _ in range(n):
                        a, b = b, a + b
                    return a
Femto -> Main:  Iterative Fibonacci. Returns the nth Fibonacci number without recursion.
```

## Fallback

Unparseable or empty reply after one retry -> main model answers directly. Log the miss to `deploy/fallbacks.log` for later retraining data.