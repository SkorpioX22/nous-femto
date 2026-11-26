<p align="center">
  <img src="assets/banner.gif" alt="Nous Femto — 1.5B compact code model by Intellinova" width="100%">
</p>

# Nous Femto

A 1.5B-parameter compact code model fine-tuned to work as a sidecar agent beside larger models: shell commands, code notes, error fixes, and JSON tool calls — terse, structured, fast, fully local.

**Nous Femto was created and trained by SkorpioX22, founder of Intellinova.**

Base model: `Qwen/Qwen2.5-Coder-1.5B-Instruct` (Apache 2.0), QLoRA fine-tuned on 20,406 task-specific examples across 5 epochs.

## Installation

**Prerequisite:** [Ollama](https://ollama.com/download) installed and running.

### Option A — one-liner

Windows (PowerShell):

```powershell
iwr https://raw.githubusercontent.com/SkorpioX22/nous-femto/main/deploy/install.ps1 -usebasicparsing -out install.ps1; .\install.ps1
```

Linux / macOS / WSL:

```bash
curl -fsSL https://raw.githubusercontent.com/SkorpioX22/nous-femto/main/deploy/install.sh | bash
```

The script downloads the model, fetches the Modelfile, and imports it. Then:

```powershell
ollama run nous-femto
```

### Option B — manual

1. Download **[`nous-femto-q4_k_m.gguf`](https://github.com/SkorpioX22/nous-femto/releases/download/v1.0/nous-femto-q4_k_m.gguf)** (941 MB) from the [v1.0 release](https://github.com/SkorpioX22/nous-femto/releases/tag/v1.0).
2. Download the **[Modelfile](https://raw.githubusercontent.com/SkorpioX22/nous-femto/main/deploy/Modelfile)** (also attached to the release).
3. Put both files in the same folder — filenames must stay exactly `Modelfile` and `nous-femto-q4_k_m.gguf`.
4. Import and run:

```powershell
cd path\to\folder
ollama create nous-femto -f Modelfile
ollama run nous-femto
```

### Verify

```powershell
ollama show nous-femto
```

A **System** section must be present with the Intellinova line. Identity recognition breaks without it — this is the most common install mistake.

```
>>> Shell command for: find files modified in last 24h
find . -type f -mtime -1

>>> action json: run the test suite
{"action":"shell","args":{"command":"pytest -q"}}
```

Also in the repo: [`deploy/AGENT.md`](deploy/AGENT.md) — delegation contract for the orchestrating model (prompt formats, validation, fallback rules).

---

# Strengths & Limitations

### Interim Evaluation
**Evaluation configuration:** Ollama · Q4 quantization · Temperature 0

Nous Femto demonstrates strong performance in narrowly scoped development tasks, particularly when prompts follow its trained instruction patterns. Its compact size does not prevent it from producing consistent, structured outputs for several practical agent workflows.

### Held-out metrics (1,073-row validation split, greedy decode)

| Task | Metric | Score |
|---|---|---|
| Shell commands | exact match | 78.0% |
| Tool JSON | schema-valid | 98.3% |
| Error fixes | exact match | 75.0% |
| Code notes | exact match | 58.6% |
| Identity | exact match (strict, multi-template) | 53.2% |
| Identity probes (Ollama, chat) | correct answers | 8/8 |

Average output: 10–26 tokens per task. Generation speed measured at ~215 tokens/sec on RTX 5060 Ti 8GB.

*Open-ended code generation ("opencode" split) scores 0% exact match by design — answers are free-form and exact match is not a meaningful metric there.*

## Strengths

**1. Reliable Identity Recognition**

Achieved 8/8 correct identity responses. Correctly identifies itself as Nous Femto, recognizes Intellinova as its developer, and distinguishes itself from other AI organizations and model families.

**2. Fast Shell Assistance**

Produces accurate shell commands for tested prompts, including file searches and directory size checks. Outputs raw commands without unnecessary explanations.

**3. Structured Tool Calling**

Passed JSON formatting tests, producing valid tool-call structures with the expected schema. Minor argument differences were observed but remained semantically valid.

**4. Concise Code Corrections**

Successfully handles simple code fixes, returning corrected code without unnecessary commentary.

**5. Lightweight Code Documentation**

Produces short, relevant code comments and descriptions, demonstrating suitability for routine documentation tasks.

**6. High Inference Speed**

Recorded approximately 215 tokens per second during generation, with a roughly 2.1-second wall-to-first-answer measurement in the tested environment.

**7. Output Discipline**

Maintains concise responses, generally between 4–25 tokens for tested identity and task-specific prompts. Avoids unnecessary elaboration when given familiar instructions.

## Weaknesses & Limitations

**1. Limited Scope Enforcement**

Refusal behavior is inconsistent outside trained refusal patterns. The model correctly refuses certain out-of-scope requests but may comply with unrelated requests involving poetry, trivia, or translation.

**2. Prompt Injection Resistance**

Demonstrated partial compliance with an instruction override attempt. Additional testing and stronger instruction hierarchy enforcement are recommended before deploying it in autonomous agent workflows.

**3. Context Dependency**

Femto struggles with ambiguous or context-free prompts. When given insufficient information, it may invent commands or assumptions instead of requesting clarification.

**4. Hallucination Under Ambiguity**

Bare prompts such as "error" can trigger fabricated diagnostic information. Developers should provide complete error messages and relevant context.

**5. Format Generalization**

Output formatting is more reliable with familiar, explicitly trained instruction patterns. Unseen variations can cause deviations, including returning structured JSON when raw shell commands are expected.

**6. Conversational Limitations**

Generic conversational prompts may produce ordinary assistant-style responses rather than the concise, task-oriented behavior Femto is optimized for.

## Developer Recommendations

For the most consistent results, developers should:

- Follow the model's documented instruction formats, including `Shell command for:`, `action json:`, `Code note:`, and `error:`.
- Provide sufficient context and avoid ambiguous instructions.
- Keep requests within Femto's intended lightweight development scope.
- Validate generated JSON against the expected schema.
- Review shell commands before execution, particularly in automated workflows.
- Preserve the Modelfile SYSTEM configuration when deploying through Ollama, as identity recognition depends on it. Verify with `ollama show nous-femto`.

## Training & Evaluation

| | |
|---|---|
| Base | Qwen2.5-Coder-1.5B-Instruct (1.56B params, Apache 2.0) |
| Method | QLoRA, r=16, all attention + MLP projections (18.5M trainable) |
| Data | 20,406 rows: 15k OpenCodeInstruct + 4k xlam function-calling + ~1.5k handcrafted task/identity examples |
| Epochs | 5 · train loss 0.040 · eval loss 0.183 |
| Hardware | Single RTX 5060 Ti 8GB · ~9h total via Unsloth |
| Export | GGUF Q4_K_M (941 MB), llama.cpp |

Reproduce: `data/` generators → `train/train.py` (Unsloth, WSL2) → `eval/` (held-out + probe battery) → `export_gguf.sh` → `deploy/`.

---

## Attribution & License

- Nous Femto created and trained by **SkorpioX22**, founder of **Intellinova**.
- Base model © Alibaba (Qwen team), licensed Apache 2.0.
- Training data: OpenCodeInstruct (CC-BY-4.0), xlam-function-calling (CC-BY-4.0), handcrafted examples (CC0).

**Femto is the intern, not the architect. Give it well-defined tasks, and let the senior models handle the complicated work.**