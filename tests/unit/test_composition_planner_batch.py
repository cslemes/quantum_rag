import json
from types import SimpleNamespace

import pytest

from bench.composition import planner_batch as batch


class Client:
    def response_identity(self):
        return {"model": "base", "dtype": "bf16", "decoding": "greedy"}

    def generate(self, **kwargs):
        assert kwargs == {"system": "system", "prompt": "statement", "seed": 1, "max_tokens": 2048}
        return SimpleNamespace(model_dump=lambda **kw: {"text": "result"})


def workload(tmp_path):
    folder = tmp_path / "workload"
    folder.mkdir()
    request = {"id": "a", "system": "system", "prompt": "statement", "seed": 1, "max_tokens": 2048}
    (folder / "requests.jsonl").write_text(json.dumps(request) + "\n")
    (folder / "manifest.json").write_text(
        json.dumps({"requests_sha256": batch.sha(folder / "requests.jsonl"), "count": 1})
    )
    return folder


def test_run_records_request_and_runtime_and_resumes(tmp_path):
    source = workload(tmp_path)
    output = tmp_path / "out"
    result = batch.run(source, output, Client())
    assert result["completed"] == 1
    receipt = json.loads((output / "a.json").read_text())
    assert receipt["response"]["text"] == "result"
    assert receipt["request_sha256"]

    class NoGenerate(Client):
        def generate(self, **kwargs):
            raise AssertionError("must resume")

    assert batch.run(source, output, NoGenerate())["completed"] == 1


def test_request_tampering_refused(tmp_path):
    source = workload(tmp_path)
    (source / "requests.jsonl").write_text("{}\n")
    with pytest.raises(ValueError, match="hash"):
        batch.run(source, tmp_path / "out", Client())


def test_changed_runtime_refuses_resume(tmp_path):
    source = workload(tmp_path)
    batch.run(source, tmp_path / "out", Client())

    class Changed(Client):
        def response_identity(self):
            return {"model": "other"}

    with pytest.raises(ValueError, match="identity"):
        batch.run(source, tmp_path / "out", Changed())


def test_tampered_receipt_refused(tmp_path):
    source = workload(tmp_path)
    output = tmp_path / "out"
    batch.run(source, output, Client())
    receipt = json.loads((output / "a.json").read_text())
    receipt["request_sha256"] = "bad"
    (output / "a.json").write_text(json.dumps(receipt))
    with pytest.raises(ValueError, match="receipt"):
        batch.run(source, output, Client())
