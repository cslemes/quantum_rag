r"""How much of each benchmark task's statement reaches the generator through the planner's
requirements (the generator prompt carries the requirements, never the statement).

Not a registered analysis; a description of stored runs. Proxy, fixed before looking at the counts:
the numeric literals of the task statement (regex \d+\.\d+|\d+, distinct, minus the task's own
n_qubits) that reappear in the text of the requirements (description + value). Decimals
(angles, weights, coefficients) are counted apart: they cannot be guessed.

    python runs/_tools/spec_survival.py label=results/<id>/runs.jsonl ...
"""
import glob
from pathlib import Path
import json
import re
import statistics
import sys

from analysis.cross_profile import depth_at_1
from bench.runner import iter_records

NUM = re.compile(r"\d+\.\d+|\d+")
tasks = {}
for f in glob.glob("bench/tasks/*/*.json"):
    t = json.load(open(f, encoding="utf-8"))
    tasks[t["task_id"]] = t

out = {}
for arg in sys.argv[1:]:
    label, path = arg.split("=", 1)
    rows = []
    for r in iter_records(Path(path)):
        t = tasks[r.task_id]
        want = set(NUM.findall(t["prompt"])) - {str(t["n_qubits"])}
        dec = {x for x in want if "." in x}
        p = next(e for e in r.trace if e["node"] == "planner")
        reqs = p.get("requirements") or []
        text = " ".join(f"{q['description']} {json.dumps(q.get('value'))}" for q in reqs)
        got = set(NUM.findall(text))
        rows.append({
            "task": r.task_id,
            "planner": "unparseable" if "unparseable_response" in p
            else "rejected" if p.get("rejected") else "parsed",
            "n_reqs": len(reqs),
            "property": any(q["kind"] == "property" for q in reqs),
            "want": len(want), "kept": len(want & got),
            "dec_want": len(dec), "dec_kept": len(dec & got),
            "depth": depth_at_1(r), "status": r.status,
        })
    n = len(rows)
    num = [x for x in rows if x["want"]]
    dec = [x for x in rows if x["dec_want"]]
    s = {
        "tasks": n,
        "planner": {k: sum(x["planner"] == k for x in rows) for k in ("parsed", "unparseable", "rejected")},
        "generator_ran_with_no_requirements": sum(x["n_reqs"] == 0 and x["depth"] is not None for x in rows),
        "has_property_requirement": sum(x["property"] for x in rows),
        "tasks_with_numbers": len(num),
        "all_numbers_kept": sum(x["kept"] == x["want"] for x in num),
        "no_number_kept": sum(x["kept"] == 0 for x in num),
        "median_number_recall": statistics.median(x["kept"] / x["want"] for x in num),
        "tasks_with_decimals": len(dec),
        "all_decimals_kept": sum(x["dec_kept"] == x["dec_want"] for x in dec),
        "any_decimal_kept": sum(x["dec_kept"] > 0 for x in dec),
        "depth_mean_by_planner": {
            k: (lambda d: [len(d), round(sum(d) / len(d), 2)] if d else None)(
                [x["depth"] for x in rows if x["planner"] == k and x["depth"] is not None])
            for k in ("parsed", "unparseable")
        },
        "all_numbers_kept_tasks": [x["task"] for x in num if x["kept"] == x["want"]],
    }
    out[label] = s
print(json.dumps(out, indent=1))
