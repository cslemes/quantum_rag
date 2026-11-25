"""Qiskit constructions independent of main_actions and its numeric matrices."""

import math

from qiskit import QuantumCircuit
from qiskit.circuit.library import RXGate, RYGate, RZGate, StatePreparation

from bench.composition.main_requests import load_contracts


def _rational(p, name):
    return math.pi * p[name + "_num"] / p[name + "_den"]


def _pattern_x(qc, controls, target, pattern):
    zeros = [q for j, q in enumerate(controls) if not (pattern >> j) & 1]
    for q in zeros:
        qc.x(q)
    if controls:
        qc.mcx(controls, target)
    else:
        qc.x(target)
    for q in reversed(zeros):
        qc.x(q)


def _basis_phase(qc, index, phase):
    zeros = [q for q in range(qc.num_qubits) if not (index >> q) & 1]
    for q in zeros:
        qc.x(q)
    qc.mcp(phase, list(range(qc.num_qubits - 1)), qc.num_qubits - 1)
    for q in reversed(zeros):
        qc.x(q)


def _add(qc, wires, constant, external=()):
    # Binary constant addition, high carry destinations updated before low bits.
    for first in range(len(wires)):
        if not (constant >> first) & 1:
            continue
        for last in range(len(wires) - 1, first, -1):
            controls = list(external) + wires[first:last]
            qc.mcx(controls, wires[last])
        if external:
            qc.mcx(list(external), wires[first])
        else:
            qc.x(wires[first])


def _rotate(qc, wires, shift):
    for _ in range(shift):
        for j in range(len(wires) - 1, 0, -1):
            qc.swap(wires[j - 1], wires[j])


