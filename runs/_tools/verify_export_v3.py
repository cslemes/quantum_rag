"""Checks on data/train-v3.jsonl before training. The check the v2 verification lacked is (c)."""

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

NUM = re.compile(r"\d+\.\d+|\d+")
new = Path(sys.argv[1] if len(sys.argv) > 1 else "data/train-v3.jsonl")
old = Path("data/train-v2.jsonl")
raw = new.read_bytes()
rows = [json.loads(x) for x in raw.decode("utf-8").splitlines()]
prev = {r["id"]: r for r in map(json.loads, old.read_text("utf-8").splitlines())}
meta = json.loads(new.with_suffix(".meta.json").read_text("utf-8"))
statements = {}
for line in Path("results/distill/train-v2/records.jsonl").read_text("utf-8").splitlines():
    if line:
        r = json.loads(line)
        statements[r["statement_id"]] = r["statement"]

problems = []
# (a) file identity and shape
if hashlib.sha256(raw).hexdigest() != meta["file_sha256"]:
    problems.append("sha256 differs from meta")
if len({r["id"] for r in rows}) != len(rows):
    problems.append("duplicate ids")
# (b) same rows, same completions as v2; the only change is the Task section
if {r["id"] for r in rows} != set(prev):
    problems.append(
        f"row set differs from v2: +{len({r['id'] for r in rows} - set(prev))} "
        f"-{len(set(prev) - {r['id'] for r in rows})}"
    )
same_completion = sum(r["completion"] == prev[r["id"]]["completion"] for r in rows if r["id"] in prev)
same_tail = 0
# (c) the prompt carries the instance
verbatim = all_numbers = 0
for r in rows:
    user = r["messages"][1]["content"]
    st = statements[r["id"]].strip()
    verbatim += user.startswith(f"## Task\n\n{st}\n\n")
    code_numbers = set(NUM.findall(r["completion"]))
    all_numbers += set(NUM.findall(st)) <= set(NUM.findall(user))
    if r["id"] in prev:
        same_tail += user.endswith(prev[r["id"]]["messages"][1]["content"])
print(json.dumps({
    "rows": len(rows),
    "per_family": dict(Counter(r["family"] for r in rows)),
    "skipped": meta["skipped"],
    "qdrant_points": meta["environment"]["qdrant_points"],
    "server_version": meta["environment"]["server_version"],
    "completion_identical_to_v2": same_completion,
    "prompt_is_task_section_plus_v2_prompt": same_tail,
    "statement_verbatim_at_top": verbatim,
    "all_statement_numbers_in_prompt": all_numbers,
    "problems": problems,
}, indent=1))
