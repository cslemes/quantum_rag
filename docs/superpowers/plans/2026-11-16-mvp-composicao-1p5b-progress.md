# SDD ledger - plan: docs/superpowers/plans/2026-11-16-mvp-composicao-1p5b.md

Workspace: C:/Users/cris/.codex/worktrees/9eb9/Quantum-RAG
Base: 9750a14. Managed worktree, detached HEAD. Original changes remain in D:/Projects/Quantum-RAG.

Authorization: local preparation only; no OpenRouter calls or training.
Baseline: original workspace report + contract suite, 58 passed. Worktree baseline plus schema tests, 66 passed.
Task 1: contracts implemented; red observed (missing module), green 8 tests plus 58 regression tests. Protocol remains draft, identities and partitions empty until catalog freeze; not runnable experiment configuration.
Task 2: pending catalog and overlap audit.
Task 3: subspace comparator in progress, red observed; catalog builders/references pending.
Tasks 4-10: pending.

Ruling: start with independently testable subspace comparison before catalog builders; prevents column-wise phase blindness and does not choose benchmark instances.
Ruling: do not copy all dirty files into the worktree. Prompt correction and its tests must be brought in explicitly before generator integration, preserving source provenance.
Ruling: no commits until the initial preparation diff is reviewed; source checkout has staged unrelated changes, so never use its index.
Interface audit: EvaluationTask holds PublicTask and private oracle; runner consumes only PublicTask; scorer consumes EvaluationTask. Protocol is shared by runner and dataset generation. Subspace comparator receives selected input columns and all output rows.

Verification: 72 tests passed (schema, subspace, report and contracts); one existing LangGraph deprecation warning. Ruff fixed two import-order issues and formatted four files. No paid API calls or training. Subspace component verified; task 3 as a whole remains pending. Catalog, role isolation, full oracle verification and dataset pilot remain pending.

2026-11-17: Task 4 implemented. LiveServices accepts optional planner_llm/generator_llm/critic_llm with explicit None fallback. route_after_planner and graph terminate aborted without downstream calls. Red: 2 failed/1 passed (real downstream invocation and missing role constructor). Green: 61 passed (roles, routing, malformed planner, contracts). Existing LangGraph warning only. Ruff formatting applied and lint checked. No OpenRouter calls or training. Ruling: task 4 proceeded independently of catalog because it fixes a known defect without choosing evaluation instances. Other pending tasks unchanged.

2026-11-17: Task 2 partial: Catalog contract validates 90 task slots, exact partition coverage/counts, group consistency, five reserved B schemas and two C families of ten; development cannot share final reserved schemas/families. audit_partitions refuses missing training provenance and reports reserved family/schema and normalized verbatim statement matches. RED import failure then 17 tests passed. Legacy inventory records train-v3 SHA256 and 2395 rows across seven families; every row lacks schema_id. This inventory is NOT semantic or lexical-near-duplicate clearance. No catalog instances frozen yet. Ruling: load_catalog returns Catalog rather than list, because partition metadata is necessary for audit; downstream tasks must consume catalog.tasks explicitly. Builders/oracles, actual catalog, semantic duplicate checks, inference client, blind runner and pilot remain pending.

2026-11-17: Concrete catalog authored: bench/composition/catalog.yaml (90 tasks), CATALOG.md (readable full statements), parameters.json and deterministic build_catalog.py. 60 test / 30 dev, A/B/C counts 20/20/20 and 10/10/10. 18 catalog/schema/partition tests pass; Ruff clean. SHA256 1415324d01008a2a8cc2f4d2a1658c69c6f92b5ecceededc1a35d72ff9c45e4c. No reference QPY files built, no semantic duplicate clearance, NOT frozen for evaluation. QPE exact-phase tasks assess final state only and permit direct preparation; do not claim proof of QPE algorithm synthesis. A known-skill controls are not all 2-3-skill compositions; B carries compositional claim. Changed dev A widths and Fourier direction to avoid identified repeated instances. Next: independent reference builders, semantic overlap and mutation checks, review QPE task strength before freeze. No paid calls/training.

