"""One canonical, parameter-driven completion per contract for the seven contracts ft-v2 fails.

Why (2026-11-26, runs/composition-ft-v2/e2e): end to end, ft-v2 fails threshold_rz,
exact_weight_ry, pattern_exchange (0/5), and_ry, controlled_add, triangular_affine,
xor_cyclic (1/5) while 13 contracts are 5/5. Two causes were measured on the training labels:
  1. the teacher solves the five predicate-with-clean-ancilla contracts with 11-29 different
     constructions (the most common one covers 22-49% of rows; 85-97% for contracts at 5/5);
  2. for xor_cyclic and triangular_affine the teacher writes the DECODED bits (mask=8 -> qc.x(3))
     and the 1.5B decodes them wrongly.
So each of these contracts gets ONE construction that copies the statement's parameters into
named variables and derives the circuit from them with loops (the bit arithmetic is done by
Python, not by the model). Constructions follow bench/composition/main_references.py.

Every completion is checked with validate_main_completion, the check the teacher passed; a
single rejection halts. Generator rows of other contracts and all planner rows are unchanged;
ids and split are unchanged.

  python scripts/composition_canonical_labels.py --data results/composition-main-training-multitask-v1 \
      --out results/composition-main-training-multitask-v2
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

PATTERN_HELPER = '''
def flip_if_pattern(qc, data, ancilla, pattern):
    # Flip the ancilla exactly when the data qubits hold `pattern` (data[0] = bit 0).
    zeros = [q for j, q in enumerate(data) if not (pattern >> j) & 1]
    for q in zeros:
        qc.x(q)
    qc.mcx(data, ancilla)
    for q in zeros:
        qc.x(q)
'''

ADD_HELPER = '''
def add_constant(qc, wires, constant, controls):
    # wires += constant (mod 2**len(wires)), little-endian, applied only when all controls are 1.
    # For each set bit of the constant, carries are written from the highest wire down, so every
    # carry condition still reads the original lower bits.
    for first in range(len(wires)):
        if not (constant >> first) & 1:
            continue
        for last in range(len(wires) - 1, first, -1):
            qc.mcx(controls + wires[first:last], wires[last])
        qc.mcx(controls, wires[first])
'''

ROTATE_HELPER = '''
def rotate(qc, wires, shift):
    # Cyclic rotation: the bit on wires[j] moves to wires[(j + shift) % len(wires)].
    for _ in range(shift):
        for j in range(len(wires) - 1, 0, -1):
            qc.swap(wires[j - 1], wires[j])
'''


def _theta(p) -> str:
    return f"theta = math.pi * {p['theta_num']} / {p['theta_den']}\n"


def xor_cyclic(n, p):
    return (
        "from qiskit import QuantumCircuit\n"
        + ROTATE_HELPER
        + f"\nn = {n}\nmask = {p['mask']}\nshift = {p['shift']}\n\n"
        "qc = QuantumCircuit(n)\n\n"
        "# z = x XOR mask: flip every qubit whose mask bit is 1.\n"
        "for q in range(n):\n"
        "    if (mask >> q) & 1:\n"
        "        qc.x(q)\n\n"
        "# y = rotate_n(z, shift).\n"
        "rotate(qc, list(range(n)), shift)\n"
    )


def triangular_affine(n, p):
    return (
        "from qiskit import QuantumCircuit\n\n"
        f"n = {n}\nlower_rows = {p['lower_rows']}\nmask = {p['mask']}\n\n"
        "qc = QuantumCircuit(n)\n\n"
        "# y = A*x over GF(2): bit c of lower_rows[t] says that y_t depends on x_c (c < t).\n"
        "# Targets go from high to low, so every control still holds its original input bit.\n"
        "for target in range(n - 1, -1, -1):\n"
        "    for control in range(target):\n"
        "        if (lower_rows[target] >> control) & 1:\n"
        "            qc.cx(control, target)\n\n"
        "# XOR b: flip every qubit whose mask bit is 1.\n"
        "for q in range(n):\n"
        "    if (mask >> q) & 1:\n"
        "        qc.x(q)\n"
    )


def controlled_add(n, p):
    return (
        "from qiskit import QuantumCircuit\n"
        + ADD_HELPER
        + ROTATE_HELPER
        + f"\nn = {n}\nadd = {p['add']}\nshift = {p['shift']}\n\n"
        "qc = QuantumCircuit(n)\n"
        "control = [0]\n"
        "data = list(range(1, n))\n\n"
        "# If q0 = 1: data += add (mod 2**len(data)).\n"
        "add_constant(qc, data, add, control)\n\n"
        "# Then rotate the data register by shift.\n"
        "rotate(qc, data, shift)\n"
    )


def _ancilla_head(n, p, data_expr):
    return (
        "import math\n\nfrom qiskit import QuantumCircuit\n"
        + PATTERN_HELPER
        + f"\nn = {n}\n"
        + _theta(p)
        + "ancilla = n - 1\n"
        + f"data = {data_expr}\n"
    )


def and_ry(n, p):
    return (
        "import math\n\nfrom qiskit import QuantumCircuit\n\n"
        f"n = {n}\n" + _theta(p)
        + "ancilla = n - 1\ntarget = n - 2\ndata = list(range(n - 2))\n\n"
        "qc = QuantumCircuit(n)\n\n"
        "# ancilla = AND of all data bits.\n"
        "qc.mcx(data, ancilla)\n\n"
        "# RY(theta) on the target when the predicate is 1.\n"
        "qc.cry(theta, ancilla, target)\n\n"
        "# Uncompute: the ancilla returns to |0>.\n"
        "qc.mcx(data, ancilla)\n"
    )


def _weight_predicate(n, p, op, gate):
    return (
        _ancilla_head(n, p, "list(range(n - 2))")
        + f"target = n - 2\nthreshold = {p['threshold']}\n\n"
        "# Every data pattern that satisfies the predicate. The patterns are disjoint, so flipping\n"
        "# the ancilla once per pattern leaves it equal to the predicate.\n"
        f'patterns = [x for x in range(2 ** len(data)) if bin(x).count("1") {op} threshold]\n\n'
        "qc = QuantumCircuit(n)\n\n"
        "for pattern in patterns:\n"
        "    flip_if_pattern(qc, data, ancilla, pattern)\n\n"
        f"qc.{gate}(theta, ancilla, target)\n\n"
        "# Uncompute: the ancilla returns to |0>.\n"
        "for pattern in reversed(patterns):\n"
        "    flip_if_pattern(qc, data, ancilla, pattern)\n"
    )


def exact_weight(n, p):
    return _weight_predicate(n, p, "==", "cry")


def threshold(n, p):
    return _weight_predicate(n, p, ">=", "crz")


def pattern_exchange(n, p):
    return (
        "import math\n\nimport numpy as np\nfrom qiskit import QuantumCircuit\n"
        "from qiskit.circuit.library import UnitaryGate\n"
        + PATTERN_HELPER
        + f"\nn = {n}\n" + _theta(p)
        + f"pattern = {p['pattern']}\n"
        "ancilla = n - 1\ndata = list(range(n - 3))\nlow, high = n - 3, n - 2\n\n"
        "# E on (low, high); basis index = low + 2*high, so |high low> = |01> is index 1.\n"
        "c, s = math.cos(theta), math.sin(theta)\n"
        "E = np.eye(4, dtype=complex)\n"
        "E[1, 1], E[2, 1] = c, s\n"
        "E[1, 2], E[2, 2] = -s, c\n"
        "exchange = UnitaryGate(E, label=\"E\")\n\n"
        "qc = QuantumCircuit(n)\n\n"
        "# ancilla = [data == pattern].\n"
        "flip_if_pattern(qc, data, ancilla, pattern)\n\n"
        "qc.append(exchange.control(1), [ancilla, low, high])\n\n"
        "# Uncompute: the ancilla returns to |0>.\n"
        "flip_if_pattern(qc, data, ancilla, pattern)\n"
    )


BUILDERS = {
    "xor_then_cyclic_permutation": xor_cyclic,
    "triangular_affine_then_xor": triangular_affine,
    "controlled_add_then_data_rotate": controlled_add,
    "and_ry_clean_ancilla": and_ry,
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
        "stage": "multitask_with_canonical_labels",
        "source_dataset": str(a.data),
        "source_train_sha256": sha(a.data / "train.jsonl"),
        "replaced_by_schema": dict(replaced),
        "implementation_sha256": sha(Path(__file__)),
        "train_sha256": sha(a.out / "train.jsonl"),
        "split_sha256": sha(a.out / "split.json"),
    }
    (a.out / "manifest.json").write_text(json.dumps(manifest, indent=1), "utf-8")
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
