"""Nous Femto QLoRA training (Unsloth)."""
import json
import os
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
MODEL = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
MAX_LEN = 2048

os.environ.setdefault("HF_HOME", str(PROJ / ".hf"))

from datasets import Dataset
from transformers import AutoTokenizer
from unsloth import FastLanguageModel


def load_rows(p):
    rows = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line)["messages"])
    return rows


def main():
    tok = AutoTokenizer.from_pretrained(MODEL)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token

    train_msgs = load_rows(PROJ / "data" / "processed" / "train.jsonl")
    val_msgs = load_rows(PROJ / "data" / "processed" / "val.jsonl")
    print("train rows:", len(train_msgs), "val rows:", len(val_msgs))

    def encode(msgs_list):
        ids, labels = [], []
        for msgs in msgs_list:
            seq = tok.apply_chat_template(msgs, tokenize=True, add_generation_prompt=False)
            seq = seq[:MAX_LEN]
            ids.append(seq)
            labels.append(list(seq))
        maxl = max(len(s) for s in ids)
        pad_id = tok.pad_token_id
        input_ids, attn, lab = [], [], []
        for s, l in zip(ids, labels):
            pad = maxl - len(s)
            input_ids.append(s + [pad_id] * pad)
            attn.append([1] * len(s) + [0] * pad)
            lab.append(l + [-100] * pad)
        return Dataset.from_dict({"input_ids": input_ids, "attention_mask": attn, "labels": lab})

    train_ds = encode(train_msgs)
    val_ds = encode(val_msgs)
    print("tokenized ok")

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=MODEL,
        max_seq_length=MAX_LEN,
        load_in_4bit=True,
        load_in_8bit=False,
        full_finetuning=False,
    )
    model = FastLanguageModel.get_peft_model(
        model,
        r=16,
        target_modules=[
            "q_proj", "k_proj", "v_proj", "o_proj",
            "gate_proj", "up_proj", "down_proj",
        ],
        lora_alpha=32,
        lora_dropout=0,
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=1337,
    )
    model.print_trainable_parameters()

    from trl import SFTConfig, SFTTrainer

    steps_per_epoch = max(1, len(train_ds) // (4 * 8))
    args = SFTConfig(
        output_dir=str(PROJ / "train" / "runs"),
        num_train_epochs=5,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=8,
        learning_rate=1.5e-4,
        lr_scheduler_type="cosine",
        warmup_ratio=0.03,
        bf16=True,
        logging_steps=10,
        optim="adamw_8bit",
        gradient_checkpointing=True,
        report_to="none",
        seed=1337,
        max_length=MAX_LEN,
        save_strategy="steps",
        save_steps=100,
        save_total_limit=5,
    )

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        args=args,
    )

    # auto-resume from latest checkpoint if present
    import re
    runs_dir = Path(args.output_dir)
    ckpts = []
    if runs_dir.exists():
        for d in runs_dir.iterdir():
            m = re.fullmatch(r"checkpoint-(\d+)", d.name)
            if m and d.is_dir():
                ckpts.append((int(m.group(1)), str(d)))
    resume = None
    if ckpts:
        resume = max(ckpts)[1]
        print("RESUMING from:", resume)

    print("steps/epoch (optimizer):", steps_per_epoch)
    trainer.train(resume_from_checkpoint=resume)

    eval_metrics = trainer.evaluate()
    print("EVAL:", eval_metrics)

    lora_dir = PROJ / "train" / "lora-femto"
    model.save_pretrained(str(lora_dir))
    tokenizer.save_pretrained(str(lora_dir))
    print("LoRA saved:", lora_dir)

    merged_dir = PROJ / "train" / "merged-femto"
    try:
        model.save_pretrained_merged(str(merged_dir), tokenizer, save_method="merged_16bit")
        print("merged saved:", merged_dir)
    except Exception as e:
        print("merge skipped:", e)


if __name__ == "__main__":
    main()