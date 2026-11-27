"""Local pilot checks. Reports gaps explicitly; does not authorize teacher calls."""

import hashlib
import json
from collections import Counter

from qiskit.quantum_info import Operator

from bench.composition.affine import audit_affine_wires
from bench.composition.audit import audit_partitions
from bench.composition.builders import expected_action
from bench.composition.lexical import screen_lexical
from bench.composition.pilot import pilot_action, pilot_reference
from bench.composition.schema import load_catalog
from qcagent.validators.subspace import equivalent_subspace


def preflight_pilot(rows, catalog_path):
    catalog = load_catalog(catalog_path)
    params = json.loads(catalog_path.with_name("parameters.json").read_text())
    reference_failures, duplicates, overlaps = [], [], []
    lexical = screen_lexical(rows, catalog)
    actions = {}
    counts = Counter(r["skill_group"] for r in rows)
    if len(rows) != 200 or counts != {str(i): 50 for i in range(1, 5)}:
        raise ValueError("Pilot requires 200 requests, 50 per skill group")
    structural = audit_partitions(catalog, rows)
    expected = {t.public.id: expected_action(t, params[t.public.id]) for t in catalog.tasks}
    for row in rows:
        action = pilot_action(row)
        actions[row["id"]] = action
        built = Operator(pilot_reference(row)).data[:, row["valid_inputs"]]
        if not equivalent_subspace(action, built):
            reference_failures.append(row["id"])
        for task in catalog.tasks:
            if row["n_qubits"] != task.public.n_qubits:
                continue
            left_inputs, right_inputs = row["valid_inputs"], task.valid_inputs
            if set(left_inputs).issubset(right_inputs):
                left = action
                right = expected[task.public.id][:, [right_inputs.index(x) for x in left_inputs]]
            elif set(right_inputs).issubset(left_inputs):
                left = action[:, [left_inputs.index(x) for x in right_inputs]]
                right = expected[task.public.id]
            else:
                continue
            if equivalent_subspace(left, right):
                overlaps.append(dict(training_id=row["id"], task_id=task.public.id))
    for i, left in enumerate(rows):
        for right in rows[i + 1 :]:
            if (
                left["n_qubits"] == right["n_qubits"]
                and left["valid_inputs"] == right["valid_inputs"]
                and equivalent_subspace(actions[left["id"]], actions[right["id"]])
            ):
                duplicates.append([left["id"], right["id"]])
    wire_audit = audit_affine_wires(rows, catalog, actions, expected)
    blocked = bool(
        reference_failures
        or structural
        or duplicates
        or overlaps
        or wire_audit["overlaps"]
        or wire_audit["duplicate_pairs"]
    )
    return dict(
        status="blocked" if blocked else "needs_review",
        rows=len(rows),
        groups=dict(counts),
        schemas=dict(Counter(r["schema_id"] for r in rows)),
        catalog_sha256=hashlib.sha256(catalog_path.read_bytes()).hexdigest(),
        parameters_sha256=hashlib.sha256(
            catalog_path.with_name("parameters.json").read_bytes()
        ).hexdigest(),
        reference_failures=reference_failures,
        structural_issues=structural,
        duplicate_pairs=duplicates,
        semantic_overlaps=overlaps,
        wire_permutation_audit=wire_audit,
        lexical_nearest=lexical["nearest"],
        lexical_metric=lexical["calibration"]["metric"],
        lexical_screening=lexical,
        ready_for_paid_collection=False,
        pending=[
            "Review lexical flags and validate recall on independent development paraphrases.",
            "Review complete schema separation and diversity (four proposed schemas).",
            "Audit cross-width embeddings and wire permutations for new pilot.",
            "Implement teacher collection, spend guard, resume and completion verification.",
        ],
        semantic_scope="Equal widths and nested valid-input domains; no cross-width certification.",
    )
