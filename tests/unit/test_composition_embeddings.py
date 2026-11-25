import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

from bench.composition.embeddings import embedded_action
from qcagent.validators.subspace import equivalent_subspace


def test_nonadjacent_embedding_preserves_spectators_on_all_inputs():
    small = QuantumCircuit(2)
    small.h(0)
    small.cx(0, 1)
    large = QuantumCircuit(4)
    large.h(3)
    large.cx(3, 1)
    action = embedded_action(Operator(small).data, 4, [3, 1], list(range(16)))
    assert equivalent_subspace(action, Operator(large).data)
    large.x(0)
    assert not equivalent_subspace(action, Operator(large).data)


def test_embedding_respects_input_subspace():
    small = np.array([[0, 1], [1, 0]])
    expected = np.eye(8)[:, [4, 5]]
    assert equivalent_subspace(embedded_action(small, 3, [2], [0, 1]), expected)


def test_cross_width_audit_handles_both_directions_and_reset(tmp_path, monkeypatch):
    import io
    import json
    from types import SimpleNamespace

    from qiskit import qpy

    import bench.composition.audit_embeddings as audit

    circuits = {}
    for name, width in [("small", 2), ("large", 4), ("reset", 2)]:
        qc = QuantumCircuit(width)
        if name == "reset":
            qc.reset(range(width))
        qc.x(0)
        circuits[name] = qc

    class Pool:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def submit(self, code, **kwargs):
            buf = io.BytesIO()
            qpy.dump(circuits[code], buf)
            return SimpleNamespace(ok=True, circuit_qpy=buf.getvalue())

    tasks = [
        SimpleNamespace(public=SimpleNamespace(id=name, n_qubits=3), valid_inputs=inputs)
        for name, inputs in [("unitary", list(range(8))), ("state", [0])]
    ]
    qc = QuantumCircuit(3)
    qc.x(0)
    matrix = Operator(qc).data
    monkeypatch.setattr(audit, "WorkerPool", Pool)
    monkeypatch.setattr(audit, "load_catalog", lambda path: SimpleNamespace(tasks=tasks))
    monkeypatch.setattr(audit, "expected_action", lambda task, p: matrix[:, task.valid_inputs])
    catalog = tmp_path / "catalog.yaml"
    catalog.write_text("fixture")
    catalog.with_name("parameters.json").write_text(json.dumps({"unitary": {}, "state": {}}))
    training = tmp_path / "training.jsonl"
    training.write_text("\n".join(json.dumps(dict(id=k, completion=k)) for k in circuits))
    report = audit.audit_embeddings(training, catalog)
    pairs = {(m["training_id"], m["task_id"]) for m in report["matches"]}
    assert pairs == {
        ("small", "unitary"),
        ("small", "state"),
        ("large", "unitary"),
        ("large", "state"),
        ("reset", "state"),
    }
    assert report["failures"] == []
