"""Kit-based canonical completions: the composition_canonical_labels.py recipes, with the helper
bodies moved into qcagent.kit so the model writes only the calls.

Why (2026-11-27, runs/composition-ft-v3 end to end 90/120): the recipes with short code went 5/5
(threshold_rz, exact_weight, xor_cyclic) but controlled_add, pattern_exchange, triangular_affine
and and_ry stayed 0/5: the 1.5B garbles long helpers copied verbatim, swaps loop indices, and
mixes the new recipe with the teacher's old style. or_rx (untouched) regressed 3/5 -> 0/5 by
writing an OR from CNOT/Toffoli inclusion-exclusion with a missing term. Here every predicate
contract (and, or, exact weight, threshold, pattern) has the same shape:
mark_patterns -> controlled rotation -> mark_patterns.

Every completion is checked with validate_main_completion; a single rejection halts. Other
contracts' generator rows and all planner rows are unchanged; ids and split are unchanged.

  python scripts/composition_kit_labels.py --data results/composition-main-training-multitask-v1 \
      --out results/composition-main-training-multitask-v3
"""

import argparse
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path

from bench.composition.collection import CollectionHalt
from bench.composition.main_collection import validate_main_completion
from qcagent.config import settings
from qcagent.distill.export import fenced
from qcagent.validators.sandbox import WorkerPool

REQUESTS = Path("bench/composition/main-ready-v1/requests.jsonl")


def _theta(p) -> str:
    return f"theta = math.pi * {p['theta_num']} / {p['theta_den']}\n"


def xor_cyclic(n, p):
    return (
        "from qiskit import QuantumCircuit\n\n"
        "from qcagent.kit import rotate, xor_constant\n\n"
        f"n = {n}\nmask = {p['mask']}\nshift = {p['shift']}\n\n"
        "qc = QuantumCircuit(n)\n"
        "wires = list(range(n))\n\n"
        "# z = x XOR mask.\n"
        "xor_constant(qc, wires, mask)\n\n"
        "# y = rotate_n(z, shift).\n"
        "rotate(qc, wires, shift)\n"
    )


def triangular_affine(n, p):
    return (
        "from qiskit import QuantumCircuit\n\n"
        "from qcagent.kit import lower_triangular, xor_constant\n\n"
        f"n = {n}\nlower_rows = {p['lower_rows']}\nmask = {p['mask']}\n\n"
        "qc = QuantumCircuit(n)\n"
        "wires = list(range(n))\n\n"
        "# y = A*x over GF(2), A given by lower_rows.\n"
        "lower_triangular(qc, wires, lower_rows)\n\n"
        "# XOR b.\n"
        "xor_constant(qc, wires, mask)\n"
    )


def controlled_add(n, p):
    return (
        "from qiskit import QuantumCircuit\n\n"
        "from qcagent.kit import add_constant, rotate\n\n"
        f"n = {n}\nadd = {p['add']}\nshift = {p['shift']}\n\n"
        "qc = QuantumCircuit(n)\n"
        "control = [0]\n"
        "data = list(range(1, n))\n\n"
        "# If q0 = 1: data += add (mod 2**len(data)).\n"
        "add_constant(qc, data, add, control)\n\n"
        "# Then rotate the data register by shift.\n"
        "rotate(qc, data, shift)\n"
    )


def _predicate(n, p, extra, patterns_expr, gate):
    return (
        "import math\n\nfrom qiskit import QuantumCircuit\n\n"
        "from qcagent.kit import mark_patterns\n\n"
        f"n = {n}\n" + _theta(p)
        + "ancilla = n - 1\ntarget = n - 2\ndata = list(range(n - 2))\n"
        + extra
        + "\n# Data patterns where the predicate is 1.\n"
        + f"patterns = {patterns_expr}\n\n"
        "qc = QuantumCircuit(n)\n\n"
        "mark_patterns(qc, data, ancilla, patterns)  # ancilla = predicate\n"
        f"qc.{gate}(theta, ancilla, target)\n"
        "mark_patterns(qc, data, ancilla, patterns)  # uncompute: ancilla back to |0>\n"
    )


