# Preparação local do piloto — 18/11/2026

Atualizacao: proposta substituida por `pilot-v2-draft`; ver `2026-11-18-piloto-auditoria-v2.md` para as dez equivalencias descobertas e a revisao.

Foram preparados **200 pedidos propostos**, 50 por grupo, em `bench/composition/pilot-v1-draft/requests.jsonl`. A versão legível está em `REQUESTS.md`. São pedidos com contratos e parâmetros; **não contêm respostas do professor nem constituem dataset aprovado**.

| Grupo | Esquema proposto | Instâncias |
| --- | --- | --- |
| Estados/emaranhamento | Estado tipo GHZ com amplitudes desiguais e fase relativa | 50 |
| Permutações/reversíveis | XOR seguido de deslocamento cíclico dos bits | 50 |
| Fases/controles | RY controlada e RZ em qubit espectador | 50 |
| Registradores/inversas | Paridade controla RX no alvo; ancilla devolvida a zero | 50 |

Os pedidos usam 3–8 qubits; os grupos reversível e de ancilla usam 4–8. Uma fórmula NumPy independente confere cada construção Qiskit, incluindo todas as entradas válidas e a restauração da ancilla. Essa verificação não aprova futuras respostas do professor: cada completion ainda precisará ser executada e pontuada.

## Auditoria executada

- 200 referências propostas conferidas, sem divergências.
- Sem duplicatas funcionais internas com mesmo tamanho/domínio, sem colisões de nomes reservados e sem sobreposição funcional com o catálogo no escopo verificado: mesmo tamanho e domínios de entrada contidos um no outro.
- A primeira proposta revelou duas equivalências com `test_a_02` e `test_a_06` (`pilot_a322ee3d2be9d7c9` e `pilot_8ea0cc899876acfc`). Antes de qualquer coleta, o grupo reversível foi restringido a 4–8 qubits, deslocamento +1 e máscaras 1–10. A proposta revisada passou no mesmo controle. Nenhuma seleção foi baseada no desempenho de um modelo.
- Proximidade lexical é apenas diagnóstico por Jaccard de tokens, sem limiar calibrado. Não equivale a liberação contra paráfrases.
- Revisão independente confirmou as ações analíticas e encontrou tradução de quebras de linha no Windows divergindo do hash. O teste reproduziu a falha, e a exportação passou a gravar exatamente os bytes usados no SHA256. O hash do artefato salvo foi conferido.

## Execução e limites

Comando: `python scripts/composition_dataset.py --dry-run --target-count 200 --out NOVO_DIRETORIO`.

O comando recusa sobrescrever uma preparação existente. Modo pago continua indisponível, inclusive com `--authorize-spend`: ainda faltam a coleta, a retomada, o controle de gasto e a verificação das respostas. Não foram importados clientes do professor, realizadas chamadas de API ou iniciado treinamento. `api_calls=0`, `teacher_completions=0`, `ready_for_paid_collection=false`, `frozen=false`.

## Validação

A primeira regressao ampliada teve 181 aprovacoes em 189 testes e oito falhas historicas. O diagnostico identificou `core.autocrlf=true`: seis referencias JSON de VQE tinham CRLF no checkout, embora os blobs Git usem LF. O hash com CRLF era `43e7c409f3379dabae2e02f6374fb67c661d5ad3aded26dcd076425ca4d5f8b1`; restaurar LF reproduziu exatamente o hash historico `34d57a45cfed84634d3fe92bba9dcc6022193f846d0c6c61a19a08f22352114e`.

Corrigido com `/bench/oracles/*.json text eol=lf` em `.gitattributes` e restauracao dos seis arquivos para LF. Nenhuma alteracao de conteudo dos blobs, hash registrado, calibracao ou logica de `GateStale`. O teste do exportador agora exige o enunciado completo antes de Requirements, conforme o contrato aprovado.

Verificacao posterior: **25/25 testes de exportacao/calibracao passaram**, incluindo recusa de gate obsoleto. A selecao ampliada executada nesta etapa passou **186/186**, com Ruff aprovado; a lista exata dos arquivos esta em `validation.json`. Essa selecao nao e apresentada como repeticao identica da selecao anterior de 189 testes. Avisos de depreciacao de dependencias permanecem.

O relatório detalhado está em `validation.json`; `preflight.json` registra os controles e hashes da preparação.

## Pendências antes da coleta

1. Calibrar a triagem lexical usando pares de desenvolvimento.
2. Revisar a separação dos esquemas completos e a diversidade: há somente quatro esquemas propostos, com 50 variações paramétricas de cada um. No grupo da ancilla, compartilhar computação/descomputação é permitido, mas isso não dispensa revisar a separação do esquema reservado de fase.
3. Auditar embeddings entre tamanhos e permutações de fios dos pedidos novos.
4. Resolvido nesta etapa: compatibilidade dos hashes historicos e teste do enunciado completo; registros historicos preservados.
5. Implementar coleta, limite de gasto, retomada, completions verificadas e exportação do novo formato; só então preparar uma solicitação concreta de orçamento.

Achado menor adiado da revisão: o preflight ainda não inclui hash próprio de `parameters.json`, usado nas ações do catálogo. Antes de congelar a preparação, esse vínculo deverá ser registrado explicitamente.
