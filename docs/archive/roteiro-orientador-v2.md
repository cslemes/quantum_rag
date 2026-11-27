> # RETIRADO em 2026-10-30. Registro histórico. Não usar para falar com o orientador.
>
> Este roteiro foi escrito para um estado do projeto que não existe mais: escopo de produto, seis semanas restantes,
> sem destilação, interface pendente. Corrigir os onze itens da varredura abaixo produziria um documento
> **localmente correto e globalmente enganoso**, então ele não foi remendado: foi retirado. O texto abaixo é mantido
> como estava (inclusive as duas edições de 2026-10-29, na pergunta 5, que **não** o tornam atual), e o registro do que
> estava errado nele está no fim, em "Registro da varredura". Um roteiro novo parte do estado atual, não deste.

# Roteiro — reunião de orientação (escopo v2)

**Atualizado**: 20/09/2026 — semana 6 de 12
**Objetivo**: validar o recorte de produto, apresentar o baseline medido e
resolver quatro decisões em aberto.
**Duração alvo**: 45 minutos, com 15 de discussão.

Leve: o sistema rodando, o `report-notes.md` e este roteiro.

---

## 1. Abertura (2 min)

> "É uma ferramenta que gera circuitos quânticos a partir de descrição em
> linguagem natural, verifica o que consegue verificar, e é explícita sobre o
> que não verificou."

Se ele perguntar o problema:

> "LLMs escrevem código Qiskit mal — alucinam APIs removidas e erram detalhes
> que parecem certos. E quem pede o circuito muitas vezes não sabe conferir.
> Código plausível e errado é o pior resultado possível."

---

## 2. O que torna o domínio tratável (3 min)

Não pule. É o que sustenta o produto existir.

> "Em geração de código comum, para saber se está certo alguém precisa escrever
> testes. Em circuito quântico existe oráculo matemático — dá para comparar a
> unitária, ou compor com a inversa e testar se dá identidade. Isso permite
> verificar de verdade, não pedir opinião a outro modelo."

Se ele vier de engenharia de software:

> "É o *oracle problem* clássico. Este domínio o resolve parcialmente, de
> graça."

---

## 3. Demonstração (8 min)

Rode ao vivo. Mostre, comentando enquanto roda.

O que apontar:

- o circuito falhou, o sistema diagnosticou, corrigiu, convergiu
- as camadas de verificação, cada uma com veredito próprio
- **o relatório de garantia** — é o diferencial, e é onde parar mais tempo

Mostre especificamente o caso sem asserção:

> "Repare que ele diz, em maiúsculas, que a corretude funcional NÃO foi
> verificada. O circuito executa, transpila, respeita as restrições — e o
> sistema se recusa a chamar isso de correto."

Se falhar ao vivo, **não é problema**. Aponte que reporta falha explícita em
vez de entregar algo não verificado.

---

## 4. A mudança de escopo (4 min)

Diga você, cedo, sem rodeios.

> "Comecei especificando um experimento controlado — cinco condições
> comparativas, ablação, teste de hipóteses. Ao confirmar que o entregável é
> produto, reduzi o escopo: saiu a matriz experimental, ficou o sistema mais
> uma suíte de regressão. As 120 tarefas que eu tinha construído mudaram de
> função — eram instrumento de medida, viraram garantia de que mudanças não
> degradam o sistema."

Se ele perguntar se foi desperdício:

> "Não. O dataset é o mesmo, a disciplina de verificação é a mesma. O que saiu
> foi o aparato de inferência estatística, que não faz sentido num produto."

---

## 5. O que está pronto (5 min)

- geração com loop de correção diagnóstica
- recuperação de documentação versionada, `recall@8` de 0,95
- verificação sem referência: asserções declaradas pelo usuário
- relatório de garantia explícito sobre o não verificado
- 120 tarefas com referências verificadas por construção independente
- suíte de regressão completa, rodando em 108 minutos

Falta: interface, execução em hardware real.

---

## 6. O baseline, com honestidade (6 min)

Este é o momento que distingue um trabalho sério. Não suavize.

> "Rodei a suíte completa — baseline de 19/09: 360 execuções, 341 válidas (19
> tiveram erro do meu próprio harness). A taxa de sucesso é baixa — 6 de 341,
> 1,8% — mas o número importante é outro: 84% (287 de 341) terminam em falha
> estática, porque o código não roda; e 331 das 335 falhas esgotam as cinco
> tentativas do loop de correção (as outras 4 foram recusadas na entrada)."
> *(Nota: "terminam em falha estática" ≠ "nunca chegam à verificação
> funcional": 63 dessas 287 chegaram a ela e a perderam. Medição atual do braço
> local: 7/120 no Ollama 0.35.1; 5/120 no Ollama 0.40.8, mesmo modelo — as tarefas individuais não se reproduzem entre as duas builds, ver report-notes.md.)*

