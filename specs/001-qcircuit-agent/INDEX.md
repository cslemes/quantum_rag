# Índice Técnico de Especificações e Caderno de Laboratório

> **Navegação Otimizada por Tokens:** Consulte este índice para localizar diretamente os arquivos temáticos sem precisar carregar notas inteiras na janela de contexto.

---

## 1. Mapa de Arquivos da Especificação

| Arquivo | Tamanho | Conteúdo Principal |
|---|---|---|
| [`spec.md`](./spec.md) | ~320 linhas | Especificação funcional do produto v2, requisitos e limites de escopo |
| [`data-model.md`](./data-model.md) | ~630 linhas | Esquemas Pydantic, estados do agente (`AgentState`, `Requirement`, `ErrorRecord`, `RunRecord`) |
| [`plan.md`](./plan.md) | ~560 linhas | Arquitetura técnica Speckit e critérios de sucesso |
| [`tasks.md`](./tasks.md) | ~320 linhas | Fases de desenvolvimento (US1 a US7) |
| [`research.md`](./research.md) | ~2.260 linhas | Log de decisões de design (D1 a D...), razões e alternativas rejeitadas |
| [`findings-catalogo.md`](./findings-catalogo.md) | ~2.320 linhas | **Catálogo completo de Achados de Engenharia (F1 a F29)** |
| [`execucoes-e-metricas.md`](./execucoes-e-metricas.md) | ~2.700 linhas | **Histórico de execuções (Runs A a G), medições de piso, ablações e baselines** |
| [`threats-and-limits.md`](./threats-and-limits.md) | ~350 linhas | **Ameaças à validade, limitações declaradas e apêndice de reprodutibilidade** |
| [`report-notes.md`](./report-notes.md) | ~830 linhas | **Diário de bordo recente (Out-Nov/2026): destilação QLoRA, ft-v1 e ft-v2** |
| [`distill-family-selection-v2.md`](./distill-family-selection-v2.md) | ~310 linhas | Seleção de famílias sintéticas para o dataset de treino |
| [`training-handoff.md`](./training-handoff.md) | ~200 linhas | Runbook de treinamento de adaptadores em GPU local via WSL2 |

---

## 2. Guia de Localização Rápida dos Achados (F1 a F29)

Consulte [`findings-catalogo.md`](./findings-catalogo.md) para a descrição completa de cada achado:

* **Oráculos e Validação:**
  * **F1:** Oráculos mais estreitos que seus enunciados rejeitam respostas corretas em silêncio (GHZ, somador modular).
  * **F2:** Checks por medição podem ser estruturalmente cegos à fase (ex: QFT).
  * **F3:** Um diagnóstico incorreto é pior que nenhum (diff posicional induzindo alucinação).
  * **F4:** Construção independente pegou 5 erros de método que code review não pegaria.
  * **F5:** Perturbações vazias teriam diluído `delta_perturbacao` sem checagem de instância.
  * **F6:** Reconhecer padrão conhecido não confirma aplicação (`GATES_SUBSET_OF`).
* **Asserções e Garantias:**
  * **F7:** Validação a frio definiu a gramática de asserções mais que revisão de desenho.
  * **F8:** Honestidade na prosa não sobrevive a status conflitante no JSON (status `success` vs `NOT VERIFIED`).
  * **F9:** Requisitos extraídos por LLM vetam, nunca estabelecem corretude.
  * **F10:** Testes ponta-a-ponta pegando falhas que 220 testes unitários mascaravam.
  * **F22:** Distinção entre "o circuito satisfaz X?" e "gere um circuito que satisfaça X".
  * **F23:** Sistema que sugere o próprio critério produz teste tautológico que nunca falha.
* **Governança, Mecanismos e Determinismo:**
  * **F11 (Achado Mestre):** Uma regra só se propaga se for enunciada sobre uma CLASSE e tiver um MECANISMO bloqueante.
  * **F15:** Semente fixa no gerador não garante determinismo sob inferência paralela/batch.
  * **F17:** Empate na fusão RRF como fonte oculta de não-determinismo.
  * **F18:** Cache de respostas em disco transformando teste de reprodutibilidade em replay inútil.
  * **F19:** Testes fora do regime de produção passam independentemente de sua qualidade.
  * **F20:** Divergência silenciosa entre grafo de inspeção manual e grafo da suíte.
  * **F21:** Campo gravado que nada verifica é decoração; ambiente declarado nunca usado é o mesmo.
  * **F28:** Piso de ruído zero media replay, não independência entre tarefas.
  * **F29 / F16:** Refutação sob instrumento quebrado vs controle que dispara.
* **RAG, Corpus e Vocabulário:**
  * **F12:** Suíte de testes sobrescrevendo o índice de retrieval em produção.
  * **F13:** Ingestão ao vivo vulnerável a falhas HTTP transitórias encolhendo o corpus em silêncio.
  * **F14:** Laço de reparo esgotando 5 iterações sem convergir (gargalo do gerador local).
  * **F24:** Metadado de versão (`library_version="1.2.4"`) estampado em chunks de APIs obsoletas.
  * **F25:** Retrieval não entrega conhecimento negativo (104 símbolos inexistentes sem menção na doc).
  * **F26:** Símbolos inventados importados do vocabulário do PennyLane para o Qiskit.
  * **F27:** Descarte de trace impedindo diagnóstico de causa-raiz.

---

## 3. Guia de Medições e Histórico de Rodadas

Consulte [`execucoes-e-metricas.md`](./execucoes-e-metricas.md) para números citáveis:
* **Predições e Refutações Registradas:** Seção inicial (T090c, T090d).
* **Piso de Ruído e Determinismo:** Medições de replay em Runs A e A2.
* **Teto de Execução (SC-007):** Emendas ao protocolo de tempo e orçamento da suíte.
* **Resultados por Modelo:**
  * Baseline 7B: Run B vs Run C (Ollama 0.34.4 vs 0.35.1).
  * Runs E, F, G e penalidade de repetição.

---

## 4. Ameaças à Validade e Limitações

Consulte [`threats-and-limits.md`](./threats-and-limits.md) para o que **não** pode ser afirmado:
* Tempos de parede antes do piso de ruído.
* Limitações de generalização out-of-family.
* Ausência de teleporte quântico no conjunto canônico (canal fidelity vs statevector).
* Perguntas em aberto para o orientador e apêndice de reprodutibilidade.

---

## 5. Experimentos Recentes de Destilação e QLoRA

Consulte [`report-notes.md`](./report-notes.md) para o diário detalhado:
* **Pilot-v1:** Resultados do piloto de 4 famílias com DeepSeek v4.1 como professor.
* **F-prime e Penalidade de Repetição:** O comportamento de truncagem e calibração de `repeat_penalty`.
* **Geração de Datasets:** `train-v1`, `train-v2` e `train-v3` (`data/`).
* **Medições de Modelos Destilados:** `ft-v1` (18 $\to$ 109 compilações, mas platô de sucesso sem prompt específico) e `ft-v2` (85/122 in-distribution).