def and_ry(n, p):
    return _predicate(n, p, "", "[2 ** len(data) - 1]", "cry")


def or_rx(n, p):
    return _predicate(n, p, "", "list(range(1, 2 ** len(data)))", "crx")


def exact_weight(n, p):
    return _predicate(
        n, p, f"threshold = {p['threshold']}\n",
        '[x for x in range(2 ** len(data)) if bin(x).count("1") == threshold]', "cry",
    )


def threshold(n, p):
    return _predicate(
        n, p, f"threshold = {p['threshold']}\n",
        '[x for x in range(2 ** len(data)) if bin(x).count("1") >= threshold]', "crz",
    )


def pattern_exchange(n, p):
    return (
        "import math\n\nfrom qiskit import QuantumCircuit\n\n"
        "from qcagent.kit import controlled_exchange, mark_patterns\n\n"
        f"n = {n}\n" + _theta(p)
        + f"pattern = {p['pattern']}\n"
        "ancilla = n - 1\ndata = list(range(n - 3))\nlow, high = n - 3, n - 2\n\n"
        "qc = QuantumCircuit(n)\n\n"
        "mark_patterns(qc, data, ancilla, [pattern])  # ancilla = [data == pattern]\n"
        "controlled_exchange(qc, theta, ancilla, low, high)\n"
        "mark_patterns(qc, data, ancilla, [pattern])  # uncompute: ancilla back to |0>\n"
    )


BUILDERS = {
    "xor_then_cyclic_permutation": xor_cyclic,
    "triangular_affine_then_xor": triangular_affine,
    "controlled_add_then_data_rotate": controlled_add,
    "and_ry_clean_ancilla": and_ry,
    "or_rx_clean_ancilla": or_rx,
    "exact_weight_ry_clean_ancilla": exact_weight,
    "threshold_rz_clean_ancilla": threshold,
    "pattern_exchange_rotation_clean_ancilla": pattern_exchange,
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--limit-per-schema", type=int, help="dry run: validate only N per schema")
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit("output must be new")
    requests = {r["id"]: r for r in map(json.loads, REQUESTS.read_text("utf-8").splitlines())}
    rows = [json.loads(s) for s in (a.data / "train.jsonl").read_text("utf-8").splitlines()]

    replaced, seen = Counter(), Counter()
    with WorkerPool(size=settings.worker_pool_size, recycle_after=50) as pool:
        for r in rows:
            schema = r.get("schema_id")
            if schema not in BUILDERS:
                continue
            if a.limit_per_schema and seen[schema] >= a.limit_per_schema:
                continue
            seen[schema] += 1
            req = requests[r["id"]]
            completion = fenced(BUILDERS[schema](req["n_qubits"], req["params"]))
            try:
                verdict = validate_main_completion(req, completion, pool)
            except CollectionHalt as exc:
                raise SystemExit(f"evaluator failed on {r['id']} ({schema}): {exc}") from exc
            if not verdict["accepted"]:
                print(completion)
                raise SystemExit(f"canonical completion rejected: {r['id']} {schema} {verdict['reason']}")
            r["completion"] = completion
            replaced[schema] += 1
    print(json.dumps(dict(replaced), indent=1))
    if a.limit_per_schema:
        return

    a.out.mkdir(parents=True)
    with (a.out / "train.jsonl").open("w", encoding="utf-8", newline="\n") as sink:
        for r in rows:
            sink.write(json.dumps(r, ensure_ascii=False) + "\n")
    shutil.copyfile(a.data / "split.json", a.out / "split.json")
    manifest = {
        "stage": "multitask_with_kit_labels",
        "source_dataset": str(a.data),
        "source_train_sha256": sha(a.data / "train.jsonl"),
        "kit_sha256": sha(Path("src/qcagent/kit.py")),
        "replaced_by_schema": dict(replaced),
        "implementation_sha256": sha(Path(__file__)),
        "train_sha256": sha(a.out / "train.jsonl"),
        "split_sha256": sha(a.out / "split.json"),
    }
    (a.out / "manifest.json").write_text(json.dumps(manifest, indent=1), "utf-8")
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
