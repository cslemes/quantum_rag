import json

import pytest

from bench.composition import main_prompt_runtime as runtime
from bench.composition.planner_batch import digest, sha


def write(path, data):
    path.write_text(json.dumps(data))


@pytest.fixture
def artifacts(tmp_path):
    work, out = tmp_path / "work", tmp_path / "out"
    work.mkdir()
    out.mkdir()
    request = {
        "id": "main_a",
        "system": "system",
        "prompt": "statement",
        "seed": 1,
        "max_tokens": 2048,
    }
    (work / "requests.jsonl").write_text(json.dumps(request) + "\n")
    write(work / "manifest.json", {"count": 1, "requests_sha256": sha(work / "requests.jsonl")})
    identity = {
        "runtime": {"model": "base", "dtype": "bf16", "decoding": "greedy"},
        "workload_sha256": sha(work / "manifest.json"),
    }
    write(out / "identity.json", identity)
    write(
        out / "summary.json",
        {"complete": True, "completed": 1, "total": 1, "identity_sha256": digest(identity)},
    )
    response = {
        "text": "{}",
        "input_tokens": 5,
        "output_tokens": 2,
        "cost_usd": 0,
        "latency_s": 1,
        "model_id": "base",
        "provenance": identity["runtime"],
    }
    write(
        out / "main_a.json",
        {
            "id": "main_a",
            "request_sha256": digest(request),
            "identity_sha256": digest(identity),
            "response": response,
            "response_sha256": digest(response),
        },
    )
    return work, out, request


def test_exact_replay_and_no_fallback(artifacts):
    work, out, request = artifacts
    client = runtime.PlannerReplay(work, out)
    args = {k: v for k, v in request.items() if k != "id"}
    assert client.generate(**args).text == "{}"
    with pytest.raises(ValueError, match="request"):
        client.generate(**{**args, "prompt": "different"})


@pytest.mark.parametrize(
    "field,value",
    [
        ("id", "wrong"),
        ("request_sha256", "wrong"),
        ("identity_sha256", "wrong"),
        ("response_sha256", "wrong"),
    ],
)
def test_tampered_receipt_refused(artifacts, field, value):
    work, out, request = artifacts
    path = out / "main_a.json"
    receipt = json.loads(path.read_text())
    receipt[field] = value
    write(path, receipt)
    with pytest.raises(ValueError, match="receipt"):
        runtime.PlannerReplay(work, out)


def test_incomplete_batch_refused(artifacts):
    work, out, request = artifacts
    (out / "run.lock").touch()
    with pytest.raises(ValueError, match="complete"):
        runtime.PlannerReplay(work, out)


def test_changed_workload_refused(artifacts):
    work, out, request = artifacts
    (work / "requests.jsonl").write_text("{}\n")
    with pytest.raises(ValueError, match="hash"):
        runtime.PlannerReplay(work, out)


def test_snapshot_replay_survives_file_mutation_without_changing_response(artifacts):
    work, out, request = artifacts
    client = runtime.PlannerReplay(work, out)
    (out / "main_a.json").write_text("{}")
    assert client.generate(**{k: v for k, v in request.items() if k != "id"}).text == "{}"
