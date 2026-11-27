import pytest

from bench.composition.main_requests import candidate_rows, load_contracts, make_request


def test_deterministic_complete_contract_catalog():
    contracts = load_contracts()
    assert len(contracts) == 24
    rows = candidate_rows(per_contract=2)
    assert len(rows) == len({r["id"] for r in rows}) == 48
    assert rows == candidate_rows(per_contract=2)
    for row in rows:
        assert 3 <= row["n_qubits"] <= 8
        assert row["schema_id"] in {c["schema_id"] for c in contracts}
        assert row["params"]
        assert "little-endian" in row["statement"]
        assert "Parametros" in row["statement"]
        expected = (
            1
            if row["contract_id"].startswith("S")
            else 2 ** (row["n_qubits"] - (row["contract_id"].startswith("A")))
        )
        assert len(row["valid_inputs"]) == expected


def test_pilot_target_and_ranges():
    row = make_request("A01", 0, 8)
    assert "q2" in row["statement"]
    assert row["valid_inputs"] == list(range(128))
    with pytest.raises(ValueError):
        make_request("A06", 0, 4)
    with pytest.raises(ValueError):
        make_request("unknown", 0)
    with pytest.raises(ValueError):
        make_request("S01", -1)


def test_register_add_contract_replaces_finite_pattern_swap():
    row = make_request("R05", 3, 6)
    assert row["schema_id"] == "scaled_register_add_then_xor"
    assert 1 <= row["params"]["split"] <= 4
    assert row["params"]["multiplier"] % 2 == 1
    assert "b_new" in row["statement"]


def test_register_add_legend_does_not_redefine_input_register():
    row = make_request("R05", 0)
    assert "b=floor" in row["statement"]
    assert "mask=b" not in row["statement"]
    assert "b=mask" not in row["statement"]
    assert "Em S03" not in row["statement"]


def test_exhaustive_rotation_pool_covers_finite_parameter_space():
    rows = candidate_rows(per_contract=1, exhaustive_r01=True)
    selected = [r for r in rows if r["contract_id"] == "R01"]
    assert len(selected) == 3031
    actual = {(r["n_qubits"], r["params"]["mask"], r["params"]["shift"]) for r in selected}
    expected = {
        (n, mask, shift) for n in range(4, 9) for mask in range(1, 2**n) for shift in range(1, n)
    }
    assert actual == expected


def test_candidate_pool_removes_identical_content_repeats():
    report = {}
    rows = candidate_rows(per_contract=300, generation_report=report)
    assert len(rows) == len({r["id"] for r in rows})
    assert report["raw_candidates"] == 7200
    assert report["identical_repeats_removed"] > 0
    assert report["raw_candidates"] - report["identical_repeats_removed"] == len(rows)


def test_rotation_parameters_are_not_synchronized_between_contracts():
    from fractions import Fraction

    values = []
    for cid in ("U01", "U02", "U03", "U04", "U05", "U06", "A01", "A02", "A03", "A04", "A05", "A06"):
        p = make_request(cid, 0, 8)["params"]
        values.append(Fraction(p["theta_num"], p["theta_den"]))
    assert len(set(values)) == len(values)


def test_candidate_id_conflict_fails_closed(monkeypatch):
    import bench.composition.main_requests as module

    monkeypatch.setattr(module, "load_contracts", lambda: [{"id": "R01"}])
    monkeypatch.setattr(
        module, "make_request", lambda cid, i: {"id": "same", "contract_id": cid, "value": i}
    )
    with pytest.raises(ValueError, match="Conflicting content"):
        module.candidate_rows(per_contract=2)
