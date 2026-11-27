"""Draft pilot requests with independent analytic actions; no teacher completions."""

import hashlib
import json
import math

import numpy as np
from qiskit import QuantumCircuit

# Selected offline by the recorded exact exclusion rule; no evaluation at generation time.
PERMUTATION_CASES = (
    (4, 1),
    (5, 1),
    (6, 1),
    (7, 1),
    (8, 3),
    (4, 3),
    (5, 3),
    (6, 3),
    (7, 5),
    (8, 5),
    (4, 5),
    (5, 7),
    (6, 5),
    (7, 7),
    (8, 9),
    (4, 7),
    (5, 11),
    (6, 7),
    (7, 9),
    (8, 11),
    (4, 15),
    (5, 15),
    (6, 9),
    (7, 11),
    (8, 13),
    (5, 31),
    (6, 11),
    (7, 13),
    (8, 15),
    (6, 13),
    (7, 15),
    (8, 17),
    (6, 15),
    (7, 19),
    (8, 19),
    (6, 21),
    (7, 21),
    (8, 21),
    (6, 23),
    (7, 23),
    (8, 23),
    (6, 27),
    (7, 27),
    (8, 25),
    (6, 31),
    (7, 29),
    (8, 27),
    (6, 63),
    (7, 31),
    (8, 29),
)


def build_pilot():
    rows = []
    for group in range(1, 5):
        for index in range(50):
            n = (4 + index % 5) if group in (2, 4) else (3 + index % 6)
            if group == 2:
                n = PERMUTATION_CASES[index][0]
            params = dict(theta_num=index + 1, theta_den=103, phi_num=2 * index + 1, phi_den=107)
            theta = f"{params['theta_num']}*pi/{params['theta_den']}"
            phi = f"{params['phi_num']}*pi/{params['phi_den']}"
            if group == 1:
                family, schema = "biased_cat_state", "biased_cat_then_relative_phase"
                kind, inputs = "statevector", [0]
                description = (
                    f"A partir de |0...0>, prepare cos(theta/2)*exp(-i*phi/2)*|0...0> "
                    f"+ sin(theta/2)*exp(i*phi/2)*|1...1>, com theta={theta}, phi={phi}."
                )
            elif group == 2:
                family, schema = "affine_permutation", "xor_then_cyclic_permutation"
                kind, inputs = "unitary", list(range(2**n))
                params = dict(mask=PERMUTATION_CASES[index][1], shift=1)
                description = (
                    f"Para toda entrada |x>, faça z=x XOR {params['mask']}; "
                    f"desloque ciclicamente os n bits de z por {params['shift']} posições, "
                    "levando o bit j para (j+deslocamento) mod n. Produza |y> sem fases relativas."
                )
            elif group == 3:
                family, schema = "controlled_rotation", "controlled_ry_then_spectator_rz"
                kind, inputs = "unitary", list(range(2**n))
                description = (
                    f"Em qualquer entrada, aplique RY({theta}) em q{n - 1} "
                    f"condicionada a q0=1 e depois RZ({phi}) em q1; preserve os demais qubits. "
                    "RY(a)|0>=cos(a/2)|0>+sin(a/2)|1>; "
                    "RY(a)|1>=-sin(a/2)|0>+cos(a/2)|1>. "
                    "RZ(a)=diag(exp(-i*a/2),exp(i*a/2))."
                )
            else:
                family, schema = "parity_controlled_rotation", "parity_rx_target_clean_ancilla"
                kind, inputs = "subspace", list(range(2 ** (n - 1)))
                description = (
                    f"q{n - 1} é uma ancilla inicialmente em |0>. Para qualquer estado "
                    f"dos dados q0 até q{n - 2}, aplique RX({theta}) em q2 se x0 XOR x1=1, "
                    f"e identidade se a paridade for zero. Devolva q{n - 1} a |0>, preservando "
                    "coerência e os demais dados. RX(a)=cos(a/2)*I-i*sin(a/2)*X. "
                    "O total informado já inclui a ancilla."
                )
            statement = (
                f"Use Qiskit 1.2.4; defina qc com exatamente {n} qubits, sem medidas "
                "e sem qubits extras. Use little-endian, q0 é o bit menos significativo. "
                + description
                + " Aceita-se uma única fase global nas entradas válidas."
            )
            row = dict(
                skill_group=str(group),
                family=family,
                schema_id=schema,
                n_qubits=n,
                params=params,
                oracle_kind=kind,
                valid_inputs=inputs,
                statement=statement,
            )
            row["id"] = (
                "pilot_" + hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()[:16]
            )
            rows.append(row)
    return rows


def pilot_reference(row):
    n, p, group = row["n_qubits"], row["params"], row["skill_group"]
    qc = QuantumCircuit(n)
    if group == "2":
        for j in range(n):
            if (p["mask"] >> j) & 1:
                qc.x(j)
        for _ in range(p["shift"]):
            for j in range(n - 1, 0, -1):
                qc.swap(j, j - 1)
        return qc
    theta = math.pi * p["theta_num"] / p["theta_den"]
    phi = math.pi * p["phi_num"] / p["phi_den"]
    if group == "1":
        qc.ry(theta, 0)
        for j in range(1, n):
            qc.cx(j - 1, j)
        qc.rz(phi, n - 1)
    elif group == "3":
        qc.cry(theta, 0, n - 1)
        qc.rz(phi, 1)
    elif group == "4":
        qc.cx(0, n - 1)
        qc.cx(1, n - 1)
        qc.crx(theta, n - 1, 2)
        qc.cx(1, n - 1)
        qc.cx(0, n - 1)
    else:
        raise ValueError("Unknown skill group")
    return qc


def pilot_action(row):
    n, p, group = row["n_qubits"], row["params"], row["skill_group"]
    size = 2**n
    result = np.zeros((size, len(row["valid_inputs"])), dtype=complex)
    if group == "2":
        for column, x in enumerate(row["valid_inputs"]):
            z = x ^ p["mask"]
            y = ((z << p["shift"]) & (size - 1)) | (z >> (n - p["shift"]))
            result[y, column] = 1
        return result
    theta = math.pi * p["theta_num"] / p["theta_den"]
    phi = math.pi * p["phi_num"] / p["phi_den"]
    c, s = math.cos(theta / 2), math.sin(theta / 2)
    if group == "1":
        result[0, 0] = c * np.exp(-1j * phi / 2)
        result[-1, 0] = s * np.exp(1j * phi / 2)
    elif group == "3":
        for column, x in enumerate(row["valid_inputs"]):
            phase = np.exp(1j * phi * (((x >> 1) & 1) - 0.5))
            result[x, column] = phase * (c if x & 1 else 1)
            if x & 1:
                result[x ^ (1 << (n - 1)), column] = phase * s * (-1 if (x >> (n - 1)) & 1 else 1)
    elif group == "4":
        for column, x in enumerate(row["valid_inputs"]):
            odd = (x & 1) ^ ((x >> 1) & 1)
            result[x, column] = c if odd else 1
            if odd:
                result[x ^ 4, column] = -1j * s
    else:
        raise ValueError("Unknown skill group")
    return result
