import copy

import numpy as np
import pytest

from bench.composition.main_actions import expected_main_action
from bench.composition.main_requests import load_contracts, make_request
from bench.composition.pilot import build_pilot, pilot_action


@pytest.mark.parametrize("cid", [c["id"] for c in load_contracts()])
def test_actions_are_isometries(cid):
    row = make_request(cid, 7)
    action = expected_main_action(row)
    assert action.shape == (2 ** row["n_qubits"], len(row["valid_inputs"]))
    assert np.allclose(action.conj().T @ action, np.eye(action.shape[1]), atol=1e-12, rtol=0)


def test_pilot_contracts_preserve_original_actions():
    for row in build_pilot()[::25]:
        assert np.allclose(expected_main_action(row), pilot_action(row), atol=1e-12, rtol=0)


def test_schema_domain_and_group_fail_closed():
    row = make_request("U01", 0)
    for field, bad in [("schema_id", "unknown"), ("skill_group", "4"), ("valid_inputs", [0])]:
        other = copy.deepcopy(row)
        other[field] = bad
        with pytest.raises(ValueError):
            expected_main_action(other)


def test_exchange_sign_and_predicate():
    row = make_request("A06", 0, 5)
    row["params"].update(pattern=1, theta_num=1, theta_den=4)
    a = expected_main_action(row)
    # Predicate bits q0,q1=01; low target q2=1, high q3=0.
    assert a[5, 5] == pytest.approx(2**-0.5)
    assert a[9, 5] == pytest.approx(2**-0.5)
    assert a[5, 9] == pytest.approx(-(2**-0.5))
    assert a[4, 4] == 1


@pytest.mark.parametrize(
    "cid,key,value",
    [
        ("R03", "add", 0),
        ("R03", "mask", 0),
        ("R02", "mask", 0),
        ("R05", "mask", 0),
        ("R06", "mask", 0),
        ("A06", "theta_num", 0),
        ("S05", "theta_den", 2),
        ("S02", "phase_den", 0),
    ],
)
def test_forbidden_degenerate_parameters_rejected(cid, key, value):
    row = make_request(cid, 0)
    if cid == "S05":
        row["params"]["theta_nums"] = [1] * row["n_qubits"]
    row["params"][key] = value
    with pytest.raises(ValueError):
        expected_main_action(row)


def test_identity_triangular_matrix_rejected():
    row = make_request("R02", 0)
    row["params"]["lower_rows"] = [1 << j for j in range(row["n_qubits"])]
    with pytest.raises(ValueError):
        expected_main_action(row)


def test_invalid_width_rejected_before_domain_allocation(monkeypatch):
    import bench.composition.main_actions as module

    row = make_request("U01", 0)
    row["n_qubits"] = 36

    def forbidden_range(*args):
        raise AssertionError("allocated before checking width")

    monkeypatch.setattr(module, "range", forbidden_range, raising=False)
    with pytest.raises(ValueError):
        expected_main_action(row)
