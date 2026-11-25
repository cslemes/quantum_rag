# Reviewed deficit export and runtime preparation
Use superpowers:executing-plans and TDD. Implements approved dataset design: missing accepted responses become documented deficits, never replacements.
Decision: derive2279/120 from original frozen2280/120, excluding ONLY reviewed training ID main_85ef60d05d3fe844. Keep original bytes and hashes in exported artifacts. No additional paid teacher calls. Original collection completeness remains false; rendering completeness separate.
- [x] Add failing tests for explicit hash-bound review, changed review/source/split, validation exclusion refusal, new unreviewed deficits, preserved original split and collection incomplete metadata.
- [x] Extend main_export.py with optional review path/hash pair; verify exact missing IDs and reasons, only train exclusions; effective split consumable by unchanged frozen trainer. Recheck inputs/review after rendering.
- [x] Generate sealed operational review for real settled2399; verify without fake production prompts. Run tests/Ruff and independent review.
- [x] Prepare separate Python3.11 runtime image extending app with exact already-used torch/transformers/accelerate pins while retaining app dependency versions. Verify imports before local prompt runtime work. No benchmark inference.

Ruling: combined Python environment impossible under installed constraints: fastembed0.3.6 requires huggingface-hub<1, Transformers5.21 requires>=1.31. Preserve versions using two processes and hash-bound planner response artifacts. Costs: an additional serialization boundary; tests must bind system/prompt/seed/tokenlimit/runtime identity. No API spend, same real planner node parses base outputs later.
Runtime implementation: new bench/composition/planner_batch.py with pure workload/response integrity logic and lazy client import. App prepares public statements+exactPLANNER_SYSTEM_PROMPT; train-derived image adds only tenacity8.5.0, runs existingTransformersClient. Persist per-row atomic receipts and immutable run identity; resume only matching request/runtime. GPU smoke one request before full batch.

## Verification
Six RED tests observed missing review arguments; GREEN44tests, then48including planner batch. Ruff passed after formatting/import fixes. Actual2399inputs validated, effective2279/120; export-reviewSHAde72529dadd95a6905ec3fac136563d16ad1e60b2df4248a78b641021a9662ce.
Fresh reviews review_deficit_export and planner_batch_review: noCritical/Important.
Final: minor (deferred): validation-exclusion test also fails missing-ID equality, so guard lacks isolated regression; additional unreviewed missing training ID not explicitly tested.
Final: minor (deferred): resume checks filename/requesthash but not receipt embeddedID; audit/replay consumer must checkID (diagnostic audit does).
GPU one-case smoke completedbf16/greedy with pinnedbaseweights; originalplanner rejected it incorrectly. Diagnostic24 publictrainingrequests completed:14rejected_input,10running. This is preprocessing, not studentadaptertraining or benchmarkinference.
Qdrant existingservice started, index1020points pinned/snapshot saved; embedder initialized offline. Prompt export must wait for planner adequacy decision. Guidance candidate27cases is diagnostic only, not adopted.

## Full planner pass
Guidance27 diagnostic complete:14/24 validrejected,10running,3/3invalidrejected; not adopted. Approveddesignline76 keeps baseplanner and reports failuredenominator. Original2399pass started quantum-composition-planner-main-v1,networknone; no training. Final prompts may have further deficits; do not drop them silently or claim2279/120finaltrainingcounts.
