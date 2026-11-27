# MVP do TCC: composição de circuitos com um modelo de 1,5B

Status: desenho aprovado pelo autor na conversa, com autorização para detalhar o plano de implementação; não autoriza geração paga nem treinamento. Data local do documento: 2026-11-16.

## Objetivo e decisões acordadas

Investigar em que medida treinamento supervisionado com exemplos verificados melhora a geração de circuitos por um modelo de 1,5B em composições inéditas. O tamanho do modelo é parte do objeto de pesquisa, não apenas uma limitação de hardware.

Recorte aceito: pedidos textuais explícitos, circuitos de 3–8 qubits (incluindo ancillas), composição de 2–3 habilidades, até uma restrição adicional, Qiskit e simulação clássica. Até três tentativas por tarefa. Avaliação proposta de 60 tarefas: 20 instâncias conhecidas, 20 composições inéditas, 20 tarefas de duas famílias não treinadas. O produto entrega código e relatório de garantia.

Não inclui promessa de atender qualquer pedido, hardware quântico real, treinamento de um modelo maior ou demonstração de generalização irrestrita. Pedidos incompletos e esclarecimento interativo ficam fora da avaliação principal deste MVP.

## Evidência de partida

Fonte: `specs/001-qcircuit-agent/report-notes.md`, entradas de 2026-11-15 a 2026-11-16/17.

- ft-v1: ganho de compila@1 de 18 para 109 nas 120 tarefas antigas, sem ganho funcional correspondente; o gerador não recebia o enunciado integral.
- ft-v2: 85/122 contra 0/122 do ft-v1, mesmos IDs de validação, bf16 via Transformers, geração gulosa, 2.048 tokens novos e mesmo avaliador. Mesmas completions; inclusão do enunciado nos prompts e novo treinamento.
- Isso mede aprendizagem dentro da distribuição. Não mede as novas composições propostas aqui.
- O planejador do ft-v1 falhou no parsing em 81/120 tarefas; o grafo continuou após `aborted`. Esse defeito deve ser resolvido antes de medir o sistema completo.
- O protocolo antigo abandonou exclusão por mecanismo compartilhado, pois ela inviabilizava treino útil. Esta proposta não restabelece essa regra: habilidades elementares podem ser compartilhadas; a composição completa e os exemplos de teste não podem entrar no ajuste.

## Abordagens e escolha proposta

1. Ampliar somente instâncias das sete famílias: simples, mas insuficiente para a pergunta sobre composição.
2. Geração direta com habilidades e composições variadas: continuação controlável do ft-v2; recomendada como MVP.
3. Treino explícito de decomposição e reparo: potencialmente útil, mas muda dados, execução e orçamento; extensão posterior, fora do experimento principal.

O autor aprovou o desenho, incluindo a abordagem 2 e os detalhes abaixo. As famílias candidatas permanecem condicionadas à auditoria descrita neste documento.

## Habilidades e famílias

Treinar quatro grupos: preparação de estados e emaranhamento; permutação e operações reversíveis; fases diagonais e controles; composição de registradores e operações inversas. Limpeza de ancillas deve ser ensinada explicitamente se aparecer no teste. Os geradores de dados existentes são reutilizados onde seus contratos forem adequados.

Exemplos de composições candidatas: preparar um estado e aplicar uma transformação controlada; computar um predicado reversível, aplicar fase e descomputar; permutar registradores antes e depois de uma transformação. Fixar a ordem e os parâmetros no enunciado, sem exigir uma decomposição específica quando outras forem válidas.

Famílias candidatas reservadas: amplificação de amplitude com oráculos booleanos explícitos e estimação de fase de unitárias pequenas explicitamente especificadas. Dez tarefas de cada. São escolhas novas e deliberadas, não holdout cego. Antes de fixá-las, auditar os dados anteriores: se houver exemplos completos dessas famílias, substituir a candidata ANTES da geração ou retirar esses exemplos do treino novo e registrar a decisão. Não declarar ausência no pré-treino do modelo base, que não é auditável aqui.

