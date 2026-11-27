"""Reversible-circuit building blocks that generated code may import (`from qcagent.kit import ...`).

Why (2026-11-27, runs/composition-ft-v3): with one parameter-driven recipe per contract the 1.5B
fixed the contracts whose code is short (threshold_rz, exact_weight, xor_cyclic: 5/5 end to end)
but kept failing those whose recipe carries a long helper copied verbatim (controlled_add,
pattern_exchange) or a loop with easily swapped indices (triangular_affine): it garbles the
helper's body. These are generic primitives, not per-contract answers: little-endian wires
(wires[0] is bit 0), every function appends gates to `qc` and returns nothing.

The sandbox worker runs with the orchestrator's sys.path, so this module is importable there.
"""

import math

import numpy as np
from qiskit.circuit.library import UnitaryGate

__all__ = [
    "xor_constant",
    "mark_patterns",
    "add_constant",
    "rotate",
    "lower_triangular",
    "controlled_exchange",
]


def xor_constant(qc, wires, constant):
    """wires ^= constant: X on every wire whose bit of `constant` is 1."""
    for j, q in enumerate(wires):
        if (constant >> j) & 1:
            qc.x(q)


def mark_patterns(qc, data, ancilla, patterns):
    """ancilla ^= [data is one of `patterns`] (distinct integers, data[0] = bit 0).

    Self-inverse: calling it again with the same patterns returns the ancilla to its value.
    """
    for pattern in sorted(set(patterns)):
        zeros = [q for j, q in enumerate(data) if not (pattern >> j) & 1]
        for q in zeros:
            qc.x(q)
        qc.mcx(list(data), ancilla)
        for q in zeros:
            qc.x(q)


def add_constant(qc, wires, constant, controls=()):
    """wires += constant (mod 2**len(wires)), applied only when every control is 1."""
    controls = list(controls)
    wires = list(wires)
    for first in range(len(wires)):
        if not (constant >> first) & 1:
            continue
        # Carries from the highest wire down, so each condition still reads the original bits.
        for last in range(len(wires) - 1, first, -1):
            qc.mcx(controls + wires[first:last], wires[last])
        if controls:
            qc.mcx(controls, wires[first])
        else:
            qc.x(wires[first])


def rotate(qc, wires, shift):
    """Cyclic rotation: the bit on wires[j] moves to wires[(j + shift) % len(wires)]."""
    wires = list(wires)
    for _ in range(shift % len(wires)):
        for j in range(len(wires) - 1, 0, -1):
            qc.swap(wires[j - 1], wires[j])


def lower_triangular(qc, wires, lower_rows):
    """y = A x over GF(2), A unit lower triangular: bit c (< t) of lower_rows[t] means y_t ^= x_c."""
    wires = list(wires)
    for t in range(len(wires) - 1, -1, -1):  # high targets first: controls still hold inputs
        for c in range(t):
            if (lower_rows[t] >> c) & 1:
                qc.cx(wires[c], wires[t])


def controlled_exchange(qc, theta, control, low, high):
    """When `control` is 1: |01> -> cos|01> + sin|10>, |10> -> -sin|01> + cos|10> on (low, high),
    |00> and |11> unchanged (|high low>, so |01> means low = 1)."""
    c, s = math.cos(theta), math.sin(theta)
    e = np.eye(4, dtype=complex)  # basis index = low + 2*high
    e[1, 1], e[2, 1] = c, s
    e[1, 2], e[2, 2] = -s, c
    qc.append(UnitaryGate(e, label="E").control(1), [control, low, high])
