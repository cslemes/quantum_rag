"""Exhaustive computational-domain overlap audit, with proved necessary filters.

Wire injections preserve little endian bit values. Transform spectators may be
fixed zero or arbitrary identity wires. Nested domains compare every column of
the smaller domain coherently; incomparable domains are outside this contract.
No change of basis, channels, or measurement distributions is inferred.
"""

import hashlib
import importlib.metadata
import itertools
import json
from pathlib import Path

import numpy as np

from bench.composition.affine import affine_signature
from bench.composition.builders import expected_action
from bench.composition.embeddings import embed_indices
from bench.composition.pilot import pilot_action
from bench.composition.schema import load_catalog
from qcagent.validators.subspace import equivalent_subspace

TOL = 1e-8
SCOPE = (
    "Pure states and computational-input partial isometries through eight qubits; "
    "all wire injections and permutations, in both width directions. States use "
    "zero spectators; transforms use zero or arbitrary identity spectators. "
    "Equal or nested authorized domains are compared on the entire smaller "
    "domain with one global phase across all columns. Incomparable domains, "
    "arbitrary changes of basis, channels and distributions are outside scope."
)


def _prepare(matrix, inputs):
    matrix = np.asarray(matrix, dtype=complex)
    size = matrix.shape[0]
    width = size.bit_length() - 1
    if not 1 <= width <= 8 or size != 2**width:
        raise ValueError("audit requires one through eight qubits")
    if matrix.shape != (size, len(inputs)) or not inputs or len(set(inputs)) != len(inputs):
        raise ValueError("invalid action/domain shape")
    if any(x < 0 or x >= size for x in inputs) or not np.isfinite(matrix).all():
        raise ValueError("invalid action/domain values")
    if not np.allclose(matrix.conj().T @ matrix, np.eye(len(inputs)), atol=TOL, rtol=0):
        raise ValueError("action is not an isometry on the authorized domain")
    r, c = np.nonzero(np.abs(matrix) > TOL)
    features = {}
    phase_features = {}
    anchor = matrix[0, inputs.index(0)] if 0 in inputs else 0
    for output, column in zip(r, c, strict=True):
        distance = (int(output) ^ inputs[column]).bit_count()
        features.setdefault(distance, set()).add(round(float(abs(matrix[output, column])), 10))
        if abs(anchor) > TOL:
            value = matrix[output, column] * abs(anchor) / anchor
            phase_features.setdefault(distance, set()).add(
                complex(round(value.real, 10), round(value.imag, 10))
            )
    zero = (
        sorted(abs(matrix[:, inputs.index(0)])[abs(matrix[:, inputs.index(0)]) > TOL])
        if 0 in inputs
        else None
    )
    affine = affine_signature(matrix) if inputs == list(range(size)) else None
    return dict(
        matrix=matrix,
        inputs=inputs,
        width=width,
        features=features,
        phase_features=phase_features,
        zero=zero,
        affine=affine,
    )


def _subset_features(a, b):
    return all(
        all(any(abs(v - w) < TOL for w in b.get(d, ())) for v in values) for d, values in a.items()
    )


