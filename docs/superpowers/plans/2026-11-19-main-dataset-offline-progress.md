# Progress — main dataset offline
Plan: docs/superpowers/plans/2026-11-19-main-dataset-offline.md

## Implemented and tested
- main_requests.py: 24 deterministic public contracts; canonical statements and content IDs, parameter legends specific to each contract.
- main_actions.py: independent NumPy actions with schema/domain/group validation before allocation, exact integer parameter validation and degenerate cases rejected.
- main_references.py: independent Qiskit constructions, including compute/action/uncompute references for ancilla contracts.
- main_audit.py: independent reference checks, benchmark/corpus overlap exclusion, explicit quotas/deficits, source hashes before inputs are consumed and end-of-run integrity check.
- 106 tests passed including existing pilot regressions and all new contracts at minimum/maximum widths. After exhaustive R01 option, 12 request/audit tests passed; Ruff passed.

## Review and fixes
Fresh independent review by main_offline_review identified five Important issues. Fixed in one pass: degenerate parameter acceptance; invalid-width allocation; contradictory R05 legend; statement/ID mismatch acceptance; unverified/truncated pilot and late source hashing.
Observed 11 new failing regressions before fixes; focused suite 48 passed afterward. Unknown schema and corrupted evidence remain fail-closed.
No Critical or deferred Minor findings reported.

## Rulings
- R05 predicate swap had at most 50 wire-relabel classes, insufficient for quota 100. Replaced before paid collection by scaled-register-add then XOR. Prior catalog version retained.
- A06 partial exchange rotation follows the design capacity correction; exact signs tested.
- Reversible reference circuits use a basis-gate interpreter for full-pool speed; checked against Qiskit Operator. No analytic oracle formulas feed reference matrices.
- Exact permutation injection search prunes only necessary zero/single-input constraints, then verifies all basis inputs. Compared against exhaustive small cases; reviewer found no issue.
- R01 finite raw space is exhaustively enumerated (3031 parameters), so a small random pool cannot be mistaken for an intrinsic capacity bound. Other schemas have a deterministic 300-candidate pool per contract; deficits there are pool deficits, not mathematical proofs of maximum capacity.

## Audit execution
- Earlier smoke: 224 independent references, 45136 comparisons, no failures, before final review fixes; historical evidence only.
- Interrupted run: results/composition-main-offline-v1; no final admission report. Its 9931-row pool contained 211 identical repeated IDs; preserved with INTERRUPTED.md.
- Current run: results/composition-main-offline-v2, container quantum-main-offline-v2, no network. 9931 raw candidates -> 9720 unique candidates plus 200 immutable pilot rows. Paid collection and training have not started.
- v2 audit.json completed: all 24 quotas reached, no failures or deficits. Complete-schema exclusion review, lexical recalibration, collector integration, aggregate budget and internal split remain subsequent gates.

## Generator regressions and corrected run
- Observed RED: regular 7200-row pool contained only 6938 distinct IDs; 12 rotation contracts shared the exact theta at the same index and width.
- Candidate generation now removes only byte-equivalent structured rows with identical IDs; conflicting content raises an error. Direct audit ingestion still rejects duplicate IDs.
- Generation report records raw count, unique count and repeats per contract. Exhaustive R01 space remains 3031.
- Scalar theta/phi now use the existing SHA256 seed/contract/index/width sampler with denominators 1000003/1000033. This removes the artificial shared angle schedule and increases parameter diversity. Pilot unchanged. Equivalence checks and tolerance unchanged.
- Validation after fixes: 110 passed in 117.72 s, including pilot regressions; Ruff passed after test formatting.
- v2 generation report: 211 repeats removed (R02 22, R03 28, R04 95, R05 22, R06 44).

## Final verified result
2400 admitted requests, including 200 unchanged pilot and 2200 new. 100/contract, 600/group. 4330 independent reference checks, 3910815 comparisons, 693.55 s. Source/artifact hashes and pilot metadata independently rechecked. Status needs_schema_review, not paid-ready. Report: docs/superpowers/reports/2026-11-19-main-offline-completo.md.
