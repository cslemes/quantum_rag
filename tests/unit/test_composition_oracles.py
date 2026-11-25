import numpy as np
from qiskit.quantum_info import Operator

from bench.composition.build_catalog import build_catalog
from bench.composition.builders import build_reference, expected_action
from qcagent.validators.subspace import equivalent_subspace


def test_all_catalog_references_match_independent_actions():
    catalog, params = build_catalog()
    for task in catalog.tasks:
        circuit = build_reference(task, params[task.public.id])
        actual = Operator(circuit).data[:, task.valid_inputs]
        expected = expected_action(task, params[task.public.id])
        assert equivalent_subspace(actual, expected), task.public.id
        assert np.allclose(expected.conj().T @ expected, np.eye(expected.shape[1])), task.public.id


def test_marked_basis_states_are_inside_register():
    catalog, params = build_catalog()
    for task in catalog.tasks:
        if task.family == "amplitude_amplification":
            assert 0 <= params[task.public.id]["marked"] < 2**task.public.n_qubits
