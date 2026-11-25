import numpy as np

from bench.composition.pilot_semantic import compare_actions


def test_hidden_wire_swap_and_cross_width_clean_spectator():
    small = np.array([[1, 0], [0, 0], [0, 1], [0, 0]], complex)
    big = np.zeros((8, 2), complex)
    big[0, 0] = 1
    big[4, 1] = 1
    assert compare_actions(small, [0, 1], big, [0, 2]) is not None


def test_coherent_columns_reject_independent_phases():
    left = np.eye(4, dtype=complex)
    right = left.copy()
    right[:, 3] *= -1
    assert compare_actions(left, list(range(4)), right, list(range(4))) is None


def test_state_zero_spectator_and_phase():
    state = np.array([[1], [1j]], complex) / np.sqrt(2)
    wide = np.array([[1], [0], [1j], [0]], complex) / np.sqrt(2)
    assert compare_actions(state, [0], wide * 1j, [0]) is not None
    wide[2, 0] *= -1
    assert compare_actions(state, [0], wide, [0]) is None


def test_nested_domain_retains_all_authorized_columns():
    full = np.eye(4, dtype=complex)
    assert compare_actions(full[:, :2], [0, 1], full, list(range(4))) is not None
    bad = full.copy()
    bad[:, 1:3] *= -1
    assert compare_actions(full[:, :2], [0, 1], bad, list(range(4))) is None


def test_zero_spectators_may_permute_among_themselves():
    small = np.array([[0, 1], [1, 0]], complex)
    big = np.zeros((8, 8), complex)
    for x in range(8):
        big[((x & 1) ^ 1) | ((x & 2) << 1) | ((x & 4) >> 1), x] = 1
    assert compare_actions(small, [0, 1], big, list(range(8))) is not None


def test_zero_amplitude_invariant_avoids_factorial_wire_search(monkeypatch):
    import pytest

    import bench.composition.pilot_semantic as semantic

    small = np.diag([1, 1j, 1, 1j])
    big = np.zeros((8, 8), complex)
    for x in range(8):
        y = (((x << 1) | (x >> 2)) & 7) ^ 3
        big[y, x] = 1
    monkeypatch.setattr(
        semantic.itertools,
        "permutations",
        lambda *args: pytest.fail("Enumerated wires despite incompatible |0> amplitude"),
    )
    assert compare_actions(small, list(range(4)), big, list(range(8))) is None
