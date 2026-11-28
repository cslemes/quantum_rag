# Distillation pilot: family specifications

Status: specification, 2026-10-24. Nothing here has generated data or spent
money. The pilot is FOUR families (1, 3, 4, 5), 80 statements. Family 2 was cut
(below); family 4 was changed from TFIM to random Pauli Hamiltonians.

## The rule for how a family is verified

- **A closed form exists: it is the oracle.** The oracle is the specification
  written down directly; the circuit builders are independent constructions
  checked against it. This is stronger than two constructions agreeing,
  because agreement can be a shared error and the closed form shares no code
  with either construction.
- **No closed form: two independent constructions check each other**, and
  analytic limit cases act as calibration points that both must reproduce
  exactly before the family is used.
- Every comparison is STRICT: equal up to global phase, no qubit-reversal or
  permutation search, no tolerance for endianness. A disagreement blocks the
  builder until resolved and recorded.

## Conventions (apply to every family)

- Qiskit little-endian. Qubit 0 is the least significant bit. Basis index
  `k = sum_i b_i 2^i`. A statevector or distribution is indexed by `k`.
- Pauli labels follow Qiskit: the LEFTMOST character acts on the HIGHEST qubit,
  the rightmost on qubit 0. Any hand-built kron product states its order.

## 1. Qubit permutations (unitary)

- **Oracle (definition):** for a permutation pi of the n qubits, the unitary
  `P|b_{n-1}..b_0> = |c_{n-1}..c_0>` with `c_{pi(i)} = b_i`, as a permutation
  matrix over basis indices built by bit manipulation.
- **Construction:** SWAP circuit from the cycle decomposition of pi.
- n = 3, 4; 20 permutations, identity excluded.

## 2. Modular constant adder, modulus 2^n — CUT from the pilot

Not built now, not resolved against the held-out list. It is the phase-2
showcase for the double-builder discipline: it is the heaviest family to build
(ripple-carry with ancillas, Draper QFT, an arithmetic oracle, a strict
comparison of three objects), and its data could not be used for training,
because it shares its mechanism with held-out `reversible_full_adder` and
`qft`. The design is kept for phase 2:

- Oracle: `x -> (x + c) mod 2^n`, qubit 0 least significant; modulus fixed at
  2^n (arbitrary N would need machinery the constructions would share).
- Constructions: Cuccaro ripple-carry (ancillas, compared as the n-qubit block
  at ancilla |0>, ancillas verified returned to |0>) and Draper QFT; their
  failure modes (ancilla chaining, QFT loop direction) are two of the five
  method errors found in the 120 references.

## 3. Graph states (statevector)

- **Oracle (closed form):** `|G> = 2^{-n/2} sum_x (-1)^{sum_{(i,j) in E} x_i x_j} |x>`.
- **Construction:** H on every qubit, CZ per edge.
- **Selection:** connected graphs on 4 and 5 vertices. For each candidate the
  local-Clifford equivalence class is ENUMERATED (breadth-first search under
  local complementation) and any graph in the class of the GHZ state (the star)
  is excluded, so no representative of GHZ's class passes under another name.
  Disconnected graphs are not used: a component that is a pair or a 3-vertex
  path is itself GHZ-class. Enumerated (labelled, connected): n=4, 38 graphs, of
  which 5 are in GHZ's class and 33 are not; n=5, 728 graphs, 6 in GHZ's class,
  722 not. 20 graphs are drawn from the non-GHZ ones.

## 4. Random local Pauli Hamiltonians, ground energy (energy)

CHANGED from the transverse-field Ising chain. TFIM shares Hamiltonian
construction with the Ising-type tasks (40 of the 120) and its two builders
shared the one act where the construction errors live ("QUBO sign convention"
is one of the five method errors found here). Random Pauli sums are not a named
physical model.

- **Definition:** `H = sum_k c_k P_k`, n = 3..5 qubits, 2..5 distinct non-identity
  Pauli strings of weight <= 3, coefficients on a declared grid
  (multiples of 0.25 in [-2, 2], zero excluded), all stated in the statement.
  The Pauli label order follows the convention above and is the family's
  analogue of a boundary condition: it is declared, not left to either builder.
- **Oracle:** exact diagonalisation. Two independent constructions of the
  matrix: A, `SparsePauliOp.to_matrix()` with `eigvalsh`; B, hand-written 2x2
  matrices and an explicit kron in the declared order, with `eigsh`/dense.
- **Calibration, both builders must reproduce exactly:** a single term `c*P`
  has ground energy `-|c|`; a diagonal (all-Z/I) Hamiltonian has ground energy
  equal to the minimum over bitstrings, computed by direct enumeration.
- **Residual adjacency, disclosed:** it shares the energy oracle kind and the
  Pauli-sum / estimator skill with the 6 H2 tasks, and with the Ising tasks the
  skill of writing a Hamiltonian as Pauli terms. It is not the same Hamiltonian
  as either. See the held-out outcome below for which H2 task is held out.

## 5. Independent biased bits (distribution)

- **Oracle (closed form):** the product distribution, `kron` of `[1-p_i, p_i]`
  in the declared order (qubit 0 the last factor).
- **Construction:** RY(2 asin sqrt(p_i)) on qubit i, exact probabilities.
- n = 3, 4; 20 probability vectors.
- **The distribution verification path has never run on a real task.** Before it
  accepts any example it is validated on a hand-computed case, so a failure is
  never ambiguous between bad data and a bad checker. Hand case, n=2,
  `p = (0.25, 0.75)` (qubit 0 has p=0.25, qubit 1 has p=0.75):
  `P(k=0) = 0.1875, P(1) = 0.0625, P(2) = 0.5625, P(3) = 0.1875`. The checker
  must accept this and reject the bit-reversed vector
  (`P(1)` would read 0.5625). A loader path for the distribution kind also has
  to be added; the suite has none.

> **SUPERSEDED 2026-10-27 (decision 2): the sections "What out-of-family means", "Adjacency of each
> training family to the 24 held-out tasks", "Registered before any training: baselines and the headline
> threshold" (its slice split and its 4/96 threshold) and "Held-out slice" describe the family-held-out
> slice `heldout-v1`, which was dropped. The 24 tasks return to the test set and evaluation is on all 120.
> They are kept as the record. The decision, its reason and what replaces them are in
> `distill-family-selection-v2.md`. The headline threshold becomes 5 of 120 for the 7B on Ollama 0.40.8
> (runs E and G): a distilled 1.5B needs 6 of 120 or more on the same build, to be confirmed.**

## What "out-of-family" means

**Task-id family, not unseen mechanism.** A held-out family is one whose
task-id family no training statement may belong to. It does NOT mean that no
training statement shares a mechanism with it. The reason is a finding about
the benchmark: the 120 tasks cover the canonical algorithm space densely
enough that a held-out slice chosen by a blind rule is adjacent to almost any
training family. That is a property of the suite, not an error in the rule.
The final claim is therefore generalization at the statement level (no
training statement is a near-duplicate of, or from the same task-id family as,
a held-out task), which is weaker than "unseen mechanism" and well defined.

The pilot is not the first 100 training examples either: it measures whether
the pipeline works, nothing more; some pilot data may be discarded or
re-partitioned.