Compartilhar QFT, controles e preparação com essas famílias é permitido e será documentado. O resultado mede transferência para famílias ausentes do ajuste supervisionado, não mecanismos nunca vistos. Variações de parâmetros da mesma construção não contam como composições inéditas.

## Partições e proteção da avaliação

Criar um benchmark novo, separado das 120 tarefas históricas e dos 122 exemplos já usados no diagnóstico. Fixar IDs, enunciados, contratos, seeds e hashes antes de produzir novos dados de treino.

- Teste A: 20 novas instâncias de famílias ensinadas, sem duplicatas semânticas do treino.
- Teste B: 20 tarefas distribuídas em pelo menos cinco esquemas de composição reservados integralmente; os blocos podem aparecer no treino, o esquema completo não.
- Teste C: 20 tarefas, dez de cada família reservada. Resultado exploratório por família.
- Desenvolvimento: 30 tarefas distintas, dez por categoria. Em C usar famílias de desenvolvimento diferentes das duas finais. Usar este conjunto para diagnóstico e escolhas; não selecionar checkpoints pelo teste final.

Auditar similaridade lexical e equivalência funcional entre treino e teste; registrar casos revisados. Não transferir automaticamente os limiares lexicais antigos para a nova distribuição. Mesmo circuito com texto diferente continua sendo duplicata. Para igualdade, usar o contrato pertinente: estado, unitária ou ação no subespaço válido de ancillas.

Respostas e referências de teste ficam restritas ao avaliador. O RAG permanece fixo entre braços e não incorpora soluções nem enunciados do novo teste. Documentação geral de algoritmos é permitida: portanto, a alegação é transferência com o suporte declarado, não conhecimento exclusivamente nos pesos.

## Contratos de corretude

Cada tarefa declara número e ordem dos qubits, entradas válidas, ação esperada, ancillas, tolerância e restrição opcional. Qiskit e convenção little-endian explicitados. Não usar medição em base computacional como prova de fases corretas.

- Preparação: equivalência do estado a partir da entrada declarada, até fase global.
- Transformação: equivalência unitária até fase global; em 8 qubits a matriz tem dimensão 256 por 256.
- Ancillas: comparar a ação em todas as entradas do subespaço válido e verificar restauração das ancillas; não exigir ação sobre entradas proibidas.
- Probabilidades: usar somente quando o pedido realmente se limita a distribuição, sem alegação sobre fase.
- Restrições: verificar de forma determinística, declarando se valem antes ou depois da transpilação.

Validar cada referência por construção independente e incluir mutações que devem falhar: sinal de fase, controle/alvo trocado, ordem de operações e ancilla não limpa. Fixar tolerâncias antes da avaliação e registrar seus valores no manifesto; proposta inicial para verificações exatas: atol=1e-8, rtol=0, com fase global removida de forma consistente. Se uma referência não puder ser validada, a tarefa não entra no teste congelado.

## Treinamento e comparação

Piloto de dados: 200 exemplos verificados para conferir formato, diversidade, cobertura e comprimento. Treino principal proposto: aproximadamente 2.400 exemplos, equilibrando quatro grupos de habilidades e composições permitidas. O número é orçamento inicial, não requisito científico; fixar distribuição e orçamento após o piloto de dados, antes do treino e sem consultar o teste.

Todos os prompts incluem o enunciado integral. Professor recebe o mesmo problema e suas restrições; somente completions aprovadas entram no dataset. Preservar identidade dos dados, rejeições e custo. Chamadas pagas exigem autorização específica de gasto já prevista no projeto.

Treinar o novo adapter a partir do mesmo modelo base do ft-v2, reutilizando a receita QLoRA viável e selecionando checkpoint por validação interna separada. Não continuar do ft-v2 nesta primeira comparação: isso confundiria a composição do dataset com histórico de treinamento adicional. Arquivar ft-v2 como referência secundária.

