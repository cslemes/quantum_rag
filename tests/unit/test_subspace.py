import numpy as np

from qcagent.validators.subspace import equivalent_subspace


def test_common_phase_is_irrelevant():
    expected = np.eye(4, dtype=complex)[:, :2]
    assert equivalent_subspace(1j * expected, expected)


def test_relative_column_phase_is_observable():
    expected = np.eye(4, dtype=complex)[:, :2]
    actual = expected.copy()
    actual[:, 1] *= -1
    assert not equivalent_subspace(actual, expected)


def test_dirty_ancilla_fails():
    expected = np.eye(4, dtype=complex)[:, :2]
    actual = np.eye(4, dtype=complex)[:, 2:]
    assert not equivalent_subspace(actual, expected)


def test_only_valid_input_columns_are_compared():
    expected = np.eye(4, dtype=complex)
    actual = expected.copy()
    actual[:, 2:] *= -1
    assert equivalent_subspace(actual[:, :2], expected[:, :2])


def test_nonfinite_and_wrong_shape_fail():
    expected = np.eye(4, dtype=complex)[:, :2]
    assert not equivalent_subspace(np.full_like(expected, np.nan), expected)
    assert not equivalent_subspace(np.eye(2), expected)


def test_nonunit_norm_is_not_hidden_by_phase_alignment():
    expected = np.eye(4, dtype=complex)[:, :2]
    assert not equivalent_subspace(2 * expected, expected)