2026-11-17: Task 3 advanced. builders.py provides Qiskit constructions and separate NumPy expected actions for all 90 requests. Tests compare all valid-input columns with one shared global phase and isometry. Found/corrected one Grover marked index outside 3-qubit range (11 -> 3); catalog regenerated before freeze. verify.py exported 90 QPY references with round-trip checks and SHA256s, verification.json: no reference mismatches, no duplicates among equal-width/equal-contract/equal-valid-input tasks. 1008 output X/Z mutations: 898 detected, 110 equivalent; every task has detected mutation. This does not cover all sign/order/control faults or cross-width embeddings; frozen remains false. 26 focused tests passed; Ruff clean. Catalog SHA256 5ab3e25313b75999097aa29f8fd6e40c100977d59602729570173af2a91a85af. References exist now; report replaces prior missing-reference status. No API calls/training. Remaining: targeted mutation coverage and scientific review/QPE strength, training overlap, runtime/pilot tasks.

2026-11-17: QPE contract strengthened to the full unitary on every input, without target initialization. Direct output preparation rejected by regression test. All 90 references regenerated and checked against independent actions and QPY round trips; no duplicates in declared scope. Targeted control/target, angle-sign and adjacent-order mutations added with equivalent variants recorded. 1557 mutations checked, 1099 detected; targeted detections by category {'order_swap': 66, 'angle_sign': 53, 'control_target_swap': 22}. 29 focused tests passed; Ruff clean after formatting fixes. Training audit processed all 2395 rows: two semantic overlaps (18d90a5e5350b078/test_a_08, 2d71f8a14524bd33/test_a_04), zero identical statements among compared circuits, 98 unresolved reset circuits. training_exclusions.json conservatively lists 100 IDs; original dataset untouched. This manifest is not yet wired to a training pipeline. Audit status remains incomplete: reset circuits, missing schema provenance, and cross-width embeddings prevent clearance. No paid calls or training. Catalog hash 5a1784b27784f5a7b9ab068d7416247fb636a743d85a22d2717473c17576aa7a. Frozen remains false.

2026-11-17: Historical audit expanded. Coherent Kraus comparison resolves all 98 initialize/reset cases (zero additional equal-width matches). Registry join and generator-template reproduction recover all 2395 statements/parameter identities, with source hashes. Cross-width audit performs 3168433 order-preserving embeddings, finds four additional QFT overlaps in test_a_04; 68 source circuits exceed eight qubits and remain quarantined. Consolidated exclusions: 6 confirmed + 68 unresolved = 74 IDs. 41 focused tests pass, Ruff clean. Ruling: keep audit capacity at eight qubits and report larger historical rows as unresolved; do not infer absence of overlap. Source generation provenance is recovered but reserved composition-schema exclusion is not certified. Arbitrary wire permutations/change of basis are outside this audit. Catalog stays draft; no external calls or training.

2026-11-17: Tasks 5/6 implemented at interface level: lazy local-only TransformersClient bf16 greedy, artifact+implementation+version cache identity, context refusal, explicit finish reason, unload; PublicTask-only runner through build_live_graph oracle=None with caps and call/candidate accounting; separate state/unitary/subspace scorer. Original full-statement prompt correction brought explicitly with RED test observed. GPU smoke passed on existing ft-v2 merged weights: RTX3070, 3100458496 bytes allocated, 24 input / 2 output tokens, no cache, 1.20s generation; only short context validated. Offline local tenacity copy supplied missing training-image dependency. Runtime review by /root/runtime_review: operational loading/transfer/context exceptions Important, all four RED then GREEN through real graph. Cache-identity test isolated configuration variables. Final: minor (deferred): authoritative public n_qubits still relies on planner in live validation, while offline scorer enforces catalog width; completed_unverified must not be treated as correct. Ruling: preserve historical Ollama profile versions (0.40.8 vs 0.40.15); isolated preexisting profile-equivalence test remains failing, unrelated to bf16. Final targeted/broadened regression 154/155 passing, sole historical-profile failure recorded in local_validation.json; Ruff clean. No final benchmark inference, paid calls, or training. Detailed report: docs/superpowers/reports/2026-11-17-composicao-auditoria-runtime.md. Remaining: long-context smoke, final schema/data exclusion controls, pilot pipeline and tasks 7-10; no freeze or integration.

