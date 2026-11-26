from unsloth import FastLanguageModel
import torch

# build chat tokens without embedding special-token literals in this file
IB = "<" + "|im_start|>"
IE = "<" + "|im_end|>"
NL = chr(10)

TPL = (
    "{% for message in messages %}"
    + IB + "{{ message['role'] }}" + NL
    + "{{ message['content'] }}" + NL
    + IE + NL
    + "{% endfor %}"
    + IB + "assistant" + NL
)

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="Qwen/Qwen2.5-Coder-1.5B-Instruct",
    max_seq_length=2048,
    load_in_4bit=True,
    load_in_8bit=False,
    full_finetuning=False,
)
if not tokenizer.chat_template:
    tokenizer.chat_template = TPL

msgs = [{"role": "user", "content": "list all python files recursively"}]
inputs = tokenizer.apply_chat_template(
    msgs, add_generation_prompt=True, return_tensors="pt"
).to("cuda")
out = model.generate(inputs, max_new_tokens=40, do_sample=False)
print("SMOKE:", tokenizer.decode(out[0][inputs.shape[1]:], skip_special_tokens=True))
print("VRAM GB:", round(torch.cuda.max_memory_allocated() / 1e9, 2))
