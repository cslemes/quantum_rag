# MVP de composição com 1,5B — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans or, if selected by the user, superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** construir um experimento reprodutível de geração de circuitos por um modelo de 1,5B em instâncias, composições e famílias reservadas.

**Architecture:** reutilizar a montagem única do grafo, os validadores e o pipeline de destilação. Adicionar um benchmark versionado de composição com avaliação posterior e isolada: referências ocultas nunca determinam o feedback nem a parada do gerador. Separar clientes por papel, trocando somente o gerador entre os braços.

**Tech Stack:** Python 3.11, Qiskit 1.2.4, Aer 0.15.1, LangGraph, Pydantic, pytest, Transformers/PEFT/QLoRA no ambiente de treinamento já registrado.

**Spec:** `docs/superpowers/specs/2026-11-16-mvp-composicao-1p5b-design.md` (aprovado).

## Global Constraints

- Modelo de 1,5B; 3–8 qubits incluindo ancillas; 2–3 habilidades; até uma restrição adicional; até três tentativas.
- Teste final: 60 tarefas, 20 por grupo A/B/C. Desenvolvimento: 30, dez por grupo. Validação de checkpoint separada de ambos.
- Grupo B: pelo menos cinco esquemas reservados. Grupo C final: duas famílias, dez tarefas cada; famílias de desenvolvimento diferentes.
- Professor atual: `teacher-deepseek-v4.1-flash-1017`, esforço high e identidade completa do perfil preservada. Nenhuma chamada paga sem teto autorizado.
- Enunciado integral em todo prompt do gerador. Planejador e crítico fixos no modelo base.
- Novo adapter começa no mesmo modelo base do ft-v2, não no adapter antigo.
- RAG congelado e idêntico nos braços. Resultados bf16 e quantizados reportados separadamente.
- Referências e resultados ocultos não entram nos prompts, no roteamento nem na seleção pelo produto.
- Preservar arquivos e resultados históricos. O workspace contém alterações prévias: não fazer staging geral nem sobrescrevê-las.
- Nomes de novos arquivos e interfaces abaixo são decisões deste plano; valores experimentais ajustáveis só podem mudar no desenvolvimento, antes do congelamento.

## Review Focus

- Fases relativas: comparação de colunas de uma unitária com fases independentes não pode aprovar transformação errada (tarefa 3).
- Ancillas: comportamento fora do subespaço permitido não deve reprovar; ancilla suja dentro dele deve reprovar (tarefa 3).
- Planejador malformado: não gerar código nem perder o status terminal (tarefa 4).
- Referência oculta: mudar o oráculo não pode mudar prompts, quantidade de tentativas ou código produzido (tarefa 6).
- Retomada/cache: repetição não pode virar medição nova nem duplicar exemplos ou gastos (tarefas 7 e 9).

## Estrutura e ordem

Novos arquivos de benchmark em `bench/composition/`: `schema.py` (contratos), `catalog.yaml` (partições), `builders.py` (construções), `verify.py` (referências), `audit.py` (sobreposição), `runner.py` (geração), `score.py` (pontuação posterior). Adicionar `__init__.py` quando o primeiro módulo for criado.

Novos módulos compartilhados: `src/qcagent/validators/subspace.py` para equivalência no subespaço e `src/qcagent/llm/transformers_client.py` para inferência local. Novos scripts: `scripts/composition_dataset.py` e `analysis/composition.py`. Não criar segunda montagem do grafo.

Dependências: 1 → 2 → 3; 1 → 4 → 5 → 6; 2+3+6 → 7 → 8 → 9 → 10. Cada tarefa de código termina com testes pertinentes e commit somente dos arquivos da tarefa, após conferir o diff. Não executar treinamento durante testes.

### Tarefa 1 — Preparar ambiente e contratos do experimento

**Arquivos:** criar `bench/composition/schema.py`, `tests/unit/test_composition_schema.py`, `bench/composition/protocol.yaml`.