2026-11-17: Long-context capacity validated offline on RTX3070/ft-v2 bf16. Natural-stopping inputs 4092, 8192, 14332 tokens all passed. Separate forced-capacity probe produced exactly 2048 new tokens after 14332 inputs (16380 total), peak allocated 4462487552 bytes / reserved 4745854976, 76.10s; min_new_tokens is capacity-only, not accuracy evaluation. No final tasks exposed. Ruling: historical profile pins remain unchanged; evidence in generator_profiles.yaml and commit e153044 proves the F-prime test premise became stale after deliberate re-pin. Updated test to assert both actual pins and retained generation-setting equality; explanatory comments only in YAML. This supersedes the earlier decision to leave the stale test failing. Latest regression 155/155 passed; Ruff clean. Report updated. Pilot preparation, schema exclusion controls, and tasks 7-10 remain; no paid calls or training.

2026-11-18: Task 7 preparation advanced, NOT complete. Added pilot.py:200 proposed requests/4 skill groups50each with Qiskit references and independent NumPy actions; pilot_preflight.py structural, equal-width nested-domain semantic and uncalibrated lexical diagnostic; scripts/composition_dataset.py dry-run-only export, existing-directory refusal, no teacher client/API. First proposals exposed two reserved equivalences (pilot_a322ee3d2be9d7c9/test_a_02, pilot_8ea0cc899876acfc/test_a_06). Ruling: before collection constrain reversible proposals to widths4–8, shift+1, masks1–10; new proposals pass implemented checks. Complete schema/diversity and cross-width clearance remain open. Review /root/pilot_review found Windows newline/hash mismatch; RED reproduced, GREEN with write_bytes and artifact hash assertion. Final: minor (deferred): record separate parameters.json hash before freeze. Nine new tests pass; broader189 tests:181pass/8fail from historical GateStale and calibration hash mismatch, documented rather than bypassed. No historical dataset/gate/reference changes. Draft requests/preflight/validation at bench/composition/pilot-v1-draft; details docs/superpowers/reports/2026-11-18-piloto-preparacao.md. No API calls, completions or training. Next: lexical calibration, schema/diversity and cross-width reviews, historical test-fixture alignment, collection/resume/spend/completion-validation pipeline.

