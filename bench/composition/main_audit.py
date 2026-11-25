"""Offline admission: independent references, exact exclusions and honest deficits."""

import argparse
import hashlib
import json
import time
from collections import Counter
from pathlib import Path

import numpy as np
from qiskit.quantum_info import Operator, Statevector

from bench.composition.builders import expected_action
from bench.composition.embeddings import embed_indices
from bench.composition.main_actions import expected_main_action, identify
from bench.composition.main_references import build_main_reference
from bench.composition.main_requests import (
    ROOT,
    candidate_rows,
    load_contracts,
    validate_public_request,
)
from bench.composition.pilot import build_pilot
from bench.composition.pilot_semantic import SCOPE, _compare, _prepare, audit_runtime_versions
from bench.composition.schema import load_catalog
from qcagent.validators.subspace import equivalent_subspace


def permutation_witness(left, right):
    """All wire injections, pruned by necessary zero/single-bit output constraints.
    Every surviving assignment is checked on EVERY source input, never only basis bits.
    """
    reverse = len(left) > len(right)
    if reverse:
        left, right = right, left
    left = np.asarray(left, dtype=int)
    right = np.asarray(right, dtype=int)
    n = int(len(left)).bit_length() - 1
    width = int(len(right)).bit_length() - 1
    if (
        len(left) != 2**n
        or len(right) != 2**width
        or sorted(left) != list(range(len(left)))
        or sorted(right) != list(range(len(right)))
    ):
        raise ValueError("Expected full permutations")
    if int(left[0]).bit_count() != int(right[0]).bit_count():
        return None
    options = {}
    for j in range(n):
        options[j] = [
            w
            for w in range(width)
            if ((int(left[0]) >> j) & 1) == ((int(right[0]) >> w) & 1)
            and int(left[1 << j]).bit_count() == int(right[1 << w]).bit_count()
            and ((int(left[1 << j]) >> j) & 1) == ((int(right[1 << w]) >> w) & 1)
            and int(left[1 << j] ^ left[0]).bit_count() == int(right[1 << w] ^ right[0]).bit_count()
        ]
    order = sorted(range(n), key=lambda j: len(options[j]))
    mapping = {}

    def search(level):
        if level == n:
            wires = [mapping[j] for j in range(n)]
            embedded = embed_indices(np.arange(len(left)), wires)
            if np.array_equal(right[embedded], embed_indices(left, wires)):
                return dict(
                    wires=wires,
                    source_is_right=reverse,
                    spectator_domain="zero",
                    domain_relation="equal" if n == width else "nested",
                    compared_inputs=embedded.tolist(),
                )
            return None
        j = order[level]
        for w in options[j]:
            if w in mapping.values():
                continue
            if any(
                ((int(left[1 << j]) >> k) & 1) != ((int(right[1 << w]) >> v) & 1)
                or ((int(left[1 << k]) >> j) & 1) != ((int(right[1 << v]) >> w) & 1)
                for k, v in mapping.items()
            ):
                continue
            mapping[j] = w
            result = search(level + 1)
            if result is not None:
                return result
            del mapping[j]
        return None

    return search(0)


def _prepared(action, inputs):
    item = _prepare(action, inputs)
    item["permutation"] = None
    if (
        action.shape[0] == action.shape[1]
        and inputs == list(range(len(action)))
        and np.count_nonzero(action) == len(action)
    ):
        dest = np.argmax(abs(action), axis=0)
        if np.all(action[dest, np.arange(len(action))] == 1):
            item["permutation"] = dest
            item["permutation_histogram"] = Counter(
                (x.bit_count(), int(y).bit_count(), (x ^ int(y)).bit_count())
                for x, y in enumerate(dest)
            )
    return item


def _compare_prepared(a, b):
    if a["permutation"] is not None and b["permutation"] is not None:
        if a["width"] == b["width"] and a["permutation_histogram"] != b["permutation_histogram"]:
            return None
        return permutation_witness(a["permutation"], b["permutation"])
    return _compare(a, b)


