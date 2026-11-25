"""Offline scoring: this module is never imported by the public runner."""

import io
from pathlib import Path

from qiskit import qpy
from qiskit.quantum_info import Operator

from bench.composition.channels import channel_matches
from bench.composition.schema import EvaluationTask
from qcagent.validators.sandbox import WorkerPool
from qcagent.validators.subspace import equivalent_subspace


def score_candidates(
    task: EvaluationTask, candidates: list[str], *, reference_root=Path("bench/composition")
) -> list[dict]:
    if task.oracle_kind == "distribution":
        raise NotImplementedError("Distribution contracts need an explicit probability scorer")
    if task.public.constraint or task.public.assertions_text:
        raise NotImplementedError("Additional public constraints need explicit scoring")
    root = Path(reference_root).resolve()
    reference = (root / task.reference_path).resolve()
    if not reference.is_relative_to(root):
        raise ValueError("Reference path escapes catalog root")
    with reference.open("rb") as stream:
        circuit = qpy.load(stream)[0]
    if circuit.num_qubits != task.public.n_qubits:
        raise ValueError("Reference width disagrees with contract")
    expected = Operator(circuit).data[:, task.valid_inputs]
    scores = []
    with WorkerPool(size=1) as pool:
        for index, code in enumerate(candidates):
            result = pool.submit(code, timeout=30)
            if not result.ok:
                scores.append(
                    dict(
                        index=index,
                        correct=False,
                        status="static_error",
                        detail=result.stderr[:1000],
                    )
                )
                continue
            actual = qpy.load(io.BytesIO(result.circuit_qpy))[0]
            if actual.num_qubits != task.public.n_qubits or any(
                item.operation.name == "measure" for item in actual.decompose(reps=10).data
            ):
                scores.append(dict(index=index, correct=False, status="public_contract_violation"))
                continue
            try:
                try:
                    matrix = Operator(actual).data[:, task.valid_inputs]
                except Exception:
                    matrix = None
                correct = (
                    equivalent_subspace(matrix, expected)
                    if matrix is not None
                    else channel_matches(actual, task.valid_inputs, expected)
                )
                scores.append(dict(index=index, correct=correct, status="scored"))
            except Exception as exc:
                scores.append(
                    dict(index=index, correct=None, status="evaluator_error", detail=str(exc))
                )
    return scores
