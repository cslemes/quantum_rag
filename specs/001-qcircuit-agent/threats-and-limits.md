# Ameaças à Validade, Limitações e Questões em Aberto

## Threats to validity

Tudo que limita o que pode ser afirmado a partir deste desenho experimental.

- **Todo tempo de parede registrado antes da execução de piso é inválido
  (F18).** O cache de respostas em disco nunca foi limpo entre execuções, e
  as chamadas com prompt idêntico (planner de toda tarefa, geração da
  tentativa 1) eram servidas do disco: ~720 de ~3.900 chamadas, ~18%. Medido
  a frio, o ritmo é ~31 s/run contra 18-21 s antes. Consequências: o ganho de
  −34% atribuído à correção de roteamento foi retirado, e **SC-007 pode
  falhar a frio** — o "2 h 45 min" tinha 15 min de margem que eram o cache.
- **Dois critérios de sucesso foram emendados DEPOIS de medir, e por isso
  descrevem o sistema em vez de restringi-lo (F23).** A independência de um
  critério é por critério e por versão, não por documento:
  - **SC-001 a SC-006 e SC-009**: alterados pela última vez em `401dd58`
    (2026-09-11), antes da primeira execução completa (2026-09-19). São
    critérios independentes no sentido forte — foram escritos sem conhecer o
    artefato, e a anterioridade é checável na ordem dos commits.
  - **SC-007**: teto passou de 3 h para 4 h em `a837d85` (2026-09-23), depois
    de medir 3 h 26 min. A emenda é argumentada (o 3 h era estimativa anterior
    a qualquer medição, e as medições que pareciam cumpri-lo tinham cache
    quente), e ainda assim "SC-007 passa" não é evidência do mesmo tipo que
    "SC-003 passa".
  - **SC-008**: reescrito no mesmo commit, depois de medir 50% e depois 36,7%
    de divergência.

  Nenhuma das duas emendas é desonesta, e ambas estão registradas com o
  raciocínio. O que não se pode fazer é citá-las como se restringissem o
  sistema: elas o descrevem.
- **Uma checagem contra critério auto-rascunhado não é evidência (F23).**
  A interface oferece rascunhos de asserção derivados da distribuição
  observada; checá-los contra o mesmo circuito passa por construção, inclusive
  quando o circuito está errado (medido: circuito uniforme de 25% "verificado"
  contra asserções que descreviam seus próprios 25%). Qualquer número ou
  demonstração que dependa de uma checagem com `circular=True` não sustenta
  nada sobre corretude.
- **O braço de API é um RETRATO, não uma medição reprodutível** (declarado
  antes de rodar, 2026-09-26). Não existe análogo de `reset_per_run` para um
  modelo remoto: não há modelo a descarregar nem controle sobre o estado do
  servidor, o provedor pode trocar o modelo por baixo de um mesmo
  identificador entre execuções sem mudança visível de versão, e a
  decodificação não é determinística nem com seed. O braço local (qwen,
  replay-idêntico 0/360, independência verificada sob reset) continua sendo o
  reprodutível; o de API responde "como este modelo, neste dia, se comporta
  nesta arquitetura", e é reportado com data, provedor que serviu cada
  chamada (fixado, sem fallback) e custo medido. Nenhuma comparação por
  tarefa entre duas execuções do braço de API tem a garantia que o braço
  local tem.
- **A replay-identidade não é independência (F28).** O que se mostrou é
  0/360 idênticos sob uma sequência de chamadas fixa — forte, e raro em
  sistemas com LLM no laço. Não se mostrou, e é falso no protocolo em que
  todas as execuções até 2026-09-26 rodaram, que o resultado de uma (tarefa,
  seed) independe das anteriores: o estado de cache do servidor atravessa
  tarefas e muda a saída a `temperature=0`. Toda comparação por tarefa entre
  execuções com prompts diferentes — T090c incluída — carrega essa
  contaminação, e a diferença entre seeds medida dentro de uma execução
  mistura efeito de seed com efeito de história. A partir de F28 as
  execuções usam `reset_per_run`; números anteriores a isso não devem ser
  comparados por tarefa com números posteriores.
