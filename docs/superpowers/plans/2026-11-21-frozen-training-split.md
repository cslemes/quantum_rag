# Frozen training split implementation plan

Use superpowers:executing-plans inline.
Goal: train_qlora consumes the already frozen composition split without resampling.
Spec: 2026-11-19-main-ready-progress.md; main-ready-v1/split.json.
Architecture: optional hash-bound split in the existing trainer; historical default unchanged. Composition main IDs require the frozen mode. No pinned collection source changes.
Constraints: 2280/120 full production IDs; seed1; no missing/extra/duplicate IDs, no overlap, no silent length exclusion. No GPU run before real attempt1 export and length preflight. New base adapter, never continue ft-v2.

- [x] Add tests for exact order/membership, missing/extra IDs, duplicates, overlap, empty partition, hash mismatch, composition fallback refusal, and length exclusion.
- [x] Observe RED, implement pure helpers and integrate CLI before CUDA imports; record split hash and actual membership in output metadata.
- [x] Run focused tests plus consolidation regression; independent final review.

Ruling: require explicit expected SHA256 with frozen split to bind the file to the sealed preparation. Historical datasets keep their original resampling behavior.

## Verification
15 RED tests observed missing helpers; 27/27 trainer+consolidation tests GREEN twice. Test file Ruff passed. Trainer full Ruff reports historical long-line violations; no blanket reformat performed. git diff --check passed. Independent frozen_split_review: no Critical/Important findings; verified real sealed2280/120 split/hash.
Final: minor (deferred): smoke records full source split IDs and smoke=true, not actual selected64/8 IDs. Full frozen membership is exact.
No GPU training or final benchmark inference. Collector/finalizer remain active.
