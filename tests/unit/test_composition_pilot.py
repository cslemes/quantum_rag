from collections import Counter

import numpy as np
from qiskit.quantum_info import Operator

from bench.composition.pilot import build_pilot, pilot_action, pilot_reference
from qcagent.validators.subspace import equivalent_subspace


def test_balanced_unique_pilot_and_independent_references():
    rows = build_pilot()
    assert len(rows) == 200
    assert Counter(r["skill_group"] for r in rows) == {str(i): 50 for i in range(1, 5)}
    assert len({r["id"] for r in rows}) == 200
    for row in rows:
        action = pilot_action(row)
        assert equivalent_subspace(
            Operator(pilot_reference(row)).data[:, row["valid_inputs"]], action
        )
        assert np.allclose(action.conj().T @ action, np.eye(action.shape[1]))
        assert 3 <= row["n_qubits"] <= 8
        assert str(row["n_qubits"]) in row["statement"]


def test_ancilla_is_clean_and_dirty_variant_is_rejected():
    row = next(r for r in build_pilot() if r["skill_group"] == "4")
    circuit = pilot_reference(row)
    circuit.x(row["n_qubits"] - 1)
    assert not equivalent_subspace(
        Operator(circuit).data[:, row["valid_inputs"]], pilot_action(row)
    )


def test_pilot_is_reproducible():
    assert build_pilot() == build_pilot()