- **Zeros são robustos; deltas pequenos não são (F15, F19).** `verificado@1 =
  0,0%` sobre 341 runs é um zero REAL: ruído de amostragem pode mover um
  número, não pode fabricar 341 ausências de sucesso na primeira tentativa. A
  recíproca também vale e é a parte inconveniente: **todo delta pequeno e
  não-nulo da história deste projeto está ininterpretável até o piso de ruído
  ser medido** — inclusive `compila@1` 10,9% → 15,6% (que a correção medida
  não podia causar, F16), a taxa de sucesso 1,8% → 1,1%, e a fidelidade média
  condicional 12,0% → 7,4%. Nenhum deles deve ser citado como efeito.

- **SC-008 NÃO está satisfeito e nunca esteve (F15, F17).** Duas fontes de
  não-determinismo em série: `temperature` não fixada (corrigida) e empates
  da fusão RRF resolvidos arbitrariamente pelo Qdrant (corrigida). Medido:
  50,0% de divergência por tarefa antes, 36,7% com só a primeira corrigida.
  As duas correções estão no código; **a medição que as valida ainda não foi
  feita**. Nenhum número comparativo deste relatório deve ser lido como efeito
  de um tratamento enquanto isso não for refeito.
- **Duas execuções do mesmo código divergiam em 26,1% já na tentativa 1
  (F15).** `temperature` não era fixada, e um seed sozinho não torna o Ollama
  determinístico. Isso invalidava qualquer comparação antes/depois e tornava
  SC-008 inalcançável. Corrigido (`temperature=0`), mas **as duas execuções já
  registradas carregam o ruído** e não devem ser usadas para atribuir efeitos
  pequenos.
- **O corpus de retrieval não é reprodutível entre ingestões (F13).** É
  raspado ao vivo, e uma resposta HTTP transitória derruba uma página em
  silêncio com a ingestão saindo com código 0 — 1020 vs 1019 chunks em duas
  execuções do mesmo código. Como o corpus é o tratamento num sistema RAG,
  duas execuções da suíte só são comparáveis se `qdocs_points` (agora
  registrado em `lib_versions`) coincidir. Enquanto não for pinado, SC-008
  mede estabilidade do harness MAIS deriva do corpus, sem separar as duas.

- **QAOA e VQE H₂ com parâmetros fixos medem fidelidade de CONSTRUÇÃO do
  ansatz, não capacidade de OTIMIZAÇÃO.** `gamma`/`beta` (QAOA, T045) e
  `theta` (VQE H₂, T045) são entregues exatos no enunciado — removendo a
  liberdade de escolha de parâmetro que tornaria a tarefa "encontre bons
  parâmetros" em vez de "reproduza fielmente este circuito parametrizado
  específico". Uma taxa de sucesso alta nessas 6 tarefas (3 QAOA + 3 VQE)
  NÃO deve ser lida como evidência de que um gerador sabe otimizar
  QAOA/VQE — só que sabe reproduzir um circuito já especificado. Precisa
  de menção explícita sempre que resultados dessas 6 tarefas forem citados
  na análise de erro (T064) ou em qualquer figura agregada. Fonte: D3e,
  D3e-3.
- **`delta_perturbacao` quebrado POR FAMÍLIA de perturbação é descritivo,
  não inferencial, nestes tamanhos de célula.** A distribuição final das 5
  famílias D12 nas 60 tarefas perturbadas é 11/14/15/11/9 (relative_phase/
  gate_set_restriction/qubit_ordering/symbolic_parameterization/
  composition) — não uniforme, porque várias combinações (tarefa × família)
  são estruturalmente vazias ou mudariam a física medida (ver F5). Efeitos
  de família e de tier ficam parcialmente confundidos. A métrica que
  carrega peso inferencial é o `delta_perturbacao` AGREGADO (canônica vs.
  perturbada, por gerador e por condição, T063/FR-023) — com 60 pares
  completos, essa agregação tem amostra suficiente; a quebra por família
  não tem, e uma célula pequena (ex.: `composition`, 9 tarefas no total, 2-3
  por tier) não deve ser lida como evidência mais forte do que realmente é.
  Fonte: D3j.
- **Teleportação está ausente do conjunto canônico.** O protocolo exige
  funcionar para um estado de entrada ARBITRÁRIO; nem `oracle_kind=
  "unitary"` nem `"statevector"` capturam isso, e fixar um estado de
  entrada específico admitiria circuitos acidentalmente corretos só para
  aquele estado — pior que omitir a tarefa. Substituída por aritmética
  booleana reversível no conjunto T1. O oráculo conceitualmente correto
  (fidelidade de canal sobre K estados de entrada aleatórios) está esboçado
  como trabalho futuro, não implementado — a convenção de como o circuito
  GERADO expõe "qual qubit é a entrada" não existe hoje, e defini-la mal
  criaria uma nova categoria de falso negativo. Um dos algoritmos mais
  citados de computação quântica está ausente do dataset; precisa constar
  explicitamente como limitação de cobertura, não ser omitido em silêncio.
  Fonte: D3d (Achado 1); `estado-e-aprendizados.md` §2.4.
