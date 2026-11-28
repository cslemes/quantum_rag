"""The example picker offers one held-out statement per contract of the composition benchmark."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

import qcagent.ui.app as ui

ROOT = Path(__file__).resolve().parents[2]


def test_examples_cover_the_24_contracts_with_validation_statements():
    doc = TestClient(ui.app).get("/api/examples").json()
    examples = doc["examples"]
    assert len(examples) == 24
    assert len({e["contract_id"] for e in examples}) == 24
    assert {e["contract_id"][0] for e in examples} == set("URAS")

    split = json.loads((ROOT / "runs/composition-ft-v4/e2e/prompts-tuned/split.json").read_text("utf-8"))
    validation = set(split["validation"])
    requests = {
        r["id"]: r
        for r in map(json.loads, (ROOT / "bench/composition/main-ready-v1/requests.jsonl").read_text("utf-8").splitlines())
    }
    by_schema = {}
    for r in requests.values():
        if r["id"] in validation:
            by_schema.setdefault(r["schema_id"], []).append(r)
    for e in examples:
        # the statement fixes the width the contract declares, and belongs to a validation instance
        assert f"exatamente {e['n_qubits']} qubits" in e["statement"]
        assert any(r["n_qubits"] == e["n_qubits"] for r in by_schema[e["schema_id"]])


def test_index_page_has_the_example_picker():
    html = TestClient(ui.app).get("/").text
    assert 'id="example"' in html and "/api/examples" in html
