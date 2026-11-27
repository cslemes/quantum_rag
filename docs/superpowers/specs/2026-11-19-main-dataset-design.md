# Conjunto principal de composicao 1,5B — distribuicao candidata

Status: desenho implementado e auditado offline; pacote main-ready-v1 selado, coleta condicionada a tarifa/perfil atuais e teto global. Decisoes abaixo sao propostas do agente fundamentadas no piloto, nao resultados de auditoria. Fonte: docs/superpowers/specs/2026-11-16-mvp-composicao-1p5b-design.md.

## Objetivo e evidencias

Aproximadamente 2400 exemplos corretos para ajustar o mesmo modelo base de 1,5B, composicoes de 2–3 habilidades, 3–8 qubits totais e contratos verificaveis. Piloto: 200 respostas verificadas em quatro contratos, custo confirmado USD 0.049404026. Isso valida o professor nesses contratos, nao a generalizacao do aluno nem a suficiencia da diversidade.

## Abordagens

1. Catalogo explicito com oraculos analiticos independentes e quotas: abordagem deste detalhamento, consistente com a arquitetura aprovada e a instrucao de seguir. Permite auditar cada contrato e exclusoes completas.
2. Gramatica livre de portas: mais combinacoes, mas aumenta o custo de excluir esquemas completos reservados e circuitos equivalentes disfarçados. Fora desta etapa.
3. Somente multiplicar parametros dos quatro contratos: simples, mas insuficiente para ampliar composicao.

## Distribuicao

24 contratos candidatos, seis por grupo, 100 exemplos cada: 600/grupo e 2400 totais. Reutilizar os 200 itens do piloto dentro das quotas dos quatro contratos correspondentes, com origem/custo/recuperacao preservados. Gerar 2200 novos. Nao confundir 24 nomes com 24 familias independentes ou classes funcionais provadas.

| ID | Grupo | Contrato | Qubits | Reuso | Novos |
|---|---|---|---|---:|---:|
| S01 | 1 | biased_cat_then_relative_phase | 3-8 | 50 | 50 |
| S02 | 1 | weighted_single_excitation | 3-8 | 0 | 100 |
| S03 | 1 | weighted_double_excitation | 4-8 | 0 | 100 |
| S04 | 1 | vacuum_plus_single_excitation | 3-8 | 0 | 100 |
| S05 | 1 | nonuniform_product_then_path_cz | 3-8 | 0 | 100 |
| S06 | 1 | product_ry_then_local_rz | 3-8 | 0 | 100 |
| R01 | 2 | xor_then_cyclic_permutation | 4-8 | 50 | 50 |
| R02 | 2 | triangular_affine_then_xor | 3-8 | 0 | 100 |
| R03 | 2 | modular_add_then_xor | 3-8 | 0 | 100 |
| R04 | 2 | controlled_add_then_data_rotate | 4-8 | 0 | 100 |
| R05 | 2 | scaled_register_add_then_xor | 4-8 | 0 | 100 |
| R06 | 2 | odd_multiply_then_xor | 3-8 | 0 | 100 |
| U01 | 3 | controlled_ry_then_spectator_rz | 3-8 | 50 | 50 |
| U02 | 3 | controlled_rx_then_target_rz | 3-8 | 0 | 100 |
| U03 | 3 | mixed_control_ry_then_spectator_rx | 4-8 | 0 | 100 |
| U04 | 3 | controlled_rz_then_target_rx | 3-8 | 0 | 100 |
| U05 | 3 | two_controls_shared_target_rx_ry | 3-8 | 0 | 100 |
| U06 | 3 | controlled_swap_then_target_ry | 3-8 | 0 | 100 |
| A01 | 4 | parity_rx_target_clean_ancilla | 4-8 | 50 | 50 |
| A02 | 4 | and_ry_clean_ancilla | 4-8 | 0 | 100 |
| A03 | 4 | or_rx_clean_ancilla | 4-8 | 0 | 100 |
| A04 | 4 | exact_weight_ry_clean_ancilla | 5-8 | 0 | 100 |
| A05 | 4 | threshold_rz_clean_ancilla | 5-8 | 0 | 100 |
| A06 | 4 | pattern_exchange_rotation_clean_ancilla | 5-8 | 0 | 100 |

Contratos formais no JSON irmao 2026-11-19-main-dataset-catalog.json. A01 preserva alvo q2 do piloto; convencoes de novos contratos nao reinterpretam registros existentes.

## Convencoes e dominios

Little-endian; q0 bit menos significativo. RX/RY/RZ nas convencoes Qiskit. Ordem textual e temporal. Uma unica fase global para todas as colunas validas; atol=1e-8, rtol=0.

S: entrada zero, comparar estado inteiro. Pesos positivos inteiros, normalizacao explicita; fases e angulos racionais multiplos de pi. Excluir blocos triviais e amplitudes nulas. S05 exige produto nao uniforme, distinto do grafo uniforme reservado. S03 pode exigir decomposicao mais longa: medir dificuldade no lote de calibracao, sem reduzir contratos por resultados de teste.

