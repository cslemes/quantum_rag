"""Deterministic public requests for the candidate main-training contracts."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = ROOT / "docs/superpowers/specs/2026-11-19-main-dataset-catalog.json"


def load_contracts():
    return json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))["contracts"]


def make_request(contract_id, index, n_qubits=None):
    contracts = {c["id"]: c for c in load_contracts()}
    if contract_id not in contracts or type(index) is not int or index < 0:
        raise ValueError("Unknown contract or invalid index")
    c = contracts[contract_id]
    n = n_qubits if n_qubits is not None else c["n_qubits_min"] + index % (9 - c["n_qubits_min"])
    if type(n) is not int or not c["n_qubits_min"] <= n <= 8:
        raise ValueError("Width outside contract")
    # Counter-indexed parameters, no sampling dependent on teacher outcomes.

    def integer(label, modulus):
        digest = hashlib.sha256(f"1:{contract_id}:{index}:{n}:{label}".encode()).digest()
        return int.from_bytes(digest[:8], "big") % modulus

    p = dict(
        theta_num=1 + integer("theta", 1000002),
        theta_den=1000003,
        phi_num=1 + integer("phi", 1000032),
        phi_den=1000033,
    )
    if contract_id in ("S02", "S03", "S04"):
        count = n * (n - 1) // 2 if contract_id == "S03" else n
        p = dict(
            weights=[1 + integer(f"w{j}", 19) for j in range(count)],
            phase_nums=[1 + integer(f"f{j}", 1012) for j in range(count)],
            phase_den=1013,
        )
        if contract_id == "S04":
            p.update(a_num=1 + integer("a", 16), a_den=19)
    elif contract_id in ("S05", "S06"):
        p = dict(theta_nums=[1 + integer(f"t{j}", 1008) for j in range(n)], theta_den=1009)
        if contract_id == "S06":
            p.update(phi_nums=[1 + integer(f"p{j}", 1012) for j in range(n)], phi_den=1013)
    elif contract_id == "R01":
        p = dict(mask=1 + integer("mask", 2**n - 1), shift=1 + integer("shift", n - 1))
    elif contract_id == "R02":
        lower = [(1 << j) | integer(f"row{j}", 1 << j) for j in range(n)]
        if all(v == 1 << j for j, v in enumerate(lower)):
            lower[1] |= 1
        p = dict(lower_rows=lower, mask=1 + integer("mask", 2**n - 1))
    elif contract_id == "R03":
        p = dict(add=1 + integer("add", 2**n - 1), mask=1 + integer("mask", 2**n - 1))
    elif contract_id == "R04":
        p = dict(add=1 + integer("add", 2 ** (n - 1) - 1), shift=1 + integer("shift", n - 2))
    elif contract_id == "R05":
        split = 1 + integer("split", n - 2)
        p = dict(
            split=split,
            multiplier=1 + 2 * integer("multiplier", 2 ** (n - split - 1)),
            mask=1 + integer("mask", 2**n - 1),
        )
    elif contract_id == "R06":
        p = dict(
            multiplier=3 + 2 * integer("multiplier", 2 ** (n - 1) - 1),
            mask=1 + integer("mask", 2**n - 1),
        )
    elif contract_id in ("A04", "A05"):
        p.update(
            threshold=(1 + integer("threshold", n - 3))
            if contract_id == "A04"
            else (2 + integer("threshold", n - 4))
        )
    elif contract_id == "A06":
        p.update(pattern=integer("pattern", 2 ** (n - 3)))
    kind = (
        "statevector"
        if contract_id[0] == "S"
        else "subspace"
        if contract_id[0] == "A"
        else "unitary"
    )
    inputs = [0] if kind == "statevector" else list(range(2 ** (n - (kind == "subspace"))))
    row = dict(
        contract_id=contract_id,
        schema_id=c["schema_id"],
        skill_group=c["skill_group"],
        family=c["schema_id"],
        n_qubits=n,
        params=p,
        oracle_kind=kind,
        valid_inputs=inputs,
    )
    return finalize_request(row)


def candidate_rows(per_contract=100, *, exhaustive_r01=False, generation_report=None):
    if type(per_contract) is not int or per_contract <= 0:
        raise ValueError("Positive candidate count required")
    rows = []
    for c in load_contracts():
        if c["id"] == "R01" and exhaustive_r01:
            for n in range(4, 9):
                for mask in range(1, 2**n):
                    for shift in range(1, n):
                        row = make_request("R01", 0, n)
                        row["params"] = {"mask": mask, "shift": shift}
                        rows.append(finalize_request(row))
        else:
            rows.extend(make_request(c["id"], i) for i in range(per_contract))
    unique = {}
    repeated = {}
    for row in rows:
        prior = unique.get(row["id"])
        if prior is not None:
            if prior != row:
                raise ValueError("Conflicting content for candidate ID")
            cid = row["contract_id"]
            repeated[cid] = repeated.get(cid, 0) + 1
        else:
            unique[row["id"]] = row
    if generation_report is not None:
        generation_report.update(
            raw_candidates=len(rows),
            unique_candidates=len(unique),
            identical_repeats_removed=sum(repeated.values()),
            repeats_by_contract=repeated,
            angle_schedule="sha256-seed1-contract-index-width-v2",
        )
    return list(unique.values())


def render_statement(row):
    c = next((c for c in load_contracts() if c["id"] == row["contract_id"]), None)
    if c is None:
        raise ValueError("Unknown contract")
    n, p, kind = row["n_qubits"], row["params"], row["oracle_kind"]
    legends = []
    if "theta_num" in p:
        legends.append("theta=pi*theta_num/theta_den")
    if "phi_num" in p:
        legends.append("phi=pi*phi_num/phi_den")
    if "theta_nums" in p:
        legends.append("theta_j=pi*theta_nums[j]/theta_den")
    if "phi_nums" in p:
        legends.append("phi_j=pi*phi_nums[j]/phi_den")
    if "phase_nums" in p:
        legends.append("w_j=weights[j], phi_j=pi*phase_nums[j]/phase_den")
    cid = c["id"]
    if cid == "S03":
        legends.append("indices dos pesos/fases sao pares (j,k), j<k, ordenados por j e depois k")
    if cid == "S04":
        legends.append("a=a_num/a_den")
    if cid in ("R01", "R02", "R03", "R06"):
        legends.append("b=mask")
    if cid == "R02":
        legends.append("lower_rows codifica em bits as linhas da matriz A")
    if cid in ("R03", "R04"):
        legends.append("k=add")
    if cid == "R06":
        legends.append("k=multiplier")
    if cid in ("R01", "R04"):
        legends.append("s=shift; rotate_m leva bit j a (j+s) mod m")
    if cid in ("A04", "A05"):
        legends.append("k=threshold")
    if cid == "A06":
        legends.append("p=pattern")
    return (
        f"Use Qiskit 1.2.4; defina qc com exatamente {n} qubits, sem medidas e sem qubits extras. "
        "Convencao little-endian, q0 e o bit menos significativo. "
        + (
            "Entrada |0...0>. "
            if kind == "statevector"
            else f"Ultima ancilla q{n - 1} inicia em zero; dados arbitrarios coerentes. "
            if kind == "subspace"
            else "Contrato valido para toda entrada e superposicao. "
        )
        + c["contract"]
        + " Parametros exatos: "
        + json.dumps(p, sort_keys=True)
        + ". "
        + "; ".join(legends)
        + ". "
        "RX(a)=cos(a/2)I-i*sin(a/2)X; RY(a)=[[cos(a/2),-sin(a/2)],[sin(a/2),cos(a/2)]]; "
        "RZ(a)=diag(exp(-ia/2),exp(ia/2)). "
        "Uma unica fase global e aceita em todas as entradas validas."
    )


def finalize_request(row):
    row = {k: v for k, v in row.items() if k not in ("id", "statement")}
    row["statement"] = render_statement(row)
    row["id"] = "main_" + hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()[:16]
    return row


def validate_public_request(row):
    c = next((c for c in load_contracts() if c["schema_id"] == row["schema_id"]), None)
    if c is None or row.get("family") != c["schema_id"] or row.get("contract_id") != c["id"]:
        raise ValueError("Public contract metadata mismatch")
    if finalize_request(row) != row:
        raise ValueError("Public statement or content ID mismatch")
