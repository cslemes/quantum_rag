"""Answer the 50 internal-validation prompts of composition-ft-v1 with the base or the tuned adapter.

Same decoding as the ft-v2 in-distribution check (runs/_tools/val_gen_hf.py): bf16 weights through
transformers, greedy, a fixed new-token budget. The adapter is merged in memory on the same base
snapshot the training used. This checks the weights, NOT a served artefact (no GGUF, no Ollama).
Validation ids come from the frozen split; never trained on.

Output: one {"id","schema_id","finish","n_new","text"} per line, appended and resumable; judged by
scripts/composition_val_judge.py.
"""

import argparse
import hashlib
import json
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

SPLIT_SHA256 = "22546aa6d44507339972139dc8cd28027a8808d5656b8eb59784f24dff984592"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    p.add_argument("--adapter", help="omit for the untuned base (control arm)")
    p.add_argument("--data", default="results/composition-main-training-v2/train.jsonl")
    p.add_argument("--split", default="results/composition-main-training-v2/split.json")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--max-new", type=int, default=2048)
    p.add_argument("--split-sha256", default=SPLIT_SHA256)
    p.add_argument(
        "--role", choices=("all", "generator", "planner"), default="all",
        help="generator: validation rows without the __planner suffix; planner: the planner "
        "prompt of EVERY statement in --population's validation (also those whose teacher "
        "answer failed the audit), read from the planner workload",
    )
    p.add_argument("--population", default="results/composition-main-training-v3/population-split.json")
    p.add_argument("--workload", default="results/composition-main-planner-workload-v1/requests.jsonl")
    p.add_argument("--requests", default="bench/composition/main-ready-v1/requests.jsonl")
    a = p.parse_args()

    split_bytes = Path(a.split).read_bytes()
    if hashlib.sha256(split_bytes).hexdigest() != a.split_sha256:
        raise SystemExit("split.json does not match the frozen split used for training")
    val = json.loads(split_bytes)["validation"]
    if a.role == "planner":
        val = json.loads(Path(a.population).read_text("utf-8"))["validation"]
        workload = {r["id"]: r for r in map(json.loads, Path(a.workload).read_text("utf-8").splitlines())}
        reqs = {r["id"]: r for r in map(json.loads, Path(a.requests).read_text("utf-8").splitlines())}
        rows = {
            i: {
                "schema_id": reqs[i]["schema_id"],
                "messages": [
                    {"role": "system", "content": workload[i]["system"]},
                    {"role": "user", "content": workload[i]["prompt"]},
                ],
            }
            for i in val
        }
    else:
        if a.role == "generator":
            val = [i for i in val if not i.endswith("__planner")]
        rows = {r["id"]: r for r in map(json.loads, Path(a.data).read_text("utf-8").splitlines())}
        for r in rows.values():
            if "schema_id" not in r:  # planner rows carry it only in family "planner:<schema>"
                r["schema_id"] = r["family"].split(":", 1)[1]
    missing = [i for i in val if i not in rows]
    if missing:
        raise SystemExit(f"{len(missing)} validation ids not in the data file")

    done = set()
    if a.out.exists():
        done = {json.loads(x)["id"] for x in a.out.read_text("utf-8").splitlines() if x.strip()}

    tok = AutoTokenizer.from_pretrained(a.base)
    model = AutoModelForCausalLM.from_pretrained(a.base, dtype=torch.bfloat16, device_map="cuda")
    if a.adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, a.adapter).merge_and_unload()
    model.eval()
    stops = {tok.eos_token_id, tok.convert_tokens_to_ids("<|im_end|>")}

    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("a", encoding="utf-8", newline="\n") as sink:
        for i, vid in enumerate(val):
            if vid in done:
                continue
            r = rows[vid]
            ids = tok.apply_chat_template(
                r["messages"], add_generation_prompt=True, return_tensors="pt", return_dict=True
            ).to("cuda")
            with torch.inference_mode():
                gen = model.generate(**ids, max_new_tokens=a.max_new, do_sample=False)
            new = gen[0, ids["input_ids"].shape[1] :]
            finish = "stop" if new[-1].item() in stops else "length"
            sink.write(
                json.dumps(
                    {
                        "id": vid,
                        "schema_id": r["schema_id"],
                        "finish": finish,
                        "n_new": int(new.shape[0]),
                        "text": tok.decode(new, skip_special_tokens=True),
                    }
                )
                + "\n"
            )
            sink.flush()
            print(i, r["schema_id"], finish, int(new.shape[0]), flush=True)


if __name__ == "__main__":
    main()
