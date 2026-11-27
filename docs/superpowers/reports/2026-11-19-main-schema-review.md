# Main dataset reserved-schema review — 2026-11-19

No complete reserved B schema or complete C protocol found in these 24 main contracts. Close this schema-review gate only for the bound files; all other audit gates remain separate.

Independent delegated Codex reviewer /root/main_schema_gate; agent-authored independent review, not human certification or machine-checked universal proof.

Complete reserved-schema exclusion review for the bound 2400-row main candidate; not collection authorization.

This review independently verified 2400 admitted requests, 100 per contract; hashes match the existing offline audit. The existing audit reports 4330 reference checks, no failures and no deficits. It has not been rerun here. No final model inference exists as evidence for this review. No paid calls were made.

## Method and boundaries

Assess semantic action/domain, not schema labels or presence of gate recipes.
Shared primitives are permitted; complete contracts, aliases and padding with spectators are excluded.
Contract review and instance equality audit are complementary: neither is a substitute for the other.
Wire relabeling and zero/identity spectators cannot change support structure, relative phases, diagonal-versus-mixing behavior on the whole authorized domain.

New scalar angles use SHA256(seed=1,contract,index,width) with theta denominator 1000003 and phi denominator 1000033, numerators strictly between 0 and denominator. Product-state theta uses denominator 1009, hence never pi/2. Reused 200 pilot rows retain their original parameters. Decisions bind actual admitted rows; unreviewed degenerate values or broadened catalog domains require re-review.

## Reserved B schemas

### prepare_control

H on one control, RY on a second and CCX to last, from zero: four support strings with a uniform control marginal. S rationales exclude this support/factor structure; R/U/A request entire operators or clean-subspace maps, not this preparation.

### predicate_phase_uncompute

Clean workspace; diagonal exp(i*a*[x0 XOR(x1 AND x2)]) with preserved data, two phase levels. R maps are positive permutations, U and A01-A04/A06 mix data, A05 has three levels. S are preparations. Predicate aliases or unused clean wires do not change these facts.

### permute_transform_unpermute

Cyclic P conjugates RY then CX; conjugation merely relabels its active wires. Absence of spelled-out P is NOT evidence. Its nondegenerate unconditional rotation mixes every basis input and some transitions differ on two wires. R is monomial; U01/U02/U05 and A have inactive identity/diagonal branches; U04 flips at most one wire; U03 independent spectator mixing does not reproduce the RY-followed-CX correlated two-wire action; U06 swap-dependent support differs. S are preparations.

### entangle_phase_disentangle

Exact simplified action exp(i*a*X_0 Z_last), not intrinsically a many-wire primitive: each column cos(a)|x>+i*sin(a)(-1)^x_last|x XOR 1>. Both control branches rotate with opposite signs. R is monomial; conditional U/A have identity branches, U04 has target-dependent diagonal phases, U03 additional disjoint mixing, U06 swap action. A05 diagonal. S domain/preparation differs. Identity spectators cannot restore these missing features.

### two_registers_interaction

From zero: Bell block, independent RY block, then CP and CX; four correlated support strings, including vacuum. R05 is full-domain register arithmetic with no mixing or relative phase. Other R/U/A also do not request this prepared state; S support/separability rationales distinguish it.

### phase_then_graph

Uniform full-support star graph with local phase. S05 uses nonuniform product magnitudes even where path/star graphs coincide; S06 remains product, S01-S04 sparse. R/U/A are transformations. Wire aliases and spectators cannot remove unequal active magnitudes.

### control_then_fourier

Last-to-q0 CX followed by full Fourier on lower register, with all 2^(n-1) lower outputs nonzero and Fourier phases. R has one output per column, U/A specify local or predicate target actions without this conditional Fourier; S are preparations.

### register_product

GHZ-phase on three wires tensor fixed |1> and |+> spectators. Fixed-one support is present regardless of phase. None of S has that factor/support contract; R/U/A are full/partial operators rather than this preparation.

### phase_then_rotate

