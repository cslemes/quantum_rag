"""Negative control for the lexical gate: it has to reject a KNOWN duplicate before
"0 of 80 rejected" (pilot-v1, highest score 0.029 against reject_at 0.283) is evidence.

The pilot's zero is what a gate that works and a gate that is broken would both
report when the statements really are far apart. The oracle filter's 40/40 had the
same shape until its negative control fired. This feeds the gate what it must refuse:
every one of the 120 test statements verbatim, and every one with a single word
removed, and checks verdict and score for each, not for a sample."""

from __future__ import annotations

import pytest

from qcagent.distill.gate import StatementRegistry


@pytest.fixture(scope="module")
def registry(tmp_path_factory: pytest.TempPathFactory) -> StatementRegistry:
    return StatementRegistry(tmp_path_factory.mktemp("gate") / "registry.jsonl")


def _drop_middle_word(text: str) -> str:
    words = text.split()
    del words[len(words) // 2]
    return " ".join(words)


def test_every_test_statement_verbatim_is_rejected_with_score_one(registry) -> None:
    misses = []
    for task_id, task in sorted(registry.tasks.items()):
        judged = registry._judge(task["prompt"], "unseen_family")
        top = judged["nearest"][0]
        if judged["verdict"] != "reject" or top["score"] != 1.0:
            misses.append((task_id, judged["verdict"], top))
    assert not misses, misses


def test_every_test_statement_with_one_word_removed_is_rejected_and_scores_are_reported(
    registry, capsys
) -> None:
    rows = []
    for task_id, task in sorted(registry.tasks.items()):
        judged = registry._judge(_drop_middle_word(task["prompt"]), "unseen_family")
        top = judged["nearest"][0]
        rows.append((top["score"], task_id, judged["verdict"], top["task_id"]))
    rows.sort()
    with capsys.disabled():
        print(
            f"\nlight edit, 120 statements: min score {rows[0][0]} ({rows[0][1]}), "
            f"max {rows[-1][0]}, reject_at {registry.calibration.reject_at:.4f}"
        )
    not_rejected = [r for r in rows if r[2] != "reject"]
    assert not not_rejected, not_rejected
