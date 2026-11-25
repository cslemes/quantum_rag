# Composition prompt export plan
Use superpowers:executing-plans with TDD and final independent review.
Spec: frozen2280/120, real attempt1_messages, unchanged baseplanner/retriever; no teacher prompt or retry hints.
Design: new bench/composition/main_export.py only. Verify sealed preparation and consolidated artifact hashes, completeness, metadata and exact split before invoking nodes. Render real attempt1_messages from statement; fence verified completion. Environment identity callback checked before and after calls; runtime caller must supply verified model/index identities. Export fresh directory only, stable order, deficits by ID without replacement. Ready for training remains false until length/GPU preflight. No live runtime CLI in this bounded module; wiring requires fixed base and index environment.
- [x] RED tests for attempt1 rendering/no leakage, frozen membership, node refusal, environment drift, tampered inputs, preview refusal.
- [x] Implement render and validated export; no pinned src edits or paid calls.
- [x] GREEN tests, Ruff, independent review, report outstanding runtime wiring.
Ruling: fail closed on incomplete input; planner refusals produce explicit deficits and no ready flag rather than sampling replacements.

## Verification and closure
RED: missing main_export import observed. GREEN:38 tests (exporter,consolidation,frozen trainer) passed twice; Ruff format/check passed. Independent composition_export_review: no Critical/Important issues in bounded exporter.
Final: minor (deferred): output writes directly to final directory; interruption can leave partial files. Consumers must require completed manifest; retry in fresh directory. Docstring claim about exceptions is broader than filesystem failure behavior.
Runtime wiring remains pending. train image has torch/transformers but no qdrant/fastembed/langgraph/qiskit; app image has retrieval/Qiskit but no torch/transformers. ProjectPython3.11; Dockerfile.trainPython3.12. Do not combine blindly or change active pinned sources.
Collection now settled2399/2400; exporter full-input gate intentionally rejects settled deficit until an explicit deficit-aware path is implemented preserving original split. Design2026-11-19-main-dataset-design.md lines82/92 allows reporting deficits without replacement; target counts must not be claimed achieved.
