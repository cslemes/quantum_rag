# Main response consolidation plan
Spec: docs/superpowers/specs/2026-11-19-main-dataset-design.md.
Goal: consolidate immutable verified response sources into the already frozen request split, without rerendering prompts or training during collection.
Implementation: NEW bench/composition/main_consolidation.py and tests/unit/test_composition_main_consolidation.py. Never edit sources pinned by the active collector.
1. TDD pure assemble(requests, split, sources): reject unknown/duplicate IDs, altered public metadata, missing labels/code, malformed/overlapping/incomplete split; preserve IDs, code and provenance; report exact deficits and schema counts.
2. Source loaders: verify sealed preparation and pilot accepted/lineage hashes; main batches require terminal closed budget entry, hashes and matching reservation/completion/accepted-verdict evidence. Active/unsealed sources may be reported missing only in explicit preview mode.
3. CLI writes a fresh directory with accepted raw records, train-candidates/validation-candidates and lineage/manifest hashes. Default refuses incomplete; --allow-incomplete emits preview with no training readiness.
4. Focused tests RED/GREEN, existing source regressions, lint and independent review. Run a preview on completed pilot/calibration while remainder runs. No fake planner/retriever outputs.
Ruling: these are raw verified solution candidates, not training-ready messages. Actual prompt export must use base planner/retriever and pinned environment, and trainer must honor frozen split instead of resampling it.
