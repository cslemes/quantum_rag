"""Verify and export reference artifacts without model calls."""

import argparse
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from qiskit import qpy
from qiskit.quantum_info import Operator

from bench.composition.builders import build_reference, expected_action
from bench.composition.mutations import targeted_mutations
from bench.composition.schema import load_catalog
from qcagent.validators.subspace import equivalent_subspace


def verify_catalog(path: Path, *, write_references: bool = False) -> dict:
    catalog = load_catalog(path)
    params = json.loads(path.with_name("parameters.json").read_text(encoding="utf-8"))
    actions = {}
    refs = {}
    failures = []
    mutations = []
    for task in catalog.tasks:
        tid = task.public.id
        circuit = build_reference(task, params[tid])
        action = expected_action(task, params[tid])
        actual = Operator(circuit).data[:, task.valid_inputs]
        actions[tid] = action
        refs[tid] = circuit
        if not equivalent_subspace(actual, action):
            failures.append(dict(id=tid, reason="reference_mismatch"))
        if not np.allclose(action.conj().T @ action, np.eye(action.shape[1]), atol=1e-8, rtol=0):
            failures.append(dict(id=tid, reason="nonisometric_action"))
        detected = 0
        for gate in ("x", "z"):
            for qubit in range(task.public.n_qubits):
                mutant = circuit.copy()
                getattr(mutant, gate)(qubit)
                changed = not equivalent_subspace(
                    Operator(mutant).data[:, task.valid_inputs], action
                )
                mutations.append(dict(id=tid, mutation=f"{gate}({qubit})", detected=changed))
                detected += changed
        detected_kinds = set()
        for name, mutant in targeted_mutations(circuit):
            kind = name.split(":")[0]
            if kind in detected_kinds:
                continue
            changed = not equivalent_subspace(Operator(mutant).data[:, task.valid_inputs], action)
            mutations.append(dict(id=tid, mutation=name, detected=changed))
            if changed:
                detected_kinds.add(kind)
        if not detected:
            failures.append(dict(id=tid, reason="no_detected_mutation"))
    duplicates = []
    for i, left in enumerate(catalog.tasks):
        for right in catalog.tasks[i + 1 :]:
            if (
                left.oracle_kind == right.oracle_kind
                and left.valid_inputs == right.valid_inputs
                and actions[left.public.id].shape == actions[right.public.id].shape
                and equivalent_subspace(actions[left.public.id], actions[right.public.id])
            ):
                duplicates.append([left.public.id, right.public.id])
    artifacts = {}
    if write_references and not failures and not duplicates:
        for task in catalog.tasks:
            target = (path.parent / task.reference_path).resolve()
            if not target.is_relative_to(path.parent.resolve()):
                raise ValueError("reference path escapes catalog directory")
            buffer = io.BytesIO()
            qpy.dump(refs[task.public.id], buffer)
            data = buffer.getvalue()
            restored = qpy.load(io.BytesIO(data))[0]
            if not equivalent_subspace(
                Operator(restored).data[:, task.valid_inputs], actions[task.public.id]
            ):
                raise ValueError(f"QPY round trip changed {task.public.id}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            artifacts[task.public.id] = hashlib.sha256(data).hexdigest()
    return dict(
        status="verified" if not failures and not duplicates else "failed",
        tasks=len(catalog.tasks),
        failures=failures,
        duplicates=duplicates,
        mutations=mutations,
        reference_sha256=artifacts,
        catalog_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        parameters_sha256=hashlib.sha256(
            path.with_name("parameters.json").read_bytes()
        ).hexdigest(),
        scope="Equal widths, contracts and valid inputs only; cross-width embeddings not audited.",
        mutation_scope=(
            "X/Z, control-target, angle sign, adjacent order; equivalent cases reported."
        ),
        frozen=False,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", type=Path, default=Path("bench/composition/catalog.yaml"))
    parser.add_argument("--write-references", action="store_true")
    args = parser.parse_args()
    report = verify_catalog(args.catalog, write_references=args.write_references)
    args.catalog.with_name("verification.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps({k: v for k, v in report.items() if k not in ("mutations", "reference_sha256")})
    )
    if report["status"] != "verified":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