def _compare(a, b):
    reversed_widths = a["width"] > b["width"]
    if reversed_widths:
        a, b = b, a
    n, width = a["width"], b["width"]
    if a["zero"] is not None and b["zero"] is not None:
        # Wire relabeling and zero/identity spectators preserve this matrix entry.
        left_anchor = abs(a["matrix"][0, a["inputs"].index(0)])
        right_anchor = abs(b["matrix"][0, b["inputs"].index(0)])
        if not np.isclose(left_anchor, right_anchor, atol=TOL, rtol=0):
            return None
        if len(a["zero"]) != len(b["zero"]) or not np.allclose(
            a["zero"], b["zero"], atol=TOL, rtol=0
        ):
            return None
    # An active subsystem of a bit permutation must be invariant. The unused
    # zero spectators can permute among themselves, but cannot acquire XOR bits.
    if a["affine"] is not None and b["affine"] is not None:
        p, q = a["affine"], b["affine"]
        if p["mask"].bit_count() != q["mask"].bit_count():
            return None
        for wires in itertools.permutations(range(width), n):
            if any(wires[p["permutation"][j]] != q["permutation"][wires[j]] for j in range(n)):
                continue
            if sum(((p["mask"] >> j) & 1) << w for j, w in enumerate(wires)) != q["mask"]:
                continue
            mapped = embed_indices(np.arange(2**n), wires)
            expected = np.zeros((2**width, 2**n), complex)
            expected[mapped, :] = a["matrix"]
            if not equivalent_subspace(expected, b["matrix"][:, mapped], atol=TOL):
                raise AssertionError("Affine witness failed independent coherent confirmation")
            return dict(
                wires=list(wires),
                source_is_right=reversed_widths,
                spectator_domain="zero",
                domain_relation="equal" if n == width else "nested",
                compared_inputs=mapped.tolist(),
            )
        return None
    modes = ["zero"] if len(a["inputs"]) == 1 or n == width else ["zero", "all"]
    target_columns = {x: j for j, x in enumerate(b["inputs"])}
    target_domain = set(target_columns)
    for mode in modes:
        source_count = len(a["inputs"]) * (2 ** (width - n) if mode == "all" else 1)
        if source_count <= len(b["inputs"]) and not _subset_features(a["features"], b["features"]):
            continue
        if source_count >= len(b["inputs"]) and not _subset_features(b["features"], a["features"]):
            continue
        if a["phase_features"] and b["phase_features"]:
            if source_count <= len(b["inputs"]) and not _subset_features(
                a["phase_features"], b["phase_features"]
            ):
                continue
            if source_count >= len(b["inputs"]) and not _subset_features(
                b["phase_features"], a["phase_features"]
            ):
                continue
        for wires in itertools.permutations(range(width), n):
            mapped_rows = embed_indices(np.arange(2**n), wires)
            spectator_wires = [j for j in range(width) if j not in wires]
            spectators = (
                embed_indices(np.arange(2 ** len(spectator_wires)), spectator_wires)
                if mode == "all"
                else [0]
            )
            domain = {
                int(mapped_rows[x]) | int(s): (j, int(s))
                for j, x in enumerate(a["inputs"])
                for s in spectators
            }
            source_domain = set(domain)
            if source_domain <= target_domain:
                selected = sorted(source_domain)
            elif target_domain <= source_domain:
                selected = sorted(target_domain)
            else:
                continue
            expected = np.zeros((2**width, len(selected)), complex)
            for j, x in enumerate(selected):
                column, spectator = domain[x]
                expected[mapped_rows | spectator, j] = a["matrix"][:, column]
            actual = b["matrix"][:, [target_columns[x] for x in selected]]
            if equivalent_subspace(expected, actual, atol=TOL):
                return dict(
                    wires=list(wires),
                    source_is_right=reversed_widths,
                    spectator_domain=mode,
                    domain_relation="equal" if source_domain == target_domain else "nested",
                    compared_inputs=selected,
                )
    return None


def compare_actions(left, left_inputs, right, right_inputs):
    """Return an exact wire/domain witness, or None within the documented scope."""
    return _compare(_prepare(left, left_inputs), _prepare(right, right_inputs))


def audit_source_hashes():
    root = Path(__file__).resolve().parents[2]
    files = [
        "bench/composition/pilot_semantic.py",
        "bench/composition/pilot.py",
        "bench/composition/builders.py",
        "bench/composition/affine.py",
        "bench/composition/embeddings.py",
        "bench/composition/schema.py",
        "src/qcagent/validators/subspace.py",
    ]
    return {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in files}


def audit_runtime_versions():
    return {name: importlib.metadata.version(name) for name in ("numpy", "qiskit", "pydantic")}


def audit_pilot_semantic(rows, catalog_path):
    catalog_path = Path(catalog_path)
    catalog = load_catalog(catalog_path)
    parameter_path = catalog_path.with_name("parameters.json")
    params = json.loads(parameter_path.read_text(encoding="utf-8"))
    report = dict(
        source_sha256=audit_source_hashes(),
        runtime_versions=audit_runtime_versions(),
        status="pending",
        overlaps=[],
        duplicates=[],
        failures=[],
        scope=SCOPE,
        counts=dict(pilot_rows=len(rows), catalog_tasks=len(catalog.tasks), comparisons=0),
        hashes=dict(
            rows_sha256=hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
            catalog_sha256=hashlib.sha256(catalog_path.read_bytes()).hexdigest(),
            parameters_sha256=hashlib.sha256(parameter_path.read_bytes()).hexdigest(),
            audit_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        ),
    )
    pilot, evaluation = {}, {}
    for row in rows:
        try:
            if row["id"] in pilot:
                raise ValueError("duplicate pilot ID")
            pilot[row["id"]] = _prepare(pilot_action(row), row["valid_inputs"])
        except Exception as exc:
            report["failures"].append(dict(id=row.get("id"), error=str(exc)))
    for task in catalog.tasks:
        try:
            if task.oracle_kind == "distribution":
                raise ValueError("distribution contract outside semantic audit scope")
            evaluation[task.public.id] = _prepare(
                expected_action(task, params[task.public.id]), task.valid_inputs
            )
        except Exception as exc:
            report["failures"].append(dict(id=task.public.id, error=str(exc)))
    pairs = itertools.chain(
        ((a, b, "overlaps") for a in pilot for b in evaluation),
        ((a, b, "duplicates") for a, b in itertools.combinations(pilot, 2)),
    )
    for left, right, kind in pairs:
        report["counts"]["comparisons"] += 1
        try:
            witness = _compare(pilot[left], (evaluation if kind == "overlaps" else pilot)[right])
            if witness is not None:
                report[kind].append(dict(left_id=left, right_id=right, **witness))
        except Exception as exc:
            report["failures"].append(dict(left_id=left, right_id=right, error=str(exc)))
    report["status"] = (
        "fail" if any(report[k] for k in ("overlaps", "duplicates", "failures")) else "pass"
    )
    return report
