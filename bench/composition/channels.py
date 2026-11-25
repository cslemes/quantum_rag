"""Compare reset channels on a coherent input subspace without dense superoperators."""

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator


def channel_matches(circuit, valid_inputs, expected, *, atol=1e-8, max_branches=256):
    """Every restricted Kraus map must be a scalar multiple of the same isometry.

    This compares coherences as well as basis states. Branch limits raise instead
    of silently certifying an unexamined circuit. Measurements are unsupported.
    """
    n = circuit.num_qubits
    size = 2**n
    expected = np.asarray(expected, dtype=complex)
    if expected.shape != (size, len(valid_inputs)) or not np.isfinite(expected).all():
        raise ValueError("Invalid expected action")
    if not np.allclose(expected.conj().T @ expected, np.eye(len(valid_inputs)), atol=atol, rtol=0):
        raise ValueError("Expected action must be an isometry")
    branches = [np.eye(size, dtype=complex)[:, valid_inputs]]
    expanded = circuit.decompose(reps=10)
    segment = QuantumCircuit(n)

    def flush():
        nonlocal branches, segment
        if segment.data:
            matrix = Operator(segment).data
            branches = [matrix @ branch for branch in branches]
            segment = QuantumCircuit(n)

    for instruction in expanded.data:
        op = instruction.operation
        qubits = [expanded.find_bit(q).index for q in instruction.qubits]
        if op.name == "barrier":
            continue
        if op.name != "reset":
            if instruction.clbits or getattr(op, "condition", None) is not None:
                raise ValueError("Classical operations are unsupported")
            segment.append(op, qubits)
            continue
        flush()
        bit = 1 << qubits[0]
        zero = np.arange(size)[(np.arange(size) & bit) == 0]
        updated = []
        for branch in branches:
            for rows in (zero, zero | bit):
                child = np.zeros_like(branch)
                child[zero] = branch[rows]
                if np.any(child):
                    updated.append(child)
        if len(updated) > max_branches:
            raise ValueError("Reset branch limit exceeded")
        branches = updated
    flush()
    norm = np.vdot(expected, expected).real
    probability = 0.0
    for branch in branches:
        scalar = np.vdot(expected, branch) / norm
        if not np.allclose(branch, scalar * expected, atol=atol, rtol=0):
            return False
        probability += abs(scalar) ** 2
    return bool(np.isclose(probability, 1, atol=atol, rtol=0))