def reference_action(row):
    """Classical reversible gates simulated on all basis inputs, otherwise Qiskit.
    This interpreter consumes the independently constructed circuit, not row formulas.
    """
    circuit = build_main_reference(row)
    if row["schema_id"] in {c["schema_id"] for c in load_contracts() if c["id"].startswith("R")}:
        n = circuit.num_qubits
        dest = np.arange(2**n, dtype=np.int64)
        for instruction in circuit.data:
            name = instruction.operation.name
            wires = [circuit.find_bit(q).index for q in instruction.qubits]
            if name == "x":
                dest ^= 1 << wires[0]
            elif name in ("cx", "ccx", "mcx", "mcx_gray"):
                mask = sum(1 << q for q in wires[:-1])
                dest[(dest & mask) == mask] ^= 1 << wires[-1]
            elif name == "swap":
                different = ((dest >> wires[0]) ^ (dest >> wires[1])) & 1
                dest[different.astype(bool)] ^= (1 << wires[0]) | (1 << wires[1])
            else:
                raise ValueError(f"Unsupported reversible reference gate: {name}")
        matrix = np.zeros((2**n, 2**n), complex)
        matrix[dest, np.arange(2**n)] = 1
        return matrix[:, row["valid_inputs"]]
    if row["oracle_kind"] == "statevector":
        return Statevector.from_instruction(circuit).data[:, None]
    return Operator(circuit).data[:, row["valid_inputs"]]


def audit_main_rows(rows, catalog_path=None, *, pilot_rows, benchmark_actions=None, progress=None):
    started = time.perf_counter()
    contracts = load_contracts()
    result = dict(
        status="running",
        ready_for_paid_collection=False,
        scope=SCOPE,
        admitted_rows=[],
        rejections=[],
        failures=[],
        comparisons=0,
        reference_checks=0,
        counts={},
    )
    prepared_benchmark = []
    try:
        if benchmark_actions is None:
            catalog_path = Path(catalog_path or ROOT / "bench/composition/catalog.yaml")
            catalog = load_catalog(catalog_path)
            params = json.loads(catalog_path.with_name("parameters.json").read_text())
            benchmark_actions = [
                (t.public.id, expected_action(t, params[t.public.id]), t.valid_inputs)
                for t in catalog.tasks
            ]
        prepared_benchmark = [
            (ident, _prepared(matrix, inputs)) for ident, matrix, inputs in benchmark_actions
        ]
    except Exception as exc:
        result["failures"].append(dict(stage="benchmark", error=str(exc)))
    expected_pilot = {r["id"]: r for r in build_pilot()}
    admitted = []
    seen = set()
    counts = Counter()
    if not result["failures"]:
        for index, (row, is_pilot) in enumerate(
            [(r, True) for r in pilot_rows] + [(r, False) for r in rows]
        ):
            try:
                if row["id"] in seen:
                    raise ValueError("Duplicate row ID")
                seen.add(row["id"])
                cid, _, _ = identify(row)
                if is_pilot:
                    if expected_pilot.get(row["id"]) != row:
                        raise ValueError("Pilot public metadata differs from audited source")
                else:
                    validate_public_request(row)
                if counts[cid] >= 100:
                    if is_pilot:
                        raise ValueError("Pilot exceeds schema quota")
                    result["rejections"].append(
                        dict(id=row["id"], contract_id=cid, reason="quota_full")
                    )
                    continue
                action = expected_main_action(row)
                reference = reference_action(row)
                result["reference_checks"] += 1
                if not equivalent_subspace(reference, action):
                    raise ValueError("Independent reference does not match analytic action")
                item = _prepared(action, row["valid_inputs"])
                collision = None
                for other_id, other in prepared_benchmark:
                    result["comparisons"] += 1
                    witness = _compare_prepared(item, other)
                    if witness is not None:
                        collision = dict(
                            id=row["id"],
                            contract_id=cid,
                            reason="benchmark_overlap",
                            other_id=other_id,
                            witness=witness,
                        )
                        break
                if collision is None:
                    for other_id, other in admitted:
                        result["comparisons"] += 1
                        witness = _compare_prepared(item, other)
                        if witness is not None:
                            collision = dict(
                                id=row["id"],
                                contract_id=cid,
                                reason="functional_duplicate",
                                other_id=other_id,
                                witness=witness,
                            )
                            break
                if collision:
                    result["rejections"].append(collision)
                    if is_pilot:
                        raise ValueError("Previously admitted pilot has a newly detected overlap")
                else:
                    result["admitted_rows"].append(row)
                    admitted.append((row["id"], item))
                    counts[cid] += 1
            except Exception as exc:
                result["failures"].append(dict(id=row.get("id"), stage="candidate", error=str(exc)))
            if progress and (index % 25 == 0):
                progress(
                    dict(
                        processed=index + 1,
                        admitted=len(admitted),
                        failures=len(result["failures"]),
                        elapsed_s=round(time.perf_counter() - started, 2),
                    )
                )
    result["counts"] = {c["id"]: counts[c["id"]] for c in contracts}
    result["deficits"] = {
        c["id"]: 100 - counts[c["id"]] for c in contracts if counts[c["id"]] < 100
    }
    result["status"] = (
        "blocked"
        if result["failures"]
        else "incomplete"
        if result["deficits"]
        else "needs_schema_review"
    )
    result["elapsed_s"] = time.perf_counter() - started
    result["remaining_gates"] = [
        "complete reserved-schema review",
        "lexical recalibration",
        "main collector integration and aggregate budget",
        "training split",
    ]
    return result


