# Main collection preparation implementation plan
> Execute inline with executing-plans; independent schema and lexical investigations are delegated under dispatching-parallel-agents.
Goal: close scientific preparation gates, freeze 2280/120 request split and 96-request calibration batch, integrate schema evaluator and cumulative budget without teacher calls.
Spec: docs/superpowers/specs/2026-11-19-main-dataset-design.md.
Constraints: existing 200 immutable; 2400 audited requests; 24 contracts; seed 1; global USD10 including pilot; three transports per request; unknown outcome never retried; no training/final-model inference.
## Tasks
1. Independent complete-schema review (agent main_schema_gate); lexical dev-only recalibration (agent main_lexical_gate). Explicitly record limitations; no false clearance by textual scores.
2. main_collection.py: generic main-schema completion evaluator using independent actions, and durable global budget allocations around existing collect_pilot. No edits to pinned historical collector. Shared exclusive lock; immutable baseline; disjoint request IDs between batches; unknown outcomes retain allocation. Closed batches settle actual conservative cost. Each allocation bounds all sends in that batch. Tests: wrong schema/action rejected; overlap refused; exhausted shared cap; restart; unknown outcomes; locking.
3. main_preparation.py: validate all existing audit source/artifact hashes, pilot integrity, review evidence; deterministic stratified 95/5 split per contract, seeded origin tie-breaking; select four new requests/contract covering widths and parameter extremes for calibration. Write sealed bundle and pin new source hashes. Tests: exact counts, order independence, tamper rejection, no reused pilot in new batches.
4. scripts/composition_main.py: prepare/check offline and explicit paid mode; verify bundle, live price and teacher profile BEFORE any paid client. Single canonical budget directory per experiment. No paid mode executed in this task.
5. Run targeted tests and offline preparation, fresh final review, fix Important findings; report artifacts, gates and no additional spend.
Ruling: main request split is frozen before collection; exported training dataset must report missing accepted IDs and never fill losses with easier requests.
Ruling: lexical evidence is advisory. If development near-negatives cannot be separated, record this and rely on full schema and exact instance audits, never call lexical a semantic pass.
Ruling: preserve mathematical audit source hashes by adding new modules rather than editing its pinned historical dependencies.
