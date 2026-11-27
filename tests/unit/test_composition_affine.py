import numpy as np

from bench.composition.affine import affine_signature, equivalent_under_wires


def action(permutation, mask):
    size = 2 ** len(permutation)
    result = np.zeros((size, size), complex)
    for x in range(size):
        y = mask ^ sum(((x >> j) & 1) << wire for j, wire in enumerate(permutation))
        result[y, x] = 1
    return result


def test_renaming_wires_finds_hidden_rotation_equivalence():
    left = action([1, 2, 3, 4, 0], 10)
    right = action([2, 3, 4, 0, 1], 3)
    mapping = equivalent_under_wires(affine_signature(left), affine_signature(right))
    assert mapping is not None
    indices = np.array([sum(((x >> j) & 1) << w for j, w in enumerate(mapping)) for x in range(32)])
    assert np.allclose(left, right[np.ix_(indices, indices)])


def test_cycle_structure_and_mask_weight_prevent_false_matches():
    cycle = affine_signature(action([1, 2, 3, 0], 1))
    assert equivalent_under_wires(cycle, affine_signature(action([2, 3, 0, 1], 1))) is None
    assert equivalent_under_wires(cycle, affine_signature(action([1, 2, 3, 0], 3))) is None


def test_only_verified_full_affine_actions_are_eligible():
    matrix = action([1, 2, 0], 1)
    assert affine_signature(matrix * 1j) is not None
    matrix[:, 2] *= -1
    assert affine_signature(matrix) is None
    assert affine_signature(np.ones((8, 1)) / np.sqrt(8)) is None
    nonlinear = action([0, 1, 2], 0)
    nonlinear[:, [6, 7]] = nonlinear[:, [7, 6]]
    assert affine_signature(nonlinear) is None


def test_audit_reports_internal_duplicates_hidden_by_wire_names():
    from types import SimpleNamespace

    from bench.composition.affine import audit_affine_wires

    rows = [
        dict(id="first", n_qubits=5, valid_inputs=list(range(32))),
        dict(id="renamed", n_qubits=5, valid_inputs=list(range(32))),
    ]
    actions = {"first": action([1, 2, 3, 4, 0], 10), "renamed": action([2, 3, 4, 0, 1], 3)}
    report = audit_affine_wires(rows, SimpleNamespace(tasks=[]), actions, {})
    assert report["duplicate_pairs"][0]["training_ids"] == ["first", "renamed"]
