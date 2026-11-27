import copy

import numpy as np

from bench.composition.main_actions import expected_main_action
from bench.composition.main_audit import audit_main_rows, permutation_witness
from bench.composition.main_requests import make_request


def test_duplicate_and_overlap_are_excluded_and_deficits_explicit():
    from bench.composition.main_requests import finalize_request

    row = make_request("R01", 0, 4)
    row["params"] = {"mask": 1, "shift": 1}
    row = finalize_request(row)
    duplicate = copy.deepcopy(row)
    duplicate["params"]["mask"] = 2
    duplicate = finalize_request(duplicate)
    result = audit_main_rows([row, duplicate], pilot_rows=[], benchmark_actions=[])
    assert len(result["admitted_rows"]) == 1
    assert result["rejections"][0]["reason"] == "functional_duplicate"
    assert result["deficits"]["R01"] == 99
    assert not result["ready_for_paid_collection"]
    collided = audit_main_rows(
        [row],
        pilot_rows=[],
        benchmark_actions=[("held-out", expected_main_action(row), row["valid_inputs"])],
    )
    assert not collided["admitted_rows"]
    assert collided["rejections"][0]["reason"] == "benchmark_overlap"


def test_invalid_action_fails_closed():
    row = make_request("U01", 0, 3)
    row["schema_id"] = "unknown"
    result = audit_main_rows([row], pilot_rows=[], benchmark_actions=[])
    assert result["status"] == "blocked"
    assert result["failures"] and not result["ready_for_paid_collection"]


def test_permutation_witness_checks_more_than_basis_vectors():
    identity = np.arange(8)
    toffoli = identity.copy()
    toffoli[3], toffoli[7] = 7, 3
    assert permutation_witness(identity, toffoli) is None
    assert permutation_witness(toffoli, toffoli) is not None
    # CNOT on low two wires embedded into high two wires of a larger system.
    small = np.array([0, 3, 2, 1])
    big = np.arange(8)
    for x in range(8):
        if x & 2:
            big[x] = x ^ 4
    witness = permutation_witness(small, big)
    assert witness is not None and witness["wires"] == [1, 2]


def test_fast_permutation_reference_matches_qiskit():
    from qiskit.quantum_info import Operator

    from bench.composition.main_audit import reference_action
    from bench.composition.main_references import build_main_reference

    for cid in ("R01", "R02", "R03", "R04", "R05", "R06"):
        row = make_request(cid, 9, 5)
        assert np.allclose(
            reference_action(row), Operator(build_main_reference(row)).data, atol=1e-10
        )


def test_permutation_search_agrees_with_exhaustive_small_oracle():
    import itertools

    from bench.composition.embeddings import embed_indices

    rng = np.random.default_rng(1)
    for _ in range(12):
        a = rng.permutation(8)
        b = rng.permutation(8)
        expected = any(
            np.array_equal(b[embed_indices(np.arange(8), w)], embed_indices(a, w))
            for w in itertools.permutations(range(3))
        )
        assert (permutation_witness(a, b) is not None) == expected
        w = tuple(rng.permutation(3))
        mapping = embed_indices(np.arange(8), w)
        b = np.empty(8, dtype=int)
        b[mapping] = embed_indices(a, w)
        assert permutation_witness(a, b) is not None


def test_changed_statement_is_never_admitted():
    row = make_request("U01", 0, 3)
    row["statement"] = "Prepare |0>"
    result = audit_main_rows([row], pilot_rows=[], benchmark_actions=[])
    assert result["status"] == "blocked"
    assert not result["admitted_rows"]


def test_verified_pilot_rejects_truncated_manifest(tmp_path):
    import hashlib
    import json

    from bench.composition.main_audit import load_verified_pilot
    from bench.composition.pilot import build_pilot

    rows = build_pilot()
    content = "".join(json.dumps(r) + "\n" for r in rows[:-1]).encode()
    (tmp_path / "accepted.jsonl").write_bytes(content)
    (tmp_path / "manifest.json").write_text(
        json.dumps(
            {
                "accepted": 200,
                "groups": {"1": 50, "2": 50, "3": 50, "4": 50},
                "accepted_sha256": hashlib.sha256(content).hexdigest(),
            }
        )
    )
    import pytest

    with pytest.raises(ValueError, match="200"):
        load_verified_pilot(tmp_path)
