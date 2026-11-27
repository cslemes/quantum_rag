import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

from bench.composition.channels import channel_matches


def test_reset_zero_ancilla_preserves_coherent_data():
    qc = QuantumCircuit(3)
    qc.reset(2)
    qc.h(0)
    qc.cx(0, 1)
    ref = QuantumCircuit(3)
    ref.h(0)
    ref.cx(0, 1)
    assert channel_matches(qc, [0, 1, 2, 3], Operator(ref).data[:, :4])


def test_reset_destroys_superpositions_even_when_basis_outputs_match():
    qc = QuantumCircuit(2)
    qc.cx(0, 1)
    qc.reset(1)
    assert not channel_matches(qc, [0, 1], np.eye(4)[:, :2])


def test_random_reset_branches_can_have_same_pure_output():
    qc = QuantumCircuit(2)
    qc.h(1)
    qc.reset(1)
    assert channel_matches(qc, [0, 1], np.eye(4)[:, :2])


def test_reset_state_preparation_and_wrong_state():
    qc = QuantumCircuit(2)
    qc.reset(0)
    qc.h(0)
    ref = QuantumCircuit(2)
    ref.h(0)
    assert channel_matches(qc, [0], Operator(ref).data[:, [0]])
    assert not channel_matches(qc, [0], np.eye(4)[:, [0]])


def test_initialize_is_supported_without_treating_it_as_unitary():
    qc = QuantumCircuit(3)
    state = np.zeros(8, dtype=complex)
    state[0] = state[7] = 1 / np.sqrt(2)
    qc.initialize(state, range(3))
    assert channel_matches(qc, [0], state[:, None])
    assert not channel_matches(qc, list(range(8)), np.eye(8))
