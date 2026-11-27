# Coleta principal restante — 21/11/2026

Status: em execucao; este documento e um snapshot, nao um relatorio de conclusao.
Container persistente: quantum-main-remainder-v2. Aguardar conclusao e conferir main_summary.json, journal e diario global antes de reiniciar.

Primeira tentativa (container quantum-main-remainder) saiu antes de qualquer chamada paga: rota nao atendia aos caps antigos. A consulta seguinte mostrou Particle AI Flex com saida USD0.275/M, 10% acima do capUSD0.25/M. O usuario ja autorizou pequena flexibilidade nas tarifas mantendo tetoUSD10. Nenhuma troca de professor, rota, pedidos ou split.

Atualizacao operacional selada: 5bb26f3ddf103c55e32d56fafb92ec4925f0482f7c3c33b67e056ebe24b4d941.
Caps novos: entradaUSD0.042/M, saidaUSD0.275/M. Teto GLOBAL permaneceUSD10; saldo anterior ao novo loteUSD9.798690302. O custo anterior conservadorUSD0.201309698 inclui piloto e calibracao.
Pacote cientifico original main-ready-v1 preservado. Ajuste registra seu hash pai, hash do codigo e cotacao usada. Cada retomada exige verificacao de integridade e nova consulta de tarifa. Nao aumentara automaticamente o limite novamente.

Validacao: 21 testes passaram; Ruff passou; revisao independente price_amendment_review sem Critical/Important. Falha de preco nao consumiu tentativas ou custo da coleta.

Snapshot 2026-11-21T16:01:07.368627+00:00: 65/2104 aceitos, 65 respostas, 0 rejeicoes; custo contabilizado em respostasUSD0.032280510. Reservas em andamento sao protegidas pelo orcamento global. Nenhum treinamento iniciado.

## Retomada
Usar o modulo bench.composition.main_reprice collect, preparado bench/composition/main-ready-v1, quote results/composition-main-preflight-v2/teacher_quote.json, amendment results/composition-main-preflight-v2/price_amendment.json, authorize-spend10.
Antes de executar: conferir container/locks, journal/summary e budget; nunca iniciar um segundo coletor simultaneo ou reenviar resultado desconhecido. Nao usar o comando antigo sem a atualizacao de tarifa.

## Evidencias
- results/composition-main-preflight-v2/price_amendment.json
- results/composition-main-preflight-v2/teacher_quote.json
- results/composition-main-preflight-v2/remainder_start_snapshot.json
- results/composition-main-collection-v1/remainder/collection_journal.jsonl
- results/composition-main-collection-v1/global-budget/budget.json
