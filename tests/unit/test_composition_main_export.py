import copy

import pytest

from bench.composition import main_export as module
from qcagent.state import Chunk, Requirement


def planner(state):
    assert "TEACHER_SECRET" not in str(state)
    return {
        "status": "running",
        "requirements": [
            Requirement(id="r", kind="property", description="Prepare the requested state")
        ],
    }


def retriever(state):
    return {
        "chunks": [
            Chunk(
                doc_id="doc",
                text="QuantumCircuit reference",
                source="qiskit_api",
                library_version="1.2.4",
                score=0.0,
            )
        ]
    }


def rows():
    return [
        {
            "id": i,
            "family": "f",
            "schema_id": "S01",
            "statement": "Create three qubits.",
            "label": "verified_against_oracle",
            "completion": "qc = QuantumCircuit(3)",
            "prompt": "TEACHER_SECRET",
            "teacher_response": "TEACHER_SECRET",
        }
        for i in ["a", "b", "c"]
    ]


SPLIT = {"train": ["b", "a"], "validation": ["c"]}
ENV = {
    "planner": {"model_sha256": "a" * 64, "precision": "bf16"},
    "retriever": {"index_sha256": "b" * 64, "embedder": "fixed"},
}


def render(**kwargs):
    return module.render(
        rows(),
        SPLIT,
        planner=kwargs.get("planner", planner),
        retriever=retriever,
        identity=kwargs.get("identity", lambda: copy.deepcopy(ENV)),
    )


def test_real_attempt1_and_frozen_membership():
    result = render()
    assert [r["id"] for r in result["train"]] == ["b", "a"]
    assert [r["id"] for r in result["validation"]] == ["c"]
    assert result["complete"]
    assert not result["ready_for_training"]
    row = result["train"][0]
    assert "Create three qubits." in row["messages"][1]["content"]
    assert "QuantumCircuit reference" in row["messages"][1]["content"]
    assert "TEACHER_SECRET" not in str(row)
    assert row["completion"] == "```python\nqc = QuantumCircuit(3)\n```"


def test_refused_planner_reports_deficits_without_replacement():
    result = render(planner=lambda s: {"status": "rejected_input"})
    assert result["train"] == result["validation"] == []
    assert set(result["deficits"]) == {"a", "b", "c"}
    assert not result["complete"]


def test_identity_drift_refused():
    calls = []

    def identity():
        value = copy.deepcopy(ENV)
        if calls:
            value["retriever"]["index_sha256"] = "c" * 64
        calls.append(1)
        return value

    with pytest.raises(ValueError, match="identity"):
        render(identity=identity)


@pytest.mark.parametrize(
    "split",
    [
        {"train": ["a", "b"], "validation": ["b", "c"]},
        {"train": ["a"], "validation": ["c"]},
        {"train": ["a", "b", "c"], "validation": []},
    ],
)
def test_bad_membership_refused(split):
    with pytest.raises(ValueError):
        module.render(rows(), split, planner=planner, retriever=retriever, identity=lambda: ENV)


def test_empty_identity_refused():
    with pytest.raises(ValueError, match="identity"):
        render(identity=lambda: {})


def test_unverified_input_refused():
    data = rows()
    data[0]["label"] = "pending"
    with pytest.raises(ValueError):
        module.render(data, SPLIT, planner=planner, retriever=retriever, identity=lambda: ENV)


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    import hashlib
    import json

    prepared, source = tmp_path / "prepared", tmp_path / "source"
    prepared.mkdir()
    source.mkdir()

    def write(path, value):
        path.write_text(json.dumps(value))

    def lines(path, values):
        path.write_text("".join(json.dumps(r) + "\n" for r in values))

    public = [{k: r[k] for k in ("id", "family", "schema_id", "statement")} for r in rows()]
    lines(prepared / "requests.jsonl", public)
    write(prepared / "split.json", SPLIT)
    lines(source / "accepted.jsonl", rows())
    for name, ids in [
        ("train-candidates", SPLIT["train"]),
        ("validation-candidates", SPLIT["validation"]),
    ]:
        lines(source / (name + ".jsonl"), [r for i in ids for r in rows() if r["id"] == i])
    write(source / "lineage.json", {r["id"]: "fixture" for r in rows()})
    manifest = {
        "complete": True,
        "preview": False,
        "ready_for_prompt_export": True,
        "preparation_sha256": "sealed",
        "frozen_split_sha256": hashlib.sha256((prepared / "split.json").read_bytes()).hexdigest(),
        "artifacts_sha256": {
            f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in source.iterdir()
        },
    }
    write(source / "manifest.json", manifest)
    monkeypatch.setattr(module, "verify_main", lambda p: {"manifest_sha256": "sealed"})
    return prepared, source, tmp_path / "output"


def export(bundle):
    return module.export(*bundle, planner=planner, retriever=retriever, identity=lambda: ENV)