def build_main_reference(row):
    by_schema = {c["schema_id"]: c for c in load_contracts()}
    if row["schema_id"] not in by_schema:
        raise ValueError("Unknown schema")
    c = by_schema[row["schema_id"]]
    cid = c["id"]
    n = row["n_qubits"]
    p = row["params"]
    if not c["n_qubits_min"] <= n <= 8 or row["skill_group"] != c["skill_group"]:
        raise ValueError("Invalid reference contract")
    qc = QuantumCircuit(n)
    if cid == "S01":
        qc.ry(_rational(p, "theta"), 0)
        for q in range(1, n):
            qc.cx(q - 1, q)
        qc.rz(_rational(p, "phi"), n - 1)
    elif cid in ("S02", "S03", "S04"):
        # Real-amplitude synthesis followed by explicit basis-selective phases.
        positions = []
        for x in range(2**n):
            if x.bit_count() == (2 if cid == "S03" else 1):
                positions.append(x)
        if cid == "S03":
            positions = [2**j + 2**k for j in range(n) for k in range(j + 1, n)]
        norm = math.sqrt(sum(w * w for w in p["weights"]))
        amplitudes = [0.0] * (2**n)
        scale = 1.0
        if cid == "S04":
            amplitudes[0] = p["a_num"] / p["a_den"]
            scale = math.sqrt(1 - amplitudes[0] ** 2)
        for pos, weight in zip(positions, p["weights"], strict=True):
            amplitudes[pos] = scale * weight / norm
        qc.append(StatePreparation(amplitudes), range(n))
        for pos, num in zip(positions, p["phase_nums"], strict=True):
            _basis_phase(qc, pos, math.pi * num / p["phase_den"])
    elif cid in ("S05", "S06"):
        for q, num in enumerate(p["theta_nums"]):
            qc.ry(math.pi * num / p["theta_den"], q)
        if cid == "S05":
            for q in range(n - 1):
                qc.cz(q, q + 1)
        else:
            for q, num in enumerate(p["phi_nums"]):
                qc.rz(math.pi * num / p["phi_den"], q)
    elif cid == "R01":
        for q in range(n):
            if (p["mask"] >> q) & 1:
                qc.x(q)
        _rotate(qc, list(range(n)), p["shift"])
    elif cid == "R02":
        for target in range(n - 1, -1, -1):
            for control in range(target):
                if (p["lower_rows"][target] >> control) & 1:
                    qc.cx(control, target)
        for q in range(n):
            if (p["mask"] >> q) & 1:
                qc.x(q)
    elif cid == "R03":
        _add(qc, list(range(n)), p["add"])
        for q in range(n):
            if (p["mask"] >> q) & 1:
                qc.x(q)
    elif cid == "R04":
        _add(qc, list(range(1, n)), p["add"], external=[0])
        _rotate(qc, list(range(1, n)), p["shift"])
    elif cid == "R05":
        split = p["split"]
        data = list(range(split, n))
        for source in range(split):
            _add(qc, data, (p["multiplier"] << source) % (1 << len(data)), external=[source])
        for q in range(n):
            if (p["mask"] >> q) & 1:
                qc.x(q)
    elif cid == "R06":
        # Odd multiplication is triangular in binary. Synthesize each high
        # output bit using the still-original low bits and shifted-add terms.
        shifts = [j for j in range(n) if (p["multiplier"] >> j) & 1]
        for target in range(n - 1, 0, -1):
            for lower in range(2**target):
                value = sum(lower << j for j in shifts)
                if (value >> target) & 1:
                    _pattern_x(qc, list(range(target)), target, lower)
        for q in range(n):
            if (p["mask"] >> q) & 1:
                qc.x(q)
    elif cid[0] == "U":
        t = _rational(p, "theta")
        f = _rational(p, "phi") if cid != "U06" else 0
        if cid == "U01":
            qc.cry(t, 0, n - 1)
            qc.rz(f, 1)
        elif cid == "U02":
            qc.crx(t, 0, n - 1)
            qc.rz(f, n - 1)
        elif cid == "U03":
            qc.x(0)
            qc.append(RYGate(t).control(2), [0, 1, n - 1])
            qc.x(0)
            qc.rx(f, 2)
        elif cid == "U04":
            qc.crz(t, 0, n - 1)
            qc.rx(f, n - 1)
        elif cid == "U05":
            qc.crx(t, 0, n - 1)
            qc.cry(f, 1, n - 1)
        else:
            qc.cswap(0, n - 2, n - 1)
            qc.ry(t, n - 1)
    else:
        anc = n - 1
        compute = QuantumCircuit(n)
        if cid == "A01":
            compute.cx(0, anc)
            compute.cx(1, anc)
        elif cid == "A02":
            compute.mcx(list(range(n - 2)), anc)
        elif cid == "A03":
            compute.x(anc)
            _pattern_x(compute, list(range(n - 2)), anc, 0)
        elif cid in ("A04", "A05"):
            m = n - 2
            patterns = [
                x
                for x in range(2**m)
                if (
                    x.bit_count() == p["threshold"]
                    if cid == "A04"
                    else x.bit_count() >= p["threshold"]
                )
            ]
            if len(patterns) > 2 ** (m - 1):
                compute.x(anc)
                patterns = [x for x in range(2**m) if x not in patterns]
            for pattern in patterns:
                _pattern_x(compute, list(range(m)), anc, pattern)
        elif cid == "A06":
            _pattern_x(compute, list(range(n - 3)), anc, p["pattern"])
        else:
            raise ValueError("Unsupported ancilla contract")
        qc.compose(compute, inplace=True)
        t = _rational(p, "theta")
        if cid == "A06":
            exchange = QuantumCircuit(2)
            exchange.cx(0, 1)
            exchange.cry(-2 * t, 1, 0)
            exchange.cx(0, 1)
            qc.append(exchange.to_gate().control(), [anc, n - 3, n - 2])
        else:
            gate = RYGate(t) if cid in ("A02", "A04") else RZGate(t) if cid == "A05" else RXGate(t)
            qc.append(gate.control(), [anc, 2 if cid == "A01" else n - 2])
        qc.compose(compute.inverse(), inplace=True)
    return qc
