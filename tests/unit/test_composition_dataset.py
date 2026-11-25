from pathlib import Path

import pytest

from bench.composition.pilot import build_pilot
from bench.composition.pilot_preflight import preflight_pilot
from bench.composition.schema import load_catalog
from scripts.composition_dataset import main

CATALOG = Path("bench/composition/catalog.yaml")


def test_pilot_preflight_checks_references_duplicates_and_holdouts():
    report = preflight_pilot(build_pilot(), CATALOG)
    assert report["reference_failures"] == []
    assert report["structural_issues"] == []
    assert report["duplicate_pairs"] == []
    assert report["semantic_overlaps"] == []
    assert report["wire_permutation_audit"]["overlaps"] == []
    assert report["wire_permutation_audit"]["duplicate_pairs"] == []
    assert report["ready_for_paid_collection"] is False
    assert report["status"] == "needs_review"
    import hashlib

    assert (
        report["parameters_sha256"]
        == hashlib.sha256(CATALOG.with_name("parameters.json").read_bytes()).hexdigest()
    )
    assert report["lexical_screening"]["calibration"]["false_negatives"] == 0


def test_reserved_schema_is_rejected_even_with_different_wording():
    rows = build_pilot()
    task = next(t for t in load_catalog(CATALOG).tasks if t.group == "B")
    rows[0]["schema_id"] = task.schema_id
    assert preflight_pilot(rows, CATALOG)["structural_issues"]


def test_duplicates_are_not_hidden_by_new_ids():
    rows = build_pilot()
    rows[-1] = dict(rows[-2], id="different_id")
    assert preflight_pilot(rows, CATALOG)["duplicate_pairs"]


def test_no_paid_mode_before_validated_collection_pipeline(tmp_path):
    with pytest.raises(SystemExit, match="Paid collection"):
        main(["--out", str(tmp_path / "out")])
    assert not (tmp_path / "out").exists()


def test_dry_run_exports_requests_without_completions(tmp_path):
    import json

    out = tmp_path / "pilot"
    main(["--out", str(out), "--dry-run"])
    rows = [json.loads(line) for line in (out / "requests.jsonl").read_text().splitlines()]
    report = json.loads((out / "preflight.json").read_text())
    assert len(rows) == 200
    assert all("completion" not in row for row in rows)
    assert report["api_calls"] == report["teacher_completions"] == 0
    assert report["ready_for_paid_collection"] is False
    assert report["frozen"] is False
    with pytest.raises(FileExistsError):
        main(["--out", str(out), "--dry-run"])


def test_export_hash_matches_bytes_with_windows_newline_translation(tmp_path, monkeypatch):
    import hashlib
    import json

    original = Path.write_text

    def windows_write(path, text, *args, **kwargs):
        if path.name == "requests.jsonl":
            return path.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
        return original(path, text, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", windows_write)
    out = tmp_path / "windows_export"
    main(["--out", str(out), "--dry-run"])
    report = json.loads((out / "preflight.json").read_text())
    assert (
        report["requests_sha256"]
        == hashlib.sha256((out / "requests.jsonl").read_bytes()).hexdigest()
    )


@pytest.mark.parametrize("amount", ["nan", "inf", "0", "-1"])
def test_paid_mode_refuses_invalid_authorization_before_prepared_files(tmp_path, amount):
    with pytest.raises(SystemExit, match="authorization"):
        main(
            [
                "--out",
                str(tmp_path / "out"),
                "--prepared",
                "does-not-exist",
                "--authorize-spend",
                amount,
            ]
        )
    assert not (tmp_path / "out").exists()


def test_paid_mode_requires_a_sealed_preparation(tmp_path):
    with pytest.raises(SystemExit, match="prepared"):
        main(["--out", str(tmp_path / "out"), "--authorize-spend", "55"])
    assert not (tmp_path / "out").exists()


def test_paid_cli_checks_live_quote_then_dispatches_collection_without_network(
    tmp_path, monkeypatch
):
    import bench.composition.budget as budget
    import bench.composition.collection as collection
    import bench.composition.preparation as preparation
    from qcagent.llm.profiles import get_profile

    profile = get_profile("teacher-deepseek-v4.1-flash-1017")
    manifest = {"profile": profile.model_dump(mode="json"), "target_count": 200}
    events = []
    monkeypatch.setattr(preparation, "verify_preparation", lambda p: ([], manifest))
    monkeypatch.setattr(budget, "fetch_quote", lambda model: {"fixture": True})
    monkeypatch.setattr(budget, "check_live_quote", lambda *a: events.append("quote_checked"))

    def collect(rows, **kw):
        assert events == ["quote_checked"]
        assert kw["authorize_spend"] == 55
        events.append("collection_dispatched")
        return {"complete": True}

    monkeypatch.setattr(collection, "collect_pilot", collect)
    main(
        [
            "--out",
            str(tmp_path / "out"),
            "--prepared",
            "prepared-fixture",
            "--authorize-spend",
            "55",
        ]
    )
    assert events == ["quote_checked", "collection_dispatched"]
