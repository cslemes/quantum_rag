"""The width the planner wrote as text is recovered as an integer n_qubits requirement.

Found 2026-11-26 on composition-ft-v2: 15 of 120 validation answers of the tuned 1.5B planner
carried the right width only as text (kind "property", "exactly 8 qubits, no extra qubits") and
no integer n_qubits requirement, so check_capacity, check_assertions and T091 saw no width at all.
Over 743 occurrences in teacher and tuned-planner requirements, "exactly N qubits" always equalled
the request's total width. Recovery is conservative: only when no integer n_qubits exists, and only
when every such phrase names the same N.
"""

import json

from qcagent.nodes.planner import _extracted_n_qubits, _parse_planner_response


def _response(*requirements: dict) -> str:
    return json.dumps(
        {"satisfiable": True, "rejection_reason": None, "requirements": list(requirements)}
    )


def _r(rid: str, kind: str, description: str, value=None) -> dict:
    return {"id": rid, "kind": kind, "description": description, "value": value}


def test_width_written_as_text_is_recovered() -> None:
    _, _, reqs = _parse_planner_response(
        _response(
            _r("R1", "output_format", "Define qc.", "qc"),
            _r("R2", "property", "The circuit uses exactly 8 qubits.", "exactly 8 qubits, no extra qubits"),
        )
    )
    assert _extracted_n_qubits(reqs) == 8
    recovered = [r for r in reqs if r.kind == "n_qubits"]
    assert len(recovered) == 1 and "recovered" in recovered[0].description


def test_portuguese_phrase_is_recovered() -> None:
    _, _, reqs = _parse_planner_response(
        _response(_r("R1", "property", "defina qc com exatamente 5 qubits", None))
    )
    assert _extracted_n_qubits(reqs) == 5


def test_existing_integer_requirement_is_left_alone() -> None:
    _, _, reqs = _parse_planner_response(
        _response(
            _r("R1", "n_qubits", "width", 6),
            _r("R2", "property", "exactly 7 qubits", None),
        )
    )
    assert _extracted_n_qubits(reqs) == 6
    assert sum(r.kind == "n_qubits" for r in reqs) == 1


def test_disagreeing_phrases_recover_nothing() -> None:
    _, _, reqs = _parse_planner_response(
        _response(
            _r("R1", "property", "exactly 3 qubits in the data register", None),
            _r("R2", "property", "exactly 5 qubits in total", None),
        )
    )
    assert _extracted_n_qubits(reqs) is None


def test_no_phrase_recovers_nothing() -> None:
    _, _, reqs = _parse_planner_response(_response(_r("R1", "property", "prepares a GHZ state", None)))
    assert _extracted_n_qubits(reqs) is None
