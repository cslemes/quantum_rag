"""Judge planner answers on the validation statements with the planner node's own parser.

Same verdicts as scripts/composition_teacher_planner.py audit: `ok` = parseable, satisfiable and an
integer n_qubits requirement equal to the request's width. Every statement in the validation
population is in the denominator (also those whose teacher answer failed the audit).

  python scripts/composition_val_judge_planner.py runs/composition-ft-v2/eval/plan-tuned.jsonl

Writes <input>.judged.jsonl and prints totals by status and by schema.
"""

import argparse
import json
from collections import Counter
from pathlib import Path

from qcagent.nodes.planner import _extracted_n_qubits, _parse_planner_response


def verdict(text: str, want: int) -> tuple[str, str | None]:
    try:
        ok, reason, reqs = _parse_planner_response(text)
    except Exception as exc:  # noqa: BLE001 - every parse failure is a verdict
        return "unparseable", str(exc)[:200]
    if not ok:
        return "rejected", reason
    got = _extracted_n_qubits(reqs)
    if got != want:
        return "wrong_n_qubits", f"{got} != {want}"
    return "ok", None


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("generated", type=Path)
    p.add_argument("--requests", default="bench/composition/main-ready-v1/requests.jsonl")
    a = p.parse_args()
    requests = {r["id"]: r for r in map(json.loads, Path(a.requests).read_text("utf-8").splitlines())}
    answers = [json.loads(x) for x in a.generated.read_text("utf-8").splitlines() if x.strip()]

    status, by_schema = Counter(), Counter()
    out = a.generated.with_suffix(".judged.jsonl")
    with out.open("w", encoding="utf-8", newline="\n") as sink:
        for g in answers:
            s, detail = verdict(g["text"], int(requests[g["id"]]["n_qubits"]))
            if s != "ok" and g.get("finish") == "length":
                detail = f"{detail}|truncated"
            status[s] += 1
            by_schema[(g["schema_id"], s == "ok")] += 1
            sink.write(json.dumps({**g, "status": s, "detail": detail}, ensure_ascii=False) + "\n")

    print(f"ok {status['ok']}/{len(answers)}", dict(status))
    for schema in sorted({k[0] for k in by_schema}):
        print(f"  {schema}: {by_schema[(schema, True)]}/{by_schema[(schema, True)] + by_schema[(schema, False)]}")


if __name__ == "__main__":
    main()
