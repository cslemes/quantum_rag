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
