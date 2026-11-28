# Auditoria e execução do MVP de composição — 17/11/2026

O trabalho está no worktree `C:/Users/cris/.codex/worktrees/9eb9/Quantum-RAG`, sem commits ou integração na árvore original. O catálogo continua em rascunho; este relatório não representa um modelo novo treinado nem resultados do benchmark final.

## Auditoria do conjunto histórico

- Os 2.395 registros de `train-v3.jsonl` foram vinculados ao registro original de geração. Os parâmetros e as chaves de variação reproduzem exatamente os 2.395 enunciados; hashes dos geradores estão registrados.
- Os 98 circuitos com `initialize/reset` agora são comparados como canais, preservando a coerência entre entradas. Nenhum acrescentou equivalências na comparação de mesmo tamanho.
- Há duas sobreposições de mesmo tamanho e quatro adicionais ao incorporar qubits espectadores. Todas pertencem aos controles de QFT do grupo A: `test_a_04` e `test_a_08`.
- A busca entre tamanhos realizou 3.168.433 comparações com mapeamentos que preservam a ordem. Outros 68 circuitos históricos excedem oito qubits e permanecem não resolvidos.
- `training_exclusions.json` reúne seis IDs sobrepostos e 68 não resolvidos, totalizando 74. O arquivo original não foi alterado. O manifesto ainda deve ser aplicado pelo futuro exportador.
- Recuperar a procedência não certifica a exclusão dos esquemas reservados. Permutações arbitrárias de fios e mudanças de base não foram auditadas. `reuse_cleared=false` permanece obrigatório.

Evidências: `bench/composition/training_overlap.json`, `training_embeddings.json`, `training_provenance.json` e `training_exclusions.json`.

A reprodução usa, em sequência, `python -m bench.composition.audit_training --training CAMINHO`, `python -m bench.composition.audit_embeddings --training CAMINHO`, `python -m bench.composition.provenance --training CAMINHO --registry REGISTRO --out bench/composition/training_provenance.json` e `python -m bench.composition.summarize_audit`. A última etapa recusa hashes incompatíveis.

## Inferência local bf16

`TransformersClient` carrega somente pesos locais completos/mesclados e importa as dependências opcionais sob demanda. Não muda silenciosamente a precisão. O cache inclui os arquivos de pesos/tokenizer/configuração, a implementação do cliente, versões e limites. A decodificação é gulosa, com uma única hipótese; o limite padrão é 2.048 tokens. Contexto insuficiente é recusado e término por limite é registrado.

O smoke utilizou os pesos ft-v2 existentes, sem rede ou treino: RTX 3070, bf16, 24 tokens de entrada, dois de saída, resposta `OK`, sem cache. Pico alocado: 3.100.458.496 bytes (2,89 GiB); geração: aproximadamente 1,20 s; processo incluindo hash/carregamento: aproximadamente 37,95 s. O contexto deste smoke foi 1.024, com teto de 16 tokens; isso não valida o consumo de memória no contexto de 16.384 do experimento.

A imagem local `qcagent-train:latest` não continha `tenacity`. Para o smoke, foi usada a cópia já instalada na imagem da aplicação, em `.cache/composition-runtime-libs`, sem download. O script reproduzível é `scripts/composition_smoke.py --weights CAMINHO --out ARQUIVO` (com ambiente Python de inferência e dependências comuns do projeto).

## Capacidade com contexto longo

A prova adicional `scripts/composition_context_smoke.py` usou somente texto sintético e os pesos ft-v2 já existentes, sem rede, cache de respostas ou treinamento. O cliente manteve bf16 e contexto de 16.384 tokens.

| Entrada real | Saída natural | Pico alocado |
| --- | --- | --- |
| 4.092 tokens | 2 tokens | 3,25 GiB |
| 8.192 tokens | 2 tokens | 3,61 GiB |
| 14.332 tokens | 2 tokens | 4,16 GiB |

Uma prova separada suprimiu a parada antecipada (`min_new_tokens=2048`) para medir o crescimento máximo do cache: 14.332 tokens de entrada mais 2.048 de saída, total de 16.380 tokens. Passou sem OOM; pico de 4,16 GiB alocados (4.462.487.552 bytes), 4,42 GiB reservados (4.745.854.976 bytes) e 76,10 segundos. Essa alteração de parada serve exclusivamente para capacidade, não é o protocolo de avaliação de acurácia. Os casos naturais acima usaram a parada normal.

A evidência está em `bench/composition/bf16_context_smoke.json`, com identidade, versões e métricas. A capacidade foi demonstrada para uma instância carregada; memória com papéis/modelos simultâneos e a qualidade em pedidos reais continuam dependentes do piloto. Não houve exposição dos casos finais.

## Execução pública e avaliação posterior

`run_public` aceita somente `PublicTask`, monta o grafo existente com `oracle=None` e remove `oracle_ref` do estado inicial. Registra os prompts, hashes, limites, identidades, respostas, tokens, latência e cache por papel. Preserva todos os candidatos na ordem, limita a três, termina sem gerar quando o planejador aborta e distingue falha operacional de erro no código.

`score_candidates` carrega referências somente depois da execução. Os testes trocam a referência mantendo enunciado e serviços iguais: as chamadas e os candidatos são idênticos, enquanto a nota muda. Preparação de estado, unitário e subespaço estão cobertos. Contratos de distribuição e restrições adicionais ainda são recusados explicitamente.

A correção do enunciado completo foi trazida explicitamente da árvore original para este worktree. A truncagem agora também considera o término `length` informado pelo cliente, inclusive abaixo do limite histórico de 4.096 tokens.

A revisão independente identificou quatro caminhos de erro operacional sem registro: tokenizer ausente, dependência ausente no carregamento, falha de alocação na transferência e contexto incompatível com o modelo. Os quatro foram reproduzidos em testes integrados e corrigidos.

Limitação registrada da validação pública: o número de qubits extraído pelo planejador ainda orienta os validadores existentes; a largura estruturada do catálogo é aplicada obrigatoriamente na pontuação posterior. Não interpretar `completed_unverified` como acerto funcional.

## Validação e pendências

Regressão atualizada: **155/155 testes passaram**, com Ruff aprovado. A falha antiga foi corrigida no teste, que agora exige explicitamente os dois pins históricos: Ollama 0.40.8 e 0.40.15. Nenhum valor de perfil foi alterado; os comentários foram esclarecidos. A mudança intencional do pin já estava documentada no commit `e153044`.

Faltam os controles finais dos dados novos, o piloto de destilação e a execução pareada base/ajustado. Não foram feitas chamadas pagas, treinamento ou inferência sobre os 60 casos finais nesta etapa. O protocolo e o catálogo não foram congelados.
