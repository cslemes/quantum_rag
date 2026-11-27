import json
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("runs/ft-v1/merged")
rows = {}
for l in open("data/train-v2.jsonl", encoding="utf-8"):
    r = json.loads(l); rows[r["id"]] = r
for p in json.load(open("runs/ft-v1/step8-probe.json")):
    if p["model"].endswith("v1"):
        n = len(tok.apply_chat_template(rows[p["id"]]["messages"], add_generation_prompt=True, tokenize=True)["input_ids"])
        print(p["family"], "hf", n, "ollama", p["prompt_eval"], "diff", p["prompt_eval"] - n)
m = [{"role": "system", "content": "S"}, {"role": "user", "content": "Write a 3-qubit GHZ circuit in Qiskit."}]
print("toy hf", len(tok.apply_chat_template(m, add_generation_prompt=True, tokenize=True)["input_ids"]), "ollama 28")