## Adjacency of each training family to the 24 held-out tasks

Adjacency is by mechanism or skill shared, not by task-id family (which is
zero for all, by construction).

| Training family | Adjacent held-out tasks | Count of 24 | Basis |
|---|---|---|---|
| 1 permutations | `qft_*` (3 + 3 perturbed: the final bit-reversal is a SWAP network), plus the other two `qubit_ordering`-perturbed tasks (`dj_balanced_6q_perturbed`, `reversible_full_adder_5q_perturbed`: "relabel qubit i as qubit n-1-i" is a qubit permutation) | 8 | the author's reading was "minimal"; corrected: 3 tasks are relabelling by construction, 8 with the QFT's SWAPs |
| 3 graph states | `bell_phi_plus_*`, `bell_psi_plus_*` (H plus a two-qubit entangler: 4), `qaoa_maxcut_*` (gates per graph edge: 6) | 10 | confirmed |
| 4 random Pauli ground energy | `vqe_h2_r075`, `vqe_h2_r075_perturbed` (same oracle kind, Pauli-sum Hamiltonian) | 2 firm; `qaoa_maxcut_*` (6) arguable, the cost operator is a Pauli sum although its oracle is a statevector | confirmed for the firm 2; up to 8 on the skill reading |
| 5 independent biased bits | none | 0 | RY product states and a distribution oracle; no held-out task has either |

A second adjacency matters more than these, and is not about the held-out
slice: see the threshold below. Half of the 7B's in-family successes are H2
energy tasks, the kind family 4 targets.

## Family 5 cannot move the benchmark

The suite has no distribution task, so family 5's 20 examples have no
corresponding test tasks. It stays in the pilot because it is the first
exercise of the distribution verification path. For scaling it has the lowest
measurable return, and the reason is a gap in the suite, not in the family.

## Registered before any training: baselines and the headline threshold

Same-slice successes of the baselines the distilled 1.5B will be compared with
(one seed per run; every figure carries its server build). Slice =
`bench/heldout.yaml` (24 tasks); in-family = the other 96.

| Run | Model | Build | In-family (of 96) | Held out (of 24) | Total |
|---|---|---|---|---|---|
| C | 7B | 0.35.1 | 7 | 0 | 7 |
| E | 7B | 0.40.8 | **4** | 1 | 5 |
| G (repeat of E) | 7B | 0.40.8 | **4** | 1 | 5 |
| F | 1.5B | 0.40.8 | 0 | 1 | 1 |

- 7B in-family successes (E and G, same tasks): `vqe_h2_r055`,
  `vqe_h2_r130_perturbed`, `ghz_linear5_mixed`, `ghz_linear5_scattered_even`.
  Held out: `qaoa_maxcut_4q_perturbed`.
- 1.5B (F): in-family 0/96, held out 1/24 (`qft_3q_perturbed`). Confirmed.
- **THRESHOLD: 4/96 on the in-family slice, on Ollama 0.40.8.** A distilled 1.5B
  must beat it, on the same slice and the same build, to support "a 1.5B
  outperforms a 7B": that means 5/96 or more. Written down here before training.
- Two properties of this threshold, stated now: (a) two of its four tasks are
  H2 energy tasks, the oracle kind family 4 is built on, and the other two are
  GHZ tasks, which the pilot does not train on; a gain through the energy tasks
  would be real but narrow. (b) A margin of one task is the smallest difference
  this suite can show; it is deterministic on a fixed build (run G repeated E
  with 0/120 differences) but says little about a new build.
- **Held-out slice expectation, registered with it:** it will probably read the
  same before and after (the baselines are 1/24 for the 7B and for the 1.5B,
  not 0/24), and a null there bounds the claim rather than failing it.

## Prediction registered before any training: repair sensitivity (2026-10-25, criterion restated the same day)

**Headline — RETRACTED 2026-10-27 (kept below as the record of the error).** The claim was that the prompt
changes while the outcome does not, inferred from "the critic's hint took 2 or 3 distinct values across the
attempts". That inference was wrong, for a reason visible once the code hash existed: the "2 distinct values" were
the four identical hints plus the EMPTY hint of the last attempt (no critic is called after the cap), so a run with
five identical codes and four identical hints counted as "two distinct hints". The measured fact, from the code
hash in F-prime's trace: **the generator emits the SAME code in all five attempts in 71 of 119 failures
(`sigma_code` = 59.7%, 95% CI 50.7 to 68.0%), and in 71 of the 81 runs whose five errors are identical.** The
failure is not "the prompt varies and the answer does not"; it is "the answer does not vary", and at
`temperature` 0 with an unchanged retry prompt that is a fixed point of a deterministic loop: after the code
repeats, the next prompt is the same prompt (same previous code, same last two errors, same hint). Empirically
the fixed point holds, but is not absolute: after three equal codes in a row the fourth is equal in 167 of 172
cases (97.1%), after two in 276 of 287 (96.2%); the exceptions are server-state effects, not a rule.

> Original text, retained:
>
> **Headline: the prompt changes and the outcome does not.** In run F (1.5B base,
> Ollama 0.40.8, one seed), 77 of the 118 failures that generated code (65.3%) carry
> the identical error (stage, type and message) in all five attempts, and in 71 of
> those 77 the critic's hint took 2 or 3 distinct values across the attempts (62 with
> two, 9 with three; 6 with one). The input to the next attempt varied; the error did
> not. This is stronger than "the system repeats itself": the critic's prompt is task,
> error, error message and the generated CODE, a different hint means a different
> prompt (a repeated prompt is answered identically, and in a run the response cache
> returns the stored text), and so in these runs the generator did change its code,
> while the error stayed constant. (F's own cache hit rate was not recorded, so this
> inference rests on the design of the cache and on determinism, not on a count.)

**`sigma` is an UPPER BOUND, and why.** The records hold identical ERRORS, not
identical code. The error taxonomy is closed, hence lossy by construction: different
code collapses into the same error record. That is the property that invalidated the
token-count test (chapter 6, section 6.5), and the hint observation above already
shows it at work. Until the code hash below exists, every `sigma` computed from
records is `sigma_error >= sigma_code`.

**Making it exact, before the two 1.5B runs.** The trace now persists, per
generation, a hash of the extracted code (`code_sha256_16`), how it was extracted
(`code_extraction`: `fenced` or `raw_fallback`) and the output tokens. Additive: no
behaviour changes, the extracted code is byte-for-byte what it was, and comparability
with C to G is kept (any trace equality across the change must ignore the three new
keys). `sigma_code` = failures whose five attempts have the same code hash / failures
that generated code. By construction `sigma_code <= sigma_error`.

**Definitions** (same suite, same build, one seed): `C` = `compila@1` (count of 120),
`S` = success (count of 120), `sigma` = the stuck fraction, `kappa` = `S / C`.
**Baseline F:** `C0` = 10, `S0` = 1, `sigma_error0` = 65.3% (77/118). `sigma_code0`
will be measured in the two 1.5B base re-runs that precede training.