Comparação principal: base versus novo modelo ajustado. Mesmo enunciado, RAG, decodificação, limite de contexto, teto de saída e ambiente. Primeira etapa em bf16/Transformers; segunda etapa verifica o artefato servido quantizado, sem misturar os dois resultados.

Planejador e crítico permanecem no modelo base e não mudam entre braços. Apenas o gerador troca. Ambos os braços recebem o enunciado completo mesmo se requisitos extraídos forem incompletos. Planejador malformado deve produzir falha explícita, não continuação silenciosa. A taxa de falha do pipeline aparece no denominador total; reportar também o alcance do gerador.

O reparo utiliza o loop existente com teto de três tentativas, sem treino de reparo novo. Fixar 2.048 tokens de saída por chamada de geração inicialmente e medir truncagem no desenvolvimento; se insuficiente, revisar antes de congelar a configuração. Fixar também limites dos demais papéis e reportar tokens totais: mesmo teto de tentativas não implica mesmo consumo.

Feedback permitido ao gerador e ao crítico: enunciado, código produzido, falhas de execução/transpilação e verificações derivadas de requisitos explicitamente declarados pelo usuário. Resultados exclusivos dos oráculos ocultos, incluindo aprovação/reprovação, valores esperados e diferenças contra referências, não condicionam as tentativas nem são renderizados nos prompts. O avaliador pontua os candidatos separadamente; definir sucesso acumulado como algum candidato correto entre os até três produzidos pelo protocolo público. A seleção exibida pelo produto não deve ser confundida com essa métrica.

## Métricas e leitura

Primárias: corretude na primeira tentativa por grupo e diferença pareada base–ajustado. Secundárias: corretude em até três tentativas, compila@1, falhas por camada, chamadas, tokens e latência por tarefa, inclusive falhas. Reportar numeradores e denominadores, pares que melhoram/pioram, e intervalos apropriados; não tratar variações da mesma família como evidências independentes de generalização entre famílias.

Nenhuma meta arbitrária de acurácia define sucesso do TCC. A entrega é um experimento reprodutível que responde ao recorte. Vinte tarefas por grupo e duas famílias reservadas sustentam conclusões limitadas; um resultado nulo é reportado. Não escolher um novo dataset após observar o teste e reapresentar a mesma avaliação como final inédita.

## Etapas e condições de avanço

1. Aprovar este desenho; fechar matriz de habilidades e composição em um plano de implementação.
2. Auditar sobreposição e validar referências do benchmark novo; congelar as partições.
3. Separar os papéis do modelo, tratar o aborto do planejador e verificar o caminho de inferência.
4. Produzir o piloto e fixar distribuição, orçamento e configuração usando somente desenvolvimento.
5. Produzir dados aprovados, treinar e avaliar; congelar modelo antes de abrir o teste final.
6. Verificar o artefato quantizado e apresentar demonstração com limites explícitos.

Entregáveis: manifesto do benchmark e seus oráculos, dataset e proveniência, adapter e manifesto de treino, registros de comparação, tabela por grupo e relatório. Publicação de pesos/dados depende das licenças; não faz parte desta autorização.

## Referências internas

Revisão independente do desenho realizada: nenhuma decisão essencial faltante para elaborar o plano. Incorporada a explicitação da fronteira de feedback no reparo. Aprovação do autor registrada na conversa antes da elaboração do plano.

- `specs/001-qcircuit-agent/report-notes.md`, entradas recentes do ft-v1 e ft-v2.
- `specs/001-qcircuit-agent/distill-family-selection-v2.md`, conflito entre exclusão de mecanismos e treino útil.
- `docs/relatorio/06-achados.md`, critérios independentes, cegueira de fase e integridade de medição.
- `specs/001-qcircuit-agent/training-handoff.md`, roteiro histórico; usar as correções registradas nas notas recentes.
