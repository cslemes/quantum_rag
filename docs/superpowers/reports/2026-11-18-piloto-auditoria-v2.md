# Auditoria do piloto: segunda proposta

Estado: **rascunho, sem autorizacao para coleta paga**. Artefato atual: `bench/composition/pilot-v2-draft/`. A primeira proposta foi preservada; sua reauditoria esta em `pilot-v1-draft/review-2026-11-18.json`.

## Achado e correcao

A comparacao original mantinha os nomes dos fios. A nova verificacao encontrou **10 pares equivalentes** entre pedidos reversiveis e o catalogo depois de renomear qubits. O mapa de fios de cada par foi confirmado comparando a matriz inteira sob uma unica fase global. Nenhuma chamada de modelo ou resultado de desempenho orientou a exclusao.

`affine.py` reconhece a classe restrita de permutacao de bits mais XOR a partir de toda a matriz, e verifica todas as permutacoes dos fios para essa classe. Nao inclui transformacoes lineares GF(2) gerais, mudanca de base, dominios parciais ou tamanhos diferentes. As classes nao elegiveis nao recebem liberacao implicita.

Os 50 casos reversiveis foram reselecionados por uma regra deterministica: mascaras nao nulas canonicas sob rotacao, exclusao das equivalencias do catalogo, alternancia de tamanhos 4-8 e ordem crescente de mascaras. O manifesto `pilot_permutation_selection.json` registra candidatos, exclusoes, selecao e hashes. O codigo usa a lista fixa selecionada; nao consulta avaliacao durante a geracao.

A segunda proposta preserva 200 pedidos, 50 por grupo. No grupo reversivel a distribuicao por tamanho e `{4: 5, 5: 6, 6: 13, 7: 13, 8: 13}`. Nao ha sobreposicoes com o catalogo nem duplicatas internas sob permutacao de fios **na classe e no tamanho auditados**. As 200 construcoes continuam conferidas contra formulas independentes. Demais controles existentes tambem passaram.

## Triagem lexical

Calibracao restrita aos 30 casos de desenvolvimento: 33 pares do mesmo esquema e 402 de esquemas diferentes. O limiar de revisao e `0.8596491228070176`, menor similaridade dos pares do mesmo esquema; ele cobre todos esses pares por construcao. 0 pares de esquemas diferentes tambem seriam sinalizados. Sao rotulos aproximados de proximidade, nao rotulos verdadeiros de equivalencia semantica; o resultado nao e uma estimativa independente de sensibilidade.

O teste garante que alterar texto/esquema de tarefas finais nao muda a calibracao. O hash dos textos e rotulos de desenvolvimento e registrado. Os textos finais so participam da aplicacao do filtro de exclusao, depois de fixado o limiar.

**Limitacao observada:** as dez equivalencias da primeira proposta nao foram sinalizadas lexicalmente. Portanto zero flags no piloto nao indica ausencia de vazamento. Ainda falta validar parafrases independentes de desenvolvimento; `automatic_rejection=false`, e esta etapa nao encerra a exigencia de exclusao lexical do plano.

## Revisao dos esquemas e diversidade

| Grupo | Composicao proposta | Distincao concreta e limite |
| --- | --- | --- |
| 1 | Amplitudes desiguais de estado tipo GHZ e fase relativa | Dois termos de base; compartilha preparacao/emaranhamento com o catalogo, sem reproduzir os esquemas completos de preparacao seguida de controle ou interacao de dois registradores. |
| 2 | XOR e permutacao ciclica | Habilidades compartilhadas com A sao intencionais; dez equivalencias de instancias foram removidas. Ainda exige auditoria entre tamanhos. |
| 3 | RY controlada e RZ em espectador | Rotacao mistura amplitudes no alvo e a fase atua em outro fio; nao reproduz apenas uma fase diagonal. Permutacoes de fios nesta classe ainda nao foram auditadas. |
| 4 | Paridade controla RX num alvo e ancilla e limpa | Compartilha computacao/descomputacao, permitida pelo desenho; difere do predicado reservado seguido de fase por alterar o alvo coerentemente. Essa distincao nao certifica exclusao sob mudancas de base ou embeddings. |

Quatro esquemas continuam sendo **quatro esquemas**, nao 200 tipos de problema. Esta proposta serve para diagnosticar o pipeline e o professor nessas composicoes; nao sustenta sozinha uma afirmacao de generalizacao ampla. A distribuicao principal devera ampliar e relatar diversidade de esquemas antes do treino. A revisao estrutural acima e preliminar, pois os controles semanticos restantes ainda podem revelar sobreposicoes.

## Evidencia e pendencias

- **194/194 testes passaram**, Ruff passou; selecao exata em `pilot-v2-draft/validation.json`.
- SHA256 dos pedidos: `69cbec8137441b9b0dfb23a3d5d12751f0108fcbbea076eb64f399cfe7ddedf4`.
- Hash separado de `parameters.json` agora integra o preflight: `0f9c805a323a800537ab42887e5437d6fefa91c94e2f85c2790f0465368f863e`.
- API: zero chamadas; zero completions; nenhum treinamento. `frozen=false`, `ready_for_paid_collection=false`.
- Pendencias: equivalencia entre tamanhos e permutacoes para outras classes; parafrases independentes; finalizar exclusao de esquemas e diversidade; coleta com retomada, teto de gasto e validacao das respostas. Depois dessas etapas sera preparado um pedido concreto de orcamento.

Revisao independente de /root/pilot_review: nenhum bug importante ou limite cientifico omitido identificado. Conferiu conjugacao, mascaras, isolamento dev, selecao/manifesto e hashes dos dois rascunhos. Revisao somente leitura; os 194 testes foram executados pelo implementador.
