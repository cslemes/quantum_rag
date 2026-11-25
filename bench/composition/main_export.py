"""Composition candidates -> real student attempt-1 prompts, before length/GPU preflight.

The runtime caller owns live node construction and must supply an identity probe that
checks the base model, inference settings, embedding model and retrieval index.
This module never uses teacher prompts as student inputs or replaces refused rows.
"""

import json
from pathlib import Path

from bench.composition.main_consolidation import _read, _rows, _sha, assemble
from bench.composition.main_preparation import verify_main
from qcagent.distill.export import attempt1_messages, fenced


def _identity(probe):
    value = json.loads(json.dumps(probe(), sort_keys=True))
    if not isinstance(value, dict) or not all(value.get(k) for k in ("planner", "retriever")):
        raise ValueError("Missing planner/retriever identity")
    return value


def render(rows, split, *, planner, retriever, identity):
    """Render complete verified inputs; refused planner/retriever rows remain deficits."""
    # Reuse the consolidation gate for exact membership and verified labels.
    requests = [{k: r[k] for k in ("id", "statement", "family", "schema_id")} for r in rows]
    assembled = assemble(requests, split, {"verified": rows})
    if not split["train"] or not split["validation"] or not assembled["complete"]:
        raise ValueError("Expected complete nonempty frozen partitions")
    environment = _identity(identity)
    by_id = {r["id"]: r for r in rows}
    rendered, deficits = {}, {}
    for ident in split["train"] + split["validation"]:
        row = by_id[ident]
        messages, reason = attempt1_messages(row["statement"], ident, planner, retriever)
        if _identity(identity) != environment:
            raise ValueError("Runtime identity changed during prompt export")
        if messages is None:
            deficits[ident] = reason
            continue
        rendered[ident] = {
            "id": ident,
            "family": row["family"],
            "schema_id": row["schema_id"],
            "messages": messages,
            "completion": fenced(row["completion"]),
        }
    return {
        "train": [rendered[i] for i in split["train"] if i in rendered],
        "validation": [rendered[i] for i in split["validation"] if i in rendered],
        "complete": not deficits,
        "deficits": deficits,
        "environment": environment,
        "ready_for_training": False,
        "remaining_step": "Token length preflight and GPU smoke; freeze runtime protocol",
    }


def _validate(prepared, source, deficit_review=None, deficit_review_sha256=None):
    if (deficit_review is None) != (deficit_review_sha256 is None):
        raise ValueError("Deficit review path and hash must be supplied together")
    preparation = verify_main(prepared)
    manifest = _read(source / "manifest.json")
    if deficit_review is None and (
        manifest.get("complete") is not True
        or manifest.get("preview") is not False
        or manifest.get("ready_for_prompt_export") is not True
    ):
        raise ValueError("Prompt export requires complete consolidated input")
    if manifest.get("preparation_sha256") != preparation["manifest_sha256"]:
        raise ValueError("Preparation hash mismatch")
    if manifest.get("frozen_split_sha256") != _sha(prepared / "split.json"):
        raise ValueError("Frozen split hash mismatch")
    expected_files = {
        "accepted.jsonl",
        "train-candidates.jsonl",
        "validation-candidates.jsonl",
        "lineage.json",
    }
    artifacts = manifest.get("artifacts_sha256", {})
    if set(artifacts) != expected_files:
        raise ValueError("Incomplete consolidated artifact hash manifest")
    for name, digest in artifacts.items():
        if _sha(source / name) != digest:
            raise ValueError(f"Artifact hash mismatch: {name}")
    split = _read(prepared / "split.json")
    rows = _rows(source / "accepted.jsonl")
    checked = assemble(_rows(prepared / "requests.jsonl"), split, {"consolidated": rows})
    effective = split
    if not checked["complete"] and deficit_review is None:
        raise ValueError("Incomplete accepted membership")
    if deficit_review is not None:
        if _sha(deficit_review) != deficit_review_sha256:
            raise ValueError("Deficit review hash mismatch")
        review = _read(deficit_review)
        if (
            review.get("version") != "reviewed-training-deficit-v1"
            or review.get("source_manifest_sha256") != _sha(source / "manifest.json")
            or review.get("original_split_sha256") != _sha(prepared / "split.json")
        ):
            raise ValueError("Deficit review binding differs")
        if manifest.get("missing_sources") != []:
            raise ValueError("Deficit review requires all sources settled")
        excluded = review.get("excluded_train")
        if (
            not isinstance(excluded, dict)
            or not excluded
            or any(
                not isinstance(reason, str) or not reason.strip() for reason in excluded.values()
            )
            or set(excluded) != set(checked["missing_ids"])
            or set(excluded) != set(manifest.get("missing_ids", []))
            or not set(excluded) <= set(split["train"])
        ):
            raise ValueError("Deficit review must match only missing training IDs with reasons")
        effective = dict(
            split,
            train=[i for i in split["train"] if i not in excluded],
            original_split_sha256=_sha(prepared / "split.json"),
            deficit_review_sha256=deficit_review_sha256,
            excluded_train_ids=sorted(excluded),
        )

    for part, filename in (
        ("train", "train-candidates.jsonl"),
        ("validation", "validation-candidates.jsonl"),
    ):
        if checked[part] != _rows(source / filename):
            raise ValueError("Consolidated partition differs from frozen split")
    if set(_read(source / "lineage.json")) != {r["id"] for r in rows}:
        raise ValueError("Consolidated lineage IDs differ")
    return rows, effective


