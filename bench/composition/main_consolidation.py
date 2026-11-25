"""Verified response consolidation into the frozen request split, before prompt export."""

import argparse
import hashlib
import json
import time
from collections import Counter
from pathlib import Path

from bench.composition.main_preparation import ROOT, _digest, verify_main


def _read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def assemble(requests, split, sources):
    expected = {r["id"]: r for r in requests}
    if len(expected) != len(requests):
        raise ValueError("Duplicate requested IDs")
    assigned = split["train"] + split["validation"]
    if len(assigned) != len(set(assigned)) or set(assigned) != set(expected):
        raise ValueError("Frozen split must cover every request exactly once")
    accepted, lineage = {}, {}
    for source, rows in sources.items():
        for row in rows:
            ident = row["id"]
            if ident not in expected or ident in accepted:
                raise ValueError("Unknown or duplicate accepted ID")
            if any(row.get(key) != value for key, value in expected[ident].items()):
                raise ValueError("Accepted public metadata differs from frozen request")
            if row.get("label") != "verified_against_oracle":
                raise ValueError("Unverified accepted label")
            if not isinstance(row.get("completion"), str) or not row["completion"].strip():
                raise ValueError("Missing accepted code")
            accepted[ident] = row
            lineage[ident] = source
    missing = sorted(set(expected) - set(accepted))
    return dict(
        complete=not missing,
        ready_for_prompt_export=not missing,
        ready_for_training=False,
        remaining_step="Render real attempt-1 base planner/retriever prompts; honor frozen split",
        accepted=[accepted[i] for i in expected if i in accepted],
        train=[accepted[i] for i in split["train"] if i in accepted],
        validation=[accepted[i] for i in split["validation"] if i in accepted],
        missing_ids=missing,
        lineage=lineage,
        accepted_by_schema=dict(Counter(r["schema_id"] for r in accepted.values())),
        missing_by_schema=dict(Counter(expected[i]["schema_id"] for i in missing)),
    )


def load_batch(folder, requests, preparation_sha256, budget):
    folder = Path(folder)
    settled = budget["batches"].get(str(folder.resolve()))
    if not settled or not settled.get("closed") or (folder / "collection.lock").exists():
        raise ValueError("Collection batch is not settled")
    files = [
        folder / name
        for name in (
            "accepted.jsonl",
            "main_summary.json",
            "collection_config.json",
            "collection_journal.jsonl",
        )
    ]
    before = {p.name: _sha(p) for p in files}
    summary = _read(folder / "main_summary.json")
    config = _read(folder / "collection_config.json")
    if summary["preparation_sha256"] != preparation_sha256:
        raise ValueError("Summary preparation differs")
    if config["manifest"]["manifest_sha256"] != preparation_sha256:
        raise ValueError("Configuration preparation differs")
    if config["rows_hash"] != _digest(requests):
        raise ValueError("Collection request hash differs")
    if _sha(folder / "accepted.jsonl") != summary["accepted_sha256"]:
        raise ValueError("Accepted artifact hash differs")
    rows = _rows(folder / "accepted.jsonl")
    if len(rows) != summary["accepted"] or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Accepted summary counts differ")
    if abs(float(settled["spent"]) - summary["budget_accounted_usd"]) > 1e-12:
        raise ValueError("Settled budget differs")
    records = {name: {} for name in ("reserved", "completed", "validated")}
    for event in _rows(folder / "collection_journal.jsonl"):
        kind = event["event"]
        if kind not in records or event["request_id"] in records[kind]:
            raise ValueError("Unknown or duplicate journal event")
        records[kind][event["request_id"]] = event
    reserved, completed, validated = (records[k] for k in ("reserved", "completed", "validated"))
    if reserved.keys() != completed.keys() or not validated.keys() <= completed.keys():
        raise ValueError("Journal has unresolved receipts")
    if any(e["accounting_halt"] for e in completed.values()):
        raise ValueError("Journal accounting unresolved")
    if (
        abs(sum(e["charged_usd"] for e in completed.values()) - summary["budget_accounted_usd"])
        > 1e-12
    ):
        raise ValueError("Journal accounting differs")
    by_row = {}
    for rid, verdict in validated.items():
        if verdict["accepted"]:
            ident = reserved[rid]["row_id"]
            if ident in by_row:
                raise ValueError("Duplicate accepted receipt")
            by_row[ident] = rid
    if set(by_row) != {r["id"] for r in rows}:
        raise ValueError("Accepted receipt IDs differ")
    expected = {r["id"]: r for r in requests}
    for row in rows:
        rid = by_row[row["id"]]
        if row["id"] not in expected or any(
            row.get(k) != v for k, v in expected[row["id"]].items()
        ):
            raise ValueError("Accepted request metadata differs")
        if (
            validated[rid]["code"] != row["completion"]
            or completed[rid]["response_text"] != row["teacher_response"]
            or completed[rid]["state"] != "responded"
            or reserved[rid]["prompt"] != row["prompt"]
        ):
            raise ValueError("Accepted code/prompt does not match validation receipt")
    if before != {p.name: _sha(p) for p in files}:
        raise ValueError("Source changed during consolidation")
    return rows


