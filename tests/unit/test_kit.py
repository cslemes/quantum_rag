"""qcagent.kit primitives checked as classical permutations of basis states (little-endian)."""

import math

import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

from qcagent.kit import (
    add_constant,
    controlled_exchange,
    lower_triangular,
    mark_patterns,
    rotate,
    xor_constant,
)


def image(qc: QuantumCircuit, x: int) -> int:
    """The basis state that x maps to; fails if the circuit is not a permutation on x."""
    col = Operator(qc).data[:, x]
    (nz,) = np.flatnonzero(np.abs(col) > 1e-9)
    assert abs(abs(col[nz]) - 1) < 1e-9
    return int(nz)


def test_xor_constant():
    qc = QuantumCircuit(4)
    xor_constant(qc, [0, 1, 2, 3], 0b1010)
    assert all(image(qc, x) == x ^ 0b1010 for x in range(16))


@pytest.mark.parametrize("patterns", [[0], [3], [1, 2, 5], list(range(1, 8))])
def test_mark_patterns_and_self_inverse(patterns):
    qc = QuantumCircuit(4)
    mark_patterns(qc, [0, 1, 2], 3, patterns)
    for x in range(16):
        data, anc = x & 7, x >> 3
        assert image(qc, x) == data | ((anc ^ (data in patterns)) << 3)
    mark_patterns(qc, [0, 1, 2], 3, patterns)
    assert all(image(qc, x) == x for x in range(16))


@pytest.mark.parametrize("constant", [0, 1, 5, 6, 7])
def test_add_constant_controlled(constant):
    qc = QuantumCircuit(4)
    add_constant(qc, [1, 2, 3], constant, [0])
    for x in range(16):
        c, d = x & 1, x >> 1
        assert image(qc, x) == c | ((((d + constant) % 8) if c else d) << 1)


def test_add_constant_uncontrolled():
    qc = QuantumCircuit(3)
    add_constant(qc, [0, 1, 2], 3)
    assert all(image(qc, x) == (x + 3) % 8 for x in range(8))


@pytest.mark.parametrize("shift", [0, 1, 2, 3, 5])
def test_rotate(shift):
    qc = QuantumCircuit(4)
    rotate(qc, [0, 1, 2, 3], shift)
    for x in range(16):
        y = sum(((x >> j) & 1) << ((j + shift) % 4) for j in range(4))
        assert image(qc, x) == y


def test_lower_triangular():
    rows = [1, 3, 6, 11]  # diagonal bit set, as in the contract; only bits c < t are read
    qc = QuantumCircuit(4)
    lower_triangular(qc, [0, 1, 2, 3], rows)
    for x in range(16):
        y = 0
        for t in range(4):
            bit = (x >> t) & 1
            for c in range(t):
                if (rows[t] >> c) & 1:
                    bit ^= (x >> c) & 1
            y |= bit << t
        assert image(qc, x) == y


def test_controlled_exchange():
    theta = 0.7
    qc = QuantumCircuit(3)
    controlled_exchange(qc, theta, 0, 1, 2)
    u = Operator(qc).data
    c, s = math.cos(theta), math.sin(theta)
    # control q0 = 0: identity on every state with bit 0 clear
    for x in (0, 2, 4, 6):
        assert np.allclose(u[:, x], np.eye(8)[:, x])
    # control = 1, |high low> = |01> (index 0b011) -> c|01> + s|10>
    assert np.allclose(u[[3, 5], 3], [c, s])
    assert np.allclose(u[[3, 5], 5], [-s, c])
    assert np.allclose(u[:, 1], np.eye(8)[:, 1]) and np.allclose(u[:, 7], np.eye(8)[:, 7])
