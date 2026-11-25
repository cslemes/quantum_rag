# Progress - main preparation
Plan: docs/superpowers/plans/2026-11-19-main-ready.md
Tasks 1-4 complete: independent schema review pass for all 24; lexical calibration dev-only (recall 1, FPR .9, advisory only); deterministic split 2280/120 and calibration96/remainder2104; generic schema evaluator, canonical experiment-wide budget allocations, immutable baseline and journal reconciliation, CLI prepare/check/collect.
TDD: observed missing modules/functions, missing per-contract report, incomplete calibration guard, missing runtime version guard; implemented then passed. 55 integration/regression tests passed; after runtime guard 15 focused tests passed. Ruff passed.
Fresh final reviewer main_ready_review_fallback found no Critical/Important findings. Original most-capable reviewer could not run due usage limit; available-model fresh reviewer used. Root subsequently added tested runtime-version guard.
Historical pilot has 3 documented corrected completed events: fold only with reconciliation evidence and unchanged cost; retain all reservations. Original files unchanged.
Global budget holds full unclosed batch allocation across crashes, disallows overlapping request IDs, serializes allocation/collection under exclusive lock, settles only terminal batch conservative costs. Old transport collector unchanged.
Ruling: remainder requires complete bound calibration; deficits require review rather than automatic advance. Accepted origin split fixed before teacher outcomes. Numerical/lexical/schema evidence remains scoped, not proof of generalization or actual ancilla usage.
Sealed offline bundle: bench/composition/main-ready-v1. No paid calls at this checkpoint. Next: live quote check, then authorized96 calibration under totalUSD10.

## Calibracao concluida em 2026-11-20
96/96 aceitos, 97 chamadas, uma rejeicao corrigida, zero falhas de infraestrutura. Custo USD0.08021492; total conservador USD0.201309698; saldo USD9.798690302. 296 solucoes verificadas acumuladas, 2104 ainda pendentes; nenhum treino. Inspecao: ancilla tocada em21/24; raw unitary11 e sintese deestado11. Pacote e hashes reconferidos, locks liberados e alocacao liquidada. Relatorio docs/superpowers/reports/2026-11-20-main-calibration.md.

## Lote restante iniciado em 2026-11-21
2104 pedidos em container persistente quantum-main-remainder-v2. Primeira tentativa parou antes da rede paga por tarifa antiga. Atualizacao operacional selada (main_reprice) limita saida0.275/M (+10%), entrada0.042/M, mesma rota/professor/pacote e tetoGLOBAL10, conforme flexibilidade autorizada. 21 testes passaram, Ruff e revisao independente limpos. Nao iniciar outro coletor; conferir estado real no journal/summary/budget. Relatorio docs/superpowers/reports/2026-11-21-main-remainder-running.md. Nenhum treino.

## Consolidacao automatica preparada
Novo modulo main_consolidation,12testes e revisao aprovados. Preview296validos segue split284/12. Container quantum-main-finalize-v1 aguardando coleta/settlement; rede desativada; saidaestrita results/composition-main-consolidated-v1. Relatorio docs/superpowers/reports/2026-11-21-main-consolidation.md. Nao e exportacao de prompts nemtreino.
