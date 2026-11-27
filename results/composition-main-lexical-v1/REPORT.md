# Main lexical calibration v1

Fit uses only the 30 development public statements and the existing authored fixture (30 positives, 30 near-negatives). No final text, hidden reference, teacher calls, or network was used for metric/threshold selection.

Candidate set fixed before final screening: token Jaccard and character 3/4/5-gram Jaccard, all with existing NFKC/casefold/whitespace normalization. Each threshold is the minimum positive score, maximizing threshold at 100% fixture recall. Select minimum false-positive rate; ties retain the first metric (baseline).

| Metric | Threshold | Recall | FPR |
|---|---:|---:|---:|
| normalized_token_jaccard_v1 | 0.175257731959 | 1.0 | 1.000000 |
| normalized_char_3gram_jaccard_v1 | 0.264822134387 | 1.0 | 0.900000 |
| normalized_char_4gram_jaccard_v1 | 0.163200000000 | 1.0 | 0.933333 |
| normalized_char_5gram_jaccard_v1 | 0.126488095238 | 1.0 | 0.966667 |

Selected: normalized_char_3gram_jaccard_v1.

Character trigrams reduce near-negative flags from 30/30 to 27/30 while retaining 30/30 positives. This is a small calibration-only improvement; FPR remains 90%, so review workload stays high. The fixture is small and templated, with no independent validation. No additional candidate search was conducted against final text.

Calibration-set recall only: 30 authored positives and 30 near-negatives, not independent held-out evidence. This lexical screen orders contract review; neither a flag nor absence of flags grants semantic clearance or automatic rejection.

The versioned policy records all pair scores and hashes of development statements, fixture bytes, implementation bytes and policy contents. Screening accepts the frozen policy explicitly, validates its hashes, and never recalibrates. Policy fitting is complete before any final screening. No final screening is included in this calibration artifact.

Validation: four newly authored tests failed before implementation and passed afterward, covering selection/recall, final-text independence, immutable screening, development-source mismatch and policy-threshold tampering.
