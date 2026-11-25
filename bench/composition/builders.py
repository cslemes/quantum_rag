"""Qiskit constructions and separately derived NumPy actions.

The expected-action path never reads a circuit or calls Qiskit simulation.
"""

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFT


def _rotate(qc, shift):
    n = qc.num_qubits
    # One rightward movement of bit positions, repeated.
    for _ in range(shift % n):
        for j in range(n - 1, 0, -1):
            qc.swap(j, j - 1)


def build_reference(task, p):
    n, s = task.public.n_qubits, task.schema_id
    q = QuantumCircuit(n)
    a = np.pi * p.get("angle_numerator", 0) / p.get("angle_denominator", 1)
    if s == "graph_preparation":
        q.h(range(n))
        for u, v in p["edges"]:
            q.cz(u, v)
        q.z(p["marked"])
    elif s == "rotate_xor":
        _rotate(q, -p["shift"])
        for j in range(n):
            if (p["mask"] >> j) & 1:
                q.x(j)
    elif s == "local_pair_phase":
        q.rz(-2 * a, 0)
        q.rzz(-4 * a, 1, n - 1)
    elif s in ("inverse_fourier", "forward_fourier"):
        q.compose(QFT(n, inverse=p["inverse"], do_swaps=True), inplace=True)
    elif s == "prepare_control":
        q.h(0)
        q.ry(a, 1)
        q.ccx(0, 1, n - 1)
    elif s == "predicate_phase_uncompute":
        q.cx(0, n - 1)
        q.ccx(1, 2, n - 1)
        q.p(a, n - 1)
        q.ccx(1, 2, n - 1)
        q.cx(0, n - 1)
    elif s == "permute_transform_unpermute":
        _rotate(q, 1)
        q.ry(a, 0)
        q.cx(0, 2)
        _rotate(q, -1)
    elif s == "entangle_phase_disentangle":
        q.h(0)
        for j in range(1, n):
            q.cx(0, j)
        q.rz(-2 * a, n - 1)
        for j in reversed(range(1, n)):
            q.cx(0, j)
        q.h(0)
    elif s == "two_registers_interaction":
        q.h(0)
        q.cx(0, 1)
        q.ry(a, 2)
        q.cp(a, 1, 2)
        q.cx(2, n - 1)
    elif s == "phase_then_graph":
        q.h(range(n))
        q.p(a, 0)
        for j in range(1, n):
            q.cz(0, j)
    elif s == "control_then_fourier":
        q.cx(n - 1, 0)
        q.compose(QFT(n - 1), qubits=list(range(n - 1)), inplace=True)
    elif s == "register_product":
        q.h(0)
        q.cx(0, 1)
        q.cx(0, 2)
        q.p(a, 0)
        q.x(3)
        q.h(range(4, n))
    elif s == "phase_then_rotate":
        q.cp(a, 0, 2)
        _rotate(q, 2)
    elif s == "parity_into_output":
        for j in range(3):
            q.cx(j, n - 1)
        q.z(n - 1)
    elif s == "grover_explicit":
        marked = p["marked"]
        if not 0 <= marked < 2**n:
            raise ValueError("marked state outside register")

        def flip(index):
            for j in range(n):
                if not (index >> j) & 1:
                    q.x(j)
            q.h(n - 1)
            q.mcx(list(range(n - 1)), n - 1)
            q.h(n - 1)
            for j in range(n):
                if not (index >> j) & 1:
                    q.x(j)

        q.h(range(n))
        for _ in range(p["rounds"]):
            flip(marked)
            q.h(range(n))
            flip(0)
            q.h(range(n))
        # Diffusion above differs from 2|s><s|-I by global -1.
    elif s == "qpe_exact_phase":
        m = n - 1
        q.h(range(m))
        for j in range(m):
            q.cp(2 * np.pi * p["phase_numerator"] * 2**j / 2**m, j, m)
        q.compose(QFT(m, inverse=True), qubits=list(range(m)), inplace=True)
    elif s == "real_overlap_test":
        q.ry(a, 1)
        q.h(0)
        q.cz(0, 1)
        q.h(0)
    elif s == "single_qubit_overlap":
        q.h(1)
        q.ry(a, 2)
        q.h(0)
        q.cswap(0, 1, 2)
        q.h(0)
    else:
        raise ValueError(s)
    return q


