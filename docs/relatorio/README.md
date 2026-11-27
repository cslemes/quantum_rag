# Relatório Final — Guia de Redação e Cockpit

> **Especialização em Inteligência Artificial — PUC-Rio**  
> **Tema:** Agente com Loop de Validação Executável e RAG Versionado para Síntese de Circuitos Quânticos  
> **Autor:** Cristiano da Silva Lemes

---

## 1. Mapa de Capítulos e Status

| Arquivo | Capítulo / Seção | Status | Conteúdo e Fontes Principais |
|---|---|---|---|
| `00-esqueleto.md` | Estrutura Mestra | **Base** | Guia de redação, regras de estilo e checklist de seções. |
| *Pendente* | **1. Introdução** | Rascunhar | O problema do *API drift* no Qiskit, tratabilidade via *oracle problem*, mudança de escopo (v1 $\to$ v2). Fonte: `00-esqueleto.md` §1. |
| *Pendente* | **2. Fundamentação & Trabalhos Relacionados** | Rascunhar | LLMs para código, RAG em documentação mutável, teste/verificação de circuitos. Fonte: `bibliografia.md`. |
| *Pendente* | **3. Arquitetura do Sistema** | Rascunhar | Cascata determinística de 4 camadas, grafo de correção, gramática de asserções reference-free. Fonte: `specs/001-qcircuit-agent/spec.md`, `data-model.md`. |
| *Pendente* | **4. Suíte de Benchmark & Regressão** | Rascunhar | As 120 tarefas (60 canônicas + 60 perturbadas), 4 tiers, construção independente de oráculos. Fonte: `bench/tasks/`, `bench/oracles/`. |
| `05-resultados.md` | **5. Resultados Medidos** | **Pronto / Revisão** | Protocolo de medição, baseline de gerador local (7B), ablações, repetibilidade e custos. |
| `06-achados.md` | **6. Achados de Engenharia** | **Pronto / Revisão** | Lições práticas (F1 a F28) classificadas por grau de evidência: `[a]` medido, `[b]` ilustrado, `[c]` afirmado. |
| *Pendente* | **7. Conclusão & Trabalhos Futuros** | Rascunhar | Síntese das contribuições, limites da abordagem, destilação de modelos pequenos (1.5B). |
| `bibliografia.md` | Referências | **Completo** | Base bibliográfica formatada. |
| `glossario.md` | Apêndice C: Glossário | **Completo** | Desambiguação de termos-chave (*oráculo de verificação* vs *oráculo do circuito*, etc.). |

---

## 2. Regras Essenciais de Redação

1. **Evidência Explícita:** Todo número em prosa deve nomear a execução (`run_id` ou letra da rodada), o commit/estado do código e a versão do Ollama sob a qual foi medido.
2. **Nenhum LLM em Caminho de Julgamento:** Destacar sempre que vereditos de sucesso/falha vêm exclusivamente da simulação determinística e oráculos matemáticos.
3. **Fuso Horário:** Todas as datas e registros de execução estão padronizados em **UTC**.
4. **Terminologia:** Usar as convenções fixadas em `glossario.md` (evitar colisões como "oráculo" sem qualificador).
