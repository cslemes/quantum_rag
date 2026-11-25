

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


## Acompanhamento 2026-11-19T17:02:47.075803+00:00

{"observed_at": "2026-11-19T17:02:47.075803+00:00", "status": "running", "accepted": 88, "target": 200, "accepted_by_skill_group": {"1": 50, "2": 38, "3": 0, "4": 0}, "calls_reserved": 95, "calls_completed": 94, "pending_requests": ["pilot_b84ee0fb369117d3:0"], "exhausted_requests": ["pilot_84f3a1f6d86da1cf"], "provider_failures": {"rate_limited": 5, "provider_error": 1}, "solution_rejections": 0, "confirmed_usd": 0.024910745999999998, "reserved_unconfirmed_usd": 0.037804031999999994, "pending_reserved_usd": 0.006300671999999999, "authorization_usd": 10, "container": "quantum-composition-pilot-supervised", "limitation": "Partial pilot: no training or teacher-quality conclusion until all groups have been assessed."}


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


Retomada Flex confirmada com novas respostas aprovadas: {"observed_at": "2026-11-19T18:31:23.292844+00:00", "status": "running", "accepted": 171, "target": 200, "confirmed_usd": 0.041589095999999985, "reserved_unconfirmed_usd": 0.07169075199999998, "authorization_usd": 10, "price_caps_usd_per_mtok": [0.042, 0.25], "endpoint": "particle-ai/us/flex", "prepared": "bench/composition/pilot-ready-v7", "container": "quantum-composition-pilot-supervised", "note": "Live journal and supervisor status supersede this snapshot."}