CP(q0,q2) then cyclic permutation by two: monomial with nonconstant relative phase. All R have constant +1 amplitudes; U/A mixing contracts are nonmonomial, A05 diagonal with target-dependent three levels and no such wire cycle. No S operator contract.

### parity_into_output

Three-data-bit parity XOR into arbitrary output followed by Z of output; signed monomial operator. R has no signs; U/A mixing rotations are nonmonomial; A05 is diagonal and performs no output XOR. A01 uses two-bit parity and arbitrary-angle RX, not signed parity write.

## Complete C families

### amplitude_amplification

Grover/marked oracle plus uniform-state reflection (including grover_explicit): no main contract asks for oracle-reflection iterations or the corresponding one-mark-versus-unmarked amplitude profile. Weighted excitation and cat support are not that full protocol; shared preparation or controlled phase alone is allowed.

### phase_estimation

QPE (qpe_exact_phase): no estimation register carrying controlled powers followed by inverse Fourier, or that full coherent action. Arithmetic/permutations and isolated controlled rotations do not supply complete phase estimation.

### hadamard_test

Hadamard test/real_overlap_test: prepared operand and H-controlled-observable-H interference on a test ancilla are absent. Inspect simplified action too: benchmark prepared state c|00>+s|11> has two active wires, whereas S01 cat has at least three, S02-S04 other support and S05/S06 full support. U/A domains specify different operators.

### swap_test

SWAP test/single_qubit_overlap: prepared pair and H-CSWAP-H on test ancilla, producing symmetric/antisymmetric branches. U06 preserves its control and then rotates target; A06 is a pattern-controlled signed partial exchange with clean workspace. Neither includes test interference even with aliases/spectators. No other main contract requests the complete swap-test action.

## Per-contract decisions

Each contract below was reviewed against all ten B schemas and all four C families above. The common reserved-schema arguments apply alongside the specific rationale.

### S01 — biased_cat_then_relative_phase — pass

Biased cat has exactly two nonzero strings differing on every active wire (at least three); prepare_control and two_registers_interaction have four, register_product has a fixed-one wire and a balanced GHZ block. Hadamard-test reference has only two active wires; adding zero spectators cannot turn these into a three-or-more-wire cat. Bias, full active support and phase survive wire relabeling.

### S02 — weighted_single_excitation — pass

Positive weighted one-excitation support contains every singleton and excludes vacuum. Reserved prepared states contain vacuum (prepare_control, two_registers_interaction, graph, overlap tests) or a fixed-one GHZ-product block with distinct support. No uniform graph preparation or complete algorithm.

### S03 — weighted_double_excitation — pass

Every weight-two string has positive amplitude; no vacuum or other weight sectors. Reserved four-support interacting-register state includes vacuum; GHZ-product includes weights one and four. Wire permutations and zero spectators preserve these weight/support distinctions.

### S04 — vacuum_plus_single_excitation — pass

Vacuum plus all singletons has no higher-weight strings. prepare_control includes a weight-three string and two_registers_interaction includes correlated multi-excitation strings; register_product excludes vacuum. Nonzero weights prevent loss of this distinction.

### S05 — nonuniform_product_then_path_cz — pass

All amplitudes are nonzero but magnitudes are product-biased: each theta_j is in (0,pi) and is not pi/2 (odd denominator 1009). CZ changes signs only. phase_then_graph has equal magnitudes on all active basis states. This invariant survives wire permutations, global phase and zero spectators. Path versus star is NOT sufficient: at n=3 they are isomorphic. Both share graph entangling primitives, but the complete uniform graph-state contract is absent.

### S06 — product_ry_then_local_rz — pass

Tensor product of locally biased, phased states remains separable; reserved prepared B states have nontrivial correlated entanglement at benchmark parameters. It is not phase_then_graph because magnitudes are nonuniform and no graph correlations arise. This is a state preparation, not the reserved operator compositions.

### R01 — xor_then_cyclic_permutation — pass

Full-domain positive permutation x -> rotate(x XOR mask). Shares permutations and benchmark-A affine primitive; no relative phase, rotation mixing, inverse conjugation contract or prepared registers.

