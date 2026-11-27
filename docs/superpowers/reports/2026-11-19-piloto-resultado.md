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

## Interpretacao e limites

198/198 respostas recebidas passaram pelos oraculos independentes; 198/200 pedidos obtiveram resposta aprovada. Essas taxas tem denominadores distintos. Falhas do provedor nao sao erros de circuito.

O resultado demonstra viabilidade de custo e capacidade do professor neste piloto de quatro esquemas. Nao demonstra generalizacao a pedidos abertos, diversidade suficiente para os aproximadamente 2400 exemplos principais, nem capacidade do aluno de 1,5B. A distribuicao principal ainda precisa ser definida e auditada antes da geracao; treino depende de autorizacao operacional propria.

As reservas incluem recusas sem custo reportado; nao devem ser apresentadas como cobranca confirmada. As migracoes preservam os journals anteriores e novos eventos de conciliacao. Contar eventos completed exige deduplicacao por request_id.

Os dois pedidos pendentes nao foram reenviados alem do limite de tres tentativas. A recuperacao precisa ser documentada como excecao operacional ou substituir instancias mediante nova auditoria; nao alterar os resultados desta rodada.
