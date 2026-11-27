"""Compare linear actions on allowed input columns using one global phase."""

import numpy as np


def equivalent_subspace(actual: np.ndarray, expected: np.ndarray, *, atol: float = 1e-8) -> bool:
    """Inputs are full output vectors for each allowed computational input.

    Select valid columns before calling. Never select output rows: that would
    hide ancilla leakage. A single phase applies to the entire linear map.
    """
    if not np.isfinite(atol) or atol < 0:
        raise ValueError("atol must be finite and nonnegative")
    actual = np.asarray(actual, dtype=complex)
    expected = np.asarray(expected, dtype=complex)
    if actual.shape != expected.shape or actual.ndim != 2 or not actual.size:
        return False
    if not np.isfinite(actual).all() or not np.isfinite(expected).all():
        return False
    index = np.unravel_index(np.argmax(np.abs(expected)), expected.shape)
    if abs(expected[index]) <= atol or abs(actual[index]) <= atol:
        return False
    phase = actual[index] / expected[index]
    phase /= abs(phase)
    return bool(np.allclose(actual, phase * expected, atol=atol, rtol=0))
