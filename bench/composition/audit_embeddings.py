"""Bounded cross-width overlap search; explicit mappings, never a universal clearance."""

import argparse
import hashlib
import io
import itertools
import json
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit, qpy
from qiskit.quantum_info import DensityMatrix, Operator

from bench.composition.builders import expected_action
from bench.composition.channels import channel_matches
from bench.composition.embeddings import embed_indices, embedded_action
from bench.composition.schema import load_catalog
from qcagent.validators.sandbox import WorkerPool
from qcagent.validators.subspace import equivalent_subspace


def audit_embeddings(training, catalog_path):
    catalog = load_catalog(catalog_path)
    params = json.loads(catalog_path.with_name("parameters.json").read_text())
    expected = {t.public.id: expected_action(t, params[t.public.id]) for t in catalog.tasks}
    report = dict(
        source_sha256=hashlib.sha256(training.read_bytes()).hexdigest(),
        catalog_sha256=hashlib.sha256(catalog_path.read_bytes()).hexdigest(),
        rows=0,
        matches=[],
        failures=[],
        comparisons=0,
        scope="Different widths, order-preserving injections, spectators initially zero. "
        "No arbitrary qubit reordering or change of basis; not universal clearance.",
    )
    with WorkerPool(size=1, recycle_after=500) as pool:
        for line in training.read_text().splitlines():
            row = json.loads(line)
            report["rows"] += 1
            code = row["completion"].strip()
            if code.startswith("```"):
                code = code.split("\n", 1)[1].rsplit("```", 1)[0]
            try:
                result = pool.submit(code, timeout=30)
                if not result.ok:
                    raise ValueError(result.stderr[:300])
                circuit = qpy.load(io.BytesIO(result.circuit_qpy))[0]
                width = circuit.num_qubits
                if not 1 <= width <= 8:
                    raise ValueError("Width outside audit capacity")
                try:
                    matrix = Operator(circuit).data
                    density = None
                except Exception:
                    matrix = None
                    density = DensityMatrix.from_instruction(circuit).data
                for task in catalog.tasks:
                    n = task.public.n_qubits
                    if n == width:
                        continue
                    target = expected[task.public.id]
                    if task.valid_inputs[0] != 0:
                        raise ValueError("Zero-input prefilter unavailable")
                    for wires in itertools.combinations(range(max(n, width)), min(n, width)):
                        report["comparisons"] += 1
                        mapped = embed_indices(np.arange(2 ** min(n, width)), wires)
                        if width < n:
                            target_zero = target[mapped, 0]
                            if not np.isclose(np.vdot(target_zero, target_zero).real, 1):
                                continue
                            probe = target_zero
                        else:
                            probe = np.zeros(2**width, dtype=complex)
                            probe[mapped] = target[:, 0]
                        if matrix is not None:
                            possible = equivalent_subspace(matrix[:, [0]], probe[:, None])
                        else:
                            possible = np.isclose(
                                np.vdot(probe, density @ probe).real, 1, atol=1e-8, rtol=0
                            )
                        if not possible:
                            continue
                        if width < n:
                            inputs = task.valid_inputs
                            action = target
                            if matrix is not None:
                                actual = embedded_action(matrix, n, wires, inputs)
                                matches = equivalent_subspace(actual, action)
                            else:
                                expanded = QuantumCircuit(n)
                                expanded.compose(circuit, qubits=list(wires), inplace=True)
                                matches = channel_matches(expanded, inputs, action)
                        else:
                            inputs = embed_indices(task.valid_inputs, wires).tolist()
                            action = np.zeros((2**width, len(inputs)), dtype=complex)
                            action[mapped] = target
                            matches = (
                                equivalent_subspace(matrix[:, inputs], action)
                                if matrix is not None
                                else channel_matches(circuit, inputs, action)
                            )
                        if matches:
                            report["matches"].append(
                                dict(
                                    training_id=row["id"],
                                    task_id=task.public.id,
                                    wires=list(wires),
                                    training_width=width,
                                    catalog_width=n,
                                )
                            )
            except Exception as exc:
                report["failures"].append(dict(id=row["id"], reason=str(exc)[:300]))
            if report["rows"] % 100 == 0:
                print(
                    json.dumps(dict(rows=report["rows"], matches=len(report["matches"]))),
                    flush=True,
                )
    report["status"] = (
        "incomplete"
        if report["failures"]
        else "overlap_found"
        if report["matches"]
        else "no_matches_in_scope"
    )
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--training", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=Path("bench/composition/catalog.yaml"))
    args = parser.parse_args()
    report = audit_embeddings(args.training, args.catalog)
    args.catalog.with_name("training_embeddings.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(json.dumps({k: v for k, v in report.items() if k != "matches"}))


if __name__ == "__main__":
    main()
