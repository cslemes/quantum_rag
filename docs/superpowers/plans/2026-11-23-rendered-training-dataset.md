# Training dataset from explicitly reported rendering attrition
Use executing-plans and TDD. Approved export policy skips failed planner/retriever rows; original failure denominator remains2400teacher/2399planner. No resampling or replacement. Current reach970train/50validation before retrieval; do not claim full2280/120.
Design: stdlib training_dataset.py validates hash-bound completed prompt export, exact rows+deficit coverage of original membership; copies dataset and explicit effective split while preserving population split and teacher exclusions. Require nonempty bothpartitions, report conditional validation distribution. ready_for_training remainsfalse until length/GPUpreflight. Lengths command uses same tokenizer/encode as trainer, measures complete prompts+completion, enforces runtime16384 context plus2048 generation budget; no length drops.
- [x] RED tests: hashes, exact membership, deficits, no split crossover and missing rows.
- [x] Implement prepare/lengthsCLI with final source checks and new output paths.
- [x] Tests/Ruff/review; execute actual preparation after prompt export, then tokenizer preflight.
Ruling: effective internal validation uses only reachable frozenvalidation IDs (expected50/120). This is conditional loss, not overall pipeline success or generalization. All excluded IDs/reasons remain traceable; final benchmark denominator unchanged.

Verification: replay/final-publication-check RED observed; training-dataset missing-module RED observed;57integrationtests and46subsequentfocused tests passed; relevant Ruff passed after formatting. Fresh reviews noCritical/Important. Actual export1020=970train/50val,zero retrieval deficits; all1379deficits fromplanner. Tokenpreflight1020,zero drops,max11510,maxprompt11365,recommended11776; GPU smoke running.
Final: minor (deferred): targeted changed-vector/same-count index regression and exact16384token-boundary regression absent; runtime fullindex check and actualtoken preflight verified.