### R02 — triangular_affine_then_xor — pass

Invertible lower-triangular GF(2) mixing then nonzero XOR is a positive computational-basis permutation. No relative signs/phases or continuous mixing; complete B compositions require those or a state-preparation domain.

### R03 — modular_add_then_xor — pass

Modular translation then XOR is a positive permutation over arbitrary inputs. Carry operations do not constitute a reserved prepared-state/register-interaction contract; no reserved rotation/phase/Fourier action.

### R04 — controlled_add_then_data_rotate — pass

Conditional modular addition and data-wire rotation preserve q0 and map each basis input to one output with amplitude +1. Neither Fourier mixing nor phase-then-rotate is present; sharing a permutation is permitted.

### R05 — scaled_register_add_then_xor — pass

Preserves original lower register a during b <- b+multiplier*a, then masks the concatenated result; invertible on all inputs. two_registers_interaction instead prepares a Bell pair and independent RY block from zero, then applies CP and CX. Arithmetic dependence between arbitrary registers does not reproduce that complete preparation. No phase or superposition mixing.

### R06 — odd_multiply_then_xor — pass

Odd modular multiplication then XOR is a positive permutation; invertibility follows from odd multiplier modulo 2^n. Not the reserved mixed RY/CX conjugate, signed parity output, or controlled-phase permutation.

### U01 — controlled_ry_then_spectator_rz — pass

CRY target has an identity control-zero branch, followed by independent spectator RZ. Reserved conjugated RY then CX rotates unconditionally and can flip a second bit; spectator phase is not that entangling action. Not a prepared state, predicate-only diagonal phase, or complete Hadamard test.

### U02 — controlled_rx_then_target_rz — pass

CRX then target RZ mixes target only when control is one. Control-zero branch is diagonal; reserved permute-transform-unpermute mixes every input and changes two-wire support in some branches. Not predicate phase because target mixing remains.

### U03 — mixed_control_ry_then_spectator_rx — pass

Mixed (0,1) predicate controls RY and an independent wire undergoes RX. Distinct active wires and control truth table survive relabeling; independent RX does not supply Fourier or the RY/CX entangling sandwich. No complete overlap or estimation protocol.

### U04 — controlled_rz_then_target_rx — pass

CRZ followed by RX has mixing on target for both control values and target-dependent phases when controlled. Unlike unconditional RY followed by CX, each transition flips at most one fixed wire; unlike entangle-phase-disentangle it is not exp(i*a X_j Z_k): its diagonal coefficients depend on both control and target. CRZ is not CP.

### U05 — two_controls_shared_target_rx_ry — pass

Two independently controlled RX/RY share one target, preserve both controls, and have an identity (00) branch. Reserved permute-transform-unpermute has unconditional mixing; entangle-phase-disentangle has opposite-sign rotations in both branches, not an identity branch. No complete predicate-only phase or parity-write action.

### U06 — controlled_swap_then_target_ry — pass

Controlled SWAP then local RY preserves the control in the computational basis and acts on arbitrary inputs. Full SWAP test has opening/closing H on the control and interference of swapped/unswapped prepared states; its H-CSWAP-H action does not preserve control computational sectors. RY on a target cannot replace these H operations under wire relabeling. CSWAP is a shared primitive only.

### A01 — parity_rx_target_clean_ancilla — pass

Parity of two bits controls RX on an arbitrary data target, with clean workspace. Active odd branch mixes target, even branch is identity. Reserved predicate-phase preserves all data and only phases x0 XOR(x1 AND x2); parity_into_output writes three-bit parity into an arbitrary target then Z, a signed monomial operator. Clean ancilla alone does not make contracts equal or prove actual uncomputation usage.

### A02 — and_ry_clean_ancilla — pass

AND on predicate bits controls nondegenerate RY of data target; nonmatching branches are identity, matching branches mix. This differs from a diagonal predicate phase and from signed deterministic parity output; distinct predicate and coherent target action both matter.

### A03 — or_rx_clean_ancilla — pass