O que isso diz:

> "O gargalo não é o modelo errar a física. É que ele raramente chega lá. E o
> loop de correção, quando engaja, praticamente nunca converge — gasta cinco
> chamadas para chegar onde começou."

E o achado que veio daí:

> "Encontrei um defeito no roteamento: 39% das falhas eram import faltando,
> classificadas como se fossem API inexistente e roteadas para reconsultar
> documentação. Nenhuma documentação adiciona uma linha de import. Corrigi,
> escrevi a previsão de melhora antes de testar — e a previsão foi refutada.
> O roteamento correto não bastou."

---

## 7. O achado metodológico mais forte (5 min)

Se houver um momento para impressionar, é este.

> "Ao medir a correção, incluí um controle: uma métrica que, por construção,
> não poderia mudar — ela mede a primeira tentativa, antes de o roteamento
> existir. Ela mudou 43%. Isso revelou que o cliente do modelo não fixava
> temperatura, e 26% das execuções divergiam entre rodadas idênticas."

O ponto:

> "Sem o controle, 'a métrica subiu 43%' teria sido o resultado reportado.
> Plausível, quotável e falso. Revisão de código não pegaria, porque não há
> bug. Mais amostras não pegariam, porque estimariam melhor o número errado. O
> que separou ruído de resultado foi nomear antes qual número não poderia se
> mover."

Se ele quiser mais, há outros: oráculos mais estreitos que os enunciados,
cegueira de fase em verificação por medição, diagnóstico incorreto pior que
nenhum. Todos documentados no `report-notes.md`.

---

## 8. A limitação, dita por você (4 min)

Antes que ele pergunte.

> "Executabilidade e transpilação eu verifico para qualquer circuito. Corretude
> funcional precisa de algo contra o que comparar — e se o usuário já tem a
> referência, por que pediria para gerar?"

A solução:

> "O usuário declara a propriedade esperada em vez do circuito. 'Amplitude
> igual em |000⟩ e |111⟩' é muito mais fácil de escrever que a implementação, e
> é verificável por simulação."

E o limite honesto da solução:

> "Testei a linguagem contra tarefas reais e ela não cobre tudo. Para
> transformação geral, como a QFT, asserções sobre o estado inicial não dizem
> nada. Para tarefas cuja corretude é uma derivação numérica, escrever a
> asserção dá o mesmo trabalho que construir o circuito. Isso está registrado
> como limitação, não escondido."

---

## 9. Perguntas para ele (15 min)

Leve escritas.

**1. O recorte de produto atende ao que o programa espera?**
> "É IA aplicada a computação quântica. Não busca vantagem quântica. A entrega
> é a ferramenta mais o relatório."

**2. O que ele espera do relatório?**
Extensão, estrutura, se há template. Isso determina o que priorizar nas seis
semanas restantes.

**3. Baseline baixo é problema?**
> "1,8% de sucesso (6/341, baseline de 19/09) pode soar mal fora de contexto. Meu argumento é que o número
> é diagnóstico, não resultado — e que a honestidade sobre ele é parte do que o
> trabalho defende. Você vê risco nisso na avaliação?"

**4. Onde investir as seis semanas restantes?**
Três candidatos, e ele deve escolher:
- **interface** — torna demonstrável, é o que uma banca vê
- **reparo incremental** — a hipótese aberta; pode mover o baseline de verdade
- **execução em hardware real** — fecha o ciclo, depende de fila externa

Minha inclinação é interface primeiro, mas a pergunta é dele.

**5. Vale publicar algo?**
A contribuição que sustento é de **método**, não de precedência: construir cada
referência duas vezes, de forma independente, pegou cinco erros de método durante
a construção da suíte de 120 tarefas (a fração das referências afetadas ainda não
foi derivada: não cite taxa). **Existem** benchmarks públicos de geração de código
quântico: Qiskit HumanEval (101 tarefas), QuanBench (44) e QCircuitBench (25
algoritmos). Do que li, o Qiskit HumanEval descreve revisão por painel de
especialistas e o QuanBench validou as referências com casos de teste contra os
programas originais; nenhum dos dois descreve uma segunda construção
independente. Não afirmo ser o primeiro, nem que nenhum outro verifica assim; do
QCircuitBench não li o método de verificação (`docs/relatorio/bibliografia.md`).
Há também 32 achados metodológicos documentados (F1 a F32 no `report-notes.md`),
agrupados em seis temas (capítulo 6). Pergunte se vê espaço em evento, e se seria
coorientado.

*Redação anterior, falsa e retirada em 2026-10-29: "não tem equivalente público".
Foi afirmada sem busca.*

---

## Se ele achar que falta experimento

