"""Audit a local historical training export against the composition catalog."""

import argparse
import hashlib
import io
import json
import re
from pathlib import Path

from qiskit import qpy
from qiskit.quantum_info import Operator

from bench.composition.builders import expected_action
from bench.composition.channels import channel_matches
from bench.composition.schema import load_catalog
from qcagent.validators.sandbox import WorkerPool
from qcagent.validators.subspace import equivalent_subspace


def audit_training(path, catalog_path):
    catalog = load_catalog(catalog_path)
    params = json.loads(catalog_path.with_name("parameters.json").read_text())
    expected = {t.public.id: expected_action(t, params[t.public.id]) for t in catalog.tasks}
    report = dict(
        source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        rows=0,
        catalog_sha256=hashlib.sha256(catalog_path.read_bytes()).hexdigest(),
        semantic_matches=[],
        exact_statements=[],
        failures=[],
        missing_schema_id=0,
        reset_circuits=0,
        skipped_width_ids=[],
        scope="Equal-width actions on catalog valid inputs; no padded embedding comparison.",
        composition_provenance=(
            "Historical export lacks schema_id; cannot certify schema exclusion."
        ),
    )
    with WorkerPool(size=1, recycle_after=500) as pool:
        for line in path.read_text().splitlines():
            row = json.loads(line)
            report["rows"] += 1
            report["missing_schema_id"] += not bool(row.get("schema_id"))
            prompt = "\n".join(m["content"] for m in row["messages"] if m["role"] == "user")
            match = re.search(r"## Task\s*\n(.*?)\n## Requirements", prompt, re.S)
            statement = match.group(1).split("\n\nThe requirements below")[0] if match else ""
            statement = " ".join(statement.casefold().split())
            for task in catalog.tasks:
                if statement == " ".join(task.public.statement.casefold().split()):
                    report["exact_statements"].append([row["id"], task.public.id])
            completion = row["completion"].strip()
            if completion.startswith("```"):
                completion = completion.split("\n", 1)[1].rsplit("```", 1)[0]
            result = pool.submit(completion, timeout=30)
            if not result.ok:
                report["failures"].append(dict(id=row["id"], reason=result.stderr[:300]))
                continue
            try:
                circuit = qpy.load(io.BytesIO(result.circuit_qpy))[0]
                if not 3 <= circuit.num_qubits <= 8:
                    report["skipped_width_ids"].append(row["id"])
                    continue
                try:
                    matrix = Operator(circuit).data
                except Exception:
                    matrix = None
                    report["reset_circuits"] += 1
                for task in catalog.tasks:
                    if task.public.n_qubits != circuit.num_qubits:
                        continue
                    matches = (
                        equivalent_subspace(matrix[:, task.valid_inputs], expected[task.public.id])
                        if matrix is not None
                        else channel_matches(circuit, task.valid_inputs, expected[task.public.id])
                    )
                    if matches:
                        report["semantic_matches"].append([row["id"], task.public.id])
            except Exception as exc:
                report["failures"].append(dict(id=row["id"], reason=str(exc)[:300]))
                continue
            if report["rows"] % 100 == 0:
                print(
                    json.dumps(
                        dict(processed=report["rows"], matches=len(report["semantic_matches"]))
                    ),
                    flush=True,
                )
    report["status"] = (
        "incomplete"
        if report["failures"]
        else "overlap_found"
        if report["semantic_matches"] or report["exact_statements"]
        else "no_matches_in_scope"
    )
    return report


def write_exclusions(report, target):
    """Quarantine unresolved rows as well as known overlaps before any reuse."""
    confirmed = sorted(
        {row[0] for key in ("semantic_matches", "exact_statements") for row in report[key]}
    )
    unresolved = sorted({row["id"] for row in report["failures"]})
    manifest = dict(
        source_sha256=report["source_sha256"],
        catalog_sha256=report["catalog_sha256"],
        confirmed_overlap_ids=confirmed,
        unresolved_ids=unresolved,
        exclude_ids=sorted(set(confirmed + unresolved)),
        reuse_cleared=False,
        reason="Schema provenance and cross-width overlap remain unaudited.",
    )
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--training", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=Path("bench/composition/catalog.yaml"))
    args = parser.parse_args()
    report = audit_training(args.training, args.catalog)
    args.catalog.with_name("training_overlap.json").write_text(json.dumps(report, indent=2) + "\n")
    write_exclusions(report, args.catalog.with_name("training_exclusions.json"))
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