OR controls nondegenerate RX of data target. Inactive all-zero branch is identity; active branches mix, unlike predicate-only phase and parity XOR plus Z. No full Hadamard/SWAP interference protocol.

### A04 — exact_weight_ry_clean_ancilla — pass

Internal exact-weight predicate controls RY, with 1<=k<m. It has both satisfying and nonsatisfying inputs and mixes a separate arbitrary target. No diagonal predicate-only phase or deterministic parity write; clean workspace is restored.

### A05 — threshold_rz_clean_ancilla — pass

Most important diagonal case: on clean subspace phases are 1 for false threshold and exp(-i*theta/2), exp(+i*theta/2) for true threshold with target 0,1. For reviewed nondegenerate 0<theta<pi these are THREE distinct phase levels. predicate_phase_uncompute has TWO (1,exp(i*a)); relabeling/global phase/identity spectators preserve number of levels. Thus this is not that reserved diagonal contract despite compute/phase/uncompute implementation. Not parity_into_output because no bits are written.

### A06 — pattern_exchange_rotation_clean_ancilla — pass

Pattern controls E(theta) on |01>,|10>, preserving |00>,|11> and restoring ancilla. E has antisymmetric off-diagonal signs, unlike SWAP, and generic reviewed theta mixes instead of deterministically exchanges. No opening/closing control Hadamards or prepared-state overlap interference. Predicate and target roles remain distinct under renaming; sharing controlled exchange does not implement full SWAP test.

## Limitations and remaining gates

- Independent agent judgment is not a formal proof of all arbitrary parameter/function equivalences. The complete-schema classification is tied to the definitions in this benchmark and reviewed catalog.
- Instance auditor covers pure states and computational-input partial isometries through eight qubits, permutations/injections both width directions, zero state spectators and zero/arbitrary identity transform spectators, equal/nested authorized domains, one global phase. Incomparable domains, arbitrary basis changes, channels and distributions are outside its scope.
- Spectator arguments do not license preparing arbitrary hidden states or imposing new target eigenstates: A targets remain arbitrary coherent data. Changing their domain can turn controlled rotations into predicate phases and is outside this approval.
- No model final inference, final completions, student accuracy, teacher quality, training outcome, paid collection or broad diversity certification is inferred.
- Four reserved C families are understood as complete benchmark protocols, not any conceivable algorithm that can be embedded into unrestricted arbitrary gates.
- Clean-ancilla functional correctness does not establish that a teacher actually used compute/uncompute; training coverage remains a separate requirement.
- Offline audit is referenced as existing evidence, not rerun by this reviewer. Its counts and bound hashes are independently checked during report creation.

Remaining gates: lexical recalibration, main collector integration and aggregate budget, training split, pre-collection freeze and authorization under existing budget controls, teacher quality and actual compute/uncompute coverage before training.

This report does not mutate audit.json, authorize paid collection, approve the training distribution, or supply a human proof. Changes to these hashes require revalidation.

## Bound SHA256 hashes

- docs/superpowers/specs/2026-11-19-main-dataset-catalog.json: 305009f17db7771c83c8a533c02c4a0afb6aef1e2fb09644fcf7725a7f9ec4b1
- bench/composition/catalog.yaml: 5a1784b27784f5a7b9ab068d7416247fb636a743d85a22d2717473c17576aa7a
- bench/composition/parameters.json: 0f9c805a323a800537ab42887e5437d6fefa91c94e2f85c2790f0465368f863e
- bench/composition/builders.py: 563b78062d4ab80693d94dfa27af8651fab722b0e8e997088bfa611972f1ee8f
- bench/composition/main_requests.py: b1a91caea91ee5df85f02f7ba1335fc6ea9dd5b4121792a65384b6f56cd274ae
- results/composition-main-offline-v2/admitted.jsonl: b21c9595d4a3adcb9120d8c1018cb988988996d46eeabdbe0dcacfe4030e627d
- results/composition-main-offline-v2/audit.json: 2497a20a028b6ead22da3cb7bc036f73b3081a00f7275f7c02f1b7d9768e0370
