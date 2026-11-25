import json

import pytest

from bench.composition import training_dataset as td


def write(path, value):
    path.write_text(json.dumps(value))


@pytest.fixture
def prompts(tmp_path):
    source = tmp_path / "prompts"
    source.mkdir()

    def row(i):
        return {
            "id": i,
            "family": "f",
            "messages": [
                {"role": "system", "content": "system"},
                {"role": "user", "content": "task"},
            ],
            "completion": "```python\nqc=1\n```",
        }

    train, val = [row("a")], [row("c")]
    for name, rows in [("all", train + val), ("train", train), ("validation", val)]:
        (source / (name + ".jsonl")).write_text("".join(json.dumps(r) + "\n" for r in rows))
    write(source / "split.json", {"train": ["a", "b"], "validation": ["c", "d"]})
    manifest = {
        "train_count": 1,
        "validation_count": 1,
        "deficits": {"b": "planner:rejected_input", "d": "planner:aborted"},
        "environment": {"planner": {"model": "base"}, "retriever": {"index": "pinned"}},
        "excluded_train_ids": [],
        "artifacts_sha256": {p.name: td.sha(p) for p in source.iterdir()},
    }
    write(source / "manifest.json", manifest)
    return source, tmp_path / "training"


def prepare(prompts):
    source, out = prompts
    return td.prepare(source, out, td.sha(source / "manifest.json"))


def test_effective_split_keeps_original_membership_and_deficits(prompts):
    report = prepare(prompts)
    split = json.loads((prompts[1] / "split.json").read_text())
    assert split["train"] == ["a"] and split["validation"] == ["c"]
    assert report["original_counts"] == {"train": 2, "validation": 2}
    assert report["effective_counts"] == {"train": 1, "validation": 1}
    assert report["ready_for_training"] is False
    assert (prompts[1] / "population-split.json").read_bytes() == (
        prompts[0] / "split.json"
    ).read_bytes()


def test_tampering_refused(prompts):
    (prompts[0] / "all.jsonl").write_text("{}\n")
    with pytest.raises(ValueError, match="hash"):
        prepare(prompts)


def test_unreported_deficit_refused(prompts):
    path = prompts[0] / "manifest.json"
    value = json.loads(path.read_text())
    del value["deficits"]["d"]
    write(path, value)
    with pytest.raises(ValueError, match="coverage"):
        prepare(prompts)


def test_partition_crossover_refused(prompts):
    path = prompts[0] / "split.json"
    write(path, {"train": ["c", "b"], "validation": ["a", "d"]})
    manifest = prompts[0] / "manifest.json"
    value = json.loads(manifest.read_text())
    value["artifacts_sha256"]["split.json"] = td.sha(path)
    write(manifest, value)
    with pytest.raises(ValueError, match="partition"):
        prepare(prompts)


def test_expected_manifest_hash_required(prompts):
    with pytest.raises(ValueError, match="hash"):
        td.prepare(*prompts, "0" * 64)
