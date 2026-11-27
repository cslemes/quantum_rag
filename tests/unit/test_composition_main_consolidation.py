import copy

import pytest

from bench.composition.main_consolidation import assemble


def fixture():
    requests = [
        dict(
            id="a",
            schema_id="one",
            family="one",
            skill_group="1",
            statement="Full task A",
            n_qubits=3,
            params={"x": 1},
            valid_inputs=[0],
            oracle_kind="statevector",
        ),
        dict(
            id="b",
            schema_id="two",
            family="two",
            skill_group="2",
            statement="Full task B",
            n_qubits=3,
            params={"x": 2},
            valid_inputs=list(range(8)),
            oracle_kind="unitary",
        ),
    ]
    rows = [
        dict(r, completion="code-" + r["id"], label="verified_against_oracle") for r in requests
    ]
    return requests, {"train": ["a"], "validation": ["b"]}, rows


def test_consolidation_preserves_frozen_split_and_reports_missing():
    requests, split, rows = fixture()
    partial = assemble(requests, split, {"pilot": rows[:1]})
    assert partial["missing_ids"] == ["b"]
    assert not partial["complete"] and not partial["ready_for_training"]
    assert partial["train"] == rows[:1] and partial["validation"] == []
    full = assemble(requests, split, {"pilot": rows[:1], "new": rows[1:]})
    assert full["complete"] and not full["ready_for_training"]
    assert full["validation"] == rows[1:]
    assert full["lineage"] == {"a": "pilot", "b": "new"}


@pytest.mark.parametrize("damage", ["unknown", "duplicate", "statement", "label", "empty_code"])
def test_untrusted_or_conflicting_accepted_records_are_refused(damage):
    requests, split, rows = fixture()
    rows = copy.deepcopy(rows)
    if damage == "unknown":
        rows[0]["id"] = "unknown"
    elif damage == "duplicate":
        rows.append(rows[0])
    elif damage == "statement":
        rows[0]["statement"] = "different problem"
    elif damage == "label":
        rows[0]["label"] = "unverified"
    else:
        rows[0]["completion"] = ""
    with pytest.raises(ValueError):
        assemble(requests, split, {"bad": rows})


@pytest.mark.parametrize(
    "split",
    [
        {"train": ["a", "b"], "validation": ["b"]},
        {"train": ["a"], "validation": []},
        {"train": ["a", "a"], "validation": ["b"]},
    ],
)
def test_split_must_cover_exactly_once(split):
    requests, _, rows = fixture()
    with pytest.raises(ValueError):
        assemble(requests, split, {"source": rows})


def make_closed_batch(folder):
    import hashlib
    import json

    from bench.composition.main_preparation import _digest

    requests, _, rows = fixture()
    requests, rows = requests[:1], rows[:1]
    rows[0].update(prompt=requests[0]["statement"], teacher_response="teacher text")
    folder.mkdir()
    content = json.dumps(rows[0]) + "\n"
    (folder / "accepted.jsonl").write_text(content)
    events = [
        dict(event="reserved", request_id="a:0", row_id="a", prompt=requests[0]["statement"]),
        dict(
            event="completed",
            request_id="a:0",
            response_text="teacher text",
            state="responded",
            accounting_halt=False,
            charged_usd=0.01,
        ),
        dict(event="validated", request_id="a:0", accepted=True, code="code-a"),
    ]
    (folder / "collection_journal.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
    (folder / "collection_config.json").write_text(
        json.dumps(dict(rows_hash=_digest(requests), manifest={"manifest_sha256": "parent"}))
    )
    (folder / "main_summary.json").write_text(
        json.dumps(
            dict(
                accepted=1,
                accepted_sha256=hashlib.sha256(
                    (folder / "accepted.jsonl").read_bytes()
                ).hexdigest(),
                preparation_sha256="parent",
                budget_accounted_usd=0.01,
            )
        )
    )
    budget = {"batches": {str(folder.resolve()): {"closed": True, "spent": "0.01"}}}
    return requests, rows, budget


def test_closed_batch_requires_matching_accepted_receipt(tmp_path):
    import hashlib
    import json

    from bench.composition.main_consolidation import load_batch

    folder = tmp_path / "batch"
    requests, rows, budget = make_closed_batch(folder)
    assert load_batch(folder, requests, "parent", budget) == rows
    rows[0]["completion"] = "tampered"
    content = json.dumps(rows[0]) + "\n"
    (folder / "accepted.jsonl").write_text(content)
    summary = json.loads((folder / "main_summary.json").read_text())
    summary["accepted_sha256"] = hashlib.sha256(
        (folder / "accepted.jsonl").read_bytes()
    ).hexdigest()
    (folder / "main_summary.json").write_text(json.dumps(summary))
    with pytest.raises(ValueError, match="receipt"):
        load_batch(folder, requests, "parent", budget)


def test_unsettled_batch_cannot_be_consolidated(tmp_path):
    from bench.composition.main_consolidation import load_batch

    folder = tmp_path / "batch"
    requests, _, budget = make_closed_batch(folder)
    budget["batches"][str(folder.resolve())]["closed"] = False
    with pytest.raises(ValueError, match="settled"):
        load_batch(folder, requests, "parent", budget)


def test_finalization_waits_only_for_an_active_collector(tmp_path):
    import json

    from bench.composition.main_consolidation import finalization_state

    root = tmp_path / "collection"
    (root / "global-budget").mkdir(parents=True)
    (root / "remainder").mkdir()
    entry = str((root / "remainder").resolve())
    budget_path = root / "global-budget/budget.json"
    budget_path.write_text(json.dumps({"batches": {entry: {"closed": False}}}))
    assert finalization_state(root) == "reconciliation_required"
    (root / "global-budget/budget.lock").touch()
    assert finalization_state(root) == "running"
    budget_path.write_text(json.dumps({"batches": {entry: {"closed": True}}}))
    assert finalization_state(root) == "running"
    (root / "global-budget/budget.lock").unlink()
    assert finalization_state(root) == "settled"