> "A infraestrutura está toda pronta — dataset, runner, comparação entre
> execuções, controle de determinismo. Reintroduzir uma comparação reduzida,
> dois geradores e duas condições, custaria uma semana."

**Ouça de verdade.** Não defenda a decisão de escopo como irreversível.

---

## Se ele perguntar da aplicação no seu trabalho

> "A conexão não é o domínio, é o método: um agente que verifica o próprio
> resultado antes de entregar. Circuito quântico é onde o oráculo é barato, o
> que torna o problema tratável num trabalho de conclusão."

---

## Depois

Registre no `report-notes.md`, na mesma sessão: o que ele pediu, o que vetou, o
que ficou combinado. E, se a pergunta 4 tiver resposta, reorganize o
`tasks.md` antes de retomar.

---

## Registro da varredura (2026-10-29): o que estava errado neste roteiro

Onze itens, contra o estado dos capítulos em 2026-10-29. Este registro é o que se mantém; o roteiro não foi corrigido.

1. **Cabeçalho:** "20/09/2026, semana 6 de 12" está 39 dias defasado; o arquivo foi editado depois (cita a 0.40.8).
2. **Perguntas 2 e 4:** "seis semanas restantes" é falso hoje; precisa do número atual (o autor fala em cinco semanas).
3. **Cabeçalho:** a agenda soma 37 min mais 15 de discussão, 52, contra a meta de 45; diz "quatro decisões" e a §9 tem cinco perguntas.
4. **§5:** "`recall@8` de 0,95" é cifra obsoleta: 0,9365 (59/63) no corpus de 875 chunks (capítulo 5, §5.3); 0,9524 era do corpus antigo.
5. **§5:** "suíte … rodando em 108 minutos" **não tem origem em nenhum registro achado** (não é obsoleta: não tem fonte). As execuções E e G levaram 81,7 e 83,9 min de relógio.
6. **§6:** "39% das falhas eram import faltando" erra o denominador: 112 de 287 `failed_static` no baseline de 19/09; o capítulo 6 cataloga essa cifra.
7. **§6:** "a previsão foi refutada" não foi re-derivado.
8. **§7:** "revelou que o cliente não fixava temperatura, e 26% divergiam" é incompleto: corrigida a temperatura, a divergência da tentativa 1 ficou em cerca de 28%; havia outras fontes (capítulo 6, §6.5).
9. **§3 contra §6 (perigoso, seria falado):** a demonstração "o circuito falhou, o sistema diagnosticou, corrigiu, convergiu" contradiz as medições: toda execução que gerou código e falhou chegou à iteração 5 (113 de 113 em C, 115 de 115 em E e G, 118 de 118 em F).
10. **§4 e "falta experimento" (perigoso, seria falado):** o roteiro diz que o aparato de inferência estatística saiu e que uma comparação reduzida "custaria uma semana", enquanto um experimento registrado de base contra ajustado, com limiares e previsões, está em andamento (`distill-pilot-families.md`).
11. **§5 / pergunta 4, interface:** "Falta: interface" não pôde ser conferido na varredura. Verificado por leitura em 2026-10-30: `src/qcagent/ui/app.py` e `src/qcagent/ui/static/index.html` existem em `main` (HEAD = `refs/heads/main`; o `git status` do início da sessão de 2026-10-28 listava só um diretório de resultados não rastreado), e há `specs/001-qcircuit-agent/demo-runbook.md` com cinco cenários ensaiados. A interface **não está pendente**; `estado-e-aprendizados.md` ("US6 — Não iniciada") é que está defasado. **Não verificado:** que ela sobe hoje. Em 2026-10-28 o Ollama do host reportava 0.40.12 contra o pino 0.40.8 (o portão de versão recusaria os perfis locais), o contêiner `quantum-rag-app-1` estava parado havia quatro semanas, e o runbook cita "1020 documents" (o índice atual tem 875 pontos) e "1.7%" (a cifra do baseline é 1,8%).
12. **Crédito ao runbook (2026-10-30):** `specs/001-qcircuit-agent/demo-runbook.md` é MELHOR que este roteiro no ponto que importava (item 9). Seu cenário 2 mostra o laço falhando honestamente em 5/5 (MAX_ITER, sem diagrama, "diga em voz alta"), que é o que as medições dizem: 113/113 em C, 115/115 em E e G, 118/118 em F. Este roteiro prometia convergência; o runbook não promete. As duas cifras defasadas apontadas no item 11 foram corrigidas no runbook: "1020 documents" virou o índice de 875 pontos (a string de saúde real é `875 documents — matches the pin`), e "1.7%" virou 1,8% (6/341) com o run nomeado (`ce9614fa3a6f60a6`, baseline de 19/09). **Ainda não verificado:** que a pilha sobe hoje (item 11).
