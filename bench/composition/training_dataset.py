"""Explicit no-resampling training membership after planner/retriever attrition."""

import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import math
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")


def verified_files(source, expected):
    if sha(source / "manifest.json") != expected:
        raise ValueError("Manifest hash mismatch")
    manifest = read(source / "manifest.json")
    files = {}
    for name, digest in manifest["artifacts_sha256"].items():
        if Path(name).name != name or name in (".", "..", "manifest.json"):
            raise ValueError("Invalid artifact name")
        raw = (source / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"Artifact hash mismatch: {name}")
        files[name] = raw
    if sha(source / "manifest.json") != expected:
        raise ValueError("Manifest changed during reading")
    return manifest, files


def prepare(source, output, expected_manifest_sha256):
    source, output = Path(source), Path(output)
    if output.exists():
        raise ValueError("Training output must be new")
    manifest, files = verified_files(source, expected_manifest_sha256)
    if not {"all.jsonl", "train.jsonl", "validation.jsonl", "split.json"} <= files.keys():
        raise ValueError("Missing prompt artifacts")
    if not all(manifest.get("environment", {}).get(k) for k in ("planner", "retriever")):
        raise ValueError("Missing prompt environment identity")
    parts = {
        p: [json.loads(s) for s in files[p + ".jsonl"].decode().splitlines()]
        for p in ("all", "train", "validation")
    }
    if parts["all"] != parts["train"] + parts["validation"]:
        raise ValueError("Combined file differs from partitions")
    population = json.loads(files["split.json"])
    assigned = population["train"] + population["validation"]
    ids = [r["id"] for r in parts["all"]]
    if len(set(ids)) != len(ids) or len(set(assigned)) != len(assigned):
        raise ValueError("Duplicate partition IDs")
    deficits = manifest["deficits"]
    allowed = {
        "planner:rejected_input",
        "planner:aborted",
        "planner:infrastructure_error",
        "planner:no_requirements",
        "retriever:no_chunks",
    }
    if (
        not isinstance(deficits, dict)
        or not set(deficits.values()) <= allowed
        or set(ids) & set(deficits)
        or set(ids) | set(deficits) != set(assigned)
    ):
        raise ValueError("Rows and explicit deficits must give exact population coverage")
    effective = {}
    for part in ("train", "validation"):
        active = [r["id"] for r in parts[part]]
        expected = [i for i in population[part] if i not in deficits]
        if not active or active != expected or len(active) != manifest[part + "_count"]:
            raise ValueError("Effective partition differs from frozen membership")
        effective[part] = active
    for row in parts["all"]:
        if (
            [m.get("role") for m in row.get("messages", [])] != ["system", "user"]
            or any(not m.get("content") for m in row["messages"])
            or not row.get("completion", "").startswith("```python\n")
            or not row.get("family")
        ):
            raise ValueError("Malformed training record")
    teacher_excluded = manifest.get("excluded_train_ids", [])
    if "original-split.json" in files:
        original = json.loads(files["original-split.json"])
        if (
            original["validation"] != population["validation"]
            or [i for i in original["train"] if i not in teacher_excluded] != population["train"]
            or set(teacher_excluded) & set(assigned)
        ):
            raise ValueError("Teacher deficit changed original membership")
    output.mkdir(parents=True, exist_ok=False)
    (output / "train.jsonl").write_bytes(files["all.jsonl"])
    (output / "population-split.json").write_bytes(files["split.json"])
    for name in ("original-split.json", "deficit-review.json"):
        if name in files:
            (output / name).write_bytes(files[name])
    effective.update(
        parent_population_split_sha256=hashlib.sha256(files["split.json"]).hexdigest(),
        parent_prompt_manifest_sha256=expected_manifest_sha256,
        selection="retain original partition; exclude reported node failures only",
    )
    write(output / "split.json", effective)
    write(
        output / "exclusions.json",
        {"teacher_missing_train_ids": teacher_excluded, "rendering_deficits": deficits},
    )
    write(output / "prompt-manifest.json", manifest)
    report = {
        "stage": "rendered_training_subset_before_token_preflight",
        "source_manifest_sha256": expected_manifest_sha256,
        "original_counts": {p: len(population[p]) for p in ("train", "validation")},
        "effective_counts": {p: len(effective[p]) for p in ("train", "validation")},
        "teacher_missing_train_ids": teacher_excluded,
        "rendering_deficit_count": len(deficits),
        "ready_for_training": False,
        "validation_scope": "Conditional validation loss; not population accuracy",
        "implementation_sha256": sha(__file__),
        "artifacts_sha256": {p.name: sha(p) for p in sorted(output.iterdir())},
    }
    write(output / "manifest.json", report)
    return report


def lengths(dataset, base, output, expected_manifest_sha256):
    from transformers import AutoTokenizer

    dataset, base, output = map(Path, (dataset, base, output))
    if output.exists():
        raise ValueError("Length report must be new")
    manifest, files = verified_files(dataset, expected_manifest_sha256)
    spec = importlib.util.spec_from_file_location(
        "trainer", Path(__file__).resolve().parents[2] / "scripts/train_qlora.py"
    )
    trainer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(trainer)
    tokenizer = AutoTokenizer.from_pretrained(
        str(base), local_files_only=True, trust_remote_code=False
    )
    rows = [json.loads(s) for s in files["train.jsonl"].decode().splitlines()]
    split = json.loads(files["split.json"])
    if {r["id"] for r in rows} != set(split["train"] + split["validation"]):
        raise ValueError("Training membership mismatch")
    sizes = []
    for row in rows:
        encoded = trainer.encode(tokenizer, row, 10**9)
        sizes.append(
            {"id": row["id"], "prompt": encoded["n_prompt"], "total": len(encoded["input_ids"])}
        )
    violations = [s["id"] for s in sizes if s["prompt"] + 2048 > 16384 or s["total"] > 16384]
    maximum = max(s["total"] for s in sizes)
    report = {
        "dataset_manifest_sha256": expected_manifest_sha256,
        "split_sha256": hashlib.sha256(files["split.json"]).hexdigest(),
        "tokenizer_files_sha256": {
            p.name: sha(p)
            for p in base.iterdir()
            if p.name in ("tokenizer.json", "tokenizer_config.json", "merges.txt", "vocab.json")
        },
        "transformers_version": importlib.metadata.version("transformers"),
        "trainer_sha256": sha(Path(trainer.__file__)),
        "count": len(rows),
        "max_total_tokens": maximum,
        "max_prompt_tokens": max(s["prompt"] for s in sizes),
        "recommended_max_len": math.ceil(maximum / 512) * 512,
        "runtime_context": 16384,
        "runtime_generation_budget": 2048,
        "violating_ids": violations,
        "ready_for_gpu_smoke": not violations,
        "ready_for_training": False,
        "lengths": sizes,
    }
    write(output, report)
    return {k: v for k, v in report.items() if k != "lengths"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("prepare", "lengths"))
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--base", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        result = prepare(args.source, args.out, args.manifest_sha256)
    else:
        if args.base is None:
            parser.error("lengths requires --base")
        result = lengths(args.source, args.base, args.out, args.manifest_sha256)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
