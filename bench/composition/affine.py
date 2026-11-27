"""Exact wire-relabeling checks for full bit-permutation plus XOR unitaries.

This deliberately excludes general affine GF(2) maps, subspaces and cross-width
embeddings. Eligibility is proved from the entire action, not schema names.
"""

import itertools

import numpy as np

from qcagent.validators.subspace import equivalent_subspace


def affine_signature(matrix):
    matrix = np.asarray(matrix)
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        return None
    size = matrix.shape[0]
    if size < 2 or size & (size - 1) or not np.isfinite(matrix).all():
        return None
    n = size.bit_length() - 1
    outputs = np.argmax(np.abs(matrix), axis=0)
    mask = int(outputs[0])
    permutation = []
    for j in range(n):
        delta = int(outputs[1 << j]) ^ mask
        if delta == 0 or delta & (delta - 1):
            return None
        permutation.append(delta.bit_length() - 1)
    if len(set(permutation)) != n:
        return None
    predicted = np.array(
        [mask ^ sum(((x >> j) & 1) << w for j, w in enumerate(permutation)) for x in range(size)]
    )
    ideal = np.zeros_like(matrix, dtype=complex)
    ideal[predicted, np.arange(size)] = 1
    if not equivalent_subspace(matrix, ideal):
        return None
    return dict(permutation=permutation, mask=mask)


def equivalent_under_wires(left, right):
    """Return a source-to-target wire map, or None. Both signatures must be proved."""
    p, q = left["permutation"], right["permutation"]
    if len(p) != len(q) or left["mask"].bit_count() != right["mask"].bit_count():
        return None
    for wires in itertools.permutations(range(len(p))):
        if any(wires[p[j]] != q[wires[j]] for j in range(len(p))):
            continue
        mapped_mask = sum(((left["mask"] >> j) & 1) << w for j, w in enumerate(wires))
        if mapped_mask == right["mask"]:
            return list(wires)
    return None


def audit_affine_wires(rows, catalog, actions, expected):
    candidates = {}
    for task in catalog.tasks:
        if task.valid_inputs == list(range(2**task.public.n_qubits)):
            signature = affine_signature(expected[task.public.id])
            if signature is not None:
                candidates[task.public.id] = signature
    overlaps, eligible = [], []
    proved = {}
    for row in rows:
        if row["valid_inputs"] != list(range(2 ** row["n_qubits"])):
            continue
        signature = affine_signature(actions[row["id"]])
        if signature is None:
            continue
        eligible.append(row["id"])
        proved[row["id"]] = signature
        for task_id, other in candidates.items():
            wires = equivalent_under_wires(signature, other)
            if wires is not None:
                size = 2 ** len(wires)
                indices = [
                    sum(((x >> j) & 1) << w for j, w in enumerate(wires)) for x in range(size)
                ]
                # Independent complete-matrix confirmation of the reported witness.
                if not equivalent_subspace(
                    actions[row["id"]], expected[task_id][np.ix_(indices, indices)]
                ):
                    raise AssertionError("Wire mapping failed full-action confirmation")
                overlaps.append(dict(training_id=row["id"], task_id=task_id, wires=wires))
    duplicates = []
    for left, right in itertools.combinations(eligible, 2):
        wires = equivalent_under_wires(proved[left], proved[right])
        if wires is not None:
            duplicates.append(dict(training_ids=[left, right], wires=wires))
    return dict(
        eligible_training_ids=eligible,
        eligible_task_ids=sorted(candidates),
        overlaps=overlaps,
        duplicate_pairs=duplicates,
        scope="Equal-width full bit permutations plus XOR; all wire permutations; "
        "not general unitaries, subspaces or cross-width embeddings.",
    )
