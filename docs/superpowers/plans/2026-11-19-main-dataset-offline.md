# Main dataset offline implementation plan

> For agentic workers: use superpowers:executing-plans to implement task by task. User instructed continuation of the accepted design; execute inline in the approved worktree.

**Goal:** Implement deterministic candidate requests, independent reference/oracle checks, and honest exclusion/capacity reports for 24 contracts, without paid collection.
**Architecture:** New main_requests.py owns exact parameter schemas and statements; main_actions.py is NumPy-only analytic action; main_references.py constructs Qiskit independently; main_audit.py orchestrates immutable reports and existing exact comparison.
**Tech Stack:** Python, NumPy, Qiskit 1.2.4, pytest; existing Docker image.
**Spec:** docs/superpowers/specs/2026-11-19-main-dataset-design.md and sibling catalog JSON.

## Global constraints
3–8 qubits, 24 schema IDs; preserve original 200 verified rows; 600/group target; seed 1; no final-model inference or paid calls. State preparation valid_inputs=[0]; R/U full basis; A clean-last-ancilla subspace. atol=1e-8, rtol=0. Unknown schemas fail closed. Reference construction must not import analytic actions. Do not rewrite existing completed pilot artifacts.

## Review Focus
- Exact schema dispatch instead of the old group-only evaluator (test in task 2).
- Little-endian exchange orientation and controlled RZ versus phase (task 2/3).
- Original pilot A01 target q2 at every width (task 1/3).
- Finite reversible capacities and duplicate conjugate permutations (task 4).
- Missing/failed oracle checks never yield ready status (task 4).

## Task 1 — Deterministic rows and statements
Files: bench/composition/main_requests.py; tests/unit/test_composition_main_requests.py.
Interfaces: load_contracts()->list[dict]; make_request(contract_id:str,index:int,n_qubits:int|None=None)->dict; candidate_rows(per_contract:int=100)->list[dict].
Rows contain id, contract_id, schema_id, skill_group, family, n_qubits, params, oracle_kind, valid_inputs, statement.
Parameter vocabulary: theta_num/theta_den, phi_num/phi_den (same as pilot); S02/S04 weights+phase_nums+phase_den; S03 pair_weights+pair_phase_nums+phase_den; S04 a_num/a_den; S05/S06 theta_nums/theta_den and phi_nums/phi_den; R02 lower_rows+mask; R03 add+mask; R04 add+shift; R05 split+multiplier+mask; R06 multiplier+mask; A04/A05 threshold; A06 pattern+theta_num/theta_den.
- [ ] Write tests: same input same row/id; 24 contracts; valid dimensions/domains; A01 target q2 explicitly; no reinterpreted pilot params.
- [ ] Observe RED, implement deterministic generation and complete public mathematical statements, then GREEN.
- [ ] Record status; no paid execution.

## Task 2 — Analytic actions
Files: bench/composition/main_actions.py; tests/unit/test_composition_main_actions.py.
Interface: expected_main_action(row:dict)->np.ndarray of shape (2**n,len(valid_inputs)).
No Qiskit imports. Validate schema/group/domain consistency and parameter ranges before numeric computation.
- [ ] Test unknown schema rejected; all 24 actions are isometries; exact known permutation columns; relative phase negative controls; coherent A cleanup; mixed controls and exchange sign.
- [ ] Observe RED; implement S amplitudes, R scalar bit maps, U direct two-level linear operations, A predicate-selected blocks; GREEN.

## Task 3 — Independent references
Files: bench/composition/main_references.py; tests/unit/test_composition_main_references.py.
Interface: build_main_reference(row:dict)->QuantumCircuit.
No imports/calls of main_actions, no matrix assembled by oracle fed to UnitaryGate. S state synthesis uses independent amplitude construction and phase operations; R reversible permutation decomposition with MCX transpositions where direct circuit unavailable; U standard controlled gates; A predicate compute/action/uncompute, generic predicate truth-table MCX acceptable at <=8 qubits.
- [ ] Parametrize all 24 contracts at minimum and maximum widths: Operator(reference) valid columns equals analytic action with global-phase comparison.
- [ ] Negative controls must distinguish sign/order/target/dirty ancilla when non-equivalent.
- [ ] Observe RED then implement and run GREEN; record gate counts/cost to flag excessive reference synthesis.

## Task 4 — Offline audit and capacity
Files: bench/composition/main_audit.py; tests/unit/test_composition_main_audit.py; results/composition-main-offline-v1/.
Interfaces: audit_main_rows(rows:list[dict],catalog_path:Path,*,pilot_rows:list[dict])->dict; CLI supports --per-contract and --out, refuses existing out.
Load exactly 200 pilot request metadata from complete dataset; dispatch compatible pilot schemas through new actions. Validate candidate references independently before equivalence. Compare against benchmark and already admitted rows using compare_actions (same declared scope); semantic failures/overlaps/duplicates excluded with reasons and evidence, never silent.
- [ ] Tests reject duplicate IDs, functional duplicates and benchmark collisions; exceptions produce blocked status; short pool reports exact deficits; nominal quotas never imply semantic readiness.
- [ ] Observe RED then implement; run smoke across all 24 before full candidate pool.
- [ ] Full pool is deterministic, pilot reused first. Report per-contract candidate/admitted/rejected counts and explicit deficit. Offline stage may reveal infeasible quotas: do not silently substitute schemas or claim main collection ready.
- [ ] Save input/source/runtime hashes and reference/mutation evidence. Run relevant regressions and Ruff, then independent final review.

## Integration and finish
- [ ] Final review and important findings fixed with regression tests.
- [ ] Ledger and report distinguish implemented mechanics from remaining scientific gates (complete-schema human/agent review, lexical calibration, full quota feasibility, collector adaptation, split, paid authorization).
- [ ] Do not commit unrelated changes, publish, train, or run teacher inference.


Ruling: R05 changed before paid collection: former predicate-swap contract had <=50 relabeling classes, so quota 100 impossible. Replaced by scaled-register-add then XOR, fully specified in updated design. Tests observed RED for missing split parameter before implementation.
