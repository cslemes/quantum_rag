import json
from collections import Counter
from pathlib import Path

from bench.composition.main_preparation import calibration_requests, split_requests

ROOT = Path(__file__).resolve().parents[2]


def test_split_is_complete_disjoint_stratified_and_order_independent():
    rows = [
        json.loads(x)
        for x in (ROOT / "results/composition-main-offline-v2/admitted.jsonl")
        .read_text()
        .splitlines()
    ]
    result = split_requests(rows)
    assert result == split_requests(list(reversed(rows)))
    assert len(result["train"]) == 2280 and len(result["validation"]) == 120
    assert not set(result["train"]) & set(result["validation"])
    by_id = {r["id"]: r for r in rows}
    assert set(Counter(by_id[i]["schema_id"] for i in result["validation"]).values()) == {5}
    batch = calibration_requests(rows)
    assert len(batch) == len({r["id"] for r in batch}) == 96
    assert all(r["id"].startswith("main_") for r in batch)
    assert set(Counter(r["schema_id"] for r in batch).values()) == {4}
    assert batch == calibration_requests(list(reversed(rows)))


def test_prepared_bundle_rejects_modified_requests(tmp_path, monkeypatch):
    import pytest

    from bench.composition.main_preparation import prepare_main, verify_main

    candidates = ROOT / "results/composition-main-offline-v2/candidates.jsonl"
    if not candidates.exists():  # 13 MB data artifact, not in git (see README, data artifacts)
        pytest.skip(f"data artifact missing: {candidates.relative_to(ROOT)}")

    output = tmp_path / "ready"
    prepared = prepare_main(output)
    assert prepared["counts"] == {"all": 2400, "new": 2200, "calibration": 96, "remainder": 2104}
    assert prepared["live_quote_required"] is True
    assert verify_main(output)["manifest_sha256"] == prepared["manifest_sha256"]
    import bench.composition.pilot_semantic as runtime

    with monkeypatch.context() as patch:
        patch.setattr(runtime, "audit_runtime_versions", lambda: {"qiskit": "changed"})
        with pytest.raises(ValueError, match="runtime"):
            verify_main(output)
    target = output / "calibration.jsonl"
    target.write_text(target.read_text() + "{}\n")
    with pytest.raises(ValueError, match="hash"):
        verify_main(output)


def test_pilot_reconciliation_preserves_cost_and_requires_evidence():
    import pytest

    from bench.composition.main_preparation import reconciled_completions

    original = dict(event="completed", request_id="a:0", charged_usd=0.1, accounting_halt=True)
    correction = dict(original, accounting_halt=False, reconciliation="Explicit refusal confirmed")
    assert reconciled_completions([original, correction]) == [correction]
    with pytest.raises(ValueError):
        reconciled_completions([original, dict(correction, charged_usd=0)])
    with pytest.raises(ValueError):
        reconciled_completions([original, original])


def test_remainder_requires_completed_bound_calibration(tmp_path):
    import pytest

    from bench.composition.main_preparation import require_calibration_ready

    with pytest.raises(ValueError):
        require_calibration_ready(tmp_path, "expected")
    (tmp_path / "calibration").mkdir()
    path = tmp_path / "calibration/main_summary.json"
    for value in (
        dict(preparation_sha256="expected", complete=False, target_count=96),
        dict(preparation_sha256="wrong", complete=True, target_count=96),
    ):
        path.write_text(json.dumps(value))
        with pytest.raises(ValueError):
            require_calibration_ready(tmp_path, "expected")
    path.write_text(json.dumps(dict(preparation_sha256="expected", complete=True, target_count=96)))
    require_calibration_ready(tmp_path, "expected")