def expected_action(task, p):
    n, s = task.public.n_qubits, task.schema_id
    size = 2**n
    a = np.pi * p.get("angle_numerator", 0) / p.get("angle_denominator", 1)
    c, t = np.cos(a / 2), np.sin(a / 2)
    result = np.zeros((size, len(task.valid_inputs)), complex)

    def bit(x, j):
        return (x >> j) & 1

    def rotate(x, k):
        return sum(bit(x, j) << ((j + k) % n) for j in range(n))

    for col, x in enumerate(task.valid_inputs):
        if s == "graph_preparation":
            for y in range(size):
                parity = bit(y, p["marked"]) + sum(bit(y, u) * bit(y, v) for u, v in p["edges"])
                result[y, col] = (-1) ** parity / np.sqrt(size)
        elif s == "rotate_xor":
            result[rotate(x, -p["shift"]) ^ p["mask"], col] = 1
        elif s == "local_pair_phase":
            result[x, col] = np.exp(
                1j * a * ((-1) ** bit(x, 0) + 2 * (-1) ** (bit(x, 1) + bit(x, n - 1)))
            )
        elif s in ("inverse_fourier", "forward_fourier"):
            sign = -1 if p["inverse"] else 1
            result[:, col] = np.exp(sign * 2j * np.pi * x * np.arange(size) / size) / np.sqrt(size)
        elif s == "prepare_control":
            for b0 in range(2):
                for b1 in range(2):
                    y = b0 + 2 * b1 + ((b0 * b1) << (n - 1))
                    result[y, col] = (c if b1 == 0 else t) / np.sqrt(2)
        elif s == "predicate_phase_uncompute":
            result[x, col] = np.exp(1j * a * (bit(x, 0) ^ (bit(x, 1) * bit(x, 2))))
        elif s == "permute_transform_unpermute":
            z = rotate(x, 1)
            b = bit(z, 0)
            for target in range(2):
                y = (z & ~1) | target
                y ^= target << 2
                amplitude = c if target == b else (t if b == 0 else -t)
                result[rotate(y, -1), col] += amplitude
        elif s == "entangle_phase_disentangle":
            # E^dagger Z_last E = X_0 Z_last; exp(i*a*P)=cos(a)I+i*sin(a)P.
            result[x, col] = np.cos(a)
            result[x ^ 1, col] = 1j * np.sin(a) * (-1) ** bit(x, n - 1)
        elif s == "two_registers_interaction":
            for b in range(2):
                for d in range(2):
                    y = b + 2 * b + 4 * d + (d << (n - 1))
                    result[y, col] = (c if d == 0 else t) * np.exp(1j * a * b * d) / np.sqrt(2)
        elif s == "phase_then_graph":
            for y in range(size):
                result[y, col] = (
                    np.exp(1j * a * bit(y, 0))
                    * (-1) ** (bit(y, 0) * sum(bit(y, j) for j in range(1, n)))
                    / np.sqrt(size)
                )
        elif s == "control_then_fourier":
            high = bit(x, n - 1)
            low = (x ^ (high)) % (size // 2)
            for y in range(size // 2):
                result[y + (high << (n - 1)), col] = np.exp(
                    2j * np.pi * low * y / (size // 2)
                ) / np.sqrt(size // 2)
        elif s == "register_product":
            for b in range(2):
                for rest in range(2 ** (n - 4)):
                    result[7 * b + 8 + (rest << 4), col] = np.exp(1j * a * b) / np.sqrt(
                        2 ** (n - 3)
                    )
        elif s == "phase_then_rotate":
            result[rotate(x, 2), col] = np.exp(1j * a * bit(x, 0) * bit(x, 2))
        elif s == "parity_into_output":
            y = x ^ ((bit(x, 0) ^ bit(x, 1) ^ bit(x, 2)) << (n - 1))
            result[y, col] = (-1) ** bit(y, n - 1)
        elif s == "grover_explicit":
            theta = np.arcsin(1 / np.sqrt(size))
            r = p["rounds"]
            result[:, col] = np.cos((2 * r + 1) * theta) / np.sqrt(size - 1)
            result[p["marked"], col] = np.sin((2 * r + 1) * theta)
        elif s == "qpe_exact_phase":
            width = size // 2
            target = bit(x, n - 1)
            low = x % width
            z = np.arange(width)
            walsh = np.array([(-1) ** int(int(k) & low).bit_count() for k in z])
            phased = walsh * np.exp(2j * np.pi * z * target * p["phase_numerator"] / width)
            result[target * width : (target + 1) * width, col] = np.fft.fft(phased) / width
        elif s == "real_overlap_test":
            result[0, col] = c
            result[3, col] = t
        elif s == "single_qubit_overlap":
            # H-controlled-SWAP-H gives (|0>(ab+ba)+|1>(ab-ba))/2.
            for b1 in range(2):
                for b2 in range(2):
                    ab = (c if b2 == 0 else t) / np.sqrt(2)
                    ba = (c if b1 == 0 else t) / np.sqrt(2)
                    result[2 * b1 + 4 * b2, col] = (ab + ba) / 2
                    result[1 + 2 * b1 + 4 * b2, col] = (ab - ba) / 2
        else:
            raise ValueError(s)
    return result
