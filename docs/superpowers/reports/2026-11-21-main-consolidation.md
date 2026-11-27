# Consolidacao automatica principal — 21/11/2026

Implementada em bench/composition/main_consolidation.py. Nao altera nenhum codigo pinado pelo coletor ativo.
- Preserva o split predefinido e os metadados publicos.
- Exige lote liquidado no diario global e ausencia de lock da coleta.
- Confere hash dos pedidos, arquivos aceitos, codigo/prompt contra comprovantes reserved/completed/validated e contabilizacao do lote.
- Recusa IDs estranhos/duplicados, codigo sem verificacao, split com sobreposicao ou faltas, fontes alteradas e recebimentos sem conclusao.
- Padrao exige todos os 2400; preview explicitamente incompleto permite diagnostico sem alegar prontidao.
- Artefatos sao candidatos brutos verificados, ainda sem messages de treino. ready_for_training=false mesmo quando completos.

Verificacao: 23 testes de consolidacao/coletor/preco passaram; depois da espera automatica,12 testes de consolidacao passaram. Ruff aprovado. Revisao independente sem Critical/Important; ajustada a observacao minor de fixture com CRLF no Windows.
Preview real em results/composition-main-consolidation-preview-v1:296 dos lotes encerrados,284 candidatos treino/12 validacao,2104 marcados ausentes porque o lote restante ainda esta ativo. Nenhuma redistribuicao do split.

## Processos persistentes
- quantum-main-remainder-v2: coleta paga autorizada, teto GLOBALUSD10.
- quantum-main-finalize-v1: sem rede, aguarda desbloqueio e liquidacao; entao consolida estritamente em results/composition-main-consolidated-v1. Nao faz chamadas pagas nem inicia treinamento. Se faltarem respostas, recusa marcar completo. Lock antigo nao e removido automaticamente; lote desbloqueado e nao liquidado exige reconciliacao.

Snapshot do lote restante em 2026-11-21T16:18:06.575705+00:00: 93/2104 aceitos, 96 respostas, 3 rejeicoes, contabilizadoUSD0.070238045. Consultar journal e estado dos containers para dados atuais; este relatorio nao e conclusao da coleta.

## Antes do treinamento
Exportar prompts reais de primeira tentativa com o planejador/retriever base e ambiente pinado; nao usar prompt do professor ou avisos de retentativa como entrada do aluno.
O script train_qlora.py atual refaz um split aleatorio por familia: adaptar para consumir os IDs congelados antes do novo treino. Nao executar com o comportamento antigo.
Base documentado: Qwen/Qwen2.5-Coder-1.5B-Instruct, novo adapter a partir do base, nao continuar ft-v2. GPU local observada RTX3070 8GiB; nenhum treinamento iniciado.