**Interfaces:** `PublicTask(id: str, statement: str, n_qubits: int, assertions_text: str | None, constraint: dict | None)`; `EvaluationTask(public: PublicTask, group: str, family: str, schema_id: str, oracle_kind: str, reference_path: str, valid_inputs: list[int])`; `load_protocol(path: Path) -> Protocol`. Pydantic com campos extras proibidos. `Protocol` contém perfis por papel, versões, hashes, limites e partições.

- [ ] Verificar ambiente Linux/container existente, Python e dependências, sem recriar o `.venv` Windows quebrado nem baixar modelos silenciosamente. Registrar comandos e versões; usar `docker compose exec app python ...` se o serviço existente estiver disponível. Todos os comandos `python` abaixo se referem a esse ambiente validado.
- [ ] Escrever testes que aceitam 3 e 8 qubits, rejeitam 2 e 9, grupos desconhecidos, IDs repetidos e protocolo com mais de três tentativas; `PublicTask` deve rejeitar `reference_path`.
- [ ] Rodar `python -m pytest tests/unit/test_composition_schema.py -q` e confirmar falha pelas interfaces ausentes.
- [ ] Implementar contratos; protocolo inicial com seed 1, greedy, saída de geração 2048, contexto 16384, sem truncagem silenciosa. Limites iniciais dos outros papéis: 2048 tokens por chamada; registrar alterações feitas no desenvolvimento.
- [ ] Reexecutar testes; confirmar aprovação e registrar baseline de testes antes de mudanças. Commit restrito da tarefa.

### Tarefa 2 — Fixar matriz e partições sem vazamento

**Arquivos:** criar `bench/composition/catalog.yaml`, `bench/composition/audit.py`, `tests/unit/test_composition_partitions.py`.

**Interfaces:** `load_catalog(path: Path) -> list[EvaluationTask]`; `audit_partitions(tasks: list[EvaluationTask], training_metadata: list[dict]) -> list[dict]`, onde cada ocorrência tem `task_id`, `reason`, `training_id`.

- [ ] Escrever teste das contagens A/B/C=20/20/20, desenvolvimento=10/10/10 e IDs disjuntos; rejeitar esquema B final presente em treino ou desenvolvimento e família C final presente em treino ou desenvolvimento.
- [ ] Confirmar teste vermelho com `python -m pytest tests/unit/test_composition_partitions.py -q`.
- [ ] Montar 20 tarefas A como cinco por grupo de habilidades. B terá cinco esquemas de quatro tarefas: preparação→controle; predicado→fase→descomputação; permutação→transformação→inversa da permutação; emaranhamento→fase→inversa do emaranhamento; preparação em dois registradores→interação controlada. Os esquemas completos ficam fora do treino; definir operações concretas para impedir que nomes diferentes escondam o mesmo esquema.
- [ ] Auditar dados anteriores e os enunciados históricos. C candidato: amplificação de amplitude e estimação de fase. Desenvolvimento C: estimação de observável por teste de Hadamard e teste de SWAP, cinco instâncias cada. Nenhuma dessas quatro famílias completas entra no treino novo. Compartilhamento de blocos é explícito e permitido.
- [ ] Se a auditoria inviabilizar uma candidata, documentar substituição antes de produzir dados; nunca escolher pela taxa de acerto observada. Desenvolver B com esquemas distintos dos cinco finais. Gerar instâncias por seeds fixos e rejeitar equivalências semânticas entre partições na tarefa 3.
- [ ] Passar testes, salvar catálogo e relatório da auditoria; commit restrito.

### Tarefa 3 — Construir e validar referências independentes

**Arquivos:** criar `bench/composition/builders.py`, `verify.py`, `src/qcagent/validators/subspace.py`, `tests/unit/test_composition_oracles.py`, `tests/unit/test_subspace.py`.

**Interfaces:** `build_reference(task: EvaluationTask) -> QuantumCircuit`; `expected_action(task: EvaluationTask) -> numpy.ndarray`; `equivalent_subspace(actual: numpy.ndarray, expected: numpy.ndarray, *, atol: float = 1e-8) -> bool`; `verify_catalog(path: Path) -> dict`.

