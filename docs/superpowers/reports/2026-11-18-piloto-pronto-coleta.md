# Piloto pronto para autorizacao de coleta

As pendencias tecnicas para iniciar o piloto foram resolvidas. O pacote verificado esta em `bench/composition/pilot-ready-v1/`: 200 pedidos, 50 por grupo; referencias, parametros, protocolo, professor, auditorias e implementacoes vinculados por SHA256. `ready_for_paid_collection=true`; **authorization_granted=false**. Nenhuma chamada paga nem treinamento foi realizado.

## Evidencia

- **243/243 testes aprovados**, Ruff aprovado. Lista executada em `validation.json`.
- Auditoria semantica: **37900 pares**, zero sobreposicoes, duplicatas ou falhas. Abrange estados puros e isometrias nos dominios computacionais autorizados, permutacoes/injecoes de fios ate oito qubits, espectadores em zero ou identidade e dominios iguais/contidos. Mudancas arbitrarias de base, canais gerais e dominios incomparaveis nao sao uma promessa deste auditor. Sao limites do escopo, nao certificacao universal.
- Uma condicao necessaria baseada na amplitude de |0...0> eliminou buscas fatoriais impossiveis. O teste reproduziu o desperdicio antes da correcao; a auditoria completa passou em 4.658 segundos.
- Lexical: 30 parafrases positivas e 30 negativos proximos, somente de desenvolvimento. Limiar 0.17525773195876287; recall na calibracao 1.0, taxa de falsos positivos 1.0. Os 18000 flags do piloto foram adjudicados pela verificacao exata de contratos e pela revisao dos esquemas. O filtro textual sozinho nao certifica ausencia de vazamento.
- Revisao dos cinco esquemas B finais, cinco de desenvolvimento e quatro familias C concluida. Quatro esquemas de treino sao adequados para este piloto diagnostico; a diversidade da distribuicao principal sera decidida com resultados reais do piloto, como previsto no desenho.
- Simulacao offline completa: um circuito por grupo aprovado no sandbox real; retomada sem reconstruir cliente nem repetir chamadas. O professor foi uma fixture local, nao uma medicao de qualidade do modelo. Creditos gastos: zero.
- Revisao independente encontrou duplicacao de uma chave na exportacao e uma janela para reutilizar auditoria apos alterar dependencias matematicas. Ambas corrigidas, com falha reproduzida e testes verdes. O auditor agora registra seus modulos auxiliares e versoes; o preparo verifica essa identidade antes de selar.

## Coleta implementada

Autorizacao positiva e finita e exigida antes de construir cliente. Reserva duravel de custo antes da chamada, uma unica tentativa de transporte, resposta gravada antes da validacao e reutilizacao na retomada. Pedido interrompido com resultado desconhecido bloqueia reenvio; custo ausente/invalido ou identidade divergente interrompe para conciliacao. Nao remover locks ou reescrever o journal para forcar nova chamada sem verificar se houve cobranca.

O provedor recebe `enforce_distillable_text=true` e `max_price` explicito. Modelo datado, esforco high e configuracao de amostragem preservados; o limite de preco e uma sobreposicao registrada na identidade efetiva deste novo dataset. Truncagens sao rejeitadas. A verificacao compara todas as colunas autorizadas sob uma fase global, admite initialize/reset apenas quando o canal preserva a acao coerente e exige largura correta e ausencia de medidas.

A exportacao mantem enunciado integral, prompt efetivamente enviado, codigo aprovado, resposta original e metadados da tarefa. Resumo registra aprovacoes/rejeicoes por grupo, truncagens, tokens, custo, latencia, comprimento e hash do dataset. Dados antigos nao entram automaticamente; o novo piloto e autocontido.

## Orcamento concreto

Cotacao publica salva em `teacher_quote.json`. Valores maximos entre provedores e janelas publicados: US$0,60/M tokens de entrada e US$2,40/M de saida. O limite de preco e enviado na propria requisicao, incluindo `request=0`, e a cotacao e consultada novamente antes da coleta. Mudanca de snapshot ou preco acima do limite exige novo preparo. Fontes: [modelos OpenRouter](https://openrouter.ai/api/v1/models), [endpoints do professor](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4.1-flash-20261017/endpoints), [limite de preco por requisicao](https://openrouter.ai/docs/guides/routing/provider-selection#max-price).

- Professor: `deepseek/deepseek-v4.1-flash-1017`, snapshot `deepseek/deepseek-v4.1-flash-20261017`, reasoning high.
- 200 tarefas, ate tres tentativas por tarefa, **maximo de 600 chamadas**.
- Reserva por chamada: 4.096 tokens de entrada e 34.048 de saida total, incluindo 32.000 de margem para raciocinio.
- Limite calculado por chamada: US$0.0841728.
- Uma passagem de 200 chamadas, todas no maximo: US$16.83456.
- Todas as 600 chamadas no maximo: **US$50.50368**.
- **Teto proposto para autorizacao: US$51.** E um limite, nao uma cobranca antecipada. Taxas de compra de creditos ficam fora desse calculo de inferencia.

A chave do OpenRouter esta configurada no `.env` original, sem copiar ou exibir seu valor. Seu saldo e validade nao foram consultados. A coleta para em erro de autenticacao/creditos. A meta e obter 200 exemplos aprovados; se alguma tarefa falhar nas tres tentativas, o resumo permanece incompleto e registra a falta, sem inventar aprovacao.

## Execucao apos autorizacao

No container ja utilizado, montando o worktree em `/app` e **somente** o `.env` original como arquivo read-only em `/run/secrets/project.env`:

```bash
python scripts/composition_dataset.py --prepared bench/composition/pilot-ready-v1 --out results/composition-pilot-v1 --authorize-spend 51 --env-file /run/secrets/project.env
```

O mesmo comando retoma o mesmo diretorio; nao duplicar diretorios para contornar uma interrupcao. O comando de preparo offline e `python scripts/composition_dataset.py --prepare --out NOVO_DIRETORIO`, usando por padrao a cotacao e as auditorias atuais. O comando de consulta `verify_preparation` confere o selo e todos os hashes antes de permitir coleta.

## O que depende da proxima etapa

Somente a autorizacao de gasto impede iniciar esta coleta. Qualidade/custo reais do professor, distribuicao principal, novo treinamento e comparacao final dependem dos dados que ela produzir. **Nao se declara o TCC, o treinamento ou a avaliacao final concluidos.** O plano aprovado exige: "Nenhuma chamada paga sem teto autorizado." Nenhuma autorizacao de treino ou publicacao esta implicita no preparo.