- **A verificação por composição (acima de 12 qubits) é PROBABILÍSTICA, não
  exata.** `Operator.equiv()` materializa uma matriz densa 2ⁿ×2ⁿ — viável
  até ~13 qubits (268 MB em 12 qubits; 4,3 GB, inviável em 14). Acima
  disso, `check_alternative_construction` usa composição com a inversa +
  5 estados Haar-aleatórios (`random_statevector`), com probabilidade de
  falso positivo desprezível mas não nula. `SemanticResult.
  verification_method` registra qual caminho foi usado por execução — a
  análise DEVE poder segmentar por método, e qualquer figura que agregue
  resultados de tarefas acima e abaixo de 12-13 qubits sem essa segmentação
  mistura um teste exato com um probabilístico. Fonte: D3b.
- **A linguagem de asserção de US3 (v2) é forte para preparação de estado e
  propriedades qualitativas, fraca para tarefas cujo conteúdo inteiro é uma
  derivação numérica.** Achado do próprio desenho da gramática (não de uma
  execução): validando a sintaxe proposta a frio contra `qubo_ising_3var`
  (T3) — "aplique a fase diagonal exp(-i·γ·H) onde H vem de expandir um
  QUBO por uma substituição declarada" — a ÚNICA asserção não-vazia
  possível (`PHASE_DIFF` entre dois estados de base) exigiu expandir a
  substituição QUBO→Ising à mão (seis coeficientes, várias linhas de
  álgebra) antes de saber o que escrever: `PHASE_DIFF(|000>, |111>) ~=
  -0.5`, verificado obtendo H(+++)=-0.25, H(---)=0.75, γ=0.5. Essa mesma
  derivação é exatamente o que CONSTRUIR o circuito exige — para esta
  classe de tarefa, "saber o que quero verificado" e "saber como
  implementar" colapsam na mesma conta, contradizendo diretamente a
  premissa central de US3 (spec.md: a asserção deve ser escrevível por
  quem sabe o que quer mas não como implementar). Contraste medido no
  mesmo exercício: a mesma gramática, aplicada a preparação de estado
  (GHZ) ou a propriedades qualitativas (autoestado coletivo, restrição de
  gate set), não exige nenhuma derivação — só conhecimento conceitual do
  que a tarefa pede. **A gramática não foi alargada para cobrir este
  caso** — alargá-la para aceitar uma derivação pronta equivaleria a
  aceitar uma referência disfarçada, o que anularia o ponto de US3
  (verificação SEM referência). Registrado como limitação de cobertura,
  não como lacuna a fechar. Fonte: exercício de validação a frio da
  gramática de asserção (v2, US3), antes de qualquer implementação.
- **As 50 consultas sintéticas de avaliação de recall (`tests/retrieval/
  queries.jsonl`, T040) foram autoradas pela mesma pessoa/processo que
  construiu e ingeriu o corpus.** Consequência demonstrada, não hipotética:
  D17-1 encontrou que 26 de 44 alvos `intent_phrasing` tinham uma resposta
  irmã legitimamente correta que o gabarito original não reconhecia,
  porque foi autorado contra um corpus de 186 chunks que nunca continha as
  duas versões do mesmo conceito competindo (D17-1). Isso já foi corrigido
  para essas 26 entradas especificamente (campo `also_correct`), mas o
  padrão geral — quem escreve as consultas de avaliação conhece a estrutura
  do corpus que construiu — é um viés estrutural do desenho, não eliminado
  pela correção pontual, e deve ser declarado como tal. Fonte: `research.md`
  T040 (`tasks.md`), D17-1 (consequência medida).

---

## Open questions for the advisor

### SC-007 reprovado a frio (205,8 min vs 180): paralelizar ou reduzir seeds?

Medido em 2026-09-22 na primeira execução completa com cache frio. A opção
importa porque muda o que a suíte mede, e T102 previa a decisão sem escolher:

