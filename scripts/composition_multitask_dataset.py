"""One training file for both roles of the 1.5B: planner rows next to generator rows.

Why one adapter for both (2026-11-24): the pipeline serves planner, generator and critic from the
same model (src/qcagent/live.py), and the goal is the smallest model. ft-v1 tuned only the
generator role and broke the planner (81/120 unparseable); training both roles keeps one model.

Inputs:
  --generator  a training dataset produced by bench.composition.training_dataset.prepare from the
               prompts rendered with the TEACHER planner's requirements (train.jsonl + split.json
               + population-split.json)
  --responses  the teacher planner receipts (scripts/composition_teacher_planner.py) with audit.json

Planner rows: id "<request id>__planner", family "planner:<schema>", system PLANNER_SYSTEM_PROMPT,
user = the statement (exactly what the planner node sends), completion = the teacher's JSON object,
re-serialised compactly. Only receipts that passed the audit (satisfiable, n_qubits equal to the
request's width). Each planner row goes to the partition its request has in the population split,
so no statement is in training under one role and in validation under the other.
"""

import argparse
import hashlib
import json
from pathlib import Path

from qcagent.nodes.planner import PLANNER_SYSTEM_PROMPT

WORKLOAD = Path("results/composition-main-planner-workload-v1/requests.jsonl")
REQUESTS = Path("bench/composition/main-ready-v1/requests.jsonl")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--generator", type=Path, required=True)
    p.add_argument("--responses", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    if a.out.exists():
        raise SystemExit("output must be new")

    gen_rows = [json.loads(s) for s in (a.generator / "train.jsonl").read_text("utf-8").splitlines()]
    gen_split = json.loads((a.generator / "split.json").read_text("utf-8"))
    population = json.loads((a.generator / "population-split.json").read_text("utf-8"))
    audit = json.loads((a.responses / "audit.json").read_text("utf-8"))
    workload = {r["id"]: r for r in map(json.loads, WORKLOAD.read_text("utf-8").splitlines())}
    requests = {r["id"]: r for r in map(json.loads, REQUESTS.read_text("utf-8").splitlines())}

    partition = {i: "train" for i in population["train"]}
    partition.update({i: "validation" for i in population["validation"]})
    planner_rows, planner_split, skipped = [], {"train": [], "validation": []}, {}
    for ident in population["train"] + population["validation"]:
        if ident in audit["bad"]:
            skipped[ident] = audit["bad"][ident]
            continue
        receipt = json.loads((a.responses / f"{ident}.json").read_text("utf-8"))
        assert workload[ident]["system"] == PLANNER_SYSTEM_PROMPT
        text = receipt["response"]["text"]
        payload = json.loads(text[text.index("{") : text.rindex("}") + 1])
        planner_rows.append(
            {
                "id": f"{ident}__planner",
                "family": f"planner:{requests[ident]['schema_id']}",
                "messages": [
                    {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
                    {"role": "user", "content": workload[ident]["prompt"]},
                ],
                "completion": json.dumps(payload, ensure_ascii=False),
            }
        )
        planner_split[partition[ident]].append(f"{ident}__planner")

    split = {
        "train": gen_split["train"] + planner_split["train"],
        "validation": gen_split["validation"] + planner_split["validation"],
    }
    a.out.mkdir(parents=True)
    with (a.out / "train.jsonl").open("w", encoding="utf-8", newline="\n") as sink:
        for r in gen_rows + planner_rows:
            sink.write(json.dumps(r, ensure_ascii=False) + "\n")
    (a.out / "split.json").write_text(json.dumps(split, indent=1), "utf-8")
    manifest = {
        "stage": "multitask_planner_plus_generator",
        "generator_dataset": str(a.generator),
        "generator_manifest_sha256": sha(a.generator / "manifest.json"),
        "teacher_planner_responses": str(a.responses),
        "teacher_planner_audit_sha256": sha(a.responses / "audit.json"),
        "counts": {
            "generator": {k: len(gen_split[k]) for k in ("train", "validation")},
            "planner": {k: len(planner_split[k]) for k in ("train", "validation")},
        },
        "planner_skipped_by_audit": skipped,
        "implementation_sha256": sha(Path(__file__)),
        "train_sha256": sha(a.out / "train.jsonl"),
        "split_sha256": sha(a.out / "split.json"),
    }
    (a.out / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps({k: v for k, v in manifest.items() if k != "planner_skipped_by_audit"}, indent=1))


if __name__ == "__main__":
    main()
