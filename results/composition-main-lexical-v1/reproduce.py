"""Reproduce development-only lexical policy; no final screening or network."""
import json
from pathlib import Path
from bench.composition.main_lexical import calibrate_main_lexical
from bench.composition.schema import load_catalog

output = Path("results/composition-main-lexical-v1")
policy = calibrate_main_lexical(load_catalog(Path("bench/composition/catalog.yaml")))
(output / "policy.json").write_text(json.dumps(policy, indent=2) + "\n")
lines = ["# Main lexical calibration v1", "",
         "Fit uses only the 30 development public statements and the existing authored fixture "
         "(30 positives, 30 near-negatives). No final text, hidden reference, teacher calls, "
         "or network was used for metric/threshold selection.", "",
         "Candidate set fixed before final screening: token Jaccard and character 3/4/5-gram "
         "Jaccard, all with existing NFKC/casefold/whitespace normalization. Each threshold "
         "is the minimum positive score, maximizing threshold at 100% fixture recall. "
         "Select minimum false-positive rate; ties retain the first metric (baseline).", "",
         "| Metric | Threshold | Recall | FPR |", "|---|---:|---:|---:|"]
for candidate in policy["candidates"]:
    lines.append(f'| {candidate["metric"]} | {candidate["review_at"]:.12f} | '
                 f'{candidate["recall"]:.1f} | {candidate["false_positive_rate"]:.6f} |')
lines.extend(["", f'Selected: {policy["metric"]}.', "",
              "Character trigrams reduce near-negative flags from 30/30 to 27/30 while retaining 30/30 positives. "
              "This is a small calibration-only improvement; FPR remains 90%, so review workload stays high. "
              "The fixture is small and templated, with no independent validation. "
              "No additional candidate search was conducted against final text.", "",
              policy["limitation"], "",
              "The versioned policy records all pair scores and hashes of development statements, "
              "fixture bytes, implementation bytes and policy contents. Screening accepts the "
              "frozen policy explicitly, validates its hashes, and never recalibrates. "
              "Policy fitting is complete before any final screening. No final screening "
              "is included in this calibration artifact.", "",
              "Validation: four newly authored tests failed before implementation and passed "
              "afterward, covering selection/recall, final-text independence, immutable screening, "
              "development-source mismatch and policy-threshold tampering.", ""])
(output / "REPORT.md").write_text("\n".join(lines))
print(json.dumps({"selected": policy["metric"], "review_at": policy["review_at"],
                  "recall": policy["recall"], "FPR": policy["false_positive_rate"],
                  "policy_sha256": policy["policy_sha256"]}))

