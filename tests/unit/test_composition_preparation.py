import hashlib
import json
from pathlib import Path

import pytest

from bench.composition.preparation import seal_bundle, verify_preparation


def fixture(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    source = root / "source.py"
    source.write_text("original")
    out = root / "prepared"
    out.mkdir()
    (out / "requests.jsonl").write_text(json.dumps({"id": "row"}) + "\n")
    manifest = {
        "ready_for_paid_collection": True,
        "authorization_granted": False,
        "source_sha256": {"source.py": hashlib.sha256(source.read_bytes()).hexdigest()},
        "bundle_sha256": {
            "requests.jsonl": hashlib.sha256((out / "requests.jsonl").read_bytes()).hexdigest()
        },
        "target_count": 1,
    }
    seal_bundle(out, manifest)
    return root, out, source


def test_prepared_bundle_is_reusable_but_never_grants_spend(tmp_path):
    root, out, _ = fixture(tmp_path)
    rows, manifest = verify_preparation(out, root=root)
    assert rows == [{"id": "row"}]
    assert manifest["authorization_granted"] is False


@pytest.mark.parametrize("target", ["source", "requests", "manifest"])
def test_changed_evidence_cannot_reuse_preparation(tmp_path, target):
    root, out, source = fixture(tmp_path)
    path = (
        source
        if target == "source"
        else out / ("requests.jsonl" if target == "requests" else "collection_manifest.json")
    )
    path.write_text(path.read_text() + " ")
    with pytest.raises(ValueError, match="changed"):
        verify_preparation(out, root=root)


def test_manifest_cannot_escape_repository(tmp_path):
    root, out, _ = fixture(tmp_path)
    manifest = json.loads((out / "collection_manifest.json").read_text())
    manifest["source_sha256"] = {"../secret": "unused"}
    seal_bundle(out, manifest)
    with pytest.raises(ValueError, match="escape"):
        verify_preparation(out, root=root)


def test_schema_review_covers_development_and_final_reserved_compositions():
    from bench.composition.schema import load_catalog

    catalog = load_catalog(Path("bench/composition/catalog.yaml"))
    by_id = {t.public.id: t for t in catalog.tasks}
    reserved = {
        by_id[i].schema_id for k, ids in catalog.partitions.items() if k.endswith("_B") for i in ids
    }
    review = json.loads(Path("bench/composition/schema_review.json").read_text())
    assert reserved <= set(review["reserved_B_review"]) | set(
        review.get("reserved_development_B_review", {})
    )


def test_semantic_report_requires_hashes_of_transitive_math_sources(monkeypatch):
    from bench.composition.pilot_semantic import audit_runtime_versions, audit_source_hashes
    from bench.composition.preparation import verify_semantic_sources

    report = {"source_sha256": audit_source_hashes(), "runtime_versions": audit_runtime_versions()}
    verify_semantic_sources(report)
    report["source_sha256"]["bench/composition/embeddings.py"] = "obsolete"
    with pytest.raises(ValueError, match="dependencies"):
        verify_semantic_sources(report)
    with pytest.raises(ValueError, match="dependencies"):
        verify_semantic_sources({})
