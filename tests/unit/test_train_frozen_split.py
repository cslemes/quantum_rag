import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "train_qlora", Path(__file__).resolve().parents[2] / "scripts/train_qlora.py"
)
trainer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trainer)


def select(tmp_path, rows=None, payload=None, digest=None):
    path = tmp_path / "split.json"
    path.write_text(
        json.dumps(payload or {"train": ["main_b", "main_a"], "validation": ["main_c"]})
    )
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    return trainer.select_split(
        rows or [{"id": i, "family": "S01"} for i in ["main_a", "main_b", "main_c"]],
        path,
        digest or sha,
        0.05,
        1,
    )


def test_frozen_membership_and_order(tmp_path):
    train, val, meta = select(tmp_path)
    assert [r["id"] for r in train] == ["main_b", "main_a"]
    assert [r["id"] for r in val] == ["main_c"]
    assert meta["mode"] == "frozen"
    assert len(meta["source_sha256"]) == 64


@pytest.mark.parametrize(
    "payload",
    [
        {"train": ["main_a"], "validation": ["main_c"]},
        {"train": ["main_a", "main_b", "extra"], "validation": ["main_c"]},
        {"train": ["main_a", "main_a", "main_b"], "validation": ["main_c"]},
        {"train": ["main_a", "main_b"], "validation": ["main_a", "main_c"]},
        {"train": ["main_a", "main_b", "main_c"], "validation": []},
        {"train": "main_a", "validation": ["main_c"]},
    ],
)
def test_invalid_partition_refused(tmp_path, payload):
    with pytest.raises(ValueError):
        select(tmp_path, payload=payload)


def test_hash_mismatch_refused(tmp_path):
    with pytest.raises(ValueError, match="hash"):
        select(tmp_path, digest="0" * 64)


def test_duplicate_input_refused(tmp_path):
    with pytest.raises(ValueError, match="duplicate"):
        select(tmp_path, rows=[{"id": i} for i in ["main_a", "main_b", "main_c", "main_c"]])


def test_composition_requires_frozen_split():
    with pytest.raises(ValueError, match="frozen"):
        trainer.select_split([{"id": "main_a", "family": "S01"}], None, None, 0.05, 1)


def test_hash_and_path_required_together(tmp_path):
    for path, digest in [(tmp_path / "split.json", None), (None, "0" * 64)]:
        with pytest.raises(ValueError):
            trainer.select_split([], path, digest, 0.05, 1)


def test_historical_split_preserved():
    rows = [{"id": str(i), "family": "old"} for i in range(20)]
    train, val, meta = trainer.select_split(rows, None, None, 0.05, 1)
    assert (train, val) == trainer.split(rows, 0.05, 1)
    assert meta["mode"] == "resampled"


def test_frozen_length_drop_refused():
    with pytest.raises(ValueError, match="frozen"):
        trainer.validate_encoded_counts(2280, 120, 2279, 120, True, 0.02)


@pytest.mark.parametrize("counts", [(0, 10), (10, 0)])
def test_empty_encoded_partition_refused(counts):
    with pytest.raises(ValueError, match="empty"):
        trainer.validate_encoded_counts(10, 10, *counts, False, 1.0)
