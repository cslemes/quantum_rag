# Quantum-RAG (`qcagent`)
### Síntese Verificada de Circuitos Quânticos Assistida por IA

> **Projeto de Especialização em Inteligência Artificial — PUC-Rio**  
> **Autor:** Cristiano da Silva Lemes  
> **Licença:** Apache-2.0

---

## 1. Visão Geral

O **Quantum-RAG** (`qcagent`) é um sistema autônomo para síntese, validação e reparo iterativo de circuitos quânticos em **Qiskit** a partir de descrições em linguagem natural e asserções verificáveis.

Diferente de abordagens genéricas de geração de código onde a corretude depende de testes manuais ou de avaliações subjetivas (*LLM-as-judge*), este projeto explora uma propriedade fundamental da computação quântica: **a existência de oráculos matemáticos determinísticos e automatizáveis**.

### Princípios Fundamentais
1. **Determinismo Estrito na Verificação:** Nenhum modelo de linguagem atua no caminho de julgamento ou veredito. Todo circuito é validado por execução isolada e simulação física.
2. **Cascata em 4 Camadas:**
   - **Camada 1 (Sintática/Estrutural):** Parsing AST, execução segura em sandbox, e transpilação para a topologia alvo.
   - **Camada 2 (Semântica Exata):** Equivalência unitária (`Operator(qc).equiv()`), comparação de statevectors ou validação contra oráculo de asserção.
   - **Camada 3 (Estatística/Distribuição):** Medição de fidelidade, dispersão de autoestados e suporte de base.
   - **Camada 4 (Recursos de Hardware):** Limites de profundidade, contagem de portas de 2 qubits (CX/CZ) e compatibilidade com `coupling_map`.
3. **Loop de Diagnóstico e Reparo:** Falhas estruturadas geram mensagens de erro direcionadas (erros de API acionam re-recuperação no RAG; erros lógicos acionam reescrita semântica; excesso de portas aciona otimização).
4. **Relatório de Garantia Honesto:** O sistema declara explicitamente o que foi verificado, como foi verificado e, crucialmente, **o que NÃO foi verificado** (evitando falsa sensação de segurança quando não há asserção formal).

---

## 2. Estrutura do Repositório

```
Quantum-RAG/
├── src/qcagent/           # Código-fonte principal
│   ├── assertions/        # Gramática e avaliador de asserções reference-free
│   ├── distill/           # Seleção de famílias e exportação de datasets de treino
│   ├── llm/               # Clientes (Ollama, Anthropic, OpenAI, Groq) com contagem de tokens
│   ├── nodes/             # Grafo de estados (planner, retriever, generator, critic)
│   ├── retrieval/         # RAG híbrido (BM25 + Qdrant) com metadados versionados de API
│   ├── ui/                # Interface interativa (FastAPI + HTMX)
│   └── validators/        # Execução isolada, transpilação e simulação determinística
│
├── bench/                 # Suíte de regressão e medição
│   ├── oracles/           # Implementações independentes de oráculos matemáticos
│   ├── tasks/             # 120 tarefas (60 canônicas + 60 perturbadas) divididas em 4 tiers
│   └── runner.py          # Runner determinístico com run_id, sementes e persistência JSONL
│
├── docs/
│   ├── relatorio/         # 🎓 Relatório Final da Especialização (PUC-Rio)
│   │   ├── 00-esqueleto.md       # Estrutura mestra do documento
│   │   ├── 05-resultados.md      # Capítulo 5: Resultados Medidos e Baselines
│   │   ├── 06-achados.md         # Capítulo 6: Achados de Engenharia (F1 a F28)
│   │   ├── bibliografia.md       # Referências bibliográficas completas
│   │   └── glossario.md          # Glossário de termos e desambiguações
│   │
│   └── archive/           # 📦 Histórico e snapshots arquivados
│       ├── estado-e-aprendizados.md      # Snapshot histórico da migração v1→v2
│       ├── roteiro-orientador-v2.md      # Roteiro histórico de orientação
│       ├── reference-pitch-v1.md         # Pitch conceitual original (Ago/2026)
│       └── distill-family-selection-v1.md
│
├── specs/001-qcircuit-agent/ # Especificações técnicas de engenharia
│   ├── spec.md                   # Requisitos e escopo do produto v2
│   ├── plan.md                   # Plano de arquitetura técnica
│   ├── data-model.md             # Modelos de dados e contratos Pydantic
│   ├── research.md               # Log de decisões de design (D1 a D...)
│   ├── report-notes.md           # Caderno de laboratório e notas append-only
│   ├── distill-family-selection-v2.md # Seleção de famílias para destilação QLoRA
│   └── training-handoff.md       # Runbook de treinamento de adaptadores em GPU local
│
├── configs/               # Arquivos de configuração de rodadas (Groq, OpenAI, Ollama, etc.)
├── config.yaml            # Configuração padrão ativa para `make eval`
├── generator_profiles.yaml# Definição e pinagem de perfis de modelos (temperaturas, URLs)
├── Makefile               # Automação de tarefas
└── pyproject.toml         # Dependências do projeto (gerenciadas via uv)
```

---

## 3. Instalação e Execução

### Pré-requisitos
- Python 3.11
- [`uv`](https://docs.astral.sh/uv/) instalado
- Docker e Docker Compose (para o container do Qdrant e ambiente isolado)

### Instalação
```bash
# Sincronizar dependências e hooks de commit
make install

# Baixar revisões fixadas de modelos de embedding offline (fastembed)
make models
```

### Comandos Rápidos
```bash
# Executar a suíte de testes unitários, contratuais e de integração (870+ testes)
make test

# Subir a interface gráfica (FastAPI + HTMX)
make ui

# Validar todos os 120 oráculos de forma independente
make validate-oracles

# Executar a suíte completa de regressão com o modelo configurado em config.yaml
make eval

# Avaliar apenas a recuperação do RAG (recall@8 e MRR sobre queries de teste)
make eval-retrieval
```

---

## 4. O Benchmark de 120 Tarefas

O sistema é avaliado contra 120 tarefas calibradas e verificadas por construção independente:
- **T1 — Primitivas (18 tarefas):** Bell, GHZ, W-state, QFT, Deutsch-Jozsa, Aritmética Booleana Reversível.
- **T2 — Algoritmos (18 tarefas):** Bernstein-Vazirani, Simon, Grover, QPE, QAOA MaxCut, VQE $H_2$.
- **T3 — Formulação Hamiltoniana (12 tarefas):** Ising ponderado, acoplamentos multicorpo, QUBO $\to$ Ising.
- **T4 — Hardware Restrito (12 tarefas):** Subconjuntos dos tiers anteriores mapeados sob topologia restrita (`linear_5`).
- **60 Variantes Perturbadas:** Tarefas com perturbações semânticas que impedem memorização trivial por modelos de linguagem.

---

## 5. Destilação e Fine-Tuning Local (QLoRA)

O projeto investiga o alinhamento de modelos compactos de código (**Qwen2.5-Coder 1.5B**) através de destilação supervisionada (QLoRA):
- Geração de dados sintéticos verificados via oráculos matemáticos usando modelos de fronteira como professores.
- Treinamento local via adaptadores LoRA (4-bit bitsandbytes em GPU de 8 GB).
- Fusão e quantização GGUF para inferência no Ollama (`runs/ft-v1`, `runs/ft-v2`).
- Comparação direta de desempenho contra modelos base e modelos 7B sob penalidade de repetição.