**Prediction, built on `sigma`, the only one of the measures with a sample (118
failures in the denominator; `S` has one success in its numerator).** "C rises"
means `C1 >= 20` (a doubling of `C0`; my operationalisation, to be confirmed before
training). **SUPERSEDED 2026-10-27: `C1 >= 29` against F-prime's baseline (see "Thresholds registered for the distilled model").**
- **Predicted:** `C` rises and `sigma` stays at or above 50%. Phase 1 improves first
  attempts without improving repair, so a better first attempt still enters a loop
  that does not recover; that is why phase 1 may not move the end-to-end number much.
- **Refuted:** `C` rises and `sigma` falls to 40% or below. Repair improved without
  repair data, so phase 2's premise is wrong.
- **Ambiguous:** `sigma` between 40% and 50%.
- **Which `sigma`.** `sigma_code` of the phase-1 run decides, when available.
  Because `sigma_error` is an upper bound, `sigma_error <= 40%` is a conclusive
  refutation on its own; `sigma_error >= 50%` is only necessary for "predicted".
  If `sigma_error >= 50%` but `sigma_code < 50%`, the outcome is ambiguous (the bound
  was too loose to decide).
- **`kappa` and all raw counts are reported alongside as description, never as a
  criterion.** The first version of this registration used `kappa < 0.10` and it was
  wrong: `C` from 10 to 40 with `S` from 1 to 3 gives `kappa` = 0.075, which would
  "confirm" a tripling of success. (The first version also read a fall of `sigma` as
  "untested", which is backwards: `sigma` falling IS the prediction failing.)

**DECISION 2026-10-27 on the finding below.** The sigma thresholds are NOT re-based on
`sigma_real`: that treats the symptom. The fix is to re-measure on a sane configuration (F-prime,
registered below) and let `sigma` mean what it was meant to mean. The split `sigma_trunc` /
`sigma_real` stays as a REPORTING dimension, being the diagnostic that found this. The 50% / 40% lines were
registered against F's `sigma_error` of 65.3%; they are to be re-registered against F-prime's measured
baseline BEFORE any training, and never after seeing the trained model. The generator now also labels a
truncated generation `GenerationTruncated` instead of a syntax error (chapter 6, section 6.3), so
`sigma_error` of the runs from F-prime on no longer counts a truncation as a repeated syntax error.

**FINDING that bears on the criterion, found while restating it (superseded by the decision above).** Of the 77 stuck failures in F, **51 are one mode**: the final
code is the raw text starting with an unclosed opening fence, ends mid-sentence in a
repetition loop ("Apply the phase oracle one last time ...") and the error is
`invalid syntax (<unknown>, line 1)`. These runs spent a mean of 21,055 output tokens
(5 attempts at about the 4,096-token cap), against 2,239 for the other F runs. The
generation degenerates into repetition until the cap, the closing fence is never
written, and `_extract_code` falls back to the raw text. It is a truncation, labelled
`SyntaxError` by the catch-all (chapter 6, section 6.6), not a circuit error and not
evidently a repair-prompt insensitivity; it also feeds the truncated code back as the
"previous attempt". The same error text is the attempt-1 error of 51 of the 120 F runs
and of 259 of F's 346 static `SyntaxError` records (verified as unclosed-fence
truncation for the 51 stuck runs only). Consequences: (1) `sigma` is mostly one mode,
and phase 1 (short, fence-closing teacher outputs) can make it fall as a side effect,
which would read as "refuted" under the criterion above without any repair
improvement; (2) among failures that are NOT this truncation, the stuck fraction at
baseline is 26 of 67 = 38.8%, already below the 40% line. So the criterion cannot be
applied to `sigma_all` with these thresholds without deciding whether it measures
repair or truncation. (The proposal made at the time, to re-base the thresholds on `sigma_real`, was
declined: see the decision above.)

**Two limits, stated now.** The critic that writes the hint is the same 1.5B, so
"repair sensitivity" is the generator-plus-critic pair, not the generator alone. The
conversion `kappa0` (1 of 10) is fragile (Wilson 95% 1.8% to 40.4%); this is a further
reason `kappa` is description only. (Superseded 2026-10-27: the result is reported on all 120 tasks; there is no
held-out slice.)

## Prediction registered before running F-prime (2026-10-27)

**F-prime** is the 1.5B with a repetition penalty (profile `local-1.5b-rp`, config
`config.local-1.5b-rp.yaml`), run on the same suite, build (Ollama 0.40.8), protocol and seed as F. **F stays
as it is**: it is the config-matched comparison against E, and the scale claim in chapter 5 rests on it. F-prime
is the distillation baseline. Each comparison uses the arm that matches it.

*What differs between F and F-prime, stated so that nothing is hidden:* (1) `repeat_penalty` 1.1 and
`repeat_last_n` 64, sent explicitly (F sent neither; an unsent `repeat_penalty` on this build is equivalent to
1.0, measured); a repetition penalty is a deterministic transform of the logits from the generated prefix, so
`temperature` 0 stays reproducible, and it is part of the model's identity (a new profile, a new cache key).
(2) The generator's code change of the same day: a response that reaches the 4,096-token cap WITHOUT closing
its code fence is labelled `GenerationTruncated` and not executed, instead of being executed and labelled a
syntax error. The two changes are made together because the second records what the first removes; their
separate contributions to F-prime are not separable in a single run (the label only matters for the attempts
that still truncate), and the trace records every truncated attempt (`generation_truncated`,
`output_tokens`, `code_sha256_16`).

*Why 1.1.* Chosen on a validation set that is not the test set: the 80 pilot statements through the bare
generator prompt, by a rule fixed before the 1.2 and 1.3 results were seen (the smallest penalty that maximises
the number of executed programs). Measured: penalty 1.0 gave 15 of 80 generations at the token cap, 5 of 80
programs executed; 1.1: 2 and 56; 1.2: 1 and 30; 1.3: 2 and 10. (Oracle-accepted: 0, 0, 1, 0 of 80, so the
validation set does not discriminate on correctness; the 1.5B does not solve these statements at any penalty.)
That probe used the bare prompt (no retrieval context, no planner), so it does not predict the pipeline.

