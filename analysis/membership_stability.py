"""Membership stability of the primary outcome, measured BEFORE any training.

    uv run python -m analysis.membership_stability     # writes bench/membership_stability.json

The binned dose-response asks WHICH tasks move, so it needs the per-task membership of the
outcome to be reproducible when nothing but the build or the penalty changes. Success is not
(7B-rp's four share nothing with E's five). This measures compila@1 and the four-level ordinal
(distill-pilot-families.md, "Primary outcome: four ordinal levels") on two pairs:

  E  vs 7B-rp : same model, same build (Ollama 0.40.8), the repeat penalty the only difference
  C  vs E     : same configuration, different build (0.35.1 vs 0.40.8)

Ordinal levels (levels 0 and 1 of the five-level scale merged, per the registration):
  0 did not execute; 1 executed, did not transpile; 2 transpiled, failed semantic; 3 passed.
Derivation from error_history entries with iteration == 1, as registered in
distill-family-selection-v2.md. A run with no attempt (rejected_input) has no level.
"""

from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = {
    "C": "1bf505bf84beb040",
    "E": "7fd09e27763b34ee",
    "7B-rp": "03c22cdf06da02e1",
}
PAIRS = (("E", "7B-rp"), ("C", "E"))

LEVEL0 = {"DeprecatedAPI", "GenerationTruncated", "SyntaxError", "MissingImport", "UnknownSymbol",
          "HallucinatedSymbol", "QubitIndexError"}
LEVEL1 = {"TranspilationFailure", "CircuitSerializationFailure"}


def level(rec: dict) -> int | None:
    if rec["status"] in ("rejected_input", "aborted") and not rec["error_history"]:
        return None
    first = [e for e in rec["error_history"] if e.get("iteration") == 1]
    if not first:
        return 3
    e = first[0]
    if e["stage"] in ("semantic", "resource") or e["error_type"] == "ParameterBindingError":
        return 2
    if e["error_type"] in LEVEL1:
        return 1
    if e["error_type"] in LEVEL0:
        return 0
    raise ValueError(f"unmapped attempt-1 error {e['error_type']!r} ({rec['task_id']})")


def compiled_at_1(rec: dict) -> bool:
    return not any(e.get("iteration") == 1 and e.get("stage") == "static" for e in rec["error_history"])


def load(run_id: str) -> dict[str, dict]:
    path = ROOT / "results" / run_id / "runs.jsonl"
    return {r["task_id"]: r for r in map(json.loads, path.open())}


def jaccard(a: set, b: set) -> float | None:
    return len(a & b) / len(a | b) if a | b else None


def spearman(x: list[int], y: list[int]) -> float | None:
    def ranks(v):
        order = sorted(range(len(v)), key=v.__getitem__)
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sx = sum((a - mx) ** 2 for a in rx) ** 0.5
    sy = sum((b - my) ** 2 for b in ry) ** 0.5
    return sxy / (sx * sy) if sx and sy else None


def compare(a: dict, b: dict) -> dict:
    tasks = sorted(set(a) & set(b))
    la = {t: level(a[t]) for t in tasks}
    lb = {t: level(b[t]) for t in tasks}
    both = [t for t in tasks if la[t] is not None and lb[t] is not None]
    out: dict = {"tasks": len(tasks), "with_level_in_both": len(both)}
    # compila@1 exactly as analysis/metrics.py: no stage == "static" error at iteration 1 (so a
    # ParameterBindingError, filed under static, is NOT compiled here though the ordinal puts it at 2)
    ca = {t for t in both if compiled_at_1(a[t])}
    cb = {t for t in both if compiled_at_1(b[t])}
    out["compila@1"] = {
        "n_a": len(ca), "n_b": len(cb), "intersection": len(ca & cb), "union": len(ca | cb),
        "jaccard": jaccard(ca, cb), "only_a": sorted(ca - cb), "only_b": sorted(cb - ca),
        "both": sorted(ca & cb),
    }
    ordinal: dict = {
        "exact_agreement": sum(la[t] == lb[t] for t in both) / len(both),
        "spearman": spearman([la[t] for t in both], [lb[t] for t in both]),
        "mean_abs_diff": sum(abs(la[t] - lb[t]) for t in both) / len(both),
        "dist_a": {k: sum(la[t] == k for t in both) for k in range(4)},
        "dist_b": {k: sum(lb[t] == k for t in both) for k in range(4)},
        "confusion": {f"{i}->{j}": sum(la[t] == i and lb[t] == j for t in both)
                      for i in range(4) for j in range(4)},
    }
    for k in (1, 2, 3):
        sa = {t for t in both if la[t] >= k}
        sb = {t for t in both if lb[t] >= k}
        ordinal[f"reaches>={k}"] = {"n_a": len(sa), "n_b": len(sb), "jaccard": jaccard(sa, sb),
                                    "only_a": sorted(sa - sb), "only_b": sorted(sb - sa), "both": sorted(sa & sb)}
    out["ordinal"] = ordinal
    return out


def main() -> None:
    runs = {k: load(v) for k, v in RUNS.items()}
    result = {"runs": RUNS, "pairs": {f"{x} vs {y}": compare(runs[x], runs[y]) for x, y in PAIRS}}
    out = ROOT / "bench" / "membership_stability.json"
    out.write_text(json.dumps(result, indent=1) + "\n")
    for name, r in result["pairs"].items():
        c, o = r["compila@1"], r["ordinal"]
        print(f"{name}: n={r['with_level_in_both']}  compila@1 {c['n_a']}/{c['n_b']} "
              f"inter {c['intersection']} union {c['union']} J={c['jaccard']:.3f}")
        print(f"   ordinal exact agreement {o['exact_agreement']:.3f}  spearman {o['spearman']:.3f}  "
              f"mean|d| {o['mean_abs_diff']:.3f}")
        for k in (1, 2, 3):
            s = o[f"reaches>={k}"]
            print(f"   reaches>={k}: {s['n_a']}/{s['n_b']} J={s['jaccard']:.3f}" if s["jaccard"] is not None
                  else f"   reaches>={k}: {s['n_a']}/{s['n_b']} J=n/a")


if __name__ == "__main__":
    main()
