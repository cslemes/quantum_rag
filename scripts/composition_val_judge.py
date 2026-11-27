"""Judge composition validation answers with the validator that accepted the teacher.

`validate_main_completion` (bench/composition/main_collection.py) is the check every teacher
completion of the main collection passed. Requests come from bench/composition/main-ready-v1.

  generated:  python scripts/composition_val_judge.py runs/.../val-gen-tuned.jsonl
  control:    python scripts/composition_val_judge.py --teacher  (the stored completions; expect 50/50)

Writes <input>.judged.jsonl (or runs/composition-ft-v1/eval/val-teacher.judged.jsonl) and prints
the totals by schema. An evaluator crash is recorded as `evaluator_error` and stays in the
denominator.
"""

import argparse
import json
from collections import Counter
from pathlib import Path

from bench.composition.collection import CollectionHalt
from bench.composition.main_collection import validate_main_completion
from qcagent.config import settings
from qcagent.validators.sandbox import WorkerPool


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("generated", nargs="?", type=Path)
    p.add_argument("--teacher", action="store_true")
    p.add_argument("--requests", default="bench/composition/main-ready-v1/requests.jsonl")
    p.add_argument("--data", default="results/composition-main-training-v2/train.jsonl")
    p.add_argument("--split", default="results/composition-main-training-v2/split.json")
    p.add_argument("--teacher-out", default="runs/composition-ft-v1/eval/val-teacher.judged.jsonl")
    a = p.parse_args()
    if bool(a.generated) == a.teacher:
        raise SystemExit("give a generated file or --teacher, not both")

    requests = {r["id"]: r for r in map(json.loads, Path(a.requests).read_text("utf-8").splitlines())}
    if a.teacher:
        val = json.loads(Path(a.split).read_text("utf-8"))["validation"]
        val = [i for i in val if not i.endswith("__planner")]  # generator rows only
        data = {r["id"]: r for r in map(json.loads, Path(a.data).read_text("utf-8").splitlines())}
        answers = [
            {"id": i, "schema_id": data[i]["schema_id"], "finish": "stop", "text": data[i]["completion"]}
            for i in val
        ]
        out = Path(a.teacher_out)
    else:
        answers = [json.loads(x) for x in a.generated.read_text("utf-8").splitlines() if x.strip()]
        out = a.generated.with_suffix(".judged.jsonl")

    ok, total, reasons = Counter(), Counter(), Counter()
    out.parent.mkdir(parents=True, exist_ok=True)
    with WorkerPool(size=settings.worker_pool_size, recycle_after=50) as pool, out.open(
        "w", encoding="utf-8", newline="\n"
    ) as sink:
        for g in answers:
            try:
                v = validate_main_completion(requests[g["id"]], g["text"], pool)
                accepted, reason = bool(v["accepted"]), v["reason"]
            except CollectionHalt as exc:
                accepted, reason = False, f"evaluator_error:{exc}"
            if not accepted and g.get("finish") == "length":
                reason = f"{reason}|truncated"
            total[g["schema_id"]] += 1
            ok[g["schema_id"]] += accepted
            if not accepted:
                reasons[str(reason)] += 1
            sink.write(json.dumps({**g, "accepted": accepted, "reason": reason}) + "\n")

    print(f"{sum(ok.values())}/{sum(total.values())}")
    for s in sorted(total):
        print(f"  {s}: {ok[s]}/{total[s]}")
    print("rejected:", dict(reasons.most_common()))


if __name__ == "__main__":
    main()