- [ ] Escrever testes com fase global comum aceita, fases relativas entre colunas rejeitadas, ancilla não limpa rejeitada e diferenças somente fora das entradas permitidas aceitas. Testar erro de ordem, de controle/alvo e de sinal com fixtures cujo efeito não seja nulo.
- [ ] Confirmar falhas com `python -m pytest tests/unit/test_subspace.py tests/unit/test_composition_oracles.py -q`.
- [ ] Implementar ação esperada por fórmula/matriz independente do construtor Qiskit. Subespaço: selecionar colunas das entradas válidas e comparar o bloco inteiro sob UMA fase global; não normalizar cada coluna separadamente. atol=1e-8, rtol=0. Preparação compara estados; transformação compara ação linear.
- [ ] Construir 90 referências e controles negativos; verificar explicitamente restauração de ancillas, convenção little-endian e restrição declarada. Não reaproveitar a mesma sequência de gates como segunda prova.
- [ ] Executar `python -m bench.composition.verify --catalog bench/composition/catalog.yaml`; exigir zero divergências e zero controles negativos indevidamente aceitos. Congelar manifesto com hashes de enunciados, contratos, referências e protocolo; commit restrito.

### Tarefa 4 — Separar papéis e terminar em aborto do planejador

**Arquivos:** modificar `src/qcagent/live.py`, `src/qcagent/graph.py`; criar `tests/unit/test_role_clients.py`, `tests/integration/test_planner_abort_terminal.py`.

**Interfaces:** adicionar a `LiveServices` campos opcionais `planner_llm`, `generator_llm`, `critic_llm`, todos `BaseLLMClient | None`, mantendo `llm` como fallback compatível. Montagem única resolve cada papel explicitamente.

- [ ] Escrever teste com três clientes falsos e inspeção de chamadas; cada nó deve chamar seu cliente. Teste integrado: planejador malformado retorna aborto terminal, gerador não é chamado.
- [ ] Confirmar falhas; implementar resolução por papel e rota terminal de `aborted`, preservando histórico e motivo.
- [ ] Rodar `python -m pytest tests/unit/test_role_clients.py tests/integration/test_planner_abort_terminal.py tests/unit/test_planner_malformed_response.py tests/contract/test_single_graph_assembly.py -q`; exigir aprovação. Commit restrito.

### Tarefa 5 — Inferência bf16 reprodutível

**Arquivos:** criar `src/qcagent/llm/transformers_client.py`, `tests/unit/test_transformers_client.py`; consultar `runs/_tools/val_gen_hf.py` sem depender desse diretório não versionado.

**Interfaces:** `TransformersClient(BaseLLMClient)` aceita caminho local dos pesos, identidade/hash, contexto e limites; implementa `_generate_impl` segundo a interface existente. Importações de treino opcionais, sem tornar Transformers obrigatório no container da aplicação.

- [ ] Escrever testes com modelo/tokenizer falsos: template idêntico ao treino, `do_sample=False`, bf16, limite 2048, contexto excedido recusado, identidade distinta para pesos distintos e saída truncada identificada.
- [ ] Confirmar falhas; implementar cliente e proveniência, incluindo versões e cache. Permitir carregamento sequencial dos modelos base/ajustado para caber na GPU; não quantizar silenciosamente nem substituir dtype.
- [ ] Rodar `python -m pytest tests/unit/test_transformers_client.py -q`. Depois, smoke local curto com modelo já disponível, registrando memória e tempo; falha de recursos bloqueia esse caminho e exige revisão operacional, não mudança silenciosa de precisão. Commit restrito.

### Tarefa 6 — Executar sem consultar o oráculo oculto

**Arquivos:** criar `bench/composition/runner.py`, `score.py`, `tests/integration/test_composition_blind_run.py`; modificar persistência de candidatos no grafo/estado apenas se o trace atual não guardar código suficiente.

