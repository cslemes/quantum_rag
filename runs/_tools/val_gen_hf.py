"""Generate the 122 validation prompts with a merged model through transformers (no Ollama, no GGUF).
bf16 weights, greedy. NOT the served artefact (that one is Q4_K_M under llama.cpp): a check of the
weights, declared as such. Output: one {"id","family","text","finish"} per line; judged elsewhere."""
import json
import sys
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_dir, out, max_new = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3])
val = set(json.loads(Path("runs/ft-v2/split.json").read_text())["val_ids"])
rows = [r for r in map(json.loads, Path(sys.argv[4] if len(sys.argv) > 4 else "data/train-v3.jsonl").read_text("utf-8").splitlines()) if r["id"] in val]
done = {json.loads(x)["id"] for x in out.read_text("utf-8").splitlines()} if out.exists() else set()
tok = AutoTokenizer.from_pretrained(model_dir)
model = AutoModelForCausalLM.from_pretrained(model_dir, dtype=torch.bfloat16, device_map="cuda").eval()
with out.open("a", encoding="utf-8", newline="\n") as sink:
    for i, r in enumerate(rows):
        if r["id"] in done:
            continue
        ids = tok.apply_chat_template(r["messages"], add_generation_prompt=True, return_tensors="pt", return_dict=True).to("cuda")
        with torch.inference_mode():
            gen = model.generate(**ids, max_new_tokens=max_new, do_sample=False)
        new = gen[0, ids["input_ids"].shape[1]:]
        finish = "stop" if new[-1].item() in (tok.eos_token_id, tok.convert_tokens_to_ids("<|im_end|>")) else "length"
        sink.write(json.dumps({"id": r["id"], "family": r["family"], "finish": finish,
                               "text": tok.decode(new, skip_special_tokens=True)}) + "\n")
        sink.flush()
        print(i, r["family"], finish, len(new), flush=True)
