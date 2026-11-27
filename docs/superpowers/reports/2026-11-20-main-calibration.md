# Preparacao principal e calibracao — 20/11/2026

A preparacao foi concluida e o professor produziu **96/96 solucoes verificadas**, quatro para cada um dos 24 contratos. Foram 97 chamadas: 95 pedidos acertados na primeira resposta e um corrigido na segunda. Nenhuma truncagem, falha de infraestrutura ou reserva de custo desconhecido nova.

## Custos efetivos
- Calibracao: USD 0.08021492.
- Confirmado acumulado (piloto + calibracao): USD 0.129618946.
- Reservas antigas nao confirmadas: USD 0.071690752.
- Contabilizacao conservadora acumulada: USD 0.201309698.
- Saldo do teto global USD10: USD 9.798690302.
- A alocacao maxima de USD2.501001216 do lote foi liquidada pelo custo efetivo; saldo nao utilizado liberado no diario global.

## Preparacao concluida
- Auditoria matematica anterior: 2400 pedidos distintos, 100/contrato e 600/grupo; 200 reutilizados +2200 novos.
- Revisao independente dos dez esquemas B e quatro familias C: pass para os 24 contratos, com escopo e limites explicitados no relatorio.
- Lexical calibrado somente em desenvolvimento: recall30/30 e falsos positivos27/30. Triagem congelada antes do texto final; 144319 pares sinalizados. E apenas auxiliar de revisao, sem aprovacao/rejeicao semantica automatica; nao foram declarados 144319 exames humanos individuais. Revisao de contratos e auditoria matematica fundamentam a exclusao.
- Split de pedidos congelado antes do professor: 2280 treino /120 validacao interna, 95/5 por contrato; nenhuma equivalencia funcional cruza o split no escopo auditado.
- Coletor despacha por schema_id, verifica perfil/preco atuais, reserva cada envio, limita a tres transportes/pedido e bloqueia resultado desconhecido. Diario global exclusivo inclui piloto e todos os lotes.
- Resto da coleta depende da calibracao completa vinculada ao mesmo manifesto. Esse requisito agora foi satisfeito; os 2104 restantes ainda nao foram coletados.

## Validacao e cobertura
55 testes de integracao/regressao passaram; depois da guarda de versoes, 15 testes focados passaram. Ruff aprovado. Revisao final independente sem Critical/Important. O revisor mais capaz ficou indisponivel por limite de uso; a revisao foi concluida por outro agente com contexto novo.
Fontes e artefatos selados reconferidos; 96 IDs e metadados iguais aos pedidos, quatro por contrato, labels verificados e hash do accepted.jsonl conferido. Nenhum lock ficou pendente.
A inspecao offline reexecutou as 96 solucoes: 21/24 solucoes do grupo de ancilla tocam esse fio apos transpilacao; tres o deixam ocioso. Uso de fio e limpeza funcional nao provam aprendizado de compute/uncompute pelo aluno. 11 solucoes usam porta unitary explicita e 11 usam sintese de estado; isso descreve o corpus, sem reprovar solucoes corretas.

## Estado e proximo passo
Existem **296 solucoes verificadas** entre piloto e calibracao. Faltam **2104** para completar a meta de 2400. A cobertura deve ser novamente medida no dataset final; nao trocar pedidos dificeis por mais faceis. Nenhum treino do modelo de1.5B nem inferencia no teste final foi executado.
Professor: deepseek/deepseek-v4.1-flash-1017, rota particle-ai/us/flex, caps0.042/0.25 USD/M, enforce_distillable_text preservado. Snapshot de tarifa publica em results/composition-main-preflight-v1/teacher_quote.json.
A corretude do professor nestes pedidos nao mede a generalizacao do aluno.

## Artefatos
- bench/composition/main-ready-v1/manifest.json
- bench/composition/main-ready-v1/split.json
- results/composition-main-collection-v1/calibration/accepted.jsonl
- results/composition-main-collection-v1/calibration/main_summary.json
- results/composition-main-collection-v1/calibration/circuit_coverage.json
- results/composition-main-collection-v1/calibration/verification.json
- results/composition-main-collection-v1/global-budget/budget.json

Manifesto selado: 5c03eb4b1294af6f918bd9b207185d7d6f7f7fbb5b936b60ab325744d0e33887.
Dataset da calibracao: e95e278dcc655f0284d679739c3146cdb15cfb0e03f57b2687cb5db3494ba614.