**Interfaces:** `run_public(task: PublicTask, services: LiveServices, protocol: Protocol) -> dict`; `score_candidates(task: EvaluationTask, candidates: list[str]) -> list[dict]`. Registro público contém candidatos em ordem, status, prompts/hashes, tokens, latência, identidades por papel e cache; pontuação é arquivo separado.

- [ ] Testar que duas referências diferentes para o mesmo pedido produzem exatamente os mesmos prompts, candidatos e número de chamadas. Testar zero chamadas do gerador após aborto, máximo de três candidatos e falha de infraestrutura distinguida de erro de circuito.
- [ ] Confirmar falhas; executar a montagem única com `oracle=None`, sem `oracle_ref` no estado. Parar por verificação pública ou teto; não forçar três chamadas quando o grafo já termina legitimamente. Oráculo oculto não dispara reparo.
- [ ] Pontuar depois, incluindo erros estáticos. Registrar separadamente primeira resposta, algum candidato correto e candidato selecionado pelo produto. Tentativa inexistente não vira candidato incorreto adicional; tarefa abortada permanece no denominador total.
- [ ] Rodar `python -m pytest tests/integration/test_composition_blind_run.py tests/contract -q`; aprovação obrigatória. Commit restrito.

### Tarefa 7 — Piloto de dados com professor atual

**Arquivos:** criar `scripts/composition_dataset.py`, `tests/unit/test_composition_dataset.py`; estender `src/qcagent/distill/export.py` e `gate.py` para catálogo explícito sem mudar defaults históricos.

**Interfaces:** CLI `python scripts/composition_dataset.py --catalog PATH --protocol PATH --target-count N --out DIR --dry-run`; modo real exige `--authorize-spend USD`. Reutilizar autorização positiva de `distill/spend.py`; `export_dataset` recebe catálogo de exclusão opcional explícito.

- [ ] Testar falta de autorização antes de construir cliente; retomada não duplica aprovados; schema reservado é recusado; completion contraditória é rejeitada; prompt contém o enunciado verbatim.
- [ ] Implementar geração de tarefas permitidas e adaptadores às famílias existentes. Aplicar exclusão lexical calibrada com pares positivos/negativos do desenvolvimento e exclusão semântica pelos contratos da tarefa 3. Não usar só a heurística de substring do script de treino.
- [ ] Rodar `python -m pytest tests/unit/test_composition_dataset.py tests/unit/test_distill_export.py tests/unit/test_distill_gate.py -q`; depois dry-run, que deve fazer zero chamadas externas.
- [ ] Preparar pedido concreto de gasto com contagens, limite de chamadas e teto USD; só executar após autorização. Piloto: 200 exemplos aprovados, 50 por grupo de habilidades, incluindo composições permitidas. Registrar tentativas e rejeições, não apenas aprovados.
- [ ] Relatar qualidade por categoria, truncagem, tokens, comprimento, custo e diversidade. Verificar se falhas são do professor ou do avaliador antes de atribuir causa. Fixar distribuição principal de aproximadamente 2400 e orçamento com esse relatório, sem abrir teste final. Commit de código e manifestos, sem staging de pesos/dados grandes.

### Tarefa 8 — Exportar e treinar o novo adapter

**Arquivos:** modificar `scripts/train_qlora.py`; criar `tests/unit/test_composition_training_split.py`, `bench/composition/training.yaml`; saídas em `runs/composition-v1/`.

**Interfaces:** script aceita `--evaluation-catalog PATH` e `--split-manifest PATH`, além das opções existentes. Split interno estratificado por grupo/esquema, seed 1, 5% validação, sem duplicata funcional entre treino e validação.