def export(
    prepared,
    source,
    output,
    *,
    planner,
    retriever,
    identity,
    deficit_review=None,
    deficit_review_sha256=None,
    before_publish=None,
):
    """Produce all.jsonl for the trainer plus partition files and integrity metadata.

    Incomplete rendering is recorded explicitly and is never training-ready. The trainer's
    frozen membership check independently refuses new rendering deficits. The manifest is
    written last; interrupted writes may leave partial files and require a fresh destination.
    Runtime caches, if desired, belong to the supplied nodes.
    """
    prepared, source, output = map(Path, (prepared, source, output))
    if output.exists():
        raise ValueError("Output directory must be new")
    source_digest = _sha(source / "manifest.json")
    rows, split = _validate(prepared, source, deficit_review, deficit_review_sha256)
    report = render(rows, split, planner=planner, retriever=retriever, identity=identity)
    # Long planner passes must not publish against inputs modified while rendering.
    _validate(prepared, source, deficit_review, deficit_review_sha256)
    if _sha(source / "manifest.json") != source_digest:
        raise ValueError("Source manifest changed during export")
    if before_publish is not None:
        before_publish()
    train, validation = report.pop("train"), report.pop("validation")
    output.mkdir(parents=True, exist_ok=False)
    for name, records in (
        ("all", train + validation),
        ("train", train),
        ("validation", validation),
    ):
        (output / f"{name}.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in records),
            encoding="utf-8",
            newline="\n",
        )
    if deficit_review is None:
        (output / "split.json").write_bytes((prepared / "split.json").read_bytes())
    else:
        (output / "original-split.json").write_bytes((prepared / "split.json").read_bytes())
        (output / "deficit-review.json").write_bytes(Path(deficit_review).read_bytes())
        (output / "split.json").write_text(json.dumps(split, indent=2) + "\n", encoding="utf-8")
    report["rendering_complete"] = report["complete"]
    report["collection_complete"] = deficit_review is None
    report["complete"] = report["rendering_complete"] and report["collection_complete"]
    report["excluded_train_ids"] = split.get("excluded_train_ids", [])

    report.update(
        source_manifest_sha256=source_digest,
        frozen_split_sha256=_sha(output / "split.json"),
        implementation_sha256=_sha(__file__),
        train_count=len(train),
        validation_count=len(validation),
        artifacts_sha256={p.name: _sha(p) for p in sorted(output.iterdir())},
    )
    (output / "manifest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report