def consolidate(prepared, output, *, allow_incomplete=False):
    prepared, output = Path(prepared), Path(output)
    if output.exists():
        raise ValueError("Output directory must be new")
    preparation = verify_main(prepared)
    requests = _rows(prepared / "requests.jsonl")
    split = _read(prepared / "split.json")
    pilot = ROOT / "results/composition-pilot-complete-v1"
    pilot_manifest = _read(pilot / "manifest.json")
    if _sha(pilot / "lineage.json") != pilot_manifest["lineage_sha256"]:
        raise ValueError("Pilot lineage hash differs")
    sources = {"pilot": _rows(pilot / "accepted.jsonl")}
    source_hashes = {
        "pilot/accepted.jsonl": _sha(pilot / "accepted.jsonl"),
        "pilot/manifest.json": _sha(pilot / "manifest.json"),
        "pilot/lineage.json": _sha(pilot / "lineage.json"),
    }
    collection = ROOT / "results/composition-main-collection-v1"
    budget = _read(collection / "global-budget/budget.json")
    missing_sources = []
    for name in ("calibration", "remainder"):
        folder = collection / name
        entry = budget["batches"].get(str(folder.resolve()), {})
        if not (folder / "main_summary.json").exists() or not entry.get("closed"):
            if not allow_incomplete:
                raise ValueError(f"Collection source not settled: {name}")
            missing_sources.append(name)
            continue
        rows = load_batch(
            folder, _rows(prepared / f"{name}.jsonl"), preparation["manifest_sha256"], budget
        )
        sources[name] = rows
        for filename in (
            "accepted.jsonl",
            "main_summary.json",
            "collection_config.json",
            "collection_journal.jsonl",
        ):
            source_hashes[f"{name}/{filename}"] = _sha(folder / filename)
        source_hashes[f"{name}/settled_budget_entry"] = _digest(entry)
    result = assemble(requests, split, sources)
    if not result["complete"] and not allow_incomplete:
        raise ValueError("Accepted responses incomplete; do not fill deficits")
    output.mkdir(parents=True, exist_ok=False)
    accepted, train, validation = (result.pop(k) for k in ("accepted", "train", "validation"))
    lineage = result.pop("lineage")
    for name, rows in (
        ("accepted", accepted),
        ("train-candidates", train),
        ("validation-candidates", validation),
    ):
        (output / f"{name}.jsonl").write_text(
            "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows),
            encoding="utf-8",
        )
    (output / "lineage.json").write_text(json.dumps(lineage, indent=2) + "\n")
    result.update(
        stage="verified_raw_candidates_before_prompt_export",
        preview=not result["complete"],
        accepted_count=len(accepted),
        train_count=len(train),
        validation_count=len(validation),
        expected_count=len(requests),
        missing_sources=missing_sources,
        preparation_sha256=preparation["manifest_sha256"],
        frozen_split_sha256=_sha(prepared / "split.json"),
        source_sha256=source_hashes,
        implementation_sha256=_sha(__file__),
        artifacts_sha256={p.name: _sha(p) for p in sorted(output.iterdir())},
    )
    (output / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def finalization_state(collection):
    collection = Path(collection)
    # A stale lock deliberately keeps this waiter blocked; it never clears locks.
    if (collection / "global-budget/budget.lock").exists() or (
        collection / "remainder/collection.lock"
    ).exists():
        return "running"
    path = collection / "global-budget/budget.json"
    if not path.exists():
        return "reconciliation_required"
    entry = _read(path)["batches"].get(str((collection / "remainder").resolve()), {})
    return "settled" if entry.get("closed") else "reconciliation_required"


def wait_for_settlement(collection):
    print("Waiting for collection settlement; no paid calls or lock removal.", flush=True)
    while True:
        state = finalization_state(collection)
        if state == "settled":
            return
        if state != "running":
            raise ValueError("Collection is unclosed without locks; reconciliation required")
        time.sleep(30)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--allow-incomplete", action="store_true")
    parser.add_argument("--wait-for-collection", action="store_true")
    args = parser.parse_args()
    if args.wait_for_collection:
        if args.allow_incomplete:
            parser.error("Automatic finalization requires a complete dataset")
        wait_for_settlement(ROOT / "results/composition-main-collection-v1")
    result = consolidate(args.prepared, args.out, allow_incomplete=args.allow_incomplete)
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k not in ("source_sha256", "missing_ids", "artifacts_sha256")
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