def test_export_writes_combined_trainer_file(bundle):
    import json

    report = export(bundle)
    output = bundle[2]
    data = [json.loads(s) for s in (output / "all.jsonl").read_text().splitlines()]
    assert [r["id"] for r in data] == ["b", "a", "c"]
    assert report["complete"] and not report["ready_for_training"]
    assert set(report["artifacts_sha256"]) == {
        "all.jsonl",
        "train.jsonl",
        "validation.jsonl",
        "split.json",
    }
    with pytest.raises(ValueError, match="new"):
        export(bundle)


def test_tampered_input_rejected_before_nodes(bundle):
    (bundle[1] / "accepted.jsonl").write_text("{}\n")
    with pytest.raises(ValueError, match="hash"):
        export(bundle)
    assert not bundle[2].exists()


def test_preview_refused(bundle):
    import json

    path = bundle[1] / "manifest.json"
    value = json.loads(path.read_text())
    value["preview"] = True
    path.write_text(json.dumps(value))
    with pytest.raises(ValueError, match="complete"):
        export(bundle)


@pytest.fixture
def deficit_bundle(bundle):
    import json

    from bench.composition.main_consolidation import _sha

    prepared, source, output = bundle
    missing = "a"
    for name in ["accepted.jsonl", "train-candidates.jsonl"]:
        path = source / name
        records = [json.loads(line) for line in path.read_text().splitlines()]
        path.write_text("".join(json.dumps(r) + "\n" for r in records if r["id"] != missing))
    (source / "lineage.json").write_text(json.dumps({"b": "fixture", "c": "fixture"}))
    manifest = json.loads((source / "manifest.json").read_text())
    manifest.update(
        complete=False,
        preview=True,
        ready_for_prompt_export=False,
        missing_sources=[],
        missing_ids=[missing],
    )
    manifest["artifacts_sha256"] = {
        name: _sha(source / name) for name in manifest["artifacts_sha256"]
    }
    (source / "manifest.json").write_text(json.dumps(manifest))
    review = output.parent / "review.json"
    review.write_text(
        json.dumps(
            {
                "version": "reviewed-training-deficit-v1",
                "source_manifest_sha256": _sha(source / "manifest.json"),
                "original_split_sha256": _sha(prepared / "split.json"),
                "excluded_train": {missing: "Three rejected candidates; no replacement"},
            }
        )
    )
    return bundle, review


def reviewed_export(fixture, **kwargs):
    from bench.composition.main_consolidation import _sha

    bundle, review = fixture
    return module.export(
        *bundle,
        planner=planner,
        retriever=retriever,
        identity=lambda: ENV,
        deficit_review=review,
        deficit_review_sha256=kwargs.get("digest", _sha(review)),
    )


def test_reviewed_deficit_preserves_validation_and_original_split(deficit_bundle):
    import json

    bundle, review = deficit_bundle
    report = reviewed_export(deficit_bundle)
    split = json.loads((bundle[2] / "split.json").read_text())
    assert split["train"] == ["b"] and split["validation"] == ["c"]
    assert (bundle[2] / "original-split.json").read_bytes() == (
        bundle[0] / "split.json"
    ).read_bytes()
    assert (bundle[2] / "deficit-review.json").read_bytes() == review.read_bytes()
    assert report["rendering_complete"] is True
    assert report["collection_complete"] is False
    assert report["complete"] is False
    assert report["excluded_train_ids"] == ["a"]
    assert report["ready_for_training"] is False


def test_review_hash_mismatch_rejected(deficit_bundle):
    with pytest.raises(ValueError, match="review.*hash"):
        reviewed_export(deficit_bundle, digest="0" * 64)


@pytest.mark.parametrize("field", ["source_manifest_sha256", "original_split_sha256"])
def test_review_wrong_binding_rejected(deficit_bundle, field):
    import json

    bundle, review = deficit_bundle
    data = json.loads(review.read_text())
    data[field] = "0" * 64
    review.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="review"):
        reviewed_export(deficit_bundle)


def test_review_cannot_exclude_validation(deficit_bundle):
    import json

    bundle, review = deficit_bundle
    data = json.loads(review.read_text())
    data["excluded_train"] = {"c": "Not allowed"}
    review.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="review"):
        reviewed_export(deficit_bundle)


def test_review_does_not_allow_unsettled_source(deficit_bundle):
    import json

    from bench.composition.main_consolidation import _sha

    bundle, review = deficit_bundle
    path = bundle[1] / "manifest.json"
    value = json.loads(path.read_text())
    value["missing_sources"] = ["remainder"]
    path.write_text(json.dumps(value))
    data = json.loads(review.read_text())
    data["source_manifest_sha256"] = _sha(path)
    review.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="settled"):
        reviewed_export(deficit_bundle)


def test_failed_final_check_prevents_publication(bundle):
    def failed():
        raise ValueError("index changed")

    with pytest.raises(ValueError, match="index changed"):
        module.export(
            *bundle,
            planner=planner,
            retriever=retriever,
            identity=lambda: ENV,
            before_publish=failed,
        )
    assert not bundle[2].exists()
