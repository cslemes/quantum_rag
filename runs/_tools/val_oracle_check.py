"""In-distribution check: the 122 validation prompts of ft-v1 (never trained on), answered by the
tuned and the base student, judged by the SAME oracles that judged the teacher (pilot._score).
Control: the teacher's stored completion for the same rows must be accepted.

Not a registered analysis. No state reset between calls (the benchmark resets per task)."""

from __future__ import annotations

import copy
import json
import os
import sys
from collections import Counter
from pathlib import Path

import httpx

from qcagent.config import settings
from qcagent.distill.families import PRODUCTION_FAMILIES
from qcagent.distill.pilot import _latest_records, _score
from qcagent.distill.rejudge import VERDICT_FIELDS
from qcagent.validators.sandbox import WorkerPool

HOST = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
OPTIONS = {"temperature": 0.0, "num_ctx": 16384, "repeat_penalty": 1.1, "repeat_last_n": 64}
MODELS = {"tuned": "qwen2.5-coder-ft:1.5b-v1", "base": "qwen2.5-coder:1.5b"}
ADMITTED = 700
OUT = Path("runs/ft-v1/val-oracle-check.jsonl")


def judge(record: dict, text: str, finish: str, family, v, pool) -> dict:
    again = {k: copy.deepcopy(x) for k, x in record.items() if k not in VERDICT_FIELDS}
    again["label"] = None
    again["reject_reason"] = None
    again["provenance"] = {"derived": {"finish_reason": finish}}
    _score(again, text, family, v, pool)
    return {"label": again.get("label"), "reject_reason": again.get("reject_reason")}


def main() -> int:
    val = set(json.loads(Path("runs/ft-v1/split.json").read_text())["val_ids"])
    rows = [
        r
        for r in map(json.loads, Path("data/train-v2.jsonl").read_text("utf-8").splitlines())
        if r["id"] in val
    ]
    records = {
        r["statement_id"]: r
        for r in _latest_records(Path("results/distill/train-v2/records.jsonl")).values()
    }
    families = {f.name: f for f in PRODUCTION_FAMILIES}
    variations = {n: {v.key: v for v in f.variations(ADMITTED)} for n, f in families.items()}
    done = set()
    if OUT.exists():
        done = {(r["id"], r["who"]) for r in map(json.loads, OUT.read_text("utf-8").splitlines())}
    with WorkerPool(size=settings.worker_pool_size, recycle_after=50) as pool, OUT.open(
        "a", encoding="utf-8", newline="\n"
    ) as sink, httpx.Client(timeout=900) as http:
        for who in ("teacher", "tuned", "base"):
            for row in rows:
                if (row["id"], who) in done:
                    continue
                record = records[row["id"]]
                family = families[record["family"]]
                v = variations[family.name][record["variation_key"]]
                if who == "teacher":
                    text, finish = row["completion"], "stop"
                else:
                    reply = http.post(
                        f"{HOST}/api/chat",
                        json={
                            "model": MODELS[who],
                            "stream": False,
                            "options": OPTIONS,
                            "messages": row["messages"],
                        },
                    ).json()
                    text, finish = reply["message"]["content"], reply.get("done_reason", "stop")
                verdict = judge(record, text, finish, family, v, pool)
                sink.write(
                    json.dumps(
                        {"id": row["id"], "family": family.name, "who": who, "finish": finish,
                         "text": text, **verdict}
                    )
                    + "\n"
                )
                sink.flush()
    table: dict[str, Counter] = {}
    reasons: dict[str, Counter] = {}
    for r in map(json.loads, OUT.read_text("utf-8").splitlines()):
        table.setdefault(r["who"], Counter())[(r["family"], bool(r["label"]))] += 1
        if not r["label"]:
            reasons.setdefault(r["who"], Counter())[str(r["reject_reason"])] += 1
    for who, counts in table.items():
        fams = sorted({f for f, _ in counts})
        ok = sum(counts[(f, True)] for f in fams)
        total = sum(counts.values())
        print(who, f"{ok}/{total}", {f: f"{counts[(f, True)]}/{counts[(f, True)] + counts[(f, False)]}" for f in fams})
        print("   rejected:", dict(reasons.get(who, {})))
    return 0


if __name__ == "__main__":
    sys.exit(main())