2026-11-18: Historical export/calibration failures resolved. Root cause proven: core.autocrlf=true translated six VQE JSON oracle files from Git LF to working-tree CRLF; raw hash 43e7c409... returns to historical 34d57a45... with LF. Added scoped .gitattributes rule /bench/oracles/*.json text eol=lf and restored LF bytes; no oracle content, stored calibration, registry or GateStale logic changes. Export test now requires full registered statement before Requirements. Verification: 25/25 export/gate tests passed; expanded selection 186/186 passed, Ruff passed, exact test_files recorded in pilot-v1-draft/validation.json (selection differs from prior 189). No paid API calls/training. Task 7 remains partial: lexical calibration, schema/diversity, cross-width/permutation audit, parameters digest, collection/resume/spend/completion validation remain.

2026-11-18: Task 7 audit advanced. Added development-only token-Jaccard calibration with same-schema proxy labels, full pair provenance and review-only semantics. Threshold 0.8596491228070176; no semantic paraphrase clearance. Added exact full bit-permutation+XOR wire-relabeling audit (entire-matrix eligibility and witness verification), including within-pilot duplicates. Found 10 catalog overlaps in original draft, none lexically flagged; original requests/preflight preserved and review-2026-11-18.json records findings. Ruling: revise 50 reversible requests by deterministic canonical masks, exact exclusion and round-robin widths; record pool/exclusions/selection in pilot_permutation_selection.json, no model-performance selection or final-catalog edits. New pilot-v2-draft:200 requests50/group, no overlaps/duplicates in declared scope, SHA256 69cbec8137441b9b0dfb23a3d5d12751f0108fcbbea076eb64f399cfe7ddedf4. Added parameters.json hash to preflight. RED observed for missing modules and internal duplicate report, GREEN17 focused tests then194/194 expanded tests, Ruff passed. Four schemas remain narrow, schema review preliminary; cross-width/general wire permutations and independent paraphrase validation still open. Collection/resume/spend/completion validation remain; no API calls/training/freeze. Report: docs/superpowers/reports/2026-11-18-piloto-auditoria-v2.md.

2026-11-18: Independent delta review /root/pilot_review found no Important bugs or omitted scientific limitations. Confirmed wire conjugation, mask mapping, dev-only calibration, selection manifest, artifact hashes and preserved drafts. No further code changes after194/194 validation.

2026-11-18: All pre-collection technical pendencies closed for diagnostic pilot. Semantic audit completed 37900 pairs, no overlaps/duplicates/failures within declared computational-domain scope, all wire injections and cross-width spectator embeddings. Added necessary zero-input anchor magnitude filter after profiling showed factorial enumeration of impossible pairs; RED performance regression then GREEN; audit 4.658s. Development lexical corpus30positive/30negative reviewed, recall1/FPR1 descriptive; flags adjudicated by semantic and complete-schema reviews (including both dev/final B). New collection.py implements explicit finite authorization beforeclient, durable reservation/completion/validation, no transport retry, cacheaccounting, max_price cap, identity/provenance/truncation guards, coherent channel checks and rich export/metrics. New preparation.py seals audited inputs and code dependencies; live quote recheck via budget.py. Review /root/pilot_review Important findings: duplicate skill_group keyword and stale semantic helper hashes, both RED then GREEN. Final regression 243/243, Ruff pass; offline real-sandbox four-group collector and resume smoke pass. Bundle bench/composition/pilot-ready-v1 sealed, ready_for_paid_collection=true, authorization_granted=false. Public quote maximum .6/2.4 USD/Mtok;600calls maximum50.50368USD; proposed authorization51USD. No paid calls/training. Task7 implementation/preparation ready; actual200 teacher completions and downstream tasks8-10 await authorized collection/results, not marked complete. Report docs/superpowers/reports/2026-11-18-piloto-pronto-coleta.md.


## 2026-11-19 — teto autorizado e coleta iniciada
- Usuario autorizou teto total de US$10 e pequena margem nas tarifas.
- Ruling: margem operacional de 20%: entrada <= US$0.042/M, saida <= US$0.18/M; max_price aplicado por chamada, destilacao obrigatoria preservada. Sem rota elegivel, interromper.
- Pacote vigente: bench/composition/pilot-ready-v2; substitui pilot-ready-v1 para coleta. Limite calculado 600 chamadas: US$3.7804032; US$10 e autorizacao, nao gasto.
- Teste de tarifas RED (parametro inexistente) -> GREEN. 50 testes de orcamento/preparacao/coleta/CLI passaram; suite de orcamento ampliada 9/9; lint corrigido.
- Coleta iniciada em results/composition-pilot-v1, container quantum-composition-pilot-v1, .env original montado somente leitura. Primeira requisicao reservada; resultado/custo ainda pendentes. Nao reenviar requisicao de resultado desconhecido.


Coleta interrompida por HTTP 429 upstream na segunda chamada. {"status": "interrupted_upstream_429", "completed_calls": 1, "accepted": 1, "reported_cost_usd": 0.000369805, "authorization_usd": 10, "price_caps_usd_per_mtok": [0.042, 0.18], "unreconciled_requests": ["pilot_004e1ce5de00ec46:0"], "note": "Second request returned HTTP 429 upstream rate limit. No automatic resend. Journal preserved; reconciliation required before resume."}


## Retomada 2026-11-19 — tratamento explicito de HTTP 429
- Causa: _SingleCall deixa TransientProviderError escapar; reserva permanecia sem desfecho mesmo com resposta HTTP 429 conhecida.
- Teste novo RED -> GREEN: 429 interrompe com registro duravel, proxima tentativa retoma sem repetir resposta aprovada. Timeouts e resultados desconhecidos continuam bloqueados.
- 52 testes relacionados passaram; apos ajuste do prompt de retomada, 24 testes do coletor passaram; Ruff passou.
- Ruling: recusas 429 consomem uma tentativa e uma reserva maxima conservadora, nao sao erros de solucao nem gasto confirmado. Limites originais de 3 tentativas/600 chamadas/US$10 permanecem. Custo: indisponibilidade pode deixar pedidos incompletos.
- Migracao auditada em results/composition-pilot-v1/recovery-2026-11-19/migration.json, com copias integrais de configuracao e journal anteriores. Somente hash de collection.py mudou entre pacotes; identidade do professor, dados e parametros cientificos preservados.
- Pacote atual pilot-ready-v3. Segundo pedido retomado; primeira resposta aprovada preservada. Reserva nao confirmada US$0.006300672; gasto confirmado anterior US$0.000369805.


Retomada em execucao: {"observed_at": "2026-11-19T14:37:46.320558+00:00", "status": "running", "accepted": 61, "target": 200, "confirmed_usd": 0.020923413, "reserved_unconfirmed_usd": 0.006300671999999999, "authorization_usd": 10, "container": "quantum-composition-pilot-v1", "prepared": "bench/composition/pilot-ready-v3", "note": "Snapshot only; live journal and final collection_summary.json supersede this record."}


## Correcao de provider_error e retomada supervisionada
- Causa confirmada por teste RED: call_teacher preservava detalhes/provenance, mas collection descartava ambos quando response=None.
- Correcao: persistir outcome_detail/outcome_reason/provenance, registrar custo desconhecido como reserva; provider_error nao conta como erro de solucao. Falha acima do custo reservado continua bloqueando; resultados desconhecidos nao sao reenviados.
- Validacao: 53 testes passaram; Ruff passou.
- Migracao auditada em recovery-provider-error-2026-11-19; journal e configuracao originais preservados. Detalhes perdidos da chamada antiga permanecem explicitamente indisponiveis; reserva integral mantida.
- Pacote vigente pilot-ready-v4. Supervisor retoma somente saida 2 com halted rate_limited/provider_error, aguarda 60 s e para apos repeticao sem progresso. Demais erros param para analise. Limites de 3 tentativas por pedido, 600 chamadas e US$10 continuam no coletor.


Correcao contabil: o total anterior US$0.020923413 incluia uma reserva nao confirmada. Eventos reconciliados devem ser deduplicados por request_id. Snapshot atualizado: {"status": "running", "accepted": 68, "confirmed_usd": 0.017419195999999998, "reserved_unconfirmed_usd": 0.012601343999999999, "container": "quantum-composition-pilot-supervised", "authorization_usd": 10, "note": "Snapshot; see supervisor_status.json and live journal for latest state. Previous 0.020923413 included one unconfirmed reservation and was not all confirmed spend."}


## Bloqueio por tarifa — 2026-11-19 17:44 UTC
- Coleta parou apos 89 respostas aprovadas. Chamada pilot_086869b578bddf90:0 recebeu HTTP 404, No endpoints found that satisfy the max price for this request. Detalhes agora preservados no journal.
- Cotacao publica atual em quote-after-404.json confirma ZERO rotas com entrada <=0.042/M e saida <=0.18/M. Nao e falha de solucao.
- Alternativa preparada offline: pilot-ready-v5-proposed, entrada <=0.042/M, saida <=0.25/M, rota listada Particle AI; maximo 600 chamadas US$5.2104192. Mantem teto total US$10 e exigencia de destilacao. Compatibilidade real da rota so se confirma na API.
- Nao migrado nem executado: aguarda concordancia com aumento do limite de saida antes fixado em 0.18/M. Registros e respostas existentes preservados.


## Tarifa de saida aprovada e retomada

{"reason": "Explicit user approval: output cap .25/M, input .042/M, total ceiling $10 unchanged", "changed_sources": ["bench/composition/collection.py", "bench/composition/teacher_quote_cheap.json", "results/composition-pilot-v1/quote-after-404.json"], "original_config_sha256": "ca5ab8f4d22e4ba2e49244e8a6da2e052b85f791fccf2b471e07dd4781c13722", "new_config_sha256": "7f8cd086442acbcf8461270235462db97a7e53442d3be49ceddc36c550bea513", "prepared": "bench/composition/pilot-ready-v6", "tests": "54 passed", "old_provider_options": {"enforce_distillable_text": true, "max_price": {"prompt": 0.042, "completion": 0.18, "request": 0}}, "new_provider_options": {"enforce_distillable_text": true, "max_price": {"prompt": 0.042, "completion": 0.25, "request": 0}}, "scientific_parameters_unchanged": true}

89 respostas existentes preservadas. Recusa por preco conciliada com reserva integral e evento original preservado. Nenhum treinamento iniciado.


## Rota Flex explicita

{"reason": "Select explicitly the approved Flex price endpoint; no tariff increase", "changed_sources": ["bench/composition/budget.py", "bench/composition/collection.py"], "original_config_sha256": "7f8cd086442acbcf8461270235462db97a7e53442d3be49ceddc36c550bea513", "new_config_sha256": "1d4a49dbaada37f19187f13cc49f5b14479a6c81b81e3d07475ef8d31427eccd", "prepared": "bench/composition/pilot-ready-v7", "tests": "55 passed; Ruff passed", "provider_options": {"enforce_distillable_text": true, "max_price": {"prompt": 0.042, "completion": 0.25, "request": 0}, "only": ["particle-ai/us/flex"], "allow_fallbacks": false}, "scientific_parameters_unchanged": true, "documentation": "https://github.com/OpenRouterTeam/docs/blob/main/guides/routing/provider-selection.mdx"}

A cotacao de 0.25/M correspondia a service_tier=flex; o roteamento padrao a excluia. Corrigido com slug particle-ai/us/flex. A chamada recusada foi conciliada mantendo reserva integral.


## Rodada encerrada: 198/200

# Piloto de composicao — resultado da rodada

Rodada encerrada com **198/200 exemplos aprovados**, sem solucoes reprovadas e sem truncagens. O alvo de 200 ainda nao foi atingido: dois pedidos do grupo 2 esgotaram tres tentativas exclusivamente por falhas de infraestrutura.

| Grupo | Aprovados | Alvo |
|---|---:|---:|
| 1 | 50 | 50 |
| 2 | 48 | 50 |
| 3 | 50 | 50 |
| 4 | 50 | 50 |

- Chamadas: 209; respostas validaveis: 198; falhas de infraestrutura: 11.
- Gasto confirmado: USD 0.04847904.
- Reservas nao confirmadas: USD 0.07169075.
- Total contabilizado conservadoramente: USD 0.12016979; teto autorizado USD 10.
- Tokens reportados nas respostas: 50492 entrada / 255195 saida, incluindo raciocinio.
- Nenhum cache hit. Nenhum treino iniciado nem teste final executado.
- Arquivo exportado: results/composition-pilot-v1/accepted.jsonl.
- SHA256: a11fae8596b0674d6913040ca1e55cbe5ffbf69a155720b083da94b73a5a158f.

## Pedidos pendentes

- pilot_84f3a1f6d86da1cf: rate_limited, rate_limited, rate_limited.
- pilot_e1fd452a09ff986a: rate_limited, rate_limited, rate_limited.


Relatorio: docs/superpowers/reports/2026-11-19-piloto-resultado.md. Alvo 200 permanece incompleto por dois esgotamentos de infraestrutura; nenhum treino iniciado.


## Recuperacao de infraestrutura dos dois casos sem candidato

Ruling: a especificacao limita a tres os candidatos/reparos do protocolo cientifico; as seis recusas HTTP 429 destes dois casos nao produziram candidatos. Recuperacao suplementar separada com uma chamada por caso, sem alterar a rodada original e sem usar avaliacao final. Autorizacao existente de USD 10 cobre a alocacao de USD 0.02; custo maximo calculado USD 0.017368064. Limites originais do coletor preservados.

{"parent_bundle": "bench/composition/pilot-ready-v7", "parent_manifest_sha256": "c57968a798ad9d07155be5a5768a3d1d55591a1ae0724634621022d5f82b01d6", "parent_report_sha256": "3a85a0e46e35d4933ec0be86e6279d552f94c2eb8359e53ec56e63fa3b0b5816", "parent_accounted_usd": 0.12016978799999996, "allocation_usd": 0.02, "aggregate_authorization_usd": 10, "reason": "Infrastructure-only supplement: six explicit HTTP 429 responses, no generated candidates for these two tasks. Original three-call round retained without alteration.", "request_ids": ["pilot_84f3a1f6d86da1cf", "pilot_e1fd452a09ff986a"]}


## Piloto completo: 200/200

# Piloto completo: 200 exemplos verificados

**200/200 pedidos com resposta aprovada**, 50 por grupo. As 200 respostas recebidas passaram pelos oraculos; nenhuma solucao foi reprovada e nao houve truncagem.

A rodada original permanece com 198/200. Dois pedidos sem candidatos, ambos com tres recusas HTTP 429, foram recuperados em suplemento separado, com uma chamada cada. Isso e uma excecao operacional documentada ao limite de chamadas da rodada; nao se deve descrever a coleta completa como tendo no maximo tres chamadas por pedido.

| Medida | Resultado |
|---|---:|
| Chamadas totais | 211 |
| Respostas verificadas | 200 |
| Falhas de infraestrutura | 11 |
| Gasto confirmado (USD) | 0.049404026 |
| Reservas nao confirmadas (USD) | 0.071690752 |
| Contabilizacao conservadora (USD) | 0.121094778 |
| Teto autorizado (USD) | 10 |
| Tokens de entrada reportados | 50950 |
| Tokens de saida reportados, incluindo raciocinio | 258840 |
| Esquemas distintos | 4 |

## Artefatos

- Dataset: results/composition-pilot-complete-v1/accepted.jsonl
- Manifesto: results/composition-pilot-complete-v1/manifest.json
- Origem por exemplo: results/composition-pilot-complete-v1/lineage.json
- SHA256 do dataset: 3fb6841666b5dd78ad0ab6b711eced32db8fa74cd2f04c2adfaa22b8eb6252b1
- Journals originais em results/composition-pilot-v1 e results/composition-pilot-recovery-v1.

Conferencia: exatamente os 200 IDs auditados; nenhum ID duplicado; 50 por grupo; metadados e enunciados originais preservados; hashes das exportacoes de origem conferidos. As reservas nao representam cobranca confirmada. Todos os custos das duas execucoes entram no mesmo teto de USD 10.

## Proximo passo

Definir e auditar a distribuicao do conjunto principal, inicialmente cerca de 2400 exemplos, com maior diversidade de esquemas e composicoes permitidas. Nao basta repetir os quatro esquemas do piloto. Preservar as exclusoes completas de B/C e a separacao entre treino, validacao interna, desenvolvimento e teste.

O professor demonstrou capacidade e custo viavel neste piloto. O resultado nao mede a capacidade do aluno de 1,5B nem generalizacao a circuitos arbitrarios. Nenhum treino foi iniciado e nenhum teste final foi consultado.



## Catalogo principal candidato e revisao

24 contratos candidatos x 100 = 2400, 600/grupo; reuso de 200 e 2200 novos. Desenho: docs/superpowers/specs/2026-11-19-main-dataset-design.md. JSON formal e builder review ao lado. Revisao independente encontrou capacidade insuficiente de A06, corrigida antes de coleta com troca parcial parametrizada. Matriz de habilidades e politica de 3 envios/custo agregado explicitadas. Auditorias funcionais e geradores ainda pendentes; nenhum gasto novo ou treino nesta etapa.

## Conjunto principal: auditoria offline concluida
Geradores, oraculos independentes, referencias Qiskit e auditoria implementados. Resultado v2: 2400 pedidos admitidos (100/contrato, 600/grupo), 200 reutilizados e 2200 novos; sem deficits/falhas, 110 testes aprovados. Fontes/artefatos e metadados do piloto reconferidos. Relatorio: docs/superpowers/reports/2026-11-19-main-offline-completo.md.
Ainda nao e dataset principal coletado nem autorizacao tecnica para coleta: faltam revisao completa de esquemas reservados, recalibracao lexical, integracao do coletor/orcamento e split. Nenhum novo gasto ou treinamento.

## Calibracao concluida em 2026-11-20
96/96 aceitos, 97 chamadas, uma rejeicao corrigida, zero falhas de infraestrutura. Custo USD0.08021492; total conservador USD0.201309698; saldo USD9.798690302. 296 solucoes verificadas acumuladas, 2104 ainda pendentes; nenhum treino. Inspecao: ancilla tocada em21/24; raw unitary11 e sintese deestado11. Pacote e hashes reconferidos, locks liberados e alocacao liquidada. Relatorio docs/superpowers/reports/2026-11-20-main-calibration.md.