R: mapa bijetivo sobre todo dominio, sem fases relativas. Em R02, A atua no vetor original, nao atualizacao in-place; em R04, q0 controle e demais bits registrador de dados. Em R05, soma entre registradores usa a original; XOR final pode alterar ambos os registradores, com ordem explicita. Provar bijetividade antes da coleta.

U: acao unitaria sobre todo dominio. U03 minimo quatro qubits deixa q2 distinto do ultimo alvo. U06 controle q0 e dois ultimos fios distintos. CRZ nao e controlled-phase; nao confundir convencoes.

A: ultima ancilla inicia/termina zero; comparar coerentemente todas as colunas validas. A01 alvo q2. A02–A05: n-2 bits predicados, alvo q(n-2), ancilla q(n-1). A06: n-3 bits predicados, dois alvos com rotacao E(theta) no setor |01>,|10>, uma ancilla; matriz exata e convencao dos alvos no JSON. A04/A05 limiares internos evitam casos AND/OR imediatos. Ancilla limpa e requisito funcional; nao exigir que uma solucao necessariamente use o fio.

Contratos A controlam acao sobre alvo de dados, nao fase global do predicado. SWAP controlado isolado nao e teste SWAP completo: nao ha Hadamards de abertura/fechamento nem estimativa de sobreposicao. Esses argumentos nao substituem auditoria.

## Geracao e diversidade

Seed 1; pool ordenado antes das respostas do professor. Parametros exatos em JSON, numeros aproximados somente no avaliador. Enunciado autossuficiente em portugues, sem codigo de referencia, resposta oculta, matriz completa gerada pelo avaliador ou receita de portas da solucao. Variantes textuais nao multiplicam exemplos.

Quotas aproximadamente uniformes nas larguras elegiveis, considerando itens reutilizados. Gerador tenta 100 exemplos semanticamente distintos por contrato. Capacidade insuficiente apos exclusoes deve produzir deficit, nunca duplicatas, renomeacao de equivalentes ou substituicao por casos mais faceis apos ver o professor. Ajustes de capacidade sao versionados antes da coleta. Escolha de parametros concretos e padroes de A triangular fica a cargo do implementador, dentro destas regras, com limites/ordem registrados.

## Auditorias antes de coleta

Excluir integralmente os dez esquemas B de desenvolvimento/final e quatro familias C: Grover, QPE, Hadamard test, SWAP test. Primitivas compartilhadas permitidas; contrato reservado completo, inclusive renomeado ou com espectadores, proibido.

Revisao obrigatoria: S05 contra phase_then_graph; A06/U06 contra SWAP test; R05 contra two_registers_interaction (que e preparacao, nao soma em entradas arbitrarias); familias A contra predicate_phase_uncompute/parity_into_output; R/U contra permute_transform_unpermute/phase_then_rotate. Se algum contrato nao passar, documentar substituicao antes de consultar professor, sem mudar benchmark.

Referencia Qiskit versus NumPy independente: S amplitudes analiticas; R mapa de indices; U matrizes condicionais; A blocos por predicado no subespaco. Controles negativos nao equivalentes: sinal, controle/alvo, ordem nao comutante, ancilla suja. Mutacao equivalente nao e defeito.

Auditar contra 90 tarefas do benchmark, 200 itens existentes e dentro dos novos itens. Equivalencia ate fase global, relabelings e embeddings nos limites do auditor existente; registrar lacunas. Pre-filtros apenas matematicamente seguros. Nao usar acertos/respostas do teste final. Distinguir exclusao de contrato completo de igualdade de instancia: ambas obrigatorias.

Triagem lexical do piloto teve FPR=1 e sinalizou todos os pares; nao e evidência discriminante. Recalibrar apenas com desenvolvimento e fixar antes de usar texto final; pode ordenar revisao, nao aprovar exclusao sozinha.

## Split

95/5 por contrato: alvo 2280 treino / 120 validacao interna, seed 1. Agrupar equivalencias antes do split; nenhuma variante funcional cruza a divisao. Origem piloto/novo estratificada quando aplicavel. Desenvolvimento e teste externos intactos. Congelar antes de treinamento. Se houver deficit de exemplos aprovados, nao alegar 2400/2280/120 nem preencher quotas silenciosamente.

## Custo e execucao posterior

Este desenho nao inicia chamadas pagas. Auditar todos os pedidos, fixar distribuicao, selar manifesto e consultar tarifa atual antes da coleta principal. Professor e garantia de destilacao preservados, provider/rota/quantizacao por chamada registrados.

2200 novos pedidos x ate tres chamadas = 6600. Limites atuais: 4096 tokens entrada, 34048 tokens totais de saida, tarifas 0.042/0.25 USD/M. Reserva maxima teorica USD 57.3146112: NAO e previsao nem gasto autorizado. Extrapolacao simples da media confirmada do piloto: cerca de USD 0.54, incerta para contratos mais complexos. Teto global USD 10; contabilizacao conservadora atual USD 0.121094778, saldo USD 9.878905222. Parar ao atingir teto mesmo que conjunto fique incompleto.