def load_verified_pilot(folder):
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    content = (folder / "accepted.jsonl").read_bytes()
    if hashlib.sha256(content).hexdigest() != manifest["accepted_sha256"]:
        raise ValueError("Pilot content hash differs from manifest")
    rows = [json.loads(line) for line in content.decode("utf-8").splitlines()]
    if len(rows) != 200 or manifest.get("accepted") != 200 or len({r["id"] for r in rows}) != 200:
        raise ValueError("Exactly 200 unique verified pilot rows required")
    expected = {"1": 50, "2": 50, "3": 50, "4": 50}
    if (
        dict(Counter(r["skill_group"] for r in rows)) != expected
        or manifest.get("groups") != expected
    ):
        raise ValueError("Pilot group counts differ")
    if any(r.get("label") != "verified_against_oracle" for r in rows):
        raise ValueError("Pilot label missing")
    keys = (
        "id",
        "schema_id",
        "skill_group",
        "family",
        "n_qubits",
        "params",
        "oracle_kind",
        "valid_inputs",
        "statement",
    )
    return [{k: r[k] for k in keys} for r in rows]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-contract", type=int, default=100)
    parser.add_argument("--exhaustive-r01", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    pilot_path = ROOT / "results/composition-pilot-complete-v1/accepted.jsonl"
    source = list((ROOT / "bench/composition").glob("*.py")) + [
        ROOT / "docs/superpowers/specs/2026-11-19-main-dataset-catalog.json",
        ROOT / "bench/composition/catalog.yaml",
        ROOT / "bench/composition/parameters.json",
        pilot_path,
        pilot_path.parent / "manifest.json",
        ROOT / "src/qcagent/validators/subspace.py",
    ]
    source_before = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in source
    }
    generation = {}
    rows = candidate_rows(
        args.per_contract, exhaustive_r01=args.exhaustive_r01, generation_report=generation
    )
    (args.out / "generation.json").write_text(json.dumps(generation, indent=2) + "\n")
    pilot = load_verified_pilot(pilot_path.parent)
    (args.out / "candidates.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows),
        encoding="utf-8",
    )
    report = audit_main_rows(
        rows, pilot_rows=pilot, progress=lambda x: print(json.dumps(x), flush=True)
    )
    admitted = report.pop("admitted_rows")
    (args.out / "admitted.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in admitted),
        encoding="utf-8",
    )
    source_after = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in source
    }
    report["source_sha256"] = source_before
    if source_after != source_before:
        report["status"] = "blocked"
        report["failures"].append(
            dict(stage="source_integrity", error="Sources changed during audit")
        )
    report["runtime_versions"] = audit_runtime_versions()
    report["artifacts_sha256"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in args.out.iterdir()
        if p.is_file()
    }
    (args.out / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(
        json.dumps(
            {k: v for k, v in report.items() if k not in ("rejections", "source_sha256")}, indent=2
        )
    )
    if report["failures"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