- [ ] Testar exclusão de tarefas reservadas, repetibilidade dos IDs do split, ausência de truncagem silenciosa e mesma completion antes/depois da exportação.
- [ ] Passar `python -m pytest tests/unit/test_composition_training_split.py tests/unit/test_distill_export.py -q`. Congelar dataset, hashes, dependências e configuração, usando receita efetiva do ft-v2: duas épocas, rank 16, alpha 32, dropout 0.05, LR 2e-4, batch efetivo 16, max-len 12288. Conferir os valores contra manifesto real antes da execução e registrar divergências.
- [ ] Após autorização operacional para treino, executar smoke nos 64 exemplos mais longos, 20 passos, com caminho novo. Não reutilizar diretórios ft-v1/ft-v2. Exigir loss finita, sem OOM e relato de exemplos descartados; queda de loss sozinha não aprova qualidade.
- [ ] Treinar a partir do modelo base; selecionar adapter-best por validação interna. Registrar manifesto e guardar adapter-last como histórico. Não consultar teste final para escolher checkpoint.

### Tarefa 9 — Comparação pareada e congelamento final

**Arquivos:** criar `analysis/composition.py`, `tests/unit/test_composition_metrics.py`; gerar registros em `results/composition-v1/`.

**Interfaces:** `summarize_pair(base_records: list[dict], tuned_records: list[dict]) -> dict`; CLI `python -m analysis.composition BASE TUNED --out PATH`.

- [ ] Testar grupo com aborto no denominador, pares ausentes recusados, protocolo incompatível recusado, replay rotulado e nunca contado como repetição independente. Fixture deve distinguir acerto de algum candidato de acerto do selecionado.
- [ ] Implementar taxas por grupo, transições pareadas, intervalo descritivo da diferença por reamostragem pareada com seed fixo, contagens por esquema/família, tokens/custo/tempo de todos os casos. Não inferir generalização populacional entre famílias com apenas duas famílias C.
- [ ] Passar `python -m pytest tests/unit/test_composition_metrics.py -q`. Executar comparação no desenvolvimento; corrigir apenas com esses dados e congelar configuração, checkpoints e manifesto antes do teste final.
- [ ] Executar base e ajustado em bf16 nos 60 casos, mesmo protocolo e corpus, caches separados e auditados. Se ocorrer defeito de instrumento, versionar correção e repetir ambos os braços; registrar exposição anterior do teste.
- [ ] Gerar tabela por grupo sem escolher subconjunto favorável. Não comparar os números como se fossem a mesma população das 120 tarefas antigas ou dos 122 exemplos ft-v2.

### Tarefa 10 — Artefato servido e demonstração

**Arquivos:** reutilizar `scripts/serve_adapter.py`, modificar `generator_profiles.yaml` para perfil novo; criar `specs/001-qcircuit-agent/composition-mvp-report.md`.

- [ ] Converter usando procedimento efetivamente validado nas notas: merge bf16, GGUF f16 e quantização explícita registrada; não repetir a instrução antiga de quantização de GGUF por `/api/create` que falhou. Preservar hash do quantizador e digest final.
- [ ] Conferir template, contagem de tokens e fim de geração em exemplos de desenvolvimento. Repetir avaliação do artefato servido, identificando Q4_K_M e parâmetros efetivos, como resultado separado do bf16. Não selecionar nova quantização olhando o teste.
- [ ] Rodar testes de perfis, API e relatório de garantia pertinentes; realizar demo em três pedidos de desenvolvimento e um pedido explicitamente fora do escopo para demonstrar limites.
- [ ] Escrever relatório com resultados, denominadores, custo, limitações, falhas e instruções reproduzíveis. Informar que nenhum veredito oculto foi usado para selecionar a resposta apresentada ao usuário. Commit restrito, sem publicar pesos automaticamente.

## Conferência do plano

Cobertura: partições/holdout (2), oráculos e ancillas (3), falha do planejador/papéis (4), bf16 (5), fronteira de informação (6), professor e gasto (7), dados/treino (8), comparação (9), produto servido (10). As cinco condições de Review Focus têm testes nas tarefas indicadas. Aprovação do desenho não inicia operações pagas nem treinamento; esta entrega é o plano.