Primeiro lote proposto: quatro novos pedidos por contrato, 96 totais, escolha deterministica cobrindo extremos de largura/parametros; reserva maxima para tres chamadas USD 2.501001216. Medir custo/corretude por contrato antes do restante. Erro do avaliador exige correcao/versionamento; falha do professor nao permite trocar caso por mais facil. Lote e subconjunto dos 2200, nao adicional.

Separar falhas de transporte, truncagens, solucoes reprovadas e casos sem resposta. Regra fixada: no maximo tres envios de transporte por pedido principal, incluindo 429 e provider_error; no maximo tres candidatos como consequencia. Cada envio reserva custo antes da rede. Recusa explicita pode ter nova tentativa apos 60 s dentro do mesmo limite; timeout desconhecido bloqueia. Esgotamento vira deficit, sem suplemento automatico nem substituicao por caso mais facil. A recuperacao excepcional documentada do piloto nao se repete como politica implicita. Timeout de resultado desconhecido nunca e repetido automaticamente. Orcamento agregado entre lotes e registro duravel obrigatorios.

## Entregas e limites

Proxima entrega: geracao/validacao offline dos 24 contratos, relatorio de capacidade/quotas/exclusoes e pacote de calibracao. Distribuicao so congela apos auditoria. Nenhum treino ou teste final nesta etapa; aluno continua modelo base de 1,5B, nao continuacao do ft-v2.

Do implementador: escolhas deterministicas de parametros, decomposicoes Qiskit independentes dos oraculos e otimizações que nao alterem equivalencia. Nao escolher contratos por desempenho no teste, nao chamar variedade parametrica de variedade estrutural.


## Resolucao do builder check

Revisor independente de contexto nao encontrou bloqueio para planejar a entrega offline. Apontou dois requisitos para congelar coleta e uma impossibilidade de capacidade, resolvidos neste desenho:

1. Matriz explicita de 2–3 habilidades por contrato incluida no JSON. Habilidades sao operacoes semanticas, nao contagem de portas nem familias independentes. Ancilla limpa e requisito funcional adicional e NAO e contada artificialmente como habilidade de inversao quando a solucao deixa o fio intacto.
2. Limite operacional principal fixado em tres envios por pedido, inclusive erros de infraestrutura; reservar cada envio e contabilizar custos/reservas desconhecidas cumulativamente entre piloto e todos os lotes. A reserva nao e liberada porque a resposta se perdeu. No teto, parar sem novo envio.
3. A06 original (SWAP condicionado a padrao) admitia 4+8+16+32=60 casos brutos nas larguras 5–8, menos que 100 antes de exclusoes. Substituido ANTES de qualquer coleta por troca parcial E(theta) condicionada a padrao, definida matematicamente no JSON. Isso remove o teto combinatorio imediato; nao certifica capacidade final.

Cobertura de operacoes inversas no grupo 4: referencias devem conter construcao compute/action/uncompute como testemunha independente; solucoes equivalentes continuam validas como exige desenho geral. O relatorio das respostas deve distinguir uso efetivo de workspace/inversa de ancilla apenas ociosa. Nao concluir que o aluno aprendeu descomputacao se o corpus nao a exemplifica; falta de cobertura e uma pendencia de desenho antes de treinar, nao motivo para reprovar uma solucao funcionalmente correta ou alterar teste. A limpeza esta explicita em todos os enunciados A.

Integracao: o coletor atual valida por pilot_action baseado no grupo e nao serve aos 24 contratos. A implementacao principal deve despachar por schema_id com recusa de schema desconhecido, injetar o avaliador correspondente e fixar hashes de todos os novos oraculos no manifesto. Nao reutilizar o avaliador antigo apenas porque o numero do grupo coincide.


## Capacidade R05 corrigida antes da coleta

A troca controlada por padrao com XOR somente nos dois alvos tem no maximo 2*(3+4+5+6+7)=50 classes por renomeacao de fios: padroes de controle colapsam por peso e as duas mascaras de um bit sao equivalentes por troca dos alvos. Portanto 100 e impossivel, independentemente de aumentar amostras. Substituida por soma escalada entre dois registradores seguida de XOR completo, contrato formal atualizado no JSON; versao anterior preservada em arquivo before-r05-capacity-fix. Essa e uma decisao baseada em capacidade matematica, sem respostas do professor ou resultados de teste final.

## Parametros deterministas da implementacao offline
Antes da coleta principal, o gerador passou a amostrar theta/phi escalares por SHA256 de seed=1, contrato, indice e largura, com denominadores 1000003/1000033. A sequencia inicial sincronizava angulos entre contratos e causava comparacoes exaustivas excessivas; nao constituia diversidade independente. Os 200 pedidos do piloto permanecem imutaveis. Duplicatas identicas de ID sao removidas na geracao com contagem explicita; conflitos de conteudo bloqueiam. A auditoria funcional continua integral, com a mesma tolerancia e exclusoes.
