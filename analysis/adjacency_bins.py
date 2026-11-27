"""Adjacency bins: how many of the seven approved training families each of the 120 test
tasks is adjacent to (distill-family-selection-v2.md, "Registered analytic structure").

    uv run python -m analysis.adjacency_bins            # writes bench/adjacency_bins.json

Adjacency comes from the skill histogram over STATEMENTS only (the fairness-approved source);
no reference circuit is opened. A task is adjacent to a family when the statement names one of
the family's skills: `strict` = its PRIMARY skills, `general` = primary + secondary. The bins
(0, 1, 2, 3+) and the strict definition as the primary analysis are fixed before training;
`general` is a registered sensitivity analysis, not an alternative to pick afterwards.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from qcagent.distill.selection import FAMILY_SKILLS_V2
from qcagent.distill.skills import histogram

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "bench" / "adjacency_bins.json"

#: the seven approved families, 350 accepted each (2,450), equal allocation.
#: independent_biased_bits is dropped (no primary skill, no task of its kind; pilot record only).
APPROVED = (
    "qubit_permutation",
    "stabilizer_graph_states",
    "pauli_hamiltonian_energy",
    "diagonal_phase_ising",
    "kickback_bv_dj",
    "qaoa_p1",
    "qft",
)
BINS = ("0", "1", "2", "3+")


def bin_of(count: int) -> str:
    return "3+" if count >= 3 else str(count)


def adjacency(kind: str) -> dict[str, list[str]]:
    """task -> approved families adjacent to it. kind: 'strict' | 'general'."""
    rows = {r["skill"]: set(r["tasks"]) for r in histogram()}
    tasks = set().union(*rows.values())
    out: dict[str, list[str]] = defaultdict(list)
    for fam in APPROVED:
        info = FAMILY_SKILLS_V2[fam]
        skills = info["primary"] + (info["secondary"] if kind == "general" else [])
        reached = set().union(*(rows.get(s, set()) for s in skills)) if skills else set()
        for t in reached:
            out[t].append(fam)
    return {t: sorted(out.get(t, [])) for t in sorted(tasks)}


def bins(kind: str) -> dict:
    adj = adjacency(kind)
    by_bin: dict[str, list[str]] = {b: [] for b in BINS}
    for task, fams in adj.items():
        by_bin[bin_of(len(fams))].append(task)
    return {
        "kind": kind,
        "tasks": len(adj),
        "union": sum(1 for f in adj.values() if f),
        "bin_sizes": {b: len(v) for b, v in by_bin.items()},
        "bins": by_bin,
        "adjacent_families": adj,
    }


def main() -> None:
    result = {"approved_families": list(APPROVED), "strict": bins("strict"), "general": bins("general")}
    OUT.write_text(json.dumps(result, indent=1) + "\n")
    for kind in ("strict", "general"):
        r = result[kind]
        print(kind, "union", r["union"], "of", r["tasks"], r["bin_sizes"])


if __name__ == "__main__":
    main()