- **Paralelizar por tarefa** (o `WorkerPool` já suporta, D1b): preserva 120
  tarefas × 3 seeds, logo preserva o poder estatístico do teste de McNemar
  proposto em T101b. Risco: execuções concorrentes ao MESMO servidor Ollama
  compartilham o estado interno que F19 mostrou influenciar a saída — a
  paralelização pode aumentar o piso de ruído, isto é, comprar tempo com
  reprodutibilidade, que é a moeda errada para este projeto.
- **Reduzir para 2 seeds**: leva a ~2,3 h, dentro do teto, e não toca no
  determinismo. Custo: menos pares (task, seed) discordantes, portanto menos
  poder para detectar regressão — precisamente a capacidade que o piso de
  ruído está sendo medido para quantificar.
- **Terceira via, não prevista em T102**: aceitar que 3 h era um teto
  calibrado contra medições com cache quente e re-derivá-lo do custo real.
  O teto existe para que a suíte seja rodável com frequência (Princípio III);
  3 h 26 min ainda satisfaz esse propósito. Emendar SC-007 seria honesto se a
  justificativa for essa — e desonesto se for só para fazer o número passar.

**Recomendo decidir DEPOIS do piso de ruído (run A2)**, porque a escolha entre
paralelizar e cortar seeds depende de quanto poder estatístico existe hoje, e
esse número ainda não existe.


Itens genuinamente em aberto, não decisões pendentes de implementação.

> **Nota datada, 2026-09-15** (migração v1→v2, ver `MIGRATION.md`): duas das
> perguntas abaixo — o segundo anotador para κ e a calibração de descarte de
> D12 — **deixaram de estar em aberto**, mas não porque alguém respondeu:
> deixaram de existir como perguntas porque o trabalho que as fazia
> perguntas (T064, o critério de descarte via piloto C5) foi removido do
> escopo. É uma distinção que importa para o relatório — "resolvido por
> remoção" não é o mesmo que "resolvido", e um leitor futuro não deve
> confundir os dois. Os itens permanecem abaixo, marcados individualmente,
> em vez de apagados — o mesmo padrão não-destrutivo de `research.md`
> (D8/D9/D12).

- **Título formal do projeto.** Três nomes em circulação:
  `qcircuit-agent`, "Quantum-RAG" (nome do diretório do repositório), "LLM
  Quantum Copilot". "Quantum RAG" colide com o termo já estabelecido na
  literatura para "recuperação acelerada por algoritmos quânticos"
  (quantum-accelerated retrieval) — um risco de confusão que pesa contra
  essa opção. Fonte: `estado-e-aprendizados.md` §7.
- **Reunião com o orientador.** Pendente desde o início do projeto (ver
  `estado-e-aprendizados.md` §7). ~~O congelamento de escopo M2 (dataset e
  conjunto de geradores imutáveis, ver `plan.md`) é o último ponto barato
  para incorporar qualquer mudança de direção — a reunião precisa
  acontecer antes de M2, não depois.~~ **SUPERADA em 2026-09-15** (migração
  v1→v2): `plan.md` não fala mais em "conjunto de geradores imutáveis" —
  M2, hoje, é só "`validate_oracles.py` 120/120 verde" mais uma nota de
  estabilidade da suíte de referências, não um congelamento de escopo
  contra o qual medir a urgência da reunião.

  Isso não é só uma correção de referência cruzada — é uma inversão real,
  e material de relatório por si só. Em v1, o conjunto de tarefas
  PRECISAVA ficar congelado em M2 porque a matriz experimental comparava
  geradores × condições sobre o MESMO instrumento de medida: adicionar uma
  tarefa no meio do experimento mudaria o que estava sendo medido a meio
  do caminho, invalidando a comparação entre braços que já tinham rodado
  contra o conjunto antigo e os que rodariam contra o novo. Em v2 não há
  mais braços a comparar — a suíte de regressão não está isolando o efeito
  de nada contra um instrumento fixo, está checando se o sistema ainda
  passa nas tarefas que já passava. Sob esse critério, **crescer a suíte
  só pode aumentar a cobertura de regressão, nunca invalidar uma
  comparação que não existe mais** — adicionar uma tarefa nova é
  estritamente uma melhoria, não um risco a conter atrás de um
  congelamento. A pressão que fazia M2 ser "o último ponto barato para
  mudar de direção" em v1 não tem equivalente em v2: não há mais uma
  janela que se fecha, porque não há mais um instrumento de medida
  compartilhado para proteger.
