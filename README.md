# Agente com Loop de Validação Executável e RAG Versionado para Síntese de Circuitos Quânticos com um Modelo de 1,5B

#### Aluno: [Cristiano da Silva Lemes](https://github.com/cslemes)
#### Orientador: Leonardo Alfredo Forero Mendonza

---

Trabalho apresentado ao curso [GenAI e LLM MASTER](https://ica.ele.puc-rio.br/cursos/ia-generativa-large-language-models/) como pré-requisito para conclusão de curso e obtenção de crédito na disciplina "Projetos de Sistemas Inteligentes de Apoio à Decisão".

> **Status: MVP.** O sistema completo funciona (planejador, recuperação, gerador, verificador e interface), mas o modelo de 1,5B foi treinado em 24 contratos de circuito e só é confiável dentro deles. Fora desse escopo, como em Grover, QPE ou QAOA, ele quase sempre falha. Para ser uma ferramenta geral, o projeto precisa de mais famílias de contratos, mais dados destilados e verificados, e de um conjunto de teste selado. Veja as seções 3 e 4.

### Demonstração

**Usar a aplicação online:** **[qweniskit.cris.run](https://qweniskit.cris.run)** (alternativo: [qcagent-4luagkb2ka-uc.a.run.app](https://qcagent-4luagkb2ka-uc.a.run.app)). Nada para instalar: escolha um exemplo e clique em *Build circuit*. A interface e o verificador rodam no Google Cloud Run, e o modelo final (bf16) no RunPod Serverless. A GPU desliga quando ninguém usa, então a primeira execução depois de um tempo parado leva de 2 a 3 minutos; as seguintes, cerca de 12 segundos. Limite de 30 execuções por hora. Infraestrutura em [`deploy/gcp/`](deploy/gcp/) (Terraform).

**O gato de Schrödinger apresenta o projeto** (52 s, vertical). Ele abre a aplicação local, escolhe um exemplo, o modelo de 1,5B gera o circuito e o verificador confirma as propriedades declaradas. Vídeo feito com IA: imagem e sincronia labial no Weave, voz e efeitos no ElevenLabs; a tela é uma gravação real da aplicação ([arquivo no repositório](docs/media/gato_schrodinger_pitch.mp4)).

https://github.com/user-attachments/assets/90b01246-3d29-4444-a1d9-ea0aa141336c

**Testar o modelo no Google Colab** (GPU T4 gratuita): <a href="https://colab.research.google.com/github/cslemes/quantum_rag/blob/main/notebooks/qweniskit_colab.ipynb"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Abrir no Colab"/></a>

O notebook [`notebooks/qweniskit_colab.ipynb`](notebooks/qweniskit_colab.ipynb) usa só o modelo, sem instalar o agente: baixa o adapter do Hugging Face, roda o planejador e o gerador em enunciados de validação e confere o operador de cada circuito gerado. Sem a documentação recuperada pelo agente, o modelo sozinho acerta 75/120 (contra 102/120 dentro do agente); o notebook mostra essa diferença num exemplo.

- [Link para o código](https://github.com/cslemes/quantum_rag).

- Trabalhos relacionados:
    - [Qiskit HumanEval: An Evaluation Benchmark For Quantum Code Generative Models](https://arxiv.org/abs/2406.14712).
    - [Qiskit Code Assistant: Training LLMs for generating Quantum Computing Code](https://arxiv.org/abs/2405.19495).
    - [QuanBench: Benchmarking Quantum Code Generation with Large Language Models](https://arxiv.org/abs/2510.16779).

---

### Resumo

Modelos de linguagem geram código Qiskit plausível, mas frequentemente errado: usam APIs removidas entre versões e produzem circuitos que executam sem implementar a operação pedida. Este trabalho constrói um agente (`qcagent`) que transforma um enunciado em linguagem natural num circuito Qiskit 1.2.4 e só o aceita depois de verificá-lo de forma determinística: execução isolada, transpilação e comparação analítica do operador do circuito com a operação pedida. Nenhum modelo de linguagem participa do veredito.

O agente é um grafo LangGraph com quatro etapas: planejador (extrai requisitos verificáveis do enunciado), recuperador (RAG híbrido (Lewis et al., 2020) sobre a documentação do Qiskit 1.2.4, num índice Qdrant com versão fixada), gerador e verificador. A restrição central do projeto é usar o menor modelo possível: Qwen2.5-Coder-1.5B-Instruct (Hui et al., 2024), ajustado com QLoRA (Dettmers et al., 2023) numa GPU de 8 GB.

Num conjunto de 120 enunciados de validação (24 contratos de circuito, 5 enunciados cada, nunca vistos no treino), o modelo base de 1,5B não produz nenhum circuito correto de ponta a ponta (0/120; o planejador recusa 70 enunciados). O mesmo modelo, ajustado por destilação de um professor verificado, chega a 102/120 (ft-v4), usando o próprio planejador, o recuperador e o gerador. Os ganhos vieram tanto de dados quanto de código: respostas canônicas determinísticas para os contratos difíceis, uma pequena biblioteca de blocos reversíveis importável pelo código gerado e recuperação da largura do circuito a partir do texto do planejador.

O resultado é um MVP: o método funciona de ponta a ponta, mas o modelo cobre apenas os 24 contratos em que foi treinado. Tarefas fora deles continuam perto de zero. Ampliar o escopo exige mais contratos e mais dados destilados e verificados.

### Abstract

Language models write plausible but often wrong Qiskit code: deprecated APIs and circuits that run without implementing the requested operation. This work builds an agent (`qcagent`) that turns a natural-language statement into a Qiskit 1.2.4 circuit and accepts it only after deterministic verification (sandboxed execution, transpilation, and analytic comparison of the circuit operator with the requested operation); no language model takes part in the verdict. The agent is a LangGraph pipeline (planner, versioned hybrid RAG over the Qiskit 1.2.4 documentation, generator, verifier) running on the smallest practical model, Qwen2.5-Coder-1.5B-Instruct, fine-tuned with QLoRA on an 8 GB GPU. On 120 held-out validation statements (24 circuit contracts), the base 1.5B model solves 0/120 end to end; the distilled model solves 102/120 (107/120 when served as an 8-bit GGUF through Ollama). The result is an MVP: the method works end to end, but the model covers only the 24 contracts it was trained on; tasks outside them remain near zero.

### 1. Introdução

Gerar código quântico com LLMs tem dois problemas que se somam. O primeiro é a deriva de API: o Qiskit mudou bastante entre as versões 0.x e 1.x, e modelos treinados em código antigo usam funções que não existem mais (Wang et al., 2025; Guo et al., 2025). O segundo é o problema do oráculo (Barr et al., 2015): em código comum, saber se a saída está correta exige testes escritos à mão ou um juiz subjetivo. Em circuitos pequenos isso não acontece: a operação implementada por um circuito é uma matriz que pode ser calculada e comparada exatamente com a pedida.

O projeto explora essa propriedade. Em vez de confiar no modelo ou num segundo modelo como juiz, o agente verifica cada circuito por simulação e devolve diagnósticos estruturados ao gerador quando algo falha. A segunda pergunta do trabalho é até onde um modelo pequeno, executável localmente, chega nesse cenário. Por isso a restrição é corrigir o modelo de 1,5B com treino, dados e código, nunca trocá-lo por um maior.

Os trabalhos mais próximos medem esse problema em benchmarks de código quântico avaliados por execução (Vishwakarma et al., 2024; Guo et al., 2025), na linha do HumanEval (Chen et al., 2021), ou treinam modelos maiores especializados em Qiskit (Dupuis et al., 2024). Aqui a verificação faz parte do agente, e o objetivo é tornar útil um modelo pequeno.

### 2. Modelagem

**Arquitetura do agente** (`src/qcagent/`):

1. **Planejador** (`nodes/planner.py`): converte o enunciado em requisitos verificáveis (largura do circuito, asserções). Rejeita enunciados insatisfazíveis.
2. **Recuperador** (`retrieval/`): busca híbrida (densa + esparsa) na documentação do Qiskit 1.2.4, indexada no Qdrant com modelos de embedding e pontos com hash fixado, verificado antes e depois de cada avaliação.
3. **Gerador** (`nodes/generator.py`): produz o código a partir do enunciado, dos requisitos e dos trechos recuperados.
4. **Verificador** (`validators/`): cascata determinística executada num processo isolado. (a) estática: AST, execução e transpilação; (b) semântica: equivalência do operador no subespaço de entradas válidas, aceitando uma fase global; (c) recursos: profundidade e portas de dois qubits.

**Benchmark de composição** (`bench/composition/`): 24 contratos paramétricos de circuitos (aritmética reversível, predicados com ancilla limpa, rotações controladas, excitações). Cada contrato tem uma referência construída independentemente (`main_references.py`) e um avaliador analítico. Foram geradas 2400 instâncias, com enunciados em português, e divididas antes de qualquer treino: 2279 de treino e 120 de validação (5 por contrato).

**Processo de destilação**

O modelo pequeno (aluno) aprende a partir das respostas de um modelo maior (professor). Ele só vê respostas que o verificador aprovou.

```mermaid
flowchart LR
    A[24 contratos paramétricos] --> B[2400 enunciados<br/>split fixo: 2279 treino / 120 validação]
    B --> C[Professor gera o código<br/>DeepSeek V4.1 Flash]
    C --> D{Verificador<br/>determinístico}
    D -- aprovado --> E[2399 respostas de código]
    D -- reprovado --> X[descartado]
    B --> F[Professor planeja<br/>requisitos]
    F --> G{Parser do<br/>planejador}
    G -- ok --> H[2275 planos]
    G -- falha --> X
    H --> I[Prompt real do agente:<br/>enunciado + requisitos +<br/>documentação recuperada]
    E --> J[Dataset multitarefa<br/>4550 linhas]
    I --> J
    J --> K[QLoRA no Qwen2.5-Coder-1.5B<br/>RTX 3070 8 GB]
    K --> L[Avaliação nos 120 enunciados<br/>de validação, pelo mesmo verificador]
```

1. **Enunciados e divisão.** O benchmark gera 2400 enunciados, em português, a partir de 24 contratos paramétricos. A divisão é feita antes de qualquer resposta do professor e fica congelada (hash gravado): 2279 de treino e 120 de validação, 5 por contrato. Um enunciado ficou sem resposta válida e foi excluído.
2. **Professor gerando código.** O DeepSeek V4.1 Flash, via API, responde cada enunciado. Uma resposta só entra no dataset se o verificador a aprovar: execução isolada, transpilação e equivalência analítica do operador com a operação pedida. Ficaram 2399 respostas.
3. **Professor planejando.** O mesmo professor responde ao prompt do planejador. A resposta é aceita quando o parser do agente a lê e a largura do circuito coincide com a do enunciado: 2275 de 2399 (114 ilegíveis, 10 recusas). Custo registrado dessa etapa: US$ 4,28.
4. **Prompts no formato real.** O prompt de cada linha do gerador é montado pelo próprio pipeline do agente: o plano do professor passa pelo nó planejador, o recuperador busca no índice Qdrant fixado (verificado por hash antes e depois) e o prompt da primeira tentativa é renderizado. O aluno aprende exatamente com o formato que vai receber em produção.
5. **Dataset multitarefa.** Uma linha de planejador e uma de gerador por enunciado: 4320 linhas de treino e 230 de validação. Um único adapter aprende os dois papéis.
6. **Respostas canônicas (ft-v3 e ft-v4).** Nos 8 contratos em que o aluno errava, a resposta do professor foi trocada por uma construção única gerada por código, depois de passar pelo mesmo verificador. No ft-v4, as funções auxiliares viraram uma biblioteca importável (`qcagent.kit`), e a resposta passou a ter só as chamadas.
7. **Treino.** QLoRA (Dettmers et al., 2023) com o modelo base em 4 bits (NF4), LoRA (Hu et al., 2021) r=16/α=32, dropout 0,05, LR 2e-4, 2 épocas (540 passos), lote efetivo 16, contexto de até 12.800 tokens, semente 1. Roda numa RTX 3070 de 8 GB em cerca de 8 h.
8. **Avaliação.** O adapter é carregado sobre o modelo base em bf16 e gera com decodificação gulosa nos 120 enunciados de validação. O julgamento usa o mesmo verificador do passo 2.

Scripts: `scripts/composition_teacher_planner.py` (passo 3), `scripts/composition_multitask_dataset.py` (passo 5), `scripts/composition_canonical_labels.py` e `scripts/composition_kit_labels.py` (passo 6), `scripts/train_qlora.py` (passo 7), `scripts/composition_val_*.py` e `scripts/composition_e2e_prompts.py` (passo 8). Dados publicados em [cslemes/qiskit-composition-1p5b-data](https://huggingface.co/datasets/cslemes/qiskit-composition-1p5b-data).

**Iterações** (cada uma motivada por uma análise das falhas da anterior):

| Rodada | Mudança | Motivo medido |
|---|---|---|
| ft-v2 | treino multitarefa (planejador + gerador) | o planejador base recusava 70/120 enunciados |
| correção de código | recuperar a largura do circuito do texto do planejador | 15 respostas escreviam a largura só por extenso |
| ft-v3 | uma resposta canônica por contrato, gerada por código, nos 7 contratos que falhavam | o professor usava de 11 a 29 construções diferentes por contrato e escrevia bits já decodificados |
| ft-v4 | blocos reversíveis em `qcagent.kit`; o código gerado só chama as funções | o 1,5B corrompia auxiliares longas copiadas literalmente |

### 3. Resultados

Validação: 120 enunciados nunca usados no treino. Ponta a ponta = o próprio modelo faz o planejamento, o recuperador busca no índice fixado e o mesmo modelo gera o código, que precisa ser aprovado pelo verificador. Geração gulosa, primeira tentativa, pesos em bf16 via transformers.

| Modelo (1,5B) | Planejador | Gerador (requisitos do professor) | **Ponta a ponta** |
|---|---|---|---|
| Base, sem ajuste | 50/120 | 2/115 | **0/120** |
| ft-v2 (multitarefa) | 120/120* | 78/115 | **83/120** |
| ft-v3 (respostas canônicas) | 120/120 | 90/115 | **90/120** |
| **ft-v4 (kit de blocos reversíveis), modelo final** | **120/120** | **100/115** | **102/120** |
| ft-v4 servido em GGUF Q8_0 (Ollama) | — | — | **107/120** |
| ft-v4 servido em GGUF Q4_K_M (Ollama) | — | — | 90/120 |
| Professor (referência) | — | 115/115 | — |

\* 105/120 antes da correção de código da largura.

Do ft-v3 para o ft-v4, os 8 contratos com respostas baseadas no `qcagent.kit` (aritmética reversível e predicados com ancilla) passaram de 16 para 36 acertos em 40 de ponta a ponta. Três contratos pioraram: `scaled_register_add_then_xor` (de 5 para 1), `vacuum_plus_single_excitation` (de 5 para 2) e `weighted_double_excitation` (de 2 para 1). Nas versões GGUF, o mesmo modelo foi servido pelo Ollama com os mesmos prompts. O Q8_0 fica no nível do bf16; a diferença é ruído da decodificação gulosa. O Q4_K_M perde 12 pontos. O modelo publicado é o [cslemes/qweniskit-coder-1.5b](https://huggingface.co/cslemes/qweniskit-coder-1.5b) (adapter, GGUF Q8_0 e Q4_K_M, Modelfile do Ollama).

Na suíte original de 120 tarefas abertas (Bell, GHZ, QFT, Grover, QPE, QAOA, Hamiltonianos e topologia restrita), com loop de reparo, os modelos locais sem ajuste específico ficaram perto do piso: 7B com 4 a 7/120 e 1,5B com 0 a 1/120. Um ajuste genérico anterior (ft-v1) levou a primeira tentativa que compila de 18 para 109/120, mas o sucesso funcional ficou em 1/120. Os detalhes estão em `docs/relatorio/05-resultados.md`.

**Limitações**:

- Os 120 enunciados de validação também orientaram a escolha das iterações, então o número final é um pouco otimista. Uma medição única num conjunto novo, gerado com outra semente dos mesmos contratos, está planejada.
- Os contratos de validação são os mesmos do treino, com parâmetros e enunciados novos. O resultado mede generalização dentro da família de contratos, não para tarefas quânticas arbitrárias.
- A quantização em 4 bits (Q4_K_M) custa 12 pontos neste modelo. Para servir, use o Q8_0.
- O código gerado com `qcagent.kit` depende desse módulo para rodar fora do agente.

### 4. Conclusões

A verificação determinística tornou possível iterar com segurança: cada mudança foi medida pelo mesmo critério objetivo, sem juiz humano nem LLM. Com ela, um modelo de 1,5B, que sem ajuste não resolvia nenhum enunciado, passou a resolver 102 de 120 de ponta a ponta, rodando numa GPU de consumo.

Os maiores ganhos não vieram de mais dados nem de um modelo maior. Vieram de tornar a tarefa mais fácil de aprender: uma única forma canônica por contrato, aritmética binária feita pelo Python em vez do modelo, e auxiliares reutilizáveis numa biblioteca em vez de copiadas a cada resposta. A lição prática é que, para modelos pequenos, a consistência dos dados de treino pesa mais que a quantidade.

Na suíte aberta, com tarefas fora da família de treino, o modelo pequeno continua perto do piso. Por isso o trabalho é um MVP: demonstra o método e a arquitetura, não uma ferramenta geral de síntese de circuitos. Próximos passos:

- **Mais contratos:** novas famílias (QFT, estimação de fase, oráculos de Grover, ansätze variacionais), cada uma com um gerador de enunciados e um oráculo analítico para o verificador.
- **Mais dados destilados e verificados:** a mesma esteira de professor e verificador, com respostas canônicas onde o professor varia demais.
- **Conjunto de teste selado:** enunciados novos, gerados com outra semente, medidos uma única vez, porque os 120 de validação também guiaram as iterações.
- **Menos dependência da documentação recuperada:** o modelo sozinho cai de 102 para 75/120 sem os trechos de documentação; treinar com e sem contexto reduziria essa dependência.

### 5. Referências

- Barr, E. T.; Harman, M.; McMinn, P.; Shahbaz, M.; Yoo, S. *The Oracle Problem in Software Testing: A Survey.* IEEE Transactions on Software Engineering 41(5), 507–525, 2015. DOI: [10.1109/TSE.2014.2372785](https://doi.org/10.1109/TSE.2014.2372785).
- Chen, M. et al. *Evaluating Large Language Models Trained on Code.* [arXiv:2107.03374](https://arxiv.org/abs/2107.03374), 2021.
- Dettmers, T.; Pagnoni, A.; Holtzman, A.; Zettlemoyer, L. *QLoRA: Efficient Finetuning of Quantized LLMs.* [arXiv:2305.14314](https://arxiv.org/abs/2305.14314), 2023.
- Dupuis, N. et al. *Qiskit Code Assistant: Training LLMs for generating Quantum Computing Code.* [arXiv:2405.19495](https://arxiv.org/abs/2405.19495), 2024.
- Guo, X.; Wang, M.; Zhao, J. *QuanBench: Benchmarking Quantum Code Generation with Large Language Models.* [arXiv:2510.16779](https://arxiv.org/abs/2510.16779), 2025.
- Hu, E. J. et al. *LoRA: Low-Rank Adaptation of Large Language Models.* [arXiv:2106.09685](https://arxiv.org/abs/2106.09685), 2021.
- Hui, B. et al. *Qwen2.5-Coder Technical Report.* [arXiv:2409.12186](https://arxiv.org/abs/2409.12186), 2024.
- Lewis, P. et al. *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.* [NeurIPS 2020](https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html); [arXiv:2005.11401](https://arxiv.org/abs/2005.11401).
- Vishwakarma, S. et al. *Qiskit HumanEval: An Evaluation Benchmark For Quantum Code Generative Models.* [arXiv:2406.14712](https://arxiv.org/abs/2406.14712), 2024.
- Wang, C. et al. *LLMs Meet Library Evolution: Evaluating Deprecated API Usage in LLM-based Code Completion.* ICSE 2025, DOI: [10.1109/ICSE55347.2025.00245](https://doi.org/10.1109/ICSE55347.2025.00245); [arXiv:2406.09834](https://arxiv.org/abs/2406.09834).

### 6. Instalação

Pré-requisitos: Python 3.11, [`uv`](https://docs.astral.sh/uv/), Docker com Docker Compose e, para treino ou inferência local, GPU NVIDIA com 8 GB.

```bash
make install        # dependências (uv) e hooks
make models         # baixa as revisões fixadas dos modelos de embedding (única etapa com rede)
docker compose up -d qdrant
make index          # indexa a documentação do Qiskit 1.2.4 no Qdrant
```

Os pesos dos adapters (74 MB cada) e os conjuntos de treino (até 86 MB por arquivo) não estão no git; os manifests registram o sha256 de cada um. O modelo final está em [cslemes/qweniskit-coder-1.5b](https://huggingface.co/cslemes/qweniskit-coder-1.5b) e os dados em [cslemes/qiskit-composition-1p5b-data](https://huggingface.co/datasets/cslemes/qiskit-composition-1p5b-data). Para treinar e avaliar é preciso a imagem Docker com GPU (`quantum-composition-planner`) e o snapshot do modelo base `Qwen/Qwen2.5-Coder-1.5B-Instruct` no cache do Hugging Face.

### 7. Como executar

A interface e o `make run` usam por padrão o modelo final (perfil `local-1.5b-qweniskit` em `generator_profiles.yaml`), que faz o planejamento e a geração. Para instalá-lo no Ollama (versão 0.40.16):

```bash
hf download cslemes/qweniskit-coder-1.5b qweniskit-coder-1.5b-Q8_0.gguf Modelfile --local-dir .
ollama create qweniskit-coder:1.5b -f Modelfile
```

O índice de recuperação tem de ser o fixado: coleção `qdocs` com 1020 pontos, manifest em `results/composition-main-retrieval-pin-v1/`. O snapshot do Qdrant está no [dataset](https://huggingface.co/datasets/cslemes/qiskit-composition-1p5b-data) e pode ser restaurado com `POST /collections/qdocs/snapshots/upload`. Sem esse índice, o agente se recusa a rodar.

```bash
make test                                              # testes unitários, de contrato e de integração
make ui                                                # interface web em http://localhost:8000
make run TASK=bench/tasks/t1_primitives/ghz_3q.json    # uma tarefa pelo grafo, com o perfil local
make eval                                              # suíte de 120 tarefas com o modelo de config.yaml
```

Treino e avaliação do modelo de composição (dentro dos containers; `DS` = `results/composition-main-training-multitask-v3`):

```bash
# treino QLoRA (cerca de 8 h numa RTX 3070)
python scripts/train_qlora.py --train $DS/train.jsonl --frozen-split $DS/split.json     --frozen-split-sha256 <sha do split> --base <snapshot do Qwen2.5-Coder-1.5B-Instruct>     --max-len 12800 --grad-accum 16 --epochs 2 --lr 0.0002 --rank 16 --alpha 32 --out runs/composition-ft-v4

# planejador e gerador nos enunciados de validação
python scripts/composition_val_generate.py --role planner   --adapter runs/composition-ft-v4/adapter-best ... --out runs/.../plan-tuned.jsonl
python scripts/composition_val_generate.py --role generator --adapter runs/composition-ft-v4/adapter-best ... --out runs/.../gen-tuned.jsonl
python scripts/composition_val_judge_planner.py runs/.../plan-tuned.jsonl
python scripts/composition_val_judge.py runs/.../gen-tuned.jsonl

# ponta a ponta: respostas do próprio planejador -> nó planejador -> recuperador fixado -> gerador
python scripts/composition_e2e_prompts.py --answers runs/.../plan-tuned.jsonl --out runs/.../e2e/prompts-tuned
```

Os resultados de cada rodada (respostas geradas, vereditos e resumo) estão em `runs/composition-ft-v*/eval` e `runs/composition-ft-v*/e2e`. A descrição técnica completa do sistema está em [docs/visao-geral-tecnica.md](docs/visao-geral-tecnica.md).

---

Matrícula: 252.100.246

Pontifícia Universidade Católica do Rio de Janeiro

Curso de Pós Graduação *Inteligência Artificial Generativa & Large Language Models*