**Prediction (the operator's, registered before the run):** the degeneration mode largely disappears, so most
of F's 51 truncation failures become ordinary failures; `sigma_error` falls toward the 38.8% measured for
non-truncation failures; and success rises modestly, **2 to 5 of 120**. **If success exceeds 10 of 120, the
1.5B baseline was dominated by decoding rather than capability, and the whole 1.5B narrative in chapter 5
(the scale claim, the `compila@1` of 10 of 120, the 1 of 120) needs rewriting.**

*Added by me, same registration:* the validation probe moved executability from 5 of 80 to 56 of 80, so a large
rise in `compila@1` (F: 10 of 120) is expected, and the branch "success above 10 of 120" is less remote than
the 2-to-5 point estimate suggests. Reported with it: `compila@1`, `sigma_error`, `sigma_trunc` and `sigma_real`
(`sigma_real` as the share of failures that are stuck and not truncations), the count of
`GenerationTruncated` attempts, and success on all 120.


## RESULT — F-prime (`cf4ba1617908dd4a`, 2026-10-27): the prediction failed; the premise it tested stands

1.5B, Ollama 0.40.8, profile `local-1.5b-rp` (repeat_penalty 1.1, repeat_last_n 64), code at commit `545c8c2`
(with the `GenerationTruncated` label), one seed, 120 tasks, `reset_per_run`, protocol canary passed, response
cache COLD (0 of 950 calls answered by an older entry; 168 self-hits). Time: 52.6 min of execution, 65.8 min of
clock (launch to exit). Figures below are F-prime against F (`a6a6a63fb3611cb6`, same build, no penalty).

| measure | F | F-prime | registered |
|---|---|---|---|
| success | 1 of 120 | **0 of 120** (95% CI 0 to 3.1%) | 2 to 5; above 10 would rewrite the 1.5B narrative |
| `compila@1` | 10 of 120 (8.3%) | 19 of 120 (15.8%; 10.4 to 23.4%) | expected to rise |
| semantic check reached in some attempt | 16 | 22 | |
| failures that generated code | 118 | 119 | |
| runs whose five attempts carry an identical error | 77 (65.3%) | 81 (68.1%; 59.2 to 75.8%) | `sigma_error` falls toward 38.8% |
| ...of which truncation (the unclosed-fence mode) | 51 | 18 (`GenerationTruncated`, 90 attempts) | largely disappears |
| ...of which not truncation (`sigma_real`: stuck / failures that are not truncation) | 26 of 67 (38.8%) | **63 of 101 (62.4%)** | |
| output tokens | 1,228,283 | 514,977 | |

**Read against the prediction.** (1) *The degeneration mode largely disappeared*: 51 runs to 18 (and 90
truncated attempts, against 259 `line 1` syntax errors in F): confirmed, not eliminated. (2) *`sigma_error` falls
toward 38.8%*: FALSE. It rose, 65.3% to 68.1%, because the stuck failures that are not truncation grew from 26
to 63: with the program now executing, the 1.5B repeats ordinary errors five times (`UnknownSymbol` for
`CXGate` and `ParameterVector` imports 22 runs, `WrongGateDecomposition` 8, `HallucinatedSymbol` 6). (3)
*Success 2 to 5*: FALSE, 0 of 120 (one less than F: `qft_3q_perturbed` is lost, within noise). (4) *Success above
10, the branch that would rewrite chapter 5*: not triggered. The decoding confound was real and large for
executability (`compila@1` 8.3% to 15.8%, tokens and latency halved) and did not move the thing the 1.5B
narrative rests on: it still essentially never finishes a task, and it still does not change its answer when told
it is wrong. **The chapter 5 1.5B narrative stands**; F-prime is added to it as a row.

**What it does to the distillation criterion.** F-prime is the distillation baseline: `C0` = 19, `S0` = 0,
`sigma_error0` = 68.1% and, EXACT because F-prime's trace carries the code hash, `sigma_code0` = 71 of 119 = 59.7%
(50.7 to 68.0%). The 50% / 40% lines were registered against F's 65.3% and are NOT disturbed by F-prime's 68.1%
(or by `sigma_code0` of 59.7%, which is the quantity that decides): no re-basing is needed.
Two things change: "C rises" is now `C1 >= 29` (see "Thresholds registered for the distilled model"), and `S0` = 0
makes any ratio of success undefined, which is one more reason `kappa` is description only.
The criterion stands as registered: the quantity that will decide is `sigma`, on a baseline that is no longer
confounded by decoding.


## What the failed prediction showed (2026-10-27), side by side

| | the prediction (mine, registered before the run) | what F-prime measured |
|---|---|---|
| truncation | the degeneration mode largely disappears | 51 runs to 18 (largely; 15.1% of F-prime's failures, 18 of 119, remain truncation-stuck) |
| `sigma_error` | falls toward the 38.8% measured for non-truncation failures | **rose**, 65.3% to 68.1% |
| non-truncation stuck | (implied: stays near 26 of 67, 38.8%) | **26 of 67 (38.8%) to 63 of 101 (62.4%)** |
| success | 2 to 5 of 120; above 10 would mean the baseline was dominated by decoding | **0 of 120** (CI 0 to 3.1%); the ">10" branch did not trigger |

**The failure is the finding.** Truncation was MASKING the stuck behaviour, not causing it. Removing it freed 34 more
non-truncation failures (67 to 101) and brought 37 more stuck ones (26 to 63): more than the number freed, which means
essentially EVERY run freed from truncation became stuck in the ordinary way instead of recovering, plus a few that
had not been stuck before.

**This STRENGTHENS the phase-2 premise rather than weakening it.** Repair insensitivity is now measured over **101
failures at 62.4%** (CI 52.6 to 71.2%) instead of over 67 at 38.8%, on a baseline that is no longer confounded by a
decoding artefact; and the exact figure, `sigma_code0` = 59.7%, says the program really is the same program, five
times. My prediction and its refutation stay in the record side by side: the prediction was wrong, and what the
refutation showed is that the premise it was testing was understated, not overstated.

**Counts corrected on the way.** The identical-error count first reported for F-prime was 80 (67.2%; non-truncation
62 of 101, 61.4%). One run (`qaoa_maxcut_5q`) carries an extra planner error record and was dropped by a rule
that required exactly five error records; ignoring planner records the count is 81 (68.1%; 63 of 101, 62.4%). F's 77
and E's and C's counts do not change under the corrected rule (the 15 for E that appeared in a working output was the
uncorrected count; the registered 17 for E and 14 for C are the corrected ones).

## Not chasing the remaining truncation: the reason (2026-10-27)

18 of F-prime's 119 failures (15.1%) are still truncation-stuck, and a stop sequence on the closing fence, or any
other way of ending those generations cleanly, was considered and is NOT done. This run's own evidence says what it
would do: every run freed from truncation by the penalty became ordinary-stuck, not a success (above), so freeing the
other 18 would raise `sigma` and change nothing else. It would also be one more instrument change aimed at a
symptom. The 15% is recorded as what it is: a residue of the degeneration mode under a penalty of 1.1, and a
property of the 1.5B at this decoding configuration.

## Thresholds registered for the distilled model (before training; 2026-10-27)

The base is F-prime: `S0` = 0 of 120, 95% CI 0 to 3.1%. On all 120 tasks, Ollama 0.40.8:

- **4 of 120 is the minimum that clears the base's interval** (3.1% of 120 is 3.7; 4 is the first count outside).
- **Anything at 1 to 3 is inside the base's noise and must not be reported as an improvement.**
- **SUPERSEDED 2026-10-27 (see "The headline claim, reframed" below): the headline claim no longer rests on beating the 7B's bar.** The text that follows is kept as the record. ~~The headline claim rests on beating the 7B's bar.~~ Against the 7B's 5 of 120 (runs E and G, no penalty) that is
  **6 of 120**. Because the distilled model is decoded with a repetition penalty, the bar is the 7B under the SAME
  configuration; it is being measured (next section), and the headline threshold is then **that result plus 1, and
  never below 4**. 6 of 120 stands only if the 7B with the penalty reads 5.
- **`compila@1`: "C rises" means `C1 >= 29`**, replacing `C1 >= 38` (a doubling, and before that `C1 >= 20`). It is
  derived from the base's interval, not from a doubling: `C0` = 19 of 120 has a 95% CI of 10.4 to 23.4%, and 29 of 120
  (24.2%) is the first count outside it. A doubling would leave a real 50% rise classified as untested.
- The `sigma` lines (50% / 40%) stand as registered and are read on `sigma_code` of the distilled run against
  `sigma_code0` = 59.7%; `kappa` and raw counts are description only.

## Prediction registered before running the 7B under the penalty (2026-10-27)

**Why.** Runs E and G ran without a repetition penalty, so comparing a penalty-enabled distilled 1.5B with a
penalty-free 7B would put a sampling-parameter difference inside the main claim. The bar is therefore measured under
the same configuration, before training: **the 7B on 120 tasks, Ollama 0.40.8, `repeat_penalty` 1.1 and
`repeat_last_n` 64, everything else matching E and G** (profile `local-7b-rp`, config `config.local-7b-rp.yaml`).
**E and G stay untouched**: they are the config-matched scale comparison against F.

**Prediction (the operator's, registered before the run): 3 to 8 of 120.** Reason: the 7B does not degenerate, and
its `SyntaxError` records are 92% runtime exceptions with only 9 real parse errors, so there is little degeneration
for the penalty to remove. *Context I add:* E and G read 5 of 120 and C read 7 of 120 (0.35.1); one seed, so a
difference of one or two tasks is inside the run-to-run and build-to-build spread already measured (C against E: 3
shared successes out of 5 and 7). If the result falls outside 3 to 8, the bar moves with it, and the headline
threshold above moves by the same rule.


## The headline claim, reframed: base versus tuned on the same model (2026-10-27)

This supersedes "the 7B under the same decoding plus 1, never below 4" as the HEADLINE (that remains a reporting
line). At n = 120 with single-digit rates, almost nothing is distinguishable from anything: 5 of 120 and 6 of 120
have almost entirely overlapping intervals, and one task in 120 is not a difference. **The headline claim is the
comparison the experiment controls: the base 1.5B (F-prime, 0 of 120, 95% CI 0 to 3.1%) against the SAME model
tuned, same suite, same build, same decoding configuration. One model, one variable.** 0 against 8 is
distinguishable from zero; 5 against 6 is not distinguishable from 5.

*What a tuned count means against the base* (computed; Wilson 95% intervals, Fisher's exact test two-sided against 0
of 120):

| tuned success | 95% CI | Fisher p vs 0/120 | reading |
|---|---|---|---|
| 0 to 3 | up to 0.9-7.1% | 1.0 to 0.25 | inside the base's noise: NOT an improvement |
| 4 | 1.3 to 8.3% | 0.12 | the minimum that clears the base's interval at the point estimate, not yet distinguishable |
| 5 | 1.8 to 9.4% | 0.060 | borderline |
| 6 to 7 | 2.3-11.6% | 0.029, 0.014 | distinguishable by the test; the intervals still overlap the base's |
| **8 or more** | 3.4% and up | 0.007 | **the interval clears the base's upper bound (3.1%)** |

*Proposed for confirmation, not decided by me:* the headline "the tuning improved the model" requires the tuned
count's interval to clear the base's (**8 of 120 or more**); 6 to 7 is reported as "distinguishable by the test, with
overlapping intervals"; 4 to 5 and below as not distinguishable. The reporting threshold of 4 of 120 and the rule that
1 to 3 is never reported as an improvement stand.

**The 7B is context, never the thesis.** It is reported alongside the base-versus-tuned result, with the interval
overlap stated out loud. Runs E and G (no penalty) stay the config-matched scale comparison against F; the 7B under
the same penalty (`local-7b-rp`, in progress) is the bar for the tuned 1.5B. *What it would take to clear it, stated
in advance (computed for a 7B-rp result m of 2 to 10 of 120):* the tuned 1.5B needs, to have a non-overlapping 95%
interval / to pass Fisher's test at p < 0.05, respectively:

| 7B-rp reads | its 95% CI | tuned needs (non-overlap) | tuned needs (Fisher p < 0.05) |
|---|---|---|---|
| 3 | 0.9 to 7.1% | 15 of 120 | 12 of 120 |
| 5 | 1.8 to 9.4% | **18 of 120** | **15 of 120** |
| 8 | 3.4 to 12.6% | 23 of 120 | 19 of 120 |

Beating the 7B in a statistically supportable way would take a 1.5B going from 0 of 120 to 15 or more. That is out of
reach for this experiment; saying so now is better than discovering it later. The claim the experiment can carry is
base versus tuned.

## Check: `repeat_last_n` is the same in F-prime and the 7B-rp (2026-10-27)

Confirmed, not assumed: `local-1.5b-rp` and `local-7b-rp` both set `repeat_penalty` 1.1 and `repeat_last_n` 64
explicitly; both are built by the same `build_client`, and the options of the request they send are identical
(`num_ctx` 16384, `temperature` 0.0, `repeat_penalty` 1.1, `repeat_last_n` 64, plus seed and `num_predict`); both
stamps read `determinism_repeat_penalty` 1.1 and `determinism_repeat_last_n` 64. F-prime's run config names
`local-1.5b-rp`. So the penalty-enabled scale comparison (F-prime against 7B-rp) carries no second
sampling-parameter difference. (E, G and F send neither; there the unsent default applies, equivalent to a penalty of
1.0 on this build.)

## A retraction, with its mechanism (2026-10-27)

The registered "headline" (the prompt varies and the answer does not) was wrong, and the error has two authors. The
count of "2 to 3 distinct hints" came from my analysis, reported without inspecting what the distinct values were;
the reviewer then asked for it to be the registration's headline without asking either. The values were four
identical hints plus the last attempt's empty one. The claim was kept because the sentence was stronger than the
true one ("the answer does not vary"): the strength of the phrasing stood in for verification. This is the THIRD
reviewer failure on record, and its mechanism differs from the first two (chapter 6, section 6.5).


## RESULT — the 7B under the penalty (`local-7b-rp`, `03c22cdf06da02e1`, 2026-10-27): the prediction held

7B, Ollama 0.40.8, `repeat_penalty` 1.1, `repeat_last_n` 64, code at commit `6e57700`, one seed, 120 tasks, cache COLD (0
of 1,092 calls answered by an older entry). 55.6 min of execution, 70 min of clock (launch to exit). Against E
(`7fd09e27763b34ee`, same model and build, no penalty):

| measure | E (no penalty) | 7B-rp | registered |
|---|---|---|---|
| success | 5 of 120 (1.8 to 9.4%) | **4 of 120** (1.3 to 8.3%) | 3 to 8: **held** |
| `compila@1` | 19 of 120 (15.8%) | **33 of 120 (27.5%)** | |
| `verificado@1` | 0 | 1 of 120 (0.8%) | |
| semantic verdict reached (success + failed_semantic) | 63 | 78 | |
| runs whose five attempts carry an identical error | 17 of 115 failures (14.8%) | 12 of 116 (10.3%) | |
| `sigma_code` (identical code five times) | not measurable (no hash) | 8 of 116 (6.9%) | |
| output tokens / execution | 229,140 / 67.2 min | 168,751 / 55.6 min | |

The successes share NOTHING with E's: 7B-rp solves `bell_phi_plus_2q`, `ghz_8q`, `vqe_h2_r075`, `ghz_linear5_endpoints`;
E solved `qaoa_maxcut_4q_perturbed`, `vqe_h2_r055`, `vqe_h2_r130_perturbed`, `ghz_linear5_mixed`,
`ghz_linear5_scattered_even`. Same count, different tasks: a one-task difference in the total hides a complete
turnover, which is what a change of decoding does to a per-task result on this suite (the same finding as C against
E). The penalty moved executability for the 7B too (`compila@1` 15.8% to 27.5%), though the 7B "does not degenerate"
(2 runs still hit the cap: 5 `GenerationTruncated` attempts), and left success where it was.

**The bar, stated.** The 7B under the same decoding as the distilled 1.5B reads **4 of 120** (95% CI 1.3 to 8.3%).
- As a reporting line: 4 + 1 = **5 of 120**, never below 4 (the base's floor).
- *What it would take to clear it* (computed): a tuned 1.5B needs **16 of 120** for a non-overlapping 95% interval, or
  **13 of 120** to pass Fisher's test at p < 0.05, against the 7B-rp's 4. Out of reach for this experiment, as
  said in advance; the headline stays base versus tuned (8 of 120 or more, proposed).
- *The scale comparison under one decoding configuration:* F-prime 0 of 120 against 7B-rp 4 of 120 is NOT
  distinguishable on success (Fisher p = 0.12). The scale difference shows in executability and reach, not in the
  success count: `compila@1` 19 against 33 of 120, and the semantic check reached in 22 against 99 of 120 runs.

## Held-out slice (`bench/heldout.yaml`, rule heldout-v1) — SUPERSEDED 2026-10-27

Seven families, 24 tasks, produced by the rule in that file (strata by oracle
kind, ascending sha256 of a fixed salt plus the family name, no reference to
any run's outcome); a test re-derives it from the task files.

| Family | Kind | Tasks |
|---|---|---|
| vqe_h2_r075 | energy | 2 |
| reversible_full_adder | unitary | 2 |
| qft | unitary | 6 |
| bell_phi_plus | statevector | 2 |
| bell_psi_plus | statevector | 2 |
| dj_balanced | statevector | 4 |
| qaoa_maxcut | statevector | 6 |

Covers unitary, statevector and energy; it cannot cover distribution, because
the suite has no distribution task. All five perturbation families are present,
canonical and perturbed both.

**The list is not changed by anything found after the rule ran.** Consequences
discovered afterwards (the adjacencies above, the overlap with known baseline
successes, the cut of family 2) are disclosures. A list that moves once the
results are known makes the hash ordering meaningless; a failure is reported,
not repaired by swapping. The overlap found after the rule ran:
`qft_3q_perturbed` (1.5B, F) and `qaoa_maxcut_4q_perturbed` (7B, E and G) are in
the slice. `vqe_h2_r055` and `vqe_h2_r130` are not held out, and the 7B passes
both.

## Built (2026-10-24; nothing generated, nothing spent)

Code: `src/qcagent/distill/strict.py`, `families/` (four families), `gate.py`;
tests `tests/unit/test_distill_{strict,families,distribution_path,gate}.py`.

- **Strict equivalence** (`strict.py`): global phase forgiven, nothing else; no
  reversal or permutation search. Tests: a bit-reversed circuit and a bit-reversed
  state are reported NOT equivalent; the QFT without its swaps is not the QFT.
  Training-data acceptance uses it for unitary and statevector families; the
  cascade's endianness-tolerant checks are not used on training data.
- **Four families, 80 variations**, each with oracle and construction agreeing
  and a test that a wrong construction is caught (the reversed swap order for
  permutations). Graph states: the GHZ local-Clifford class is enumerated (38
  connected graphs on 4 vertices, 5 in the class; 728 on 5, 6 in the class);
  10 graphs per size are drawn round-robin over isomorphism classes.
- **Family 4, what the label order does and does not decide.** The ground energy
  is a spectrum, invariant under relabelling the qubits, so the oracle value
  cannot disagree between builders because of endianness, and the limit-case
  calibration (30 checks) would not catch a reversal either. The order decides
  which STATE reaches the energy, and is exercised where a state is involved: the
  reference circuit must pass the cascade's `check_energy`, and a teacher's
  circuit is judged by the expectation of H under the declared label order.
  (The earlier wording "label order is this family's endianness" holds for the
  state, not for the energy.)
- **Family 5 and the distribution path.** The cascade already had a counts-based
  distribution check (`check_distribution`, Hellinger fidelity) and a graph
  branch for a counts oracle, but no loader; `bench/run_single._load_oracle`
  now loads `{"counts": ...}` for the `distribution` kind. The checker was
  validated on the hand-computed case (accepts the right circuit, rejects the
  bit-reversed one at Hellinger 0.5625) before it accepts anything. The same
  validation found that the sampled check alone cannot tell a reversed register
  from the right one when the biases are close (a reversed (0.75, 0.8, 0.7)
  reads above 0.99). So acceptance also requires the exact output distribution to
  match within 1e-3, and a variation is used only if reversing its register
  changes the distribution by at least 0.05.
- **Leakage gate, phase 1.** Lexical (word 5-gram Jaccard, exact), structural
  (family id vs the suite's task-id families; one registration per key) and the
  post-generation circuit check against the references of the same width and
  kind. Registry is the only writer; generation takes ids; `export` re-runs the
  gate and refuses on any failure; the gate version is a hash of the test set's
  content. Semantic measure: phase 2, and each reject log says "not measured".
  **Calibration finding:** the first design's rule (reject anything as close as the
  LEAST similar twin pair) is unusable: that pair is at Jaccard 0.0076, and the 5th
  percentile of twins (0.051) is below the 95th percentile of cross-family
  test-vs-test pairs (0.122), so lexically twins and unrelated tasks overlap.
  Thresholds in use (`bench/leakage_calibration.json`): reject at the median twin
  (0.283), review from the cross-family 95th percentile (0.122). The lexical
  measure finds copies and light edits; what it cannot see (a perturbed rewrite,
  a shared mechanism) is what the semantic measure and the adjacency table are for.
  Result on the 80 pilot statements: all pass; the highest lexical score against
  any test task is 0.029.

## Primary outcome: four ordinal levels, levels 0 and 1 merged (2026-10-29, before any training)

> **Superseded as the primary outcome on 2026-10-30** (see "Control gradients" at the end): levels 1 and 3 are empty, so the ordinal is a binary; the primary outcome is `compila@1` gained and lost by adjacency bin. The level definitions below stand for description.

The primary outcome is the depth attempt 1 reaches in the cascade, on four ordinal levels:

0. did not execute;
1. executed but did not transpile;
2. transpiled but failed the semantic check;
3. passed.

The previous scale's levels 0 and 1 are merged into level 0. **Reason (the operator's, recorded as given).** The
`SyntaxError` label is a catch-all: 78% of the 1.5B's `SyntaxError` records are real parse errors, so 22% are not,
which exceeds any sensible threshold for treating the distinction as clean. The audit of the 120 attempt-1 errors and
its 5% threshold are dropped: the existing measurement already answers the question, and merging BEFORE the data is
cleaner than merging after an audit conducted while looking at the distribution. **Caveat, stated with the reason:**
the 78% is over ALL `SyntaxError` records, not the attempt-1 ones specifically; the operator reads that as making the
merge the conservative direction (it relies on no classification known to be partly wrong).

**The merge is for the 1.5B and must NOT be carried to the 7B without re-deriving it.** The two models are nearly
inverted: the 1.5B's `SyntaxError` records are 78% real parse errors, the 7B's are about 8% (92% runtime exceptions,
9 real parse errors; see "Prediction registered before running the 7B under the penalty" above). The 1.5B is the
model being trained, so its distribution is the right one to justify the merge. For the 7B the two levels are MORE
separable, not less, so merging them there would throw away a real distinction.

*Not re-derived in this edit:* the 78% figure. The old scale's levels 0 and 1 are deliberately left UNMARKED: I did
not find where they were registered and will not guess. If the report consolidation finds them, mark them
superseded by this section then.
`sigma_code` is the NEGATIVE CONTROL under this outcome (chapter 6, section 6.5, "A well-measured wrong thing").

## Membership stability of the primary outcome, measured before any training (2026-10-30)

The binned dose-response asks WHICH tasks move, so it needs the per-task membership of the outcome to be reproducible
when nothing but the build or the penalty changes. Success is not (7B-rp's four share nothing with E's five; C and E
share three). Code: `analysis/membership_stability.py`, output `bench/membership_stability.json`. `compila@1` is the
repository's definition (no `static` error at iteration 1); it reproduces the reported counts (E 19, 7B-rp 33, C 20).
Nothing was generated; the three runs already existed.

| pair (what differs) | membership | n (a / b) | shared | union | Jaccard | chance Jaccard | P(shared >= observed) |
|---|---|---|---|---|---|---|---|
| E vs 7B-rp (the penalty only) | success | 5 / 4 | 0 | 9 | 0.00 | | |
| E vs 7B-rp | `compila@1` | 19 / 33 | 11 | 41 | **0.27** | 0.11 | 0.002 |
| C vs E (build 0.35.1 vs 0.40.8) | success | 7 / 5 | 3 | 9 | 0.33 | | |
| C vs E | `compila@1` | 20 / 19 | 14 | 25 | **0.56** | 0.09 | 5e-10 |

Raw sets (full lists in the JSON). **E vs 7B-rp**, both: `field_coupling_linear5_scattered`,
`field_coupling_linear5_scattered_perturbed`, `grover_3q`, `qft_3q_perturbed`, `qft_5q_perturbed`, `qubo_ising_3var`,
`qubo_ising_5var_perturbed`, `reversible_boolean4_8q`, `reversible_full_adder_5q`, `vqe_h2_r075`,
`zstring_linear5_scattered_perturbed`; only E: `dj_constant_4q_perturbed`, `grover_4q`, `grover_5q_perturbed`,
`ising_field_coupling_5q_perturbed`, `ising_linear5_mixed_perturbed`, `qaoa_maxcut_4q`, `w_state_3q`,
`zstring_linear5_full_chain`; only 7B-rp: 22 tasks (JSON). **C vs E**, both: 14 tasks; only C: `ghz_linear5_endpoints`,
`grover_5q`, `ising_linear5_endpoints`, `ising_weighted_maxcut_3q_perturbed`, `ising_zzzz_4q`, `simon_10q`; only E:
`dj_constant_4q_perturbed`, `ising_field_coupling_5q_perturbed`, `reversible_full_adder_5q`, `w_state_3q`,
`zstring_linear5_scattered_perturbed`.

**Reading, in two parts that must not be blurred.**
1. `compila@1` membership is MORE stable than success's (0.56 and 0.27 against 0.33 and 0.00) and far above chance in
   both pairs. It is not stable in the sense the binned analysis would like: across the penalty, 11 of E's 19 stay
   (58%) while 22 tasks enter; across the build, 14 of 20 stay (70%). Under the build, the same configuration moves
   about a third of the membership; that is the noise floor of a per-task result on this suite.
2. **The four-level ordinal adds nothing over `compila@1` at these rates.** Attempt-1 depth in E is 100 / 0 / 19 / 0
   (levels 0 / 1 / 2 / 3), in 7B-rp 86 / 0 / 33 / 1, in C 100 / 0 / 20 / 0 (merged scale; ParameterBindingError counted
   at level 2 per the registration, which is why the ordinal shows 20 / 34 where `compila@1` shows 19 / 33). Levels 1
   and 3 are empty or near-empty, so the primary outcome is a binary variable (did / did not execute) wearing four
   labels. Exact per-task agreement on it is 0.73 (E vs 7B-rp) and 0.90 (C vs E), Spearman 0.26 and 0.65. Those
   high agreements come mostly from the 100 tasks that sit at level 0 in both.

**What this does and does not decide.** The pairs measure decoding and build perturbations of the SAME weights, not a
change of weights, so they bound how much of a per-task difference tuned-versus-base could be noise; they do not say
how much of it tuning will cause. Stated plainly: the membership is partly reproducible and partly not, the
reproducible part is the 9 tasks that compile at attempt 1 under all three runs (of 44 that compile in any), and a tuned model's gains will be
measured as movement among the ~100 tasks that currently sit at level 0, where a build change alone moves 5 to 6
tasks each way. The binned analysis is therefore NOT dropped on this evidence, and it is NOT cleared either: its
per-bin counts (bins of 19 / 59 / 42) will carry noise of about the size of a build change, and no per-bin
difference smaller than that can be read. **This is for the operator to rule on**; the rule offered in the request
("stable where success is not stands; also unstable, drop") gives "stable relative to success, unstable in absolute
terms", which it does not resolve. A paired design with the C-to-E build change run as a null comparison inside the
analysis (the tuned-minus-base per-bin change tested against the base-against-base per-bin change) is the use of
this measurement that fits.

## Threshold ladder for the tuned 1.5B, replacing the bare "8 of 120" (2026-10-30, before any training)

Base (F-prime) 0 of 120, Wilson 95% interval 0 to 3.1%; 7B-rp 4 of 120, 1.3 to 8.3%. Recomputed (Fisher's exact,
two-sided; Wilson): the ladder is on the count of successes of the tuned 1.5B over the same 120 tasks.

| tuned count | Fisher vs 0/120 | vs 7B-rp 4/120 | rung |
|---|---|---|---|
| 4 or more | p = 0.12 at 4 | | the point estimate clears the base's upper bound (3.1%): **descriptive only**, intervals overlap |
| 6 or more | p = 0.029 | | **significant against 0/120**, intervals still overlap |
| 13 or more | p = 0.0002 | p = 0.041 (12: 0.067) | **matches the 7B-rp**: significantly above it on Fisher's |
| 16 or more | p < 0.0001 | p = 0.0087 | **non-overlapping intervals with the 7B-rp** (lower bound 8.4% against its 8.3%; 15 gives 7.7%) |

Each rung is reported with its own sentence, and nothing above 4 stands in for the one below it: at 4 to 5, "the
count is above the base's point estimate and not distinguishable from it"; at 6 or more, "distinguishable from the
base by Fisher's exact, with overlapping intervals"; at 13 or more, "distinguishable from the 7B under the same
decoding"; at 16 or more, "the interval is clear of the 7B's". **The headline stays base versus tuned** on the same
model; the 7B rungs are context, never the thesis. The earlier "8 or more" (the tuned interval's lower bound, 3.4%,
clears the base's upper bound) is subsumed: it falls between the second and third rungs and is no longer a headline
threshold.

**Written down now, not after:** 13 to 16 from a base of zero is out of reach for a LoRA on 2,450 examples, and the
expected outcome is a modest or null improvement, honestly reported. A result in 0 to 3 is inside the base's noise
and is not an improvement; 4 to 5 is a hint; 6 or more is the first rung that can carry a claim, and a claim of that
size is "distinguishable from the base", not "competitive with the 7B".

## Control gradients: is the churn structured by adjacency? (2026-10-30, computed from existing runs, before any training)

**The question changed.** With about 10 tasks of expected improvement against 5 to 22 tasks of configuration churn,
"is the improvement large enough to show per bin" has the answer no. The question is whether the CHURN is
structured by adjacency. Neither the repeat penalty nor the server build knows anything about the training
families, so neither should show a gradient across the strict adjacency bins (19 / 59 / 42; `analysis/adjacency_bins.py`,
`bench/adjacency_bins.json`). Data: the three existing runs, `compila@1` as in `analysis/metrics.py`; gained = compiles
in the later configuration and not the earlier one, lost = the reverse. Results in `bench/churn_gradients.json`.
(Computed after the membership table above, so the control results are known; what follows is registered before the
tuned run exists, and the tuned comparison below is fixed by the same code.)

| change | bin | tasks | gained | lost | stayed | churn (g+l) / bin |
|---|---|---|---|---|---|---|
| E to 7B-rp (penalty added) | 0 | 19 | 3 | 2 | 3 | 26% |
| | 1 | 59 | 13 | 2 | 4 | 25% |
| | 2+ | 42 | 6 | 4 | 4 | 24% |
| C to E (build changed) | 0 | 19 | 2 | 2 | 3 | 21% |
| | 1 | 59 | 1 | 3 | 5 | 7% |
| | 2+ | 42 | 2 | 1 | 6 | 7% |

Permutation tests (20,000 shuffles of the bin label against the indicator, correlation with bin score 0/1/2; gained
tested among the earlier configuration's non-compilers, lost among its compilers):

| change | churn | gained | lost |
|---|---|---|---|
| E to 7B-rp | r = -0.02, p = 0.88 | r = -0.05, p = 0.72 | r = 0.10, p = 0.79 |
| C to E | r = -0.13, p = 0.17 | r = -0.07, p = 0.51 | r = -0.23, p = 0.37 |

**Reading.**
1. **Penalty: flat.** Total churn is 26 / 25 / 24% across the bins. The 13 gains in bin 1 are 59% of all gains, but
   that bin is 49% of the tasks and the gained RATE is non-monotone (21 / 25 / 18% of non-compilers): no gradient with
   adjacency.
2. **Build: no gradient detected, not excluded, and its direction is OPPOSITE to a family effect (corrected
   2026-10-31).** Churn is 21% in bin 0 (tasks adjacent to no approved family) against 7% in bins 1 and 2+ (r = -0.13:
   churn FALLS with adjacency), on 4 / 4 / 3 tasks (p = 0.17). A family effect would raise churn in the ADJACENT bins,
   so this runs against the expected signal. The first version of this paragraph said it "points the way a family
   effect would"; that was wrong. Consequence: the control bounds the MAGNITUDE of a gradient that arises with no
   family knowledge whatever; it is not a signed bound, and it does not say how large a gradient in the expected
   direction can be produced by chance. With 11 events in three bins this test cannot see anything short of a large
   gradient; "flat" means not detected at this size, and the report says so.
3. By the rule set for this check, both are usable as negative controls. The limit is stated with it: they would
   miss a gradient of the size the tuned run is expected to produce (about 10 tasks in total), and so can only fail
   the design when large. If the tuned run's churn gradient is smaller than the build control's 21% against 7%, it is
   inside what a build change alone shows.

**Registered for the tuned run (same code, no new choices).** The base-to-tuned `compila@1` change is binned the same
way, gained and lost separately, with the same three permutation statistics. A dose-response claim requires: gained
rate increasing with adjacency (positive correlation, p < 0.05) AND the tuned gained-rate gradient exceeding both
control gradients in absolute correlation (0.05 and 0.07), AND lost showing no matching rise. The comparators are
magnitudes (the controls bound size, not sign). Confirmed by the operator 2026-10-31, with a fourth outcome added.
Every result is reported as exactly one of:
- **Dose-response:** the three conditions above. Sentence: "the tuned model's gain concentrates in the adjacent bins,
  by more than configuration churn alone produces."
- **No structure:** none of the above, and no significant gradient in either direction. Sentence: "no adjacency
  structure distinguishable from configuration churn."
- **Inverse gradient (the wrong direction):** the gained rate FALLS with adjacency (negative correlation, p < 0.05,
  magnitude above both controls), or lost RISES with it. This is NOT the null and is not absorbed into it. Sentence:
  "the change runs against adjacency: either training hurt the tasks adjacent to its families, or the adjacency
  labelling is wrong." It sends the analysis to the labelling (statement-only skill histogram) and to the lost set
  before anything is said about training.
- **Inconclusive:** a significant gradient in the expected direction that does not exceed both controls. Sentence:
  "a gradient in the expected direction, not larger than a configuration change produces."
The count and the bins are not re-cut after the tuned numbers.

**The four-level ordinal is dropped as the primary outcome.** Levels 1 and 3 are empty or near-empty (E 100 / 1 / 19 /
0; 7B-rp 86 / 0 / 33 / 1; C 100 / 0 / 20 / 0), so it is a binary in costume. The primary outcome becomes `compila@1`
gained and lost by adjacency bin. The ordinal section above is superseded as to which outcome is primary; its level
definitions stand for description. `sigma_code` stays the negative control.

**Finding, recorded on its own: the cascade's second layer discriminates nothing at attempt 1, and its one occupant
is not a transpilation failure (corrected 2026-10-31).** "Executed but did not transpile" (level 1) holds **1 of 120 in
E**, 0 in 7B-rp and 0 in C. The occupant is `ising_weighted_maxcut_5q` with `CircuitSerializationFailure`: the QPY
round-trip of a composed library circuit (the instruction-naming instability in "O hash de QPY NÃO é identidade de
circuito", `report-notes.md`), `IndexError: list assignment index out of range`. **Serialization is not
transpilation.** `TranspilationFailure` appears in NONE of the 360 records at ANY attempt (not only attempt 1): the
level has no genuine transpilation failure in it. (The request stated 0 of 120 in both E and 7B-rp; E has one, found
by running it, and it is a different kind of event.)

*Where it is filed:* `validators/static.py` builds the record with `stage="static"` and the `StaticResult` with
`parsed=True, executed=True, transpiled=False` (checked in the source and in the E record at iterations 1, 2, 4 and 5).
So the label lands in the slot that reads "did not transpile" because the QPY round-trip sits inside the static check
after execution; the stage and the flag say transpilation, the cause is serialization.

**Another instance of the stage-and-label mismatch family**, alongside `SyntaxError` absorbing sandbox timeouts, dead
workers and empty responses (`report-notes.md`, the 2026-10 entries on the pool and the empty response). Same shape:
a catch-all slot in the taxonomy receives an event whose cause is something else, and the count in the slot is read as
if it measured the slot's name. Here it is harmless for the numbers (one record, level 1 is not a primary outcome any
more) and is recorded so that the "did not transpile" count is never quoted as transpilation.