- **Segunda anotação independente para o cálculo de Cohen's κ (T064,
  FR-024, v1).** ~~A taxonomia qualitativa de erros exige dupla anotação em
  20% da amostra (150 falhas estratificadas), com discordâncias indo a um
  terceiro anotador que decide por maioria. Depende de disponibilidade de
  um terceiro — sem isso resolvido, trava na semana 11 do cronograma.~~
  **SUPERADA em 2026-09-15** (migração v1→v2): T064 foi removida do escopo
  (`MIGRATION.md` §3 — "a remoção de T064 elimina o risco mais frágil do
  projeto"). Não há mais taxonomia com dupla anotação, logo não há mais
  segundo anotador a arranjar — a pergunta não foi respondida, deixou de
  existir. Fonte original: `spec.md` v1 (κ ≥ 0,70), `tasks.md` v1 T064
  (ambos reescritos em v2; a citação acima é histórica).
- **Calibração de descarte das perturbações (D12, v1).** ~~O critério —
  descartar uma perturbação onde o gerador de fronteira, na condição
  completa (C5), não passe de 20% de acerto — exige RODAR geradores contra
  as 60 tarefas perturbadas. Essa decisão só pode ser tomada no piloto
  (T055), não antes; até lá, as 60 variantes perturbadas construídas em
  T048 são candidatas, não confirmadas.~~ **SUPERADA em 2026-09-15**
  (migração v1→v2): o critério de descarte dependia da condição C5 e do
  piloto T055, nenhum dos dois existe mais (`research.md` D12, marcada
  SUPERADA na migração). As 60 variantes perturbadas de T048 permanecem
  construídas e verificadas — mudam de função (controle de contaminação →
  teste de robustez, `MIGRATION.md` §2), sem precisar de nenhuma calibração
  de descarte para isso. De novo: resolvida por remoção do critério, não
  por uma resposta à pergunta original.
- **Nota, não pergunta em aberto**: "treinar ou ajustar fino qualquer
  gerador" já está explicitamente listado em Out of Scope (`spec.md`) —
  não é uma extensão a decidir, é uma exclusão já fixada. Registrado aqui
  só para que uma leitura futura deste documento não reabra a pergunta sem
  necessidade.

---

## Reproducibility appendix material

Material para a seção de reprodutibilidade/apêndice metodológico.

**Ambiente canônico** (D15): container Linux via `docker-compose.yml`
(`app` + `qdrant`), Ollama nativo no host Windows, alcançado via
`host.docker.internal:11434`. Desenvolvimento e a matriz experimental
completa DEVEM rodar nesta mesma configuração — nunca uma mistura de
execução nativa Windows e containerizada entre sessões, porque o
`WorkerPool` (D1b) depende de `fork` (herança copy-on-write, só disponível
nativamente no Linux) para a amortização medida de ~1,58 s → ~0,0002 s por
chamada; sob `spawn` nativo do Windows a mesma otimização não existe.

**Hardware de referência** (`plan.md`): Ryzen 7 5700X, 32 GB RAM, RTX 3070
8 GB. IBM Quantum open plan para a validação em hardware real (US4, T068).

**Versões pinadas** (`plan.md`, D1, D5b):

| Componente | Versão |
|---|---|
| Python | 3.11 |
| Qiskit | 1.2.4 |
| qiskit-aer | 0.15.1 (CPU por padrão — ver D1; variante `-gpu` opcional) |
| Qdrant | 1.12 (imagem `qdrant/qdrant:v1.12.x` fixada) |
| Framework de orquestração | LangGraph |
| Validação de dados | Pydantic v2 |
| Embeddings | fastembed (denso + esparso BM25/IDF) |

**Como uma execução é reproduzida a partir de config**: `run_id = hash(config
+ git_sha + timestamp)` (`config.py`, T015) — todo `RunRecord` carrega
`git_sha` e `lib_versions` (incluindo a versão do Ollama, consultada em
tempo de execução via `GET /api/version` do host, já que o Ollama não é
mais fixado por tag de imagem desde que saiu do compose — D15 item 3;
fallback `"unknown"` se o host estiver inacessível). `num_ctx` gravado é o
valor EFETIVO enviado na requisição (D10b), nunca herdado de default de
servidor. Execução dirigida por `config.yaml` (`make eval`).

**Convenção de hash de snapshot do Qdrant** (T036b, `contracts/
retrieval.md`): `snapshot(client, out_dir)` cria um snapshot da coleção via
`POST /collections/{name}/snapshots`, baixa para `out_dir`, e retorna nome,
caminho local e **sha256 do arquivo**. Esse hash entra no `run_id` —
permite reconstruir bit a bit, numa semana posterior do cronograma,
exatamente o corpus recuperável no momento em que uma rodada foi executada,
mesmo que a documentação upstream (Qiskit release notes, etc.) tenha
mudado no intervalo. Chamado ao fim da ingestão e antes de cada rodada
experimental.

**Escala da matriz experimental** (`plan.md`): 3 geradores (2 de fronteira
via API + 1 local) × 5 condições (C1–C5) × 120 tarefas (60 canônicas + 60
perturbadas) × 3 seeds = **5.400 execuções**. Meta de wall-clock: ≤72h.
Corpus de documentação: ~15k unidades (chunks).

---

## To measure

Números que o relatório provavelmente precisa, ainda não registrados em
nenhum lugar — não reconstruídos de memória, listados aqui como pendência.

- **Validação pendente, amarrada à US7 — o gerador otimiza para as
  asserções e ignora o resto do pedido?** (`tasks.md` T090b). Desde T090b
  o gerador vê as asserções declaradas desde a primeira tentativa. O risco
  é um circuito que satisfaz o que foi afirmado e ignora o resto do que foi
  pedido. **Por que não foi medido ainda**: nenhuma das 120 tarefas da suíte
  declara asserção, então seus prompts são byte a byte idênticos antes e
  depois (fixado por teste), e um antes/depois na suíte sairia igual por
  construção; e o runner da suíte (`bench/runner.py`, US7) não existe.
  **Por que só o oráculo mede isso**: um circuito que satisfaz as asserções
  e ignora o resto passa em todas elas por definição, e só a comparação com
  a referência verificada o denuncia. **Desenho**: (1) um subconjunto de
  tarefas da suíte recebe asserções escritas A FRIO a partir do enunciado,
  nunca do oráculo (mesmo protocolo de F7), cobrindo os três tipos de
  escopo que F7 achou; (2) cada tarefa roda em dois braços com os mesmos
  seeds: asserções declaradas mas OCULTAS do gerador, e asserções
  VISÍVEIS; (3) os dois braços são pontuados pela comparação com a
  referência (`semantic_check`), não pelas asserções; (4) métricas por
  tarefa, não só agregadas: taxa de acerto contra o oráculo em cada braço,
  e a assinatura exata do risco, **"todas as asserções passam E o oráculo
  reprova"**, comparada entre braços. Um aumento dessa assinatura no braço
  visível é evidência direta do risco; uma queda na taxa de acerto sem
  aumento da assinatura é outro problema e precisa ser separado dele.
  **Precondições**: runner da US7; tarefas com asserções; retrieval
  disponível (Qdrant fora do ar no ambiente atual) ou stub declarado como
  tal no resultado.
- **Valor real de Cohen's κ** (T064) — a meta é ≥0,70 (`spec.md`), mas
  nenhuma anotação dupla foi executada ainda; depende também da pergunta
  em aberto sobre o segundo anotador.
- **`delta_perturbacao` agregado real**, por gerador e por condição (T063)
  — nenhuma execução da matriz ocorreu ainda; toda a discussão de F5 e da
  limitação correspondente é sobre o DESENHO da métrica, não seu valor.
- **Custo em USD e tempo real extrapolado do piloto** (T055, fecha D8
  — teto de iterações —, D9 — idioma dos prompts —, D12 — descarte de
  perturbação —, e o orçamento de API) — nenhum piloto formal rodou ainda.
- **Resultado do piloto formal de D4** (modelo de embedding) — não
  bloqueante para prosseguir (D17-1, já que M1 passa sem ele), mas ainda
  não executado; os dois falsos negativos genuínos remanescentes (rotação
  em X/Y) são o material de partida se/quando esse piloto rodar.
- **Validação em hardware IBM real** (US4, T068) — `results/{run_id}/
  hardware.jsonl` ainda não populado; nenhuma tarefa foi executada contra
  hardware físico até o momento deste registro.
- **Recall@8 pós-expansão final do corpus**, se o corpus crescer de novo
  além dos 1.020 chunks atuais — D17 exige reavaliação de M1 a cada
  expansão significativa; o número de 0,9524 vale para o corpus como está
  hoje, não é uma garantia permanente.

