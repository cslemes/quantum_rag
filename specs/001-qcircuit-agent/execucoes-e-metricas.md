# Resultados Medidos e Histórico de Execuções

## Measured results

Todo número citável, como foi obtido, e ressalva relevante.

### PREDIÇÃO REGISTRADA ANTES DA CORREÇÃO (T090c) — para poder estar errada

Escrita **antes** de aplicar a correção de roteamento e antes de rodar a
suíte de novo. O ponto de registrar é que a execução seguinte seja um TESTE e
não uma confirmação: um resultado previsto por escrito pode ser refutado, um
resultado interpretado depois do fato não pode.

**Hipótese**: o que determina se um laço de reparo converge é a QUALIDADE DO
DIAGNÓSTICO, não o orçamento de iterações. 112 runs gastaram 5 iterações numa
ação (`retry_retrieval`) que não pode acrescentar uma linha de `import`.

**Controles — devem ficar IGUAIS, e se mudarem a comparação está contaminada:**

| métrica | baseline | por que não pode se mover |
|---|---|---|
| `compila@1` | 10,9% | mede a tentativa 1, que acontece ANTES de existir qualquer roteamento — não há histórico de erro ainda |
| `verificado@1` | 0,0% | conta sucessos com `iterations==1`; os 6 sucessos levaram 2,2,3,3,5,5 |

Com seeds fixos, prompt do gerador inalterado e MESMO índice
(`qdocs_points=1019`, F13 — **não reingerir antes da execução seguinte**), a
tentativa 1 é determinística. Estes dois números voltando diferentes significa
que algo não intencional mudou, não que a correção funcionou.

**Efeitos esperados (previsão do orientador, registrada como dele):**

1. queda substancial do tempo de parede, bem abaixo de 2 h 45 min, porque as
   falhas deixam de custar 5 iterações cada;
2. convergência em 1-2 iterações para a classe corrigida;
3. o sistema passar a ALCANÇAR verificação funcional com frequência — hoje
   quase nunca chega lá, então ainda não se sabe se o gerador acerta a física.

**Correção de minha parte à formulação de (3)**: `verificado@1` não pode medir
isso (é controle, acima). A métrica correta é **quantos runs alcançam um
veredito semântico**, e a física do gerador é a taxa de aprovação CONDICIONAL
a chegar lá:

| métrica de tratamento | baseline | previsão |
|---|---|---|
| alcançou veredito semântico | 50/341 = **14,7%** | sobe muito; é o denominador que a correção destrava |
| aprovados dentre os que chegaram | 6/50 = **12,0%** | **se mantiver ~12% com denominador maior, a física do gerador é a próxima parede** |
| taxa de sucesso | 1,8% | sobe, mas limitada por 12% acima |
| iterações até sucesso (média) | 3,33 | cai |
| esgotou MAX_ITER | 331/335 = 98,8% | cai muito; é o indicador mais direto da hipótese |
| tempo de parede | 165 min | cai |

**O que refutaria a hipótese**, explicitamente:

- `esgotou MAX_ITER` continuar perto de 98% depois da correção — significaria
  que a classe corrigida não era o gargalo e que o laço não converge por outro
  motivo;
- `alcançou veredito semântico` subir pouco — significaria que resolver o
  import só revela o erro seguinte, e que os 39% de "símbolo inexistente"
  dominam assim que os imports saem do caminho;
- tempo de parede não cair — significaria que o custo estava em outro lugar
  que não as iterações desperdiçadas.

O terceiro cenário é o mais informativo se ocorrer: seria evidência de que
`max_iter=5` é gasto de qualquer forma, por qualquer causa, e que o problema
não é roteamento e sim que o gerador não melhora com feedback nenhum.

---

### RESULTADO DA PREDIÇÃO — REFUTADA (T090c, execução `6cf69f6ab7f3d2c0`, 2026-09-20)

A predição registrada acima foi escrita antes da correção justamente para
poder estar errada. **Está.** Registrado como medido.

| métrica | antes | depois | predição | veredito |
|---|---|---|---|---|
| esgotou MAX_ITER | 98,8% | **98,9%** | "cai muito" | **REFUTADA** |
| alcançou veredito semântico | 14,7% | **15,0%** | "sobe muito" | **REFUTADA** |
| taxa de sucesso | 1,8% | **1,1%** | "sobe" | refutada (caiu, dentro do ruído) |
| aprovados dentre os que chegaram | 12,0% | 7,4% | "~12% se física for a parede" | inconclusivo (n=54) |
| tempo de parede | 165 min | 108 min | "cai" | **CONFUNDIDO** — cache quente (F18); ver correção abaixo |
| `harness_error` | 19 | **1** | — | corrigidos bugs 17/19/20 |
| `compila@1` (CONTROLE) | 10,9% | **15,6%** | "não pode mudar" | **CONTROLE DISPAROU — ver F15** |

O classificador funciona mecanicamente: **374 diagnósticos `MissingImport`**
na execução depois, contra 0 antes. A ação mudou, a dica passou a nomear a
linha exata, e nada disso moveu a convergência.

**As duas condições de refutação que eu mesmo escrevi se realizaram**, nas
palavras registradas antes do fato: "esgotou MAX_ITER continuar perto de 98%
— significaria que a classe corrigida não era o gargalo", e "alcançou
veredito semântico subir pouco — significaria que resolver o import só revela
o erro seguinte". Ambas.

**Por que eu esperava outra coisa, e o erro de método que cometi**: um smoke
de 4 runs depois da correção mostrou 1 sucesso e 2 chegando ao semântico
(contra 0 antes), e eu li aquilo como confirmação antecipada. Quatro runs.
Com o ruído medido depois (F15), quatro runs não distinguem nada. É F6 outra
vez — reconhecer o padrão esperado e tomar o reconhecimento por evidência —
e desta vez no papel de quem coleta o dado, não de quem o interpreta.

**O que o resultado permite afirmar mesmo com o ruído de F15**: o efeito
previsto era GRANDE (MAX_ITER cairia "muito"), e o observado é ZERO (98,8 →
98,9). Ruído de poucos pontos não mascara um efeito grande. A refutação do
ponto principal é sólida, ainda que as diferenças pequenas (sucesso 1,8 vs
1,1) sejam indistinguíveis de ruído.

**O que sobrevive como ganho real** — e aqui preciso RETIRAR parte de uma
afirmação anterior:

- **19 → 1 `harness_error`** (bugs 17/19/20). Este é estrutural: são defeitos
  corrigidos, não amostragem.
- **−34% de tempo de parede (165 → 108 min): CONFUNDIDO, retirado como
  evidência.** Eu atribuí a queda a pular a chamada de LLM do crítico em 374
  reparos determinísticos, e afirmei que era "estrutural, não amostral". Não
  é. O cache de respostas em disco (F18) não foi limpo entre as duas
  execuções, e os prompts que as duas compartilham exatamente — **as ~360
  chamadas do planner (prompt = só o enunciado, idêntico por construção) e as
  ~360 chamadas de geração da tentativa 1** — eram acertos de cache na
  execução "depois". São ~720 de ~3.900 chamadas de LLM, ~18%, servidas do
  disco em vez de geradas.

  A medida que expôs isto foi a execução de piso de ruído, com cache
  deliberadamente frio: **~31 s por run contra 18-21 s das execuções
  anteriores**. As execuções anteriores eram mais rápidas porque eram
  parcialmente replay, não porque o sistema ficou mais rápido.

  O que sobra de verdadeiro: pular a chamada do crítico em `MissingImport`
  economiza uma chamada real por ocorrência, e isso é um ganho genuíno de
  desenho. Sua MAGNITUDE é desconhecida, porque a única medição que existe
  está contaminada. Não vai para o relatório como número.

  Registro isto explicitamente porque era a única linha da tabela de T090c
  que eu tinha marcado como CONFIRMADA, e porque o erro é o mesmo de F16 na
  direção oposta: lá, um número que não podia se mover moveu e eu quase o
  celebrei; aqui, um número que se moveu por um motivo que eu não havia
  considerado, e que eu chamei de estrutural sem ter checado o cache.
- **19 → 1 `harness_error`** (bugs 17/19/20).

**A explicação rival que os dados agora favorecem**: nem (a) "roteamento é o
gargalo" nem exatamente (b) "o gerador não melhora com feedback". O histórico
de erros de um run típico depois da correção mostra o mecanismo:

    MissingImport, WrongGateDecomposition, WrongGateDecomposition, MissingImport

O modelo acrescenta o import quando avisado, compila, falha no semântico,
recebe dica semântica, **regenera do zero e perde o import de novo**. O laço
oscila entre dois modos de falha, consertando um ao quebrar o outro. A causa
é de desenho e é anterior a qualquer roteamento: cada tentativa é uma geração
nova que recebe os dois últimos ERROS mas não as partes que já funcionavam da
tentativa anterior. Antes da correção isso era invisível, porque nada passava
do estático.

Isso NÃO estava nas duas hipóteses de F14 e é a contribuição real desta
execução: **o laço não acumula progresso**. Roteamento correto é necessário e
não suficiente; o que falta é o reparo ser incremental em vez de
regenerativo. Fica como a próxima hipótese a testar, não como conclusão —
uma execução, com o ruído de F15 ainda no lugar.

---

### PREDIÇÃO REGISTRADA — reparo incremental (T090d), escrita antes de qualquer teste

Mesma disciplina de T090c, pelo mesmo motivo: o padrão de oscilação é
convincente, e é exatamente por isso que precisa de uma forma declarada de
estar errado. F6 já aconteceu duas vezes neste projeto — uma na correção de
`GATES_SUBSET_OF`, outra quando li um smoke de 4 runs como confirmação
antecipada de T090c. Não há terceira.

**Observação que motiva a hipótese** (execução `6cf69f6ab7f3d2c0`, histórico
de erros típico de um run depois da correção de roteamento):

    MissingImport, WrongGateDecomposition, WrongGateDecomposition, MissingImport

O modelo acrescenta o import quando avisado, compila, falha no semântico,
recebe dica semântica, regenera e **perde o import de novo**.

**Hipótese (H-inc)**: o laço não converge porque cada tentativa é uma geração
NOVA. O gerador recebe os dois últimos ERROS, mas nunca o artefato que já
funcionava parcialmente. Reparo regenerativo desfaz progresso; reparo
incremental (editar o código anterior) não.

**Intervenção a testar**: passar ao gerador o CÓDIGO da tentativa anterior
junto do erro, com instrução de EDITAR em vez de reescrever.

**O que medir, e o que cada resultado significa:**

| métrica | valor atual | H-inc prevê |
|---|---|---|
| reincidência do mesmo `error_type` após ter sido resolvido | a medir (é a assinatura da oscilação) | **cai para perto de zero** |
| esgotou MAX_ITER | 98,9% | cai substancialmente |
| alcançou veredito semântico | 15,0% | sobe |
| taxa de sucesso | 1,1% | sobe |
| `compila@1` (CONTROLE) | — | **não pode mudar**: a tentativa 1 não tem código anterior para editar |

A métrica primária é a **primeira linha**, não a taxa de sucesso: ela mede o
mecanismo proposto diretamente. Sucesso depende também da física, que H-inc
não afirma corrigir.

**Condições de refutação, declaradas antes:**

1. **A reincidência não cair.** Se o mesmo erro resolvido volta na mesma
   proporção mesmo com o código anterior no prompt, o problema não é falta de
   contexto — é o modelo não conseguir editar cirurgicamente, e H-inc está
   errada na sua premissa causal.
2. **Reincidência cair e MAX_ITER não cair.** Significaria que a oscilação era
   real mas não era o gargalo: o laço para por outro motivo, e consertar a
   oscilação só troca qual erro fica pendente no fim.
3. **Sucesso subir sem a reincidência cair.** Seria efeito de outra coisa
   (mais contexto ajuda de modo difuso), não do mecanismo proposto — e eu
   deveria dizer isso, não creditar H-inc.
4. **`compila@1` mudar.** Contaminação, como em F15: a tentativa 1 não tem
   tentativa anterior, logo não pode ser afetada.

**Risco conhecido da intervenção, registrado antes de medi-lo**: mostrar o
código anterior pode ancorar o modelo num desenho errado, impedindo o
abandono de uma abordagem ruim. Isso apareceria como reincidência baixa E
sucesso estagnado — casos que param de oscilar mas convergem para algo
errado. É um resultado distinto de (1) e (2) e deve ser reportado como tal,
não como ruído.

**Pré-condição**: só é mensurável depois de SC-008 e do piso de ruído reais
(F15). Com 26,1% de divergência na tentativa 1, nenhuma das linhas acima é
interpretável.


> **Rótulos de run (2026-10-06, sem reuso de letra).** **A** = `99960870239e97e7`
> (2026-09-22, 360 execuções, 3 seeds); **A2** = `7de38e77ac071bd3` (2026-09-22,
> o REPLAY de A para o piso de ruído — antes chamado "run B" nas seções de
> 22/09, renomeado porque "B" passou a designar outro run); **B** =
> `9e19fa1225e65c9d` (2026-09-26, 360 execuções, 3 seeds, `reset_per_run`,
> Ollama 0.34.4); **C** = `1bf505bf84beb040` (2026-10-06, 120 execuções, 1
> seed, Ollama 0.35.1); **T102** = `ce9614fa3a6f60a6` (2026-09-19). Séries por
> seed: o "40/74" do run B é a FATIA da seed 1 (120 tarefas, das quais 74
> chegaram a uma checagem semântica); as três seeds dão o mesmo 74/40, e as 360
> execuções juntas dão 222/120 (a mesma taxa, 54,1%).

---
---

### PISO DE RUÍDO DE REPLAY MEDIDO: ZERO — 0/360 idênticos sob sequência de chamadas fixa (runs A `99960870239e97e7` e A2 `7de38e77ac071bd3`, 2026-09-22)

> **Corrigido em 2026-09-26 (F28).** Título original: "PISO DE RUÍDO MEDIDO:
> ZERO. O sistema é determinístico". O que foi mostrado é **0/360
> replay-idênticos sob uma sequência de chamadas fixa**: as duas execuções
> tinham a mesma ordem de tarefas e, portanto, o mesmo histórico de estado no
> servidor em cada ponto. Continua sendo um resultado forte — poucos sistemas
> com LLM no laço podem afirmá-lo. O que a redação original implicava, e que
> NUNCA foi medido, é que o resultado de uma (tarefa, seed) independe das
> demais. Não independe: com o unload feito uma vez por suíte, o cache de
> prompt/KV do Ollama leva estado de uma tarefa para a seguinte e muda a
> saída a `temperature=0` (F28). As afirmações abaixo que dependiam da
> independência estão marcadas no próprio lugar.

**Duas execuções completas, mesmo código, mesmo corpus, cache frio nas duas.
Divergência em TODAS as medidas: 0.**

| medida | divergência | IC 95% |
|---|---|---|
| status por (tarefa, seed) | **0/360 = 0,0%** | [0,0%, 1,1%] |
| classificação da tentativa 1 | **0/360 = 0,0%** | [0,0%, 1,1%] |
| `final_code` byte a byte | **0/360 = 0,0%** | [0,0%, 1,1%] |
| sequência completa de erros | **0/360 = 0,0%** | [0,0%, 1,1%] |
| vetor de resultado por tarefa | **0/120 = 0,0%** | [0,0%, 3,1%] |
| pares discordantes (McNemar) | **0** | — |

**SC-008a (camada determinística): APROVADO.** 360 pares com `final_code`
byte-idêntico, 0 vereditos discordantes.

**SC-008b (piso do gerador): o piso é ZERO**, com o limite superior do IC em
1,1% por (tarefa, seed) — não se prova zero eterno com 360 amostras, mas
observou-se 0/360.

**Verificação anti-replay (exigida por F18)**: ambas as execuções levaram
~205 min e limparam `.cache/llm` antes de começar. Uma execução servida por
cache levou 2 min 24 s quando medida em F18. As duas pagaram geração completa.

**Eu estava errado, e é a terceira posição que tomo nesta questão.** A
sequência, registrada porque o erro do meio é instrutivo:

1. *"Igualdade exata é o critério certo"* — premissa: toda fonte encontrada
   era defeito nosso. Correto por acidente.
2. *"Igualdade exata é inatingível; o estado do servidor de inferência não é
   controlável por configuração"* — **errado**, e errado pelo motivo exato
   que F19 descreve. Concluí "não controlável" de sondas isoladas (prompt
   repetido, carga/descarga do modelo, prompts intercalados). Nenhuma delas
   era o regime de produção. Escrevi F19 e violei F19 na conclusão seguinte.
3. *"É controlável, e o sistema é determinístico"* — medido no regime de
   produção, 0/360. **[Corrigido, F28: o que se mediu é replay-identidade
   sob sequência fixa. Era o regime de produção para a pergunta "a mesma
   execução se repete?", e não para "uma tarefa independe das outras?" — a
   que o portão e toda comparação antes/depois fazem. Quarta posição,
   portanto, e a mesma lição de F19.]**

O que tornou (2) falso foi um protocolo, não uma descoberta: descarregar o
modelo antes da execução e fixar `keep_alive` para impedir recarga no meio.
O estado interno do motor não é imprevisível; é apenas **herdado**, e herdado
é exatamente o que D10b, F15 e F17 já mandavam nunca fazer. A regra que
faltava aplicar era a mesma, pela quarta vez, agora ao estado do processo
servidor em vez de a um parâmetro da requisição.

**Consequência para o portão (T101b): a proposta de McNemar fica
DESNECESSÁRIA e é retirada.** Ela existia para tolerar um piso de ruído que
não existe. Com piso zero, o portão original de `compare.py` está correto
como está: qualquer mudança por tarefa É uma mudança real, e sair com código
1 numa regressão não gera falso positivo nenhum. A camada estatística seria
complexidade paga para resolver um problema medido como inexistente.

> **Retirada condicionada (F28).** A premissa era "o piso é zero"; o zero é de
> replay. Uma comparação antes/depois muda prompts, e sob contaminação entre
> tarefas uma mudança real na tarefa k se espalha para k+1..N — o diff por
> tarefa vira mancha em vez de ponto, e a função do portão (localizar a
> regressão numa tarefa) falha. Com `reset_per_run` (padrão desde F28), a
> retirada volta a valer SE a independência for medida; até essa medição,
> T101b não está resolvida.

O que o portão PRECISA ganhar, em vez disso, é a garantia de que as duas
execuções comparadas foram produzidas sob o protocolo que torna o zero
válido: recusar a comparação quando `lib_versions` divergir nos campos
controlados (`ollama_temperature`, `qdocs_points`, `generator_state`,
`ollama_num_ctx`). Sem isso o zero vira convenção, e uma invariante que
depende de todo mundo lembrar do protocolo será quebrada — o mesmo argumento
de F8/F10, aplicado à comparação em vez de ao veredito.

**O que isto destrava**: a comparação antes/depois de T090c pode ser refeita
com validade. Todos os deltas pequenos declarados ininterpretáveis em
"Threats to validity" tornam-se mensuráveis — não porque o ruído foi
estimado, mas porque foi ELIMINADO. **[Corrigido, F28: só sob
`reset_per_run`. Refazer T090c no protocolo antigo reproduziria a
contaminação cruzada, porque a correção muda os prompts.]**

---

### Os seeds NÃO são redundantes sob `temperature=0` — e isso decide SC-007

**Hipótese testada** (proposta pelo orientador): se `temperature=0` é argmax,
o seed não deveria ter efeito; os três seeds por tarefa produziriam saída
idêntica, dois terços dos 360 runs seriam custo puro, a suíte cairia para
~69 min e SC-007 passaria sem perder cobertura.

**Refutada, com o mesmo número nas duas execuções:**

| dentro de UMA execução, ao longo dos 3 seeds | run A | run A2 |
|---|---|---|
| `final_code` idêntico entre seeds | 41/120 = 34,2% | 41/120 = 34,2% |
| status idêntico entre seeds | 98/120 = 81,7% | 98/120 = 81,7% |
| sequência de erros idêntica | 63/120 = 52,5% | 63/120 = 52,5% |

Em ~66% das tarefas os três seeds produzem CÓDIGO DIFERENTE. O Ollama usa o
seed mesmo com `temperature=0` — a decodificação não é argmax puro. E o
efeito é **determinístico**: run A e run A2 concordam nos três números e nas
mesmas tarefas, o que confirma que seed é uma entrada reprodutível do
sistema, não ruído.

> **Confundido (F28).** Os seeds 1, 2 e 3 de uma tarefa rodaram em
> sequência sobre o mesmo estado de servidor: o seed 2 herdava a história do
> seed 1. Parte da diferença entre seeds pode ser história, não seed. A
> concordância entre run A e run A2 é replay e não separa as duas causas. A
> checagem de independência com ordem de seeds invertida sob `reset_per_run`
> separa. **A refutação desta seção não era evidência (F29)**, qualquer que
> seja o resultado da predição `9ce9b42`: o instrumento não separava efeito de
> seed de efeito de história.

**O que a dimensão de seed compra (run A):**

| | com 3 seeds | só seed 1 | retido |
|---|---|---|---|
| tarefas com sucesso em ≥1 seed | 4 | 2 | **50%** |
| tarefas alcançando veredito semântico | 40 | 30 | **75%** |

Dois dos quatro sucessos — `ghz_3q` e `qaoa_maxcut_4q_perturbed` — só
existem nos seeds 2 ou 3. Cortar seeds não remove custo redundante; remove
metade da evidência de sucesso.

**Portanto SC-007 não se resolve por corte de seeds, e a decisão vai para o
teto.**

### Emenda a SC-007: teto de 4 h, derivado de medição em vez de estimativa

**Decisão**: o teto passa de 3 h para **4 h**, com a medição a frio (3 h 26
min) registrada como referência.

**Razão**: o número 3 h foi escrito antes de qualquer execução existir — era
uma estimativa, e as únicas medições que pareciam confirmá-la (2 h 45 min)
estavam contaminadas por cache quente (F18). O propósito do teto é o
Princípio III: a suíte tem de ser barata o bastante para ser rodada com
frequência. 3 h 26 min para 360 gerações completas com verificação satisfaz
esse propósito — é uma execução noturna, que é exatamente o regime para o
qual a suíte foi desenhada.

Duas condições tornam a emenda honesta em vez de conveniente:

1. **Não se corta cobertura para caber num número.** Foi o que a checagem de
   seeds testou, e cortar custaria 50% dos sucessos. O teto cede porque o
   custo é real e a cobertura vale mais que o número.
2. **O teto emendado é folga medida, não aspiração.** 4 h dá ~16% de margem
   sobre 3 h 26 min, o suficiente para variação de hardware sem esconder uma
   regressão de desempenho — se a suíte passar de 4 h, algo mudou de verdade.

**Alternativa rejeitada — paralelizar por tarefa**: o `WorkerPool` suporta
(D1b), mas execuções concorrentes compartilham o servidor Ollama, cujo estado
interno acabou de se revelar determinante para a saída (F19). O zero medido
depende de uma execução sequencial com estado resetado. Paralelizar trocaria
reprodutibilidade — o resultado mais forte deste projeto — por 90 min de
parede. Moeda errada.

---

### Segunda emenda a SC-007 — por PROTOCOLO, não por medição (F28, 2026-09-26)

**O que muda**: o protocolo sob o qual SC-007 é medido, não o teto. A suíte
passa a rodar com `reset_per_run: true` — unload do modelo antes de cada
(tarefa, seed).

**Por que isto NÃO é a mesma manobra da primeira emenda, duas vezes**: a
primeira ajustou um LIMIAR a uma MEDIÇÃO — 3 h virou 4 h depois de medir 3 h
26 min — e F23 já a classifica como descritiva: ela descreve o sistema, não o
restringe. Esta segunda muda o PROTOCOLO por uma razão substantiva e anterior
a qualquer número: sem reset por run, a saída de uma tarefa depende da
anterior (F28), e o portão de `compare.py` não consegue localizar uma
regressão — a função pela qual a suíte existe. O custo é uma CONSEQUÊNCIA
aceita do protocolo, não o motivo da mudança. Se o custo tivesse de caber no
teto, o teto seria reajustado outra vez — e seria a mesma manobra. Por isso:

**O teto de 4 h NÃO é reajustado ao custo do reset.** Medido na checagem de
independência: ~3 s de espera fixa após o pedido de unload, mais ~3,5 s de
recarga do modelo na primeira chamada de cada run — **~6-7 s por run, ~+40
min sobre 360 runs**, o que coloca a suíte em torno de **4 h 05 min** e
provavelmente REPROVA SC-007 por poucos minutos. Se reprovar, é reportado
como reprovado, com a causa. Duas saídas legítimas existem e nenhuma é mexer
no teto: (1) substituir a espera fixa de 3 s por uma consulta ao estado do
servidor (`/api/ps`) até o descarregamento se confirmar — engenharia, não
critério; (2) se o S0 refeito confirmar que os seeds são redundantes sob o
protocolo novo (F28, observação lateral), a pergunta sobre o número de seeds
é reaberta com dados que a primeira emenda não tinha. A segunda é decisão
de escopo e não é tomada aqui.

**Status F23**: SC-007 continua descritivo pela primeira emenda; esta não o
agrava nem o repete, porque não toca o limiar.

---

### SC-007 REPROVADO a frio, e a primeira execução limpa (run A, `99960870239e97e7`, 2026-09-22)

**O número honesto de SC-007: 205 min 47 s (3 h 26 min) contra o teto de
3 h — REPROVADO por 14%.**

O "2 h 45 min, aprovado com 15 min de margem" registrado no baseline media um
sistema parcialmente em replay: o cache de respostas em disco nunca fora limpo
(F18), e ~18% das chamadas de LLM eram servidas do disco. A margem de 15 min
era o cache. Esta é a primeira execução COMPLETA e FRIA da suíte, e o ritmo
sobe de 18-21 s para 33,4 s por run.

**Primeira execução sem nenhum defeito nosso**: `harness_error = 0` em 360
runs, contra 19 no baseline. Bugs 17, 19, 20 e 21 confirmados corrigidos sob
carga real — incluindo os caminhos de ansatz parametrizado, que sozinhos
custavam 15 crashes. O denominador é 360, sem nada excluído, pela primeira
vez.

**Condições, todas registradas em `lib_versions` do próprio arquivo:**
`temperature=0`, ordenação de RRF determinística, cache de respostas FRIO,
estado do servidor de inferência resetado antes da execução
(`generator_state=reset_before_run`), corpus fixo em `qdocs_points=1019`,
mesmo SHA.

| métrica | run A (limpa) | baseline (confundida) |
|---|---|---|
| tempo de parede | **205,8 min (REPROVA SC-007)** | 165,1 min (cache quente) |
| `harness_error` | **0** | 19 |
| denominador | **360** | 341 |
| sucesso | 6 (1,7%) | 6 (1,8%) |
| `failed_semantic` | **76** | 44 |
| `failed_static` | 278 | 287 |
| `compila@1` | 16,7% | 10,9% |
| `verificado@1` | **0,0%** | 0,0% |

**`verificado@1 = 0,0%` sobre 360 runs limpos** é agora um zero robusto no
sentido forte: execução sem exclusões, sem defeitos nossos, sem replay.

**O que NÃO se afirma aqui**: `failed_semantic` subiu de 44 para 76 enquanto
`failed_static` caiu — mais runs alcançando verificação funcional, que é a
direção que a correção de `MissingImport` deveria produzir. **Não é reportado
como efeito.** É exatamente para decidir se um deslocamento de 32 runs excede
o ruído que a execução B existe; creditar agora seria F16 outra vez, com o
controle já construído e ignorado.

**Consequência para T102**: SC-007 reprovado exige a decisão que a própria
tarefa previa — paralelizar por tarefa (o `WorkerPool` suporta, D1b) ou
reduzir seeds. Não decidida unilateralmente: muda o que a suíte mede. Ver
"Open questions".

---

### PREDIÇÃO REGISTRADA — corpus na versão fixada (T111), depois corretor de símbolo (T113), medidos SEPARADAMENTE — escrita antes de qualquer teste (2026-09-26)

**Por que em duas etapas e medidas entre elas**: as duas intervenções atuam no
mesmo caminho, e o corretor consertaria erros que o corpus criou. Medidas
juntas, o efeito do corretor sairia inflado e nenhuma das duas teria efeito
atribuível. Ordem: corpus primeiro (remove a causa), corretor depois (trata o
que o corpus não pode conter, F25).

**Subconjunto, não a suíte**: a métrica de mecanismo não precisa das 120
tarefas. 16 tarefas × 3 seeds = 48 runs (~25 min a frio, contra 3 h 26 min),
em dois estratos tirados da execução `99960870239e97e7`:

- **Estrato A — erros ensinados pelo corpus** (8): `dj_constant_4q`,
  `dj_constant_4q_perturbed`, `dj_balanced_4q`, `simon_6q_perturbed`,
  `grover_3q`, `grover_4q`, `ising_weighted_maxcut_4q`,
  `ising_field_coupling_4q_perturbed`.
- **Estrato B — só símbolos inventados** (8): `bell_phi_plus_2q`, `ghz_5q`,
  `qft_5q`, `w_state_5q`, `qpe_4q`, `bv_4q`, `reversible_half_adder_4q`,
  `qaoa_maxcut_4q_perturbed`.

O piso de ruído medido é zero (runs `99960870`/`7de38e77`), então diferenças
entre braços no mesmo subconjunto não precisam de estimativa de ruído. Três
braços: **S0** (código e corpus atuais), **S1** (corpus 1.2), **S2** (corpus
1.2 + corretor). A suíte completa roda uma vez, depois de S2, só para o número
ponta a ponta.

> **Emenda de protocolo (2026-09-26), texto registrado acima mantido como
> escrito.** (1) A frase sobre o piso zero estava errada: o zero é de replay
> (F28), e sem reset por run o estrato B se moveria por efeito do estrato A.
> Os três braços rodam com `reset_per_run: true`; o S0 original
> (`f5a69657`) foi descartado como braço e é refeito sob o mesmo protocolo,
> ANTES de qualquer mudança no corpus. Métricas, estratos, previsões e
> condições de refutação não mudam. (2) A suíte completa deixa de ser parte
> da sequência: roda se houver tempo, é reportada à parte, e nada é
> condicionado a ela — a própria predição diz que o número ponta a ponta
> provavelmente não se move, e o corpus é corrigido porque está errado, não
> porque o efeito foi medido.

**Métricas**: (m1) taxa de erros ensinados pelo corpus — `ImportError` de
símbolo ausente no runtime mas presente no corpus antigo, mais
`'module' object is not callable`, mais `AttributeError` de método 2.x;
(m2) **taxa de repetição do mesmo símbolo** — fração das transições
`ImportError(s)` → tentativa seguinte que importa `s` de novo; (m3)
`compila@1`; (m4) sucesso e `esgotou MAX_ITER`.

| métrica | S0 → S1 (corpus) prevê | S1 → S2 (corretor) prevê |
|---|---|---|
| m1, estrato A | **cai para ~0** | já ~0; não pode subir |
| m2, estrato B | **não muda** (CONTROLE: o corpus não contém nem contradiz `H`) | **cai para perto de zero** |
| m2, estrato A | cai (sai a contribuição do corpus) | cai no que restar |
| `compila@1` | pode mudar (a tentativa 1 lê o corpus novo) | **não pode mudar** (CONTROLE: o corretor atua em tentativas ≥ 2) |
| sucesso / `esgotou MAX_ITER` | move pouco | **move pouco — ver abaixo** |

**Por que o sucesso ponta a ponta provavelmente NÃO se move, declarado
antes**: o precedente direto é `MissingImport` (T090c). Aquela correção estava
certa — a classe estava mal roteada, a ação nova era a certa — e
`esgotou MAX_ITER` foi de 98,8% para 98,9%. Dois mecanismos já medidos
explicam, e os dois se aplicam aqui: (1) resolver um erro estático só revela o
seguinte, e o seguinte costuma ser semântico; (2) o reparo é REGENERATIVO — o
reparo incremental (T090d) não foi implementado — e o histórico
`MissingImport, WrongGateDecomposition, WrongGateDecomposition, MissingImport`
mostra o modelo perdendo, ao regenerar, a correção que tinha acabado de
aplicar. Um `HGate` corrigido na tentativa 2 pode voltar a `H` na tentativa
4. Se isso acontecer, m2 cai menos do que o previsto, e a causa é a
oscilação, não o corretor — o que é distinguível olhando se a reincidência é
imediata (corretor falhou) ou após uma tentativa limpa (oscilação).

**Condições de refutação:**

1. **m1 não cair no estrato A em S1** — o corpus não era a causa desses
   erros, e F24 superestima seu custo.
2. **m2 cair no estrato B em S1** — o controle disparou: algo além do corpus
   mudou entre S0 e S1 (F15/F18), e a comparação S0→S1 está contaminada.
3. **m2 não cair no estrato B em S2** — o modelo não obedece a uma correção
   explícita de símbolo, e a premissa do corretor (a informação faltante era
   o nome) está errada.
4. **`compila@1` mudar entre S1 e S2** — contaminação, como em F15.
5. **sucesso subir substancialmente em S2** — não refuta nada, mas contraria
   o precedente de `MissingImport`, e a explicação teria de ser procurada
   antes de ser creditada ao corretor (F6).

---

### PREDIÇÃO REGISTRADA — os seeds são redundantes sob `reset_per_run` (2026-09-26), escrita ANTES de ler o S0 refeito

**Estado no momento da escrita**: o S0 refeito sob `reset_per_run` (config
`config.subset.yaml`, 16 tarefas × 3 seeds) já estava rodando — foi lançado
antes desta predição ser pedida — e **nenhuma saída dele foi lida**. Esta
entrada é commitada antes da leitura; o hash do commit precede o do
resultado.

**Origem**: na checagem de independência de F28, sob reset por run, os 3
seeds de cada uma das 2 tarefas produziram o MESMO `final_code`. Duas tarefas
não sustentam nada; esta predição diz o que 16 decidem.

**Mecanismo proposto**: sob reset por run, o seed do run só entra nas
chamadas ao LLM (opção `seed` do Ollama) e na chave do cache de disco — os
validadores usam seeds FIXOS próprios (simulador, `seed_transpiler`, os seeds
1-3 de Hellinger, `random_statevector`), verificado no código. A
`temperature=0` a decodificação é gulosa, e o seed não deveria ter onde agir.
A diferença entre seeds medida antes ("Os seeds NÃO são redundantes") teria
sido CONTAMINAÇÃO CRUZADA: o seed 2 herdava o estado de servidor do seed 1.

**Predição (H-red)**: no S0 refeito, **16/16 tarefas** têm os três seeds
byte-idênticos em `final_code`, sequência de erros e trace.

**Refutação, declarada antes**: **uma única tarefa** com seeds divergentes
refuta a redundância absoluta. O mecanismo é binário — na decodificação
gulosa o seed age ou não age —, então não há limiar tolerante a exceções: uma
exceção significa que o seed tem efeito, e aí o que se reporta é quantas
tarefas e onde a divergência começa (o trace de T112 localiza). Divergência
entre seeds de uma mesma tarefa também não pode ser atribuída a ordem, porque
F28 mostrou 6/6 de independência de ordem sob o mesmo protocolo.

**Limite de generalização**: 16 tarefas escolhidas por outro critério
(estratos A/B). Confirmação sobre as 120 exige uma execução completa; a suíte
noturna condicional (fora da sequência) mede isso sem custo adicional, e até
lá a afirmação vale para o subconjunto.

**Consequências SE confirmada — registradas agora para não serem
racionalizadas depois:**

1. **SC-007 passa sem tocar o teto nem otimizar a espera.** 360 → 120 runs:
   ~69 min de geração (3 h 26 min / 3) + 120 × ~6,5 s de reset ≈ **1 h 20
   min**. Ainda assim é uma mudança de protocolo (`seeds: [1]`) e é decisão
   do mantenedor, não consequência automática.
2. **Duas decisões anteriores se invertem.** (a) A manutenção dos 3 seeds foi
   justificada por "cortá-los custa 50% dos sucessos" (`ghz_3q` só no seed 2,
   `qaoa_maxcut_4q_perturbed` só no 2 ou 3). Se essa variação era
   contaminação, a justificativa é nula. (b) O conselho de F20 e da docstring
   de `bench/run_single.py` — "`ghz_3q` succeeds on seed 2 and fails on 1 and
   3. A demo without a stated seed is a coin flip" — é conselho derivado de um
   artefato: sob o protocolo novo, o seed não é o que decide.
3. **O tamanho amostral efetivo de toda TAXA do baseline cai para 120.** Três
   seeds redundantes são redundância tripla, não três sorteios; intervalos
   calculados com n=360 eram estreitos demais. (O resultado de determinismo
   não é afetado: ali as duplicatas testam replay, que é o que ele afirma.)
   Ver "Correção da precisão reportada", que NÃO depende desta predição.

**Se refutada**: os 3 seeds são cobertura real sob o protocolo novo, a
decisão de mantê-los se sustenta por outra razão que a original, e SC-007
continua dependendo da otimização da espera ou reprova por minutos.

### RESULTADO — CONFIRMADA: 16/16 tarefas com os três seeds byte-idênticos (S0 refeito, `21494e564a3a119c`, 2026-09-26)

Commit limpo `e489ec3`, `generator_state=reset_before_each_run`,
`qdocs_points=1019` (corpus antigo), cache de disco frio. Para **todas** as 16
tarefas, os seeds 1, 2 e 3 produziram `final_code`, sequência de erros e
trace idênticos. Nenhuma exceção; a condição de refutação (uma tarefa
divergente) não ocorreu.

**O que isto estabelece, e o que não**: no subconjunto, sob o protocolo novo,
o seed não tem efeito — o que é o esperado mecanicamente para decodificação
gulosa. A diferença de ~66% entre seeds medida antes era, portanto, efeito do
protocolo contaminado (F28), não do seed; F29 deixa de ser uma possibilidade
e passa a ser o caso para estas 16 tarefas. A generalização para as 120 fica
com a execução completa (condicional, noturna), como registrado.

**Consequências, na forma registrada antes da leitura:**

1. **SC-007**: uma suíte de 120 runs (`seeds: [1]`) caberia em ~1 h 20 min.
   É mudança de protocolo e **decisão do mantenedor**; não aplicada aqui.
2. **As duas decisões se invertem**: a justificativa dos 3 seeds ("cortar
   custa 50% dos sucessos") é nula para o subconjunto — `qaoa_maxcut_4q_perturbed`
   tem sucesso nos TRÊS seeds agora; e o conselho "`ghz_3q` só converge no
   seed 2" é derivado de artefato até prova em contrário (`ghz_3q` não está
   no subconjunto).
3. **n efetivo**: sob o protocolo novo, o n efetivo de uma execução é
   exatamente o número de tarefas. Isto se aplica AGORA aos braços deste
   experimento: S0, S1 e S2 têm **16 unidades, não 48**, e toda contagem de
   `analysis/symbol_arms.py` é três cópias de um mesmo desfecho. Os braços
   S1/S2 mantêm os 3 seeds registrados — trocar o protocolo no meio do
   experimento seria pior que o custo, e os seeds repetidos replicam H-red
   de graça sob o corpus novo e sob o corretor —, mas os resultados são
   reportados por tarefa.

**Decisão tomada (mantenedor, 2026-09-26)**: suíte com **um seed** (120 runs)
MAIS um canário de protocolo — 2 tarefas rápidas × 3 seeds, byte-idênticas,
verificado antes de toda execução e gravado em `lib_versions`; se divergir, a
suíte recusa rodar e deixa `PROTOCOL_CHECK_FAILED.txt` com o ponto de
divergência. A redundância dos seeds é CONSEQUÊNCIA do protocolo de reset
funcionar: se a contaminação voltar, os seeds voltam a divergir. É uma
invariante, e uma invariante ganha um mecanismo, não 240 runs redundantes
pagando por um canário — F11 aplicado à própria suíte.

**Validado ao vivo (2026-09-26), nos dois sentidos**: `python -m
bench.runner --verify-protocol-only` com o protocolo de `config.yaml` →
**passou**, 2 tarefas × 3 seeds byte-idênticos, 5 min 31 s. E o CONTROLE
POSITIVO — o mesmo canário com `reset_per_run: false` → **falhou**, como tem
de falhar: `dj_constant_4q` divergiu nos seeds 2 e 3 já no passo 0 (planner),
saída com código 1. Um canário que só foi visto passar não mostrou que
consegue falhar (F16); este mostrou. Nota: `qaoa_maxcut_4q_perturbed` NÃO
divergiu nessa execução sem reset — a contaminação não se manifesta em toda
tarefa toda vez, e é por isso que o canário tem duas.

**Contraste que mede o tamanho do problema de F28**: o S0 contaminado
(`f5a69657`) e o S0 limpo diferem em desfecho, não só em detalhe — estrato B
teve 8 sucessos lá e 3 aqui; m2 no estrato B foi 57% lá e 81% aqui. A
contaminação movia resultados, não apenas ruído na margem.

**Linha de base limpa para T114 (S0, por tarefa = contagens ÷ 3):**

| estrato | m1 (ensinados pelo corpus) | runs c/ m1 | m2 repetição | `compila@1` | sucesso | esgotou |
|---|---|---|---|---|---|---|
| A | 16 tentativas | 5/8 tarefas | 8/12 = 67% | 1/8 | 0/8 | 8/8 |
| B | 0 | 0/8 | 17/21 = 81% | 1/8 | 1/8 | 7/8 |

### T111 aplicada — corpus reindexado na versão fixada, e M1 reavaliado com a verdade-base congelada (2026-09-26)

**Ingestão**: 170 páginas de `/docs/en/api/qiskit/1.2/`, **875 chunks**, 0
falhas de verificação contra o runtime, 0 páginas puladas, 6 avisos (todos
atributos de instância, esperados). Snapshot da coleção antiga preservado
antes (`qdocs-8057096986406956-2026-09-26-01-24-51.snapshot`); a lista dos
181 ids da coleção antiga sem correspondente no runtime está em
`analysis/data/corpus_2x_only.json`.

**Procedimento da verdade-base, declarado ANTES de ver os resultados no corpus
novo**: (1) textos das 63 consultas congelados — nenhuma editada, adicionada
ou removida; (2) alvos classificados contra o RUNTIME fixado, não contra o
corpus: 0 de 63 alvos e 0 `also_correct` ausentes na 1.2.4, logo nenhuma
exclusão; (3) alvo ausente do corpus novo contaria como erro e lacuna de
cobertura, nunca seria removido — no ensaio a seco, todos os 63 alvos e
`also_correct` estavam presentes; (4) `also_correct` não cresce depois de ver
o corpus novo; (5) mesmo conjunto medido nos dois corpora.

| corpus | recall@8 | MRR | exact_identifier | intent_phrasing |
|---|---|---|---|---|
| antigo (2.x rotulado 1.2.4, 1.019) | 0,9524 (60/63) | 0,7196 | 1,0000 | 0,9400 |
| **1.2 (875)** | **0,9365 (59/63)** | **0,7152** | 1,0000 | 0,9200 |

**Portão M1 (≥ 0,85): PASSA.** Erros no corpus novo: `QuantumCircuit.rx`,
`QuantumCircuit.rz`, `QuantumCircuit.to_gate`, `QuantumCircuit.to_instruction`.
Qual consulta virou não é determinável: a avaliação antiga só gravou o
agregado, não o resultado por consulta — o mesmo padrão de F27, em escala
menor. A queda de uma consulta sobre 63 não é distinguível de nada; o que o
número estabelece é que corrigir a versão do corpus não custou a
recuperação.

### RESULTADO S0 → S1 (corpus 1.2, `9c62799eaeab9a40`, 2026-09-26) — efeito principal confirmado; o CONTROLE disparou, e o defeito era do controle

Commit limpo `325a1fe`, `qdocs_points=875`, `reset_before_each_run`, cache
frio. **16/16 tarefas com os três seeds idênticos de novo** — H-red replica
sob o corpus novo. Por tarefa (contagens ÷ 3), contra o S0 limpo
(`21494e56`):

| métrica | S0 | S1 | predição | |
|---|---|---|---|---|
| m1, estrato A (erros ensinados pelo corpus) | 16 tentativas, 5/8 tarefas | **0** | cai para ~0 | ✅ |
| m2, estrato B (**CONTROLE**) | 17/21 = 81% | **16/26 = 62%** | não muda | ❌ disparou |
| m2, estrato A | 8/12 = 67% | 4/8 = 50% | cai | ✅ (n pequeno) |
| `compila@1` A / B | 1/8, 1/8 | 2/8, 0/8 | pode mudar | — |
| sucesso A / B | 0/8, 1/8 | 0/8, 2/8 | move pouco | ✅ |
| esgotou A / B | 8/8, 7/8 | 8/8, 6/8 | move pouco | ✅ |

**O efeito principal é inequívoco e mecânico**: os erros ensinados pelo corpus
(`grover_operator` não chamável, símbolos 2.x) desapareceram porque o corpus
deixou de ensiná-los. A atribuição é direta — as páginas que os continham não
existem no corpus 1.2.

**O controle disparou, e o diagnóstico (possível pelo trace de T112) mostra
que o defeito era do CONTROLE, não do instrumento.** Nas 8 tarefas do estrato
B, a saída do planner é IDÊNTICA entre S0 e S1; o que difere são os chunks
recuperados — de 4 a 7 dos 8 coincidem. O estrato B também recupera, então o
corpus novo mudou o contexto delas e as trajetórias mudaram
(`bell_phi_plus_2q` passou a ter sucesso; `reversible_half_adder_4q` passou a
chegar ao semântico). A condição de refutação 2 dizia que um movimento aqui
significaria "algo além do corpus mudou (F15/F18)". Não foi isso: a
independência sob reset estava verificada (F28), o planner é idêntico, e a
única diferença é o próprio corpus. **A premissa do controle estava errada.**
Eu o justifiquei com "o corpus não contém nem contradiz `H`" — o que explica
por que retrieval não pode CORRIGIR `H`, e não diz nada sobre se o corpus
ALCANÇA o estrato B. Alcança, pelo retrieval, em todas as tarefas.

É exatamente o corolário de F16 aplicado a mim: *"Um controle escolhido por
argumento estrutural é forte. Um escolhido por 'isto provavelmente não muda
muito' é só mais uma métrica."* Este foi do segundo tipo, com uma frase que
parecia estrutural. O argumento estrutural correto teria sido: o que é
constante entre os braços? O planner (prompt = enunciado) sim; o contexto de
retrieval, não — para NENHUMA tarefa. Um controle de S0→S1 teria de medir
algo anterior ao retrieval, e o único candidato é o planner, que de fato não
mudou (16/16 idênticos).

**Consequência para S1 → S2**: o controle registrado ali é `compila@1`, e o
argumento É estrutural — a tentativa 1 ocorre antes de o corretor poder
agir, e o corpus é o mesmo nos dois braços, logo o prompt da tentativa 1 é o
mesmo. S2 é lido com esse controle; m2 no estrato B, alvo do corretor, é
comparado S1 → S2 com o corpus fixo.

**n**: 8 tarefas por estrato. 81% → 62% no estrato B são 4 tarefas cujas
trajetórias mudaram; não é uma estimativa de efeito, e não é reportado como
tal.

### RESULTADO S1 → S2 (corretor, `fafbb93db8cd7c63`, 2026-09-26) — o mecanismo funciona como previsto; o laço passa a OSCILAR, e há uma segunda causa não prevista

Commit limpo `513acf7`, corpus 1.2 (875), `reset_before_each_run`, cache
frio. **16/16 com seeds idênticos** — terceira réplica de H-red. Por tarefa:

| métrica | S1 | S2 | predição | |
|---|---|---|---|---|
| m2, estrato A | 4/8 = 50% | **0/6 = 0%** | cai no que restar | ✅ |
| m2, estrato B (alvo) | 16/26 = 62% | **0/22 = 0%** | cai para perto de zero | ✅ |
| `compila@1` A / B (**CONTROLE estrutural**) | 2/8, 0/8 | **2/8, 0/8** | não pode mudar | ✅ |
| sucesso A / B | 0/8, 2/8 | **0/8, 0/8** | move pouco | ⚠️ caiu |
| esgotou A / B | 8/8, 6/8 | 8/8, 8/8 | move pouco | ⚠️ |

**Condições de refutação**: (1) m1 caiu em S1 — não refutada. (2) o controle
de S0→S1 disparou, diagnosticado como defeito do controle (acima). (3) m2
caiu a zero em S2 — não refutada: o modelo OBEDECE a uma correção explícita de
símbolo. (4) `compila@1` idêntico — sem contaminação. (5) sucesso não subiu.

**A distinção que a predição registrou antecipadamente** — reincidência
imediata (o corretor falhou) versus reincidência após uma tentativa limpa
(oscilação) —, medida sobre o seed 1 de cada tarefa:

| | S0 | S1 | S2 |
|---|---|---|---|
| símbolo corrigido volta NA tentativa seguinte | 25 | 20 | **0** |
| símbolo corrigido volta DEPOIS de outra tentativa | 1 | 1 | **15** |
| tentativas com `ImportError` | 41 | 41 | 36 |

O corretor faz exatamente o que se propôs; o que resta é oscilação:
`CNOTGate, HadamardGate, CNOTGate, HadamardGate, CNOTGate`
(`bell_phi_plus_2q`), `RZ, HadamardGate, RZ, HadamardGate, RZ`
(`qaoa_maxcut_4q_perturbed`). Duas causas:

1. **Prevista — o reparo é regenerativo** (T090d não implementado). O modelo
   aplica a correção, regenera o código inteiro e reintroduz o símbolo
   corrigido na tentativa anterior. É o mecanismo de H-inc, agora sem
   ambiguidade: a correção chega, é obedecida, e é desfeita pela regeneração.
2. **NÃO prevista — o erro revela só o primeiro símbolo.** Em **5 das 8**
   execuções de S2 que terminaram em `ImportError`, o código final importa
   MAIS DE UM símbolo inexistente. O Python levanta no primeiro; o corretor
   só pode nomear esse. A informação sobre o segundo existe no CÓDIGO, não na
   mensagem de erro — e o corretor lê a mensagem. A correção é barata e
   determinística: analisar as importações do código (AST) e corrigir todas
   de uma vez, contra o mesmo `_importable_symbols()`.

**O sucesso caiu de 2/8 para 0/8 no estrato B** — `bell_phi_plus_2q` e
`qaoa_maxcut_4q_perturbed`, que em S1 chegaram ao acerto por um caminho em
que o modelo acabou acertando os imports sozinho, e em S2 oscilam até
esgotar. Duas tarefas não são estimativa de efeito, e a predição não listou
queda como condição de refutação; registro a direção porque ela é o
contrário do que um leitor esperaria de "a métrica de mecanismo foi a zero".
O precedente de `MissingImport` (98,8% → 98,9%) previa "não move"; aqui moveu
para pior em 2 de 8, e a oscilação é a explicação candidata, não
estabelecida.

**O que a sequência de três braços estabelece** (16 tarefas, n efetivo 16):

- O corpus 2.x causava uma classe inteira de erros, e corrigi-lo a eliminou
  (16 → 0 tentativas no estrato A), sem custo de recuperação (M1 0,9365).
- O conhecimento negativo derivado do runtime é OBEDECIDO: um símbolo
  corrigido nunca volta na tentativa seguinte (20 → 0).
- Nenhuma das duas correções melhorou o resultado ponta a ponta no
  subconjunto — como a predição disse, e pela razão que ela deu: consertar o
  erro atual expõe o seguinte, e o reparo regenerativo desfaz o anterior.
  **O gargalo agora medido é o reparo regenerativo (T090d)**, com a
  correção de todas as importações de uma vez como passo barato anterior a
  ele.

### RESULTADO S3 — T115 (todas as importações de uma vez), `1eb35fad922ec8ef`, 2026-09-26

Commit `41a7b21`, 1 seed (redundância confirmada 120/120), mesmo subconjunto
e corpus. Contra o seed 1 de S2, por tarefa:

| | S2 | S3 |
|---|---|---|
| tentativas `ImportError`, estrato B | 29 | 25 |
| símbolo corrigido volta depois de outra tentativa, B | 14 | 13 |
| `compila@1` A / B (controle de ORDEM: a tentativa 1 precede o corretor) | 2/8, 0/8 | 2/8, 0/8 |
| sucesso | 0/16 | 1/16 |

T115 faz o que se propôs — corrige todos os símbolos inventados de uma vez —
e a oscilação quase não se move (14 → 13). Isso confirma a separação de S2:
a oscilação que resta é regenerativa, fora do alcance de qualquer correção de
importação. `qaoa_maxcut_4q_perturbed` passou a ter sucesso e
`simon_6q_perturbed` regrediu de semântico para estático; com n=16, nenhuma
das duas é efeito. Este é o braço qwen comparável a qualquer braço de
fronteira rodado no mesmo código.

---

### EXECUÇÃO COMPLETA sob o protocolo novo (`9e19fa1225e65c9d`, 2026-09-26) — reportada à parte, nada condicionado a ela

Commit `df596b7` (corpus 1.2, `reset_before_each_run`, corretor T113; ANTES
de T115), `seeds: [1, 2, 3]`, 360 runs, 0 `harness_error`.

**1. Generalização de H-red (predição `9ce9b42`): CONFIRMADA sobre as 120
tarefas.** 120/120 com os três seeds byte-idênticos em código, erros e trace.
A redundância medida no subconjunto vale para a suíte inteira — o que
sustenta a decisão de `seeds: [1]` tomada antes deste resultado.

**2. SC-007 com 3 seeds sob o protocolo novo: 260 min 22 s — REPROVADO**
contra o teto de 4 h, por 20 min. Pior que a estimativa registrada (~4 h 05
min): o custo do reset por run foi de ~54 min sobre 3 h 26 min, não ~40.
Ressalva: durante a execução rodaram, na mesma máquina, a suíte de testes
(~30 s, várias vezes) e checagens estáticas; a contenção é pequena e não foi
medida. Reportado como reprovado, com a causa, como a segunda emenda exigia.
Com `seeds: [1]` a execução seguinte deve levar ~1 h 30 min (1/3 + canário);
isso é medido, não assumido, na próxima execução.

**3. Números ponta a ponta — linha de base nova, por tarefa (n = 120, IC 95%
Wilson):**

| métrica | valor | IC 95% |
|---|---|---|
| sucesso | 1/120 = 0,8% | [0,1%, 4,6%] |
| `compila@1` | 20/120 = 16,7% | [11,1%, 24,3%] |
| `verificado@1` | 0/120 | [0, 3,1%] |
| alcançou veredito semântico | 34/120 = 28,3% | [21,0%, 37,0%] |
| esgotou MAX_ITER | 119/120 = 99,2% | [95,4%, 99,9%] |

**Não comparável por tarefa com o baseline de 2026-09-19** (`ce9614fa`):
protocolo (contaminação cruzada lá, F28), corpus (2.x lá, F24), código
(roteamento, corretor) e n efetivo (F29) diferem todos. Como descrição: a
fração que chega ao veredito semântico é maior aqui (28% contra ~16% lá), e o
sucesso continua na casa de 1%. O gargalo medido em S2 — oscilação por reparo
regenerativo — é consistente com 99% esgotando as cinco tentativas, e é o que
T090d endereça.

---

### PREDIÇÃO REGISTRADA — braço de API (piloto GPT-6 Luna), escrita antes de qualquer chamada (2026-09-26)

**A pergunta**: o gargalo medido em S2/S3 — oscilação por reparo regenerativo,
99% esgotando as cinco tentativas — é da ARQUITETURA ou do GERADOR (qwen2.5
7B local)? Um braço de API com todo o resto fixo responde.

**Desenho**: mesmas 16 tarefas, mesmo corpus 1.2 (875), mesmos validadores,
roteamento, corretor (T113+T115) e código (`config.fronteira-b.yaml`); o LLM
muda em TODOS os papéis (planner, gerador, crítico). Piloto: seed 1 (16
runs, ~US$ 0,10-0,30). Comparação: S3 (`1eb35fad922ec8ef`), o braço qwen no
mesmo código.

**Predição (do orientador)**: um modelo de fronteira praticamente elimina a
classe de símbolos inventados, porque conhece a API real do Qiskit, e
provavelmente não oscila — logo o sucesso deve subir substancialmente.

**Falsificação**: se oscilar a uma taxa comparável à de S3 (símbolo corrigido
voltando após outra tentativa: 13 no estrato B), a arquitetura está implicada
e T090d passa de trabalho futuro a prioridade.

**Regra de decisão sobre um segundo braço (Sonnet 5, US$ 3-9)**:
- sucesso alto, sem oscilação → respondido: o gargalo é o gerador; um
  segundo braço acrescenta pouco;
- oscila também → o resultado mais interessante, implica a arquitetura, e aí
  um segundo modelo vale o custo para descartar "é só este modelo";
- falha de modo estranho (erros de API, saída malformada) → problema de
  integração, corrigido antes de gastar mais.

**Ressalva registrada ANTES do resultado, porque muda a leitura de um dos
ramos**: a predição e a regra falam de "um modelo de fronteira". GPT-6 Luna,
pela descrição do próprio OpenRouter, é "o modelo rápido e de baixo custo da
série GPT-6, posicionado abaixo do GPT-6 Sol". Os ramos se leem assim:
- Luna NÃO oscila → evidência FORTE de que o gargalo é o gerador — se até o
  nível pequeno de outra família resolve, a arquitetura não era o limite;
- Luna OSCILA → AMBÍGUO: compatível com arquitetura implicada e com "modelo
  pequeno". Nesse caso o próximo passo é um modelo de nível de fronteira
  (`openai/gpt-6-sol-pro` já está precificado, ou Sonnet 5) — não um segundo
  modelo pequeno —, e T090d NÃO é promovido com base só no Luna.

**Terceira leitura, registrada antes (orientador, 2026-09-26)**: o Luna roda
com raciocínio em esforço `high`; o qwen não raciocina. "Luna NÃO oscila"
admite então uma terceira interpretação: ele RACIOCINA sobre o erro antes de
regenerar, fazendo internamente o que T090d faria externamente (reparo
incremental a partir do código anterior). Isso é diferente de "um modelo
capaz não tem o problema": implica que T090d é um SUBSTITUTO de algo que
modelos com raciocínio já têm — e muda se vale a pena construí-lo, porque
seu valor ficaria restrito a geradores sem raciocínio, como o local.

**Protocolo do braço, ampliado antes de rodar (três execuções, < US$ 1):**

| braço | configuração | papel |
|---|---|---|
| **L1** | Luna, raciocínio `high`, seed 1, 16 tarefas | o braço |
| **L2** | idêntico a L1 | **piso de ruído do braço**: `temperature` não é suportado, o modelo roda no padrão do provedor e pode amostrar. Sem réplica, 16 runs não dão estimativa de variância e nenhuma diferença Luna × qwen tem barra de erro. O braço qwen não precisou disso porque seus seeds são redundantes (120/120); o Luna não tem essa garantia |
| **L0** | idêntico a L1 com raciocínio desligado/mínimo (o menor valor que a API aceitar, verificado por sonda antes) | separa CAPACIDADE DO MODELO do EFEITO DO RACIOCÍNIO |

> **Emenda antes de qualquer execução (2026-09-26): o modelo passa a ser
> `openai/gpt-oss-120b` via Groq** (escolha do mantenedor; o OpenRouter ficou
> inacessível do sandbox — o proxy remove o cabeçalho `Authorization`). Texto
> acima mantido; o que muda:
> - **A ressalva sobre "modelo de fronteira" vale igualmente**: gpt-oss-120b é
>   o modelo de pesos abertos da OpenAI de 2025, com raciocínio — capaz, mas
>   não a fronteira de 2026. "Oscila" continua AMBÍGUO e levaria a um modelo
>   de nível de fronteira, não à promoção de T090d.
> - **L0 é esforço `low`, não raciocínio desligado**: a API rejeita qualquer
>   valor fora de `low | medium | high` (sondado). L1 × L0 separa QUANTIDADE de
>   raciocínio, não presença; a terceira leitura só é testada em parte.
> - **Paridade melhor que a do Luna**: `temperature: 0` e `seed` são aceitos e
>   enviados, como no qwen. O Groq serve o modelo ele mesmo — não há
>   redirecionamento de provedor a fixar. Contexto 131k; tokenizador o200k.
> - **Limite de 8.000 tokens/minuto** (cabeçalhos da resposta): cada braço leva
>   ~1,5 h. O cliente espera o reset informado pelo provedor em um 429 antes de
>   tentar de novo, para que cota não vire `infrastructure_error`. Um limite
>   DIÁRIO não aparece nos cabeçalhos; se existir e for atingido, aparecerá
>   como `infrastructure_error` e será reportado como tal.
> - **Custo**: o Groq não devolve custo por chamada, e o preço não pôde ser
>   lido do sandbox. A tabela usada (US$ 0,15 / 0,60 por M) é NÃO VERIFICADA;
>   no plano gratuito a cobrança real é zero. Reportado como estimativa.

> **Primeira tentativa L1 (`e131ab519d08688e`, 2026-09-26): falha de
> INTEGRAÇÃO, interrompida — o ramo "falha de modo estranho" da regra de
> decisão.** 5 runs, todos `harness_error` com `413 Payload Too Large` na
> primeira chamada do GERADOR (as do planner passaram). Diagnóstico por sonda
> direta: o Groq recusa qualquer requisição individual maior que o limite
> POR MINUTO inteiro desta chave — "Request too large … TPM: Limit 8000,
> Requested 17075". O prompt do gerador (8 chunks recuperados + tarefa +
> erro) passa de 8.000 tokens. Hipótese anterior (o `max_tokens` com a
> folga de raciocínio contava) refutada pela sonda: 16.096 com prompt
> pequeno passa. Custo estimado da tentativa: ~US$ 0,005. Neste plano o
> gpt-oss-120b NÃO PODE receber os prompts que o braço qwen recebeu, e
> encurtá-los quebraria a paridade da qual a comparação depende — então o
> braço não roda assim. Correção lateral: o cliente passou a carregar a
> mensagem do provedor no erro; a tentativa tinha perdido o "Limit 8000,
> Requested 17075" para um "413 Payload Too Large" sem corpo.

> **Segunda emenda antes de qualquer execução válida (2026-09-26): o braço
> passa a `gpt-6-luna` pela API DA OPENAI DIRETAMENTE** (escolha do
> mantenedor; Groq inviável neste plano, OpenRouter bloqueado pelo proxy).
> Sondado antes (custo ~US$ 0,0015):
> - limites: 200.000 tokens/min e 500 req/min; um prompt de 14.010 tokens é
>   aceito — o modo de falha do Groq não se repete;
> - **`temperature: 0` é REJEITADO** ("só o padrão (1) é suportado"). O braço
>   AMOSTRA a temperatura 1, contra 0 no qwen. Não há como igualar; a
>   diferença entra na tabela de paridade, e torna L2 — o piso de ruído — a
>   parte mais importante do protocolo;
> - `reasoning_effort` aceita `none | low | medium | high | xhigh`. **L0 roda
>   com `none`: raciocínio DESLIGADO de fato** (0 tokens de raciocínio na
>   sonda), então L1 × L0 separa PRESENÇA de raciocínio, e a terceira leitura
>   é testável por inteiro — ao contrário do Groq;
> - a ressalva de "não é fronteira" vale como registrada para o Luna.
> Configurações: `config.openai-L1.yaml` / `-L2` (idênticas, esforço `high`) e
> `-L0` (esforço `none`); seed 1; cache de disco limpo antes de cada braço.

**Como os três se leem juntos**, nomeado antes para não ser escolhido depois:
- L1 × L2 → o piso: fração de tarefas cujo desfecho (status) muda entre duas
  execuções idênticas, e a variação da métrica de oscilação. Uma diferença
  Luna × qwen (L1 × S3) só é reportada como efeito se exceder esse piso;
  com n=16 e duas execuções, o piso é ele mesmo grosseiro, e isso é dito.
- L1 × L0 → o efeito do raciocínio, com o modelo fixo. Se L0 oscila e L1 não,
  a terceira leitura (raciocínio faz o papel de T090d) é a favorecida.
- L0 × S3 → capacidade do modelo sem raciocínio contra o qwen. Se L0 não
  oscila, a leitura "modelo capaz" é a favorecida, e o raciocínio não é
  necessário para evitar a oscilação.

**Paridade de integração — o que é igual e o que não pode ser** (checado
antes de rodar; `tests/unit/test_openrouter_arm.py::test_the_messages_sent_are_byte_identical_to_the_qwen_arm`):

| parâmetro | qwen (S3) | Luna | igual? |
|---|---|---|---|
| mensagens enviadas | `[system, user]`, strings dos nós | idem | **byte-idêntico** (teste) |
| prompts de sistema, recuperação (k=8, corpus 1.2), validadores, roteamento, corretor | código de `41a7b21` | idem | idêntico |
| `temperature` | 0,0 fixado | **não suportado** pelo modelo (não enviado) | NÃO — decodificação no padrão do provedor |
| teto de saída visível | `num_predict` = orçamento do nó (512/2048/4096) | orçamento do nó + 12.000 de raciocínio, compartilhados | NÃO — o Luna pode escrever mais texto visível que o qwen podia |
| janela de contexto | 16.384, com recusa acima disso | ~1.050.000 | NÃO na regra; SIM na prática: a recusa do qwen **nunca disparou** (0 em S2, S3 e na execução completa) |
| raciocínio | nenhum | esforço `high` | NÃO — é parte do que "o modelo" é |
| seed | enviado, determinístico sob reset | enviado, não reprodutível | NÃO (ver Threats) |
| tokenizador | Qwen | GPT | NÃO — contagens de tokens não são comparáveis entre braços |
| provedor servidor | local | OpenRouter → OpenAI (fixado, sem fallback; contado por chamada) | — |

---

### RESULTADO — braço de API, `gpt-6-luna` via API da OpenAI (L1 `9422188cca9dbcdf`, L2 `03fd12066865c628`, L0 `dbb915edaf9f7e32`, 2026-09-26)

Commit `9caf370`, 16 tarefas, seed 1, mesmo corpus/validadores/roteamento/
corretor de S3. 0 `harness_error`. **Retrato, não medição reprodutível**
(Threats): temperatura 1 imposta pela API, modelo remoto.

| por tarefa (n=16) | S3 qwen | **L1** Luna, raciocínio high | **L2** = L1 | **L0** Luna, raciocínio none |
|---|---|---|---|---|
| sucesso | 1 | **15** | **16** | 12 |
| `verificado@1` | 0 | 14 | 16 | 11 |
| `compila@1` | 2 | 16 | 16 | 16 |
| alcançou semântico | 2 | 16 | 16 | 12 |
| esgotou MAX_ITER | 15 | 1 | 0 | 0 |
| `rejected_input` (planner recusou) | 0 | 0 | 0 | **4** |
| tentativas `ImportError` | 33 | **0** | **0** | **0** |
| símbolo corrigido volta depois (oscilação) | 16 | 0 | 0 | 0 |
| iterações médias | 4,88 | 1,31 | 1,00 | 0,81 |
| custo (tokens medidos × preço de lista; a API não devolve custo) | — | US$ 0,041 | US$ 0,028 | US$ 0,014 |

**Custo total do braço**: US$ 0,083 (L1+L2+L0) + sondas US$ 0,0015 + a
tentativa no Groq ~US$ 0,005 a preço não verificado (provavelmente zero no
plano gratuito). Tempo de parede: 334 s, 218 s, 78 s.

**Piso de ruído (L1 × L2, configuração idêntica)**: desfecho (status) igual
em **15/16** tarefas — uma diverge (`ising_field_coupling_4q_perturbed`:
`failed_semantic` em L1, sucesso em L2). `final_code` byte-idêntico em só
**3/16**: a temperatura 1 muda o CÓDIGO quase sempre e o DESFECHO raramente.
Taxa de virada de desfecho ≈ 1/16 (IC 95% Wilson [1%, 28%] — o piso é
grosseiro com n=16, como registrado). O custo também varia: US$ 0,041 × 0,028
na mesma configuração (~45%).

**Comparações que o piso SUSTENTA:**
- **Luna × qwen**: sucesso 15-16/16 contra 1/16, `verificado@1` 14-16 contra
  0 — uma diferença de ~14 tarefas contra um piso de ~1. Inequívoca.
- **A classe de símbolos inventados desaparece**: 0 `ImportError` em 48 runs
  de Luna contra 33 tentativas em 16 runs de qwen; oscilação 0 contra 16.
- **Raciocínio desligado muda o PLANNER** (L0 × L1/L2): 4 tarefas recusadas
  na entrada contra 0 — acima do piso de 1 —, mas o mecanismo é a etapa de
  planejamento (ver F30), não a geração: **nas 12 tarefas em que gerou, o
  L0 acertou 12**, 11 na primeira tentativa.

**Comparações que o piso NÃO sustenta:** diferenças de iteração média entre
L1, L2 e L0 (1,31 × 1,00 × 0,81); qualquer afirmação sobre uma tarefa
isolada (a de `ising` virou entre L1 e L2); diferenças de custo entre braços
de API; e — o mais importante — **qualquer afirmação sobre como o Luna
REPARA**: ele precisou de reparo em no máximo 2 das 16 tarefas por braço. "Não
oscila" é em grande parte vacuidade: não houve o que reparar. O único
episódio longo (L1, `ising`, 5 iterações) foi física errada persistente
(fidelidade ≤ 0,07, sem alternância entre classes de erro), não oscilação.

**Leitura contra a predição e a regra de decisão registradas:**
- **Predição do orientador ("um modelo de fronteira elimina a classe de
  símbolos inventados e não oscila; o sucesso sobe substancialmente"):
  CONFIRMADA, e com um modelo que nem é de fronteira.** Pela ressalva
  registrada, esse é o ramo FORTE: se até o nível pequeno de outra família
  resolve, o gargalo é o gerador.
- **O que exatamente é o gargalo**: não a qualidade do reparo, e sim acertar
  na PRIMEIRA tentativa (`verificado@1` 14-16/16 contra 0/16). O laço de
  reparo mal é exercitado por um gerador capaz.
- **Terceira leitura (o raciocínio faz internamente o que T090d faria):
  NÃO favorecida.** Com raciocínio desligado (L0) o Luna ainda gera código
  correto de primeira em 11 das 12 tarefas que gerou. O problema que T090d
  resolveria não surge — não é o raciocínio que o substitui.
- **Regra de decisão → "sucesso alto, sem oscilação: respondido; um segundo
  braço acrescenta pouco". Sonnet NÃO roda.**
- **T090d permanece trabalho futuro**, agora com escopo preciso: seu valor
  fica restrito a geradores fracos — que é exatamente o braço local, cuja
  motivação em D10 (custo, privacidade, soberania) é a razão de o projeto
  ter um gerador local. A evidência que aponta para ele é a oscilação de
  S2/S3; o braço de API diz que um gerador melhor a evita, não que o reparo
  incremental a corrigiria.

**Achado lateral de integração**: em L1, uma resposta do planner do Luna
não passou na validação do esquema `Requirement` (`MalformedPlannerResponse`,
tipo do campo `value`); o run seguiu. Uma ocorrência em 48 runs; registrado,
não corrigido.

---

### F30 — 52 enunciados da suíte citam outra tarefa pelo nome, e só um modelo que os leu ao pé da letra revelou isso

**O que aconteceu**: no braço L0 (Luna sem raciocínio), o planner RECUSOU
quatro tarefas. Três com o mesmo motivo — `simon_6q_perturbed`: *"references
the undefined named task "simon_6q" as the source of the standard Simon
circuit"*. Verificado na suíte: **52 dos 120 enunciados — todos variantes
perturbadas — citam a tarefa-base pelo `task_id`** ("the standard circuit as
in the ising_field_coupling_4q task (…)"). Cada um também dá a especificação
completa, então a referência é redundante; mas é um identificador interno da
suíte vazando para o que deveria ser uma descrição autossuficiente em
linguagem natural, e para quem não vê as outras tarefas ela é uma dependência
indefinida.

**Por que ninguém viu antes**: o qwen nunca recusou — ele raramente chegava a
algo que dependesse de interpretar o enunciado com esse cuidado. O Luna com
raciocínio resolveu a ambiguidade (usou a especificação completa). Só um
modelo capaz o bastante para ler o enunciado com rigor e sem raciocínio para
contornar a ambiguidade a tratou como o que ela é. É F19 do lado do
instrumento de medida: o defeito estava no texto da suíte o tempo todo, e o
gerador usado para medir era fraco demais para tropeçar nele.

**Consequência**: a recusa do planner é o comportamento CORRETO segundo a
regra do próprio planner (F9: requisitos vetam), e não uma falha do modelo em
3 dos 4 casos. A quarta recusa (`reversible_half_adder_4q`: "XOR não pode ser
calculado só com CNOT e Toffoli") é erro do modelo — é trivialmente possível.

**Contramedida proposta, não aplicada**: reescrever os 52 enunciados sem o
`task_id` (a especificação completa já está lá). Não aplicada agora porque
muda a suíte no meio de uma comparação e invalida a linha de base por tarefa;
entra como mudança deliberada, com execução nova de referência.

**Fonte**: `results/dbb915edaf9f7e32` (L0, traces do planner);
`bench/tasks/*/*_perturbed.json`; F9; F19.

---

### PREDIÇÃO REGISTRADA — braço RunPod (modelo de pesos abertos auto-hospedável), escrita antes de criar qualquer pod (2026-09-26)

**A pergunta**: D10 escolheu um gerador LOCAL por custo e privacidade. O
braço de API mostrou que a arquitetura funciona com um gerador capaz — mas
PROPRIETÁRIO e REMOTO. Um modelo de pesos abertos, que se pode hospedar,
também resolve? Se sim, a conclusão preserva a motivação original: "é preciso
hardware melhor, não uma API proprietária" — um resultado mais forte para o
relatório que o do braço de API.

**Desenho, para que o MODELO seja a única variável:**
- **Só o Ollama roda no RunPod**; o app, a recuperação e toda a verificação
  continuam locais. Geração remota, verificação local — a mesma divisão dos
  braços de API. Rodar a pilha inteira lá mudaria também o ambiente de
  verificação e confundiria as duas coisas.
- **Mesmo cliente, mesmos parâmetros do braço qwen local**: `OllamaClient`,
  prompts idênticos por construção, `temperature=0`, `num_ctx=16384`, mesmo
  `num_predict` por nó, mesma versão do Ollama (0.34.4, fixada no pod). O
  que muda: o modelo e a GPU.
- **O servidor é nosso → `reset_per_run` e o canário de protocolo se
  aplicam.** Este braço é REPRODUTÍVEL, ao contrário do braço de API (um
  retrato): capacidade e reprodutibilidade no mesmo braço, o que nenhum outro
  braço deste projeto tinha.
- **Endpoint seguro**: o proxy HTTP do RunPod (`<pod>-<porta>.proxy.runpod.net`)
  NÃO é autenticado — quem tiver a URL usa, e o Ollama não tem autenticação
  própria. Então nenhuma porta HTTP é exposta: o Ollama escuta em localhost
  dentro do pod e é alcançado por TÚNEL SSH com autenticação por chave (par de
  chaves gerado só para isto). A saída SSH do sandbox foi verificada.
- **Modelo**: `qwen3-coder:30b` (MoE 30B-A3B, ~19 GB) numa GPU de 24 GB —
  mesma família do braço local, o tamanho seguinte da geração atual.

**Pré-condições que INTERROMPEM o braço se falharem** (verificadas antes das
16 tarefas, cada uma registrada):
1. `ollama ps` mostra **100% GPU** — uma execução com offload para CPU não
   mede o modelo, mede o hardware (D10c);
2. o **canário de protocolo passa** no pod remoto (2 tarefas × 3 seeds
   byte-idênticos) — prova que a reprodutibilidade vale lá também.

**Ramos, com critérios fixados agora** (16 tarefas, seed 1; Luna L1/L2 =
15-16/16, piso ~1):
- **igual ao Luna**: sucesso ≥ 14/16 e ~0 `ImportError` de símbolo inventado
  → **a manchete**: a arquitetura funciona com qualquer gerador capaz,
  inclusive um que se pode auto-hospedar;
- **parcial**: sucesso 4-13/16 → gradiente de capacidade; reportar quais
  classes de erro restam (símbolos inventados? física? oscilação?);
- **como o qwen 7B**: sucesso ≤ 3/16 → um modelo aberto deste porte não
  basta; o limiar de capacidade está acima dele.

**Métrica PRIMÁRIA adicionada antes de criar o pod (orientador,
2026-09-26): tarefas que FALHARAM a tentativa 1 e CONVERGIRAM até a
tentativa 5** (m5 em `analysis/symbol_arms.py`). Definição fixada agora:
laço *engajado* = erro estático ou semântico na iteração 1 (erros do planner
e `rejected_input` excluídos — não houve código); *convergiu* = engajado e
terminou em `success` dentro de MAX_ITER=5. Reportado como k/n sobre os
engajados, com os engajados separados por CAUSA da falha na tentativa 1:
**semântica** (compilou, física errada) e **estática**.

**Por que ela importa mais que a contagem de sucesso**: este projeto É um
laço de reparo com diagnóstico estruturado, e o laço NUNCA foi testado de
fato. Valores retrospectivos, mesma definição:

| braço | laço engajado | convergiu |
|---|---|---|
| S3 qwen 7B | **16/16** | 1 |
| L1 Luna | 2/16 | 1 |
| L2 Luna | **0/16** | 0 |
| L0 Luna | 1/16 | 1 |

O qwen engajou o laço sempre e o laço falhou por limitação do gerador; o
Luna quase não o engajou, porque acertou de primeira. **A contagem de sucesso
testa o GERADOR; a contagem falhou-e-convergiu testa a ARQUITETURA.** Ela só
é informativa num braço que caia na faixa do meio — capaz o bastante para
compilar e usar o diagnóstico, não o bastante para acertar sempre de
primeira. O 30B é o primeiro candidato a essa faixa.

**Critérios, fixados antes** (n = tarefas engajadas):
- **o mecanismo central funciona**: n ≥ 4 e convergiu ≥ n/2, com pelo menos
  uma convergência a partir de falha SEMÂNTICA na tentativa 1 (física errada
  corrigida pelo diagnóstico — o cenário que o desenho existe para servir);
- **o laço engaja e não converge**: convergiu ≤ n/4 → o diagnóstico não
  basta nem para um gerador capaz; T090d vira prioridade;
- **inconclusivo**: n < 4 (o gerador acertou de primeira quase sempre — como
  o Luna) ou convergência entre n/4 e n/2.

**Consequência registrada antecipadamente, se cair no primeiro ramo**: T090d
ganha um endereço preciso. O reparo incremental serve a modelos CAPAZES DE
USAR O FEEDBACK MAS NÃO DE ACERTAR DE PRIMEIRA — muito mais específico que
"trabalho futuro para geradores locais fracos", e identifica a população a
que a intervenção serviria. (Para o qwen 7B, que não usa o feedback, o reparo
incremental provavelmente não bastaria; para o Luna, que não precisa dele,
não há o que servir.) Se as convergências do 30B vierem com oscilação antes
de convergir, é ali que T090d mediria seu efeito.

**Reprodutibilidade**: este braço é determinístico sob reset (canário), então
não precisa de réplica para piso de ruído — ao contrário do braço de API.

**Minha expectativa, registrada para poder estar errada**: PARCIAL tendendo a
alto. Um modelo coder de 2025 deve conhecer a API do Qiskit 1.x muito melhor
que o 7B, então a classe de símbolos inventados cai fortemente; mas o acerto
na primeira tentativa fica abaixo do Luna, e o laço de reparo passa a ser de
fato exercitado — o que torna este braço o primeiro a medir se um gerador
capaz OSCILA quando precisa reparar (o Luna quase nunca precisou).

**Custo**: taxa horária da GPU × tempo de parede do pod (download do modelo +
canário + 16 runs), reportados os dois; o pod é encerrado imediatamente
depois. "Menos de um dólar" é parte do achado e é medido, não estimado.

---

### T116 aplicada — nenhum enunciado da suíte depende de outra tarefa (2026-09-27)

**53 enunciados reescritos**: 52 citavam a tarefa-base pelo `task_id` (F30)
e, na revisão, apareceu a mesma classe de defeito SEM nome — "the standard
task", "the unperturbed task" — em 12 enunciados (um deles fora dos 52).
Corrigir só os nomeados deixaria o defeito pela metade.

**Como**: onde a especificação completa já estava no enunciado, a cláusula
comparativa foi APAGADA ("the circuit as in the X task (spec)" → "the circuit
(spec)"; "— the SAME target as the X task." → removida; "(3/5 = 0.6, the
same value as the standard task's gamma)" → "(3/5 = 0.6)"). Onde a
comparação carrega significado — instruções de reetiquetagem, "ao contrário
da construção usual, NÃO aplique a camada final de SWAP" — a referência
passou a "the usual (unreversed) construction", que é conhecimento comum, não
um artefato oculto da suíte. Uma primeira versão mecânica ("the standard
textbook construction") foi DESCARTADA na revisão: dizia "o mesmo alvo que a
construção de livro-texto" para γ = 0,45, o que é falso — nenhum livro define
esses parâmetros. Todas as 76 edições foram revisadas frase a frase; 5
pediram correção manual.

**Verificações**: nenhum enunciado cita outro `task_id` nem "standard/
unperturbed task"; as 120 referências continuam verificadas (Princípio IV —
os oráculos não mudaram, só o texto); 569 testes passam.

**Comparabilidade**: 4 das 16 tarefas do subconjunto mudaram de enunciado
(`dj_constant_4q_perturbed`, `ising_field_coupling_4q_perturbed`,
`qaoa_maxcut_4q_perturbed`, `simon_6q_perturbed`). Toda execução anterior a
este commit usou os enunciados antigos; comparações por tarefa através dele
nessas 53 tarefas carregam a mudança de texto.

---

### RESULTADO — braço RunPod, `qwen3-coder:30b` auto-hospedado (`bbc5b05c62a59fd4`, 2026-09-27)

Commit `8c2ac36`. Pod `75qrd0lpj570r1`: RTX A5000 24 GB, Secure Cloud,
EU-SE-1, **US$ 0,27/h**. Ollama 0.34.4 no pod, só em localhost, via túnel SSH
com chave. **Pré-condições: ambas passaram** — `ollama ps` 100% GPU (20,1 GB
em VRAM a `num_ctx` 16384) e canário de protocolo 2 × 3 byte-idênticos no
pod. **Braço REPRODUTÍVEL** (reset por run, `temperature=0`), ao contrário
do de API.

**Custo medido**: saldo US$ 8,528 → 8,356 = **US$ 0,172** por ~38 min de pod
(criação + download do modelo em 65 s + checagem de GPU + canário 6,4 min +
braço 26,7 min, que inclui o canário de novo). Carga do modelo: 42,5 s por
run sob reset. Pod encerrado logo após; gasto verificado em US$ 0/h, sem
pods nem volumes.

| por tarefa (n=16) | qwen 7B (S3) | **qwen3-coder 30B** | Luna (L1/L2) |
|---|---|---|---|
| sucesso | 1 | **4** | 15 / 16 |
| sucesso de primeira | 0 | 3 | 14 / 16 |
| `compila@1` | 2 | **12** | 16 |
| `rejected_input` | 0 | 1 | 0 |
| **laço engajado (m5)** | 16 | **12** (8 semântico, 4 estático) | 2 / 0 |
| **convergiu (m5)** | 1 | **1** (`w_state_5q`, de `SyntaxError`) | 1 / 0 |

**Leitura contra o registro:**
- **Sucesso 4/16 → ramo PARCIAL**, na borda inferior (o ramo "como o qwen 7B"
  era ≤ 3). Não igual ao Luna: **a manchete "funciona com qualquer gerador
  capaz, inclusive auto-hospedado" NÃO se confirma com este modelo.**
- **m5: laço engajado em 12, convergiu 1 (≤ n/4) → ramo "engaja e não
  converge".** Das 8 falhas SEMÂNTICAS na tentativa 1, **nenhuma convergiu**.
- **Minha expectativa (parcial tendendo a alto; símbolos inventados caem)**:
  parcial sim, "tendendo a alto" não. A classe de símbolos inventados de fato
  quase desaparece (0 `ImportError`; `compila@1` 12/16 contra 2/16 do 7B).
  O que resta é FÍSICA errada.

**Onde o ramo registrado e o mecanismo divergem — declarado, não escondido.**
O registro dizia que "engaja e não converge" tornaria T090d (reparo
incremental) prioridade. Esse consequente supunha que a não-convergência
seria OSCILAÇÃO — perder o progresso ao regenerar —, que é o que T090d trata.
**Não foi isso.** O que se observou é PERSISTÊNCIA: a mesma física errada
repetida com fidelidade presa em 0,0; nos três Deutsch-Jozsa, o modelo
escreveu GROVER nas cinco tentativas. Reparo incremental editaria o Grover,
não o substituiria. O mecanismo está em F31, e aponta para outro componente.
Por isso **não adoto o consequente registrado** (T090d prioridade) e registro
a divergência aqui; a decisão sobre o que vem primeiro é do mantenedor.

**Achados laterais**: o planner do 30B devolveu requisitos que falharam na
validação do esquema (`MalformedPlannerResponse`) em 8/16 runs — o mesmo
modo visto uma vez no Luna; e a recusa de `reversible_half_adder_4q` repete
a do L0 (o mesmo erro sobre XOR).

---

**Como este braço deve ser lido, independentemente do que vier depois
(orientador, 2026-09-27)**: é o PRIMEIRO braço que de fato exercitou o laço de
reparo — 12 engajamentos, 1 convergência — e a falha tem causa identificada
(F31). Uma falha VALIDADA, com mecanismo, é mais útil para o relatório que um
mecanismo nunca testado. Reportar assim, não como uma taxa de sucesso
decepcionante.

**Sequência decidida (mantenedor)**: T116 → T117 → remedir o braço RunPod.
T090d NÃO é construído agora: ele trata oscilação, a falha observada é
persistência, e a persistência é plausivelmente CAUSADA pelo crítico pedindo
uma versão melhor da coisa errada — reparo incremental sobre Grover-quando-
se-queria-Deutsch-Jozsa produz um Grover melhor. Corrige-se o diagnóstico e
vê-se o que sobra para T090d.

**Desenho da remedição, para não confundir as duas mudanças**: T116 muda os
enunciados e T117 muda o crítico; uma remedição só depois das duas não
atribuiria nada. Na MESMA sessão de pod (modelo e setup pagos uma vez): **R1**
= código com T116 apenas; **R2** = T116 + T117. O braço é reprodutível, então
R0 (`bbc5b05c`) → R1 → R2 é comparável por tarefa sem piso de ruído.

---

### F31 — O crítico diagnostica uma falha de física sem saber qual era a tarefa, e o palpite que produz ancora o gerador no erro

**O que se observou** (braço RunPod): nos três Deutsch-Jozsa, o gerador
escreveu Grover; o validador semântico reprovou (fidelidade 0,0000); o
crítico — o próprio 30B — produziu dicas como *"verify that the
GroverOperator is initialized with the correct oracle"*. Em
`bv_4q` (Bernstein-Vazirani), idem: *"ensure that the GroverOperator is
constructed with proper initialization"*. Cinco tentativas, o mesmo algoritmo
errado.

**A causa, lida no código**: `critic.py::_build_hint_prompt` monta o prompt
do crítico com `error_type`, `error_message` e o CÓDIGO — e mais nada. O
crítico **não recebe o enunciado da tarefa**. Diante de código Grover e da
frase "estado gerado diverge da referência (fidelidade=0.0000)", a leitura
mais plausível para ele é "o Grover está mal montado", e é o que ele diz.
O diagnóstico não é neutro: reforça a premissa errada. **É F3 observado ao
vivo e no laço: um diagnóstico incorreto é pior que nenhum**, porque manda o
gerador na direção errada com a autoridade de um passo de verificação.

**A informação que desfaria o erro existe e é descartada**: o `payload` do
erro semântico traz `expected_gate_counts={h: 7, x: 1}` contra
`actual_gate_counts={Q: 1}` — um operador Grover onde a referência só tem H e
X. Mas há uma tensão legítima de desenho: esse payload vem da REFERÊNCIA, que
um usuário real não tem; FR-012 o mantém fora do gerador de propósito, para
que a suíte não meça um laço que o produto não pode ter. **O enunciado da
tarefa não tem essa tensão** — o usuário sempre o tem — e sozinho permitiria
ao crítico ver "isto é Grover; a tarefa é Deutsch-Jozsa".

**Por que isto reformula o resultado do braço**: a pergunta "o mecanismo
central funciona?" não foi respondida negativamente por um gerador capaz que
não usa feedback; foi respondida por um canal de feedback que não carrega a
informação necessária para física errada. Para erros ESTÁTICOS o canal é
rico (mensagem exata, símbolo, correção derivada — T113/T115); para erros
SEMÂNTICOS ele é um número de fidelidade e um palpite. A única convergência
do braço veio de um erro estático.

**Contramedida proposta (T117), não aplicada**: incluir o enunciado da tarefa
no prompt do crítico (sem vazamento de referência). **Regra, fixada pelo
orientador em 2026-09-27, mais permissiva que FR-012 como estava escrito e
compatível com ele** — *o que um usuário real teria é justo; o que só o
benchmark tem, não*:
- **chega ao crítico**: o enunciado da tarefa (o usuário sempre o tem);
  propriedades do circuito GERADO — suas próprias contagens de portas, sua
  própria distribuição de saída (descrevem o artefato, não a resposta); qual
  asserção declarada falhou e como (o usuário a escreveu);
- **nunca chega ao crítico**: contagens de portas esperadas, fidelidade
  contra a referência, qualquer coisa calculada a partir do oráculo — só o
  benchmark tem isso.
"Seu circuito produz 25% uniformes em quatro estados" descreve o artefato e
não vaza nada — e é exatamente a informação que teria pegado o Grover-para-DJ. Decisão separada, e do
mantenedor: se alguma parte do payload da referência pode entrar — o que
mudaria a suíte de "mede o produto" para "mede o laço com informação que o
produto não tem". Medir com o mesmo braço RunPod: é reprodutível, então
antes/depois é comparável por tarefa sem piso de ruído.

**Fonte**: `results/bbc5b05c62a59fd4` (traces do crítico);
`src/qcagent/nodes/critic.py::_build_hint_prompt`; FR-012; F3; T113; T115.

---

### PREDIÇÃO REGISTRADA — remedição RunPod: R1 (T116) e R2 (T116 + T117), escrita antes de criar o pod (2026-09-27)

Mesmo modelo, versão do Ollama, GPU (tipo), subconjunto e protocolo de R0
(`bbc5b05c`). Um pod NOVO — R0 rodou noutro. R1 no commit `c5c3b0b` (T116);
R2 no mesmo pod, depois de incorporar T117 (`d298b2c`).

**R0 → R1 (só T116):**
- 12 das 16 tarefas têm enunciado INALTERADO. Controle de estrutura: o
  planner e a recuperação dependem só do enunciado, e o braço é
  determinístico sob reset; logo essas 12 devem sair **byte-idênticas** a R0.
  Isto testa também algo que o canário não testa: reprodutibilidade ENTRE
  pods (o canário provou replay DENTRO de um pod). Se divergirem, R0 não é
  comparável por tarefa com R1/R2, e registro isso; R1 → R2, no mesmo pod,
  continua sendo a comparação limpa.
- Nas 4 tarefas reescritas, nenhuma predição direcional: a mudança remove
  uma dependência indefinida; pode ou não mudar o desfecho.

**R1 → R2 (T117):**
- **Controle de ORDEM (F16)**: `compila@1` NÃO pode mudar — a tentativa 1
  ocorre antes de o crítico agir, e T117 só muda o crítico.
- **Predição**: com o enunciado e a descrição do próprio circuito à vista, o
  crítico passa a nomear o algoritmo errado; as falhas semânticas da
  tentativa 1 passam a convergir em parte. Critério (o mesmo de R0): **o
  mecanismo central funciona** se n ≥ 4 engajadas, convergiu ≥ n/2, e pelo
  menos uma convergência vem de falha SEMÂNTICA na tentativa 1.
- **Assinatura específica esperada**: nos Deutsch-Jozsa, o código deixa de
  usar `GroverOperator` depois da primeira dica.
- **Refutação**: se as convergências semânticas continuarem em 0, a
  informação que faltava ao crítico não era o gargalo — o gerador não usa o
  diagnóstico nem quando ele é certo —, e aí T090d também não resolveria
  (editaria o código que o modelo não sabe consertar).

Custo esperado: ~US$ 0,30 (setup e modelo pagos uma vez, dois braços de
~27 min).

---

### RESULTADO — R1 (T116) e R2 (T116 + T117), segunda sessão de pod (`2a4084f403a9435a`, `b15c1a385088051f`, 2026-09-27) — O MECANISMO CENTRAL FUNCIONA

Pod `7tpm1zvbd0vhlf`: RTX A5000, Secure Cloud, CA-MTL-1, US$ 0,27/h; mesmo
digest do modelo (`06c1097efce0`) e mesma versão do Ollama que R0; 100% GPU;
canário byte-idêntico antes de cada braço. **Custo da sessão: US$ 0,237**
(saldo 8,356 → 8,119; ~53 min de pod, dois braços). **Custo total do RunPod:
US$ 0,409** (R0 0,172 + R1/R2 0,237). Pod encerrado; gasto US$ 0/h, sem pods
nem volumes.

**R0 → R1 (T116): o controle de estrutura SEGUROU, e mais do que o
registrado.** As 12 tarefas de enunciado inalterado saíram **byte-idênticas
a R0** — código e trace —, noutro pod, noutro datacenter (CA-MTL-1 × EU-SE-1).
**A reprodutibilidade vale ENTRE pods**, o que o canário (replay dentro de um
pod) não mostrava. T116 corrigiu um defeito da suíte sem mudar desfechos: as
4 tarefas reescritas continuam falhando; sucesso 4/16.

**R1 → R2 (T117):**

| | R1 | R2 |
|---|---|---|
| sucesso | 4/16 | **9/16** |
| `compila@1` (CONTROLE de ordem) | 11 | **11** ✅ |
| tentativa 1 idêntica (planner + primeiro erro) | — | **16/16** ✅ |
| laço engajado | 12 (7 semânticas) | 12 (7 semânticas) |
| **convergiu** | 1 (de erro estático) | **6 — 5 de falha SEMÂNTICA** |

**Contra o critério registrado** (n ≥ 4 engajadas, convergiu ≥ n/2, ≥ 1
convergência semântica): n = 12, convergiu **6 = n/2**, 5 semânticas.
**Ramo "o mecanismo central funciona" — no limite exato do critério, e
declarado assim.** É a primeira evidência neste projeto de que o laço de
reparo com diagnóstico estruturado faz o que foi desenhado para fazer: um
gerador que compila, erra a física, recebe um diagnóstico certo e converge.

**Assinatura registrada — confirmada como foi redigida**: nos
Deutsch-Jozsa, o código deixa de USAR `GroverOperator` depois da primeira
dica. A linha de import sobrevive (importado, nunca chamado — resto da
regeneração), e os circuitos são DJ/BV corretos. A primeira dica do crítico
agora descreve a construção pedida: *"initialize ancilla to |1> with X gate,
apply Hadamard to all 4 qubits, apply no oracle gates (since f(x)=0), then
apply Hadamard only to qubits 0-2"*.

**Ressalva, dita agora para não ser descoberta depois**: com o enunciado à
vista, o crítico — o mesmo 30B — em parte RE-PLANEJA a solução, não só
diagnostica. Continua dentro da regra de informação (usa só o que o usuário
tem), mas o ganho não é só de "diagnóstico melhor": é também de uma segunda
passada de planejamento com o erro à vista. O relatório deve dizer isso.

**Os controles**: `compila@1` 11 → 11 e tentativa 1 idêntica em 16/16 — T117
atua só depois da tentativa 1, e nada antes dela mudou. Com o braço
determinístico e R1/R2 no mesmo pod, a diferença de 5 tarefas é atribuível
a T117 sem piso de ruído.

**O que resta, e o endereço preciso de T090d**: das 6 falhas que geraram
código, **5 ALTERNAM entre classes de erro** (estático ↔ semântico) — a
assinatura da regeneração que desfaz o progresso. O caso mais claro:
`ising_field_coupling_4q_perturbed` chega a fidelidade **0,8949** duas vezes
e a perde para um `SyntaxError` a cada regeneração. Só
`ising_weighted_maxcut_4q` é persistência pura. Com o diagnóstico corrigido,
o que sobra é exatamente o que T090d trata. **T090d ganha o endereço previsto
pelo orientador**: modelos capazes de usar o feedback (o 30B convergiu 5 de 7
falhas semânticas) mas que perdem progresso ao regenerar. Não para o qwen 7B,
que não usa o feedback; não para o Luna, que não precisa dele.

---

### F32 — Com o enunciado à vista, o crítico re-planeja: o "laço de reparo" é, na prática, re-planejamento com o erro acumulado à vista

**A observação** (R2, orientador, 2026-09-29, com peso de achado e não de
nota): depois de T117, a primeira dica do crítico nos Deutsch-Jozsa não
diagnostica o Grover — descreve a construção pedida inteira (*"initialize
ancilla to |1>, Hadamard on all 4, no oracle gates for f(x)=0, Hadamard on
the inputs"*). O crítico e o planner passaram a SOBREPOR-SE: os dois leem o
enunciado e os dois produzem um plano. Cada iteração é então "planeje de novo,
com o contexto de erro acumulado" — e não REPARO no sentido estrito, que
seria alterar o artefato existente naquilo que falhou.

**Isto não é errado, e não diminui o 9/16** — é o mecanismo que funcionou, e
a regra de informação é respeitada. Mas o relatório tem de NOMEÁ-LO com
precisão: um leitor que entenda "laço de reparo" como reparo incremental lerá
o resultado de R2 errado. O que R2 mostra é que **re-planejar com o erro à
vista converge onde um diagnóstico cego não convergia**; não mostra que o
sistema conserta circuitos.

**O que isto afia sobre T090d**: T090d (passar o código anterior e pedir
EDIÇÃO) faria o laço de fato REPARAR em vez de re-planejar. Isso muda o que
T090d testa: não só "reduz a oscilação?" (as 5 alternâncias restantes de R2),
mas "reparo estrito converge melhor ou pior que re-planejamento?" — duas
perguntas que o relatório deve manter separadas.

**Correção a F31, registrada**: F31 afirmou que FR-012 mantinha o `payload`
do erro semântico fora do GERADOR. **Errado.** `generator.py::_render_errors`
entrega ao gerador, em falhas semânticas, o tipo de erro derivado da
referência, a fidelidade contra ela, **as contagens de portas ESPERADAS
contra as obtidas** (`render_structural_diff`) e a checagem de ordem de bits
invertida com sua fidelidade. Em todos os braços até aqui — inclusive as 5
convergências semânticas de R2 — o gerador tinha as contagens de portas da
referência, que nenhum usuário real tem. É exatamente o que T118 remove.

---

### PREDIÇÃO REGISTRADA — T118 (regra de informação aplicada ao GERADOR), escrita antes de implementar (2026-09-29)

**A mudança — substituição, não remoção** (orientador): em falhas
SEMÂNTICAS, o gerador deixa de ver tudo o que é derivado da referência — tipo
de erro semântico, fidelidade, contagens esperadas, checagem de ordem de bits
— e passa a ver as propriedades do SEU circuito, sobretudo a distribuição de
saída. "Seu circuito produz 25% uniforme em quatro estados" é descritivo do
artefato, disponível a qualquer usuário, e é informação melhor que um escalar:
a distribuição diz o que o circuito fez; a fidelidade só diz que está errado.
Erros ESTÁTICOS mantêm a mensagem exata (vem de executar o código do próprio
usuário).

**Direção prevista: PROVAVELMENTE MENOR.** Remover informação tende a custar
sucesso — e o achado de F32/correção de F31 reforça: se o gerador vinha se
apoiando nas contagens de portas esperadas, as convergências semânticas
caem. É uma correção que ninguém faria para parecer melhor, e esse é o
argumento para fazê-la. Se a substituição SUBIR o número, melhor ainda — não
se planeja com isso.

**Desenho**: R3 = R2 + T118, braço RunPod (mesmo modelo, versão, tipo de
GPU, subconjunto, protocolo). Pod novo; R0 → R1 mostrou reprodutibilidade
entre pods (12/12), então R2 → R3 é comparável por tarefa.

**Controles de ORDEM (F16)**: na tentativa 1 não há erro anterior, logo o
prompt do gerador é idêntico; `compila@1` NÃO pode mudar, e o desfecho da
tentativa 1 deve ser idêntico em 16/16.

**O que se lê**: sucesso e m5 (convergências, por causa). Queda nas
convergências SEMÂNTICAS = o gerador dependia da informação que só o
benchmark tem, e o 9/16 de R2 superestimava o que o produto faria. Estável ou
maior = a distribuição do próprio circuito basta, e o resultado de R2
sobrevive sem o vazamento.

---

### RESULTADO — R3 (T118: regra de informação no gerador), `a9b9b379ec2771db`, 2026-09-29 — PREDIÇÃO CONFIRMADA: MENOR; e o 9/16 de R2 dependia do vazamento

Pod `pxccz8kmgsxn3x`: RTX A5000, CA-MTL-1, US$ 0,27/h, mesmo digest e versão;
100% GPU; canário byte-idêntico. Mesmo TIPO de GPU mantido de propósito (a
primeira tentativa não tinha A5000; esperou-se em vez de trocar, porque a
reprodutibilidade entre pods de R1 vale dentro do mesmo tipo). **Custo da
sessão: US$ 0,134. Total RunPod: US$ 0,543** (R0 0,172; R1+R2 0,237; R3
0,134). Pod encerrado; US$ 0/h verificado.

| | R2 (T117; gerador via a referência) | **R3 (T117 + T118)** |
|---|---|---|
| sucesso | 9/16 | **6/16** |
| `compila@1` (CONTROLE de ordem) | 11 | **11** ✅ |
| tentativa 1 idêntica | — | **16/16** ✅ |
| laço engajado | 12 (7 semânticas) | 12 (7 semânticas) |
| convergiu | 6 (5 semânticas) | **3 (2 semânticas)** |

**A predição registrada ("provavelmente menor") se confirmou.** As três
perdas são exatamente os Deutsch-Jozsa que R2 havia convertido.

**Consequência que o relatório TEM de carregar**: o critério "o mecanismo
central funciona", atingido em R2 no limite exato (6 = n/2), **dependia de
informação que só o benchmark tem** — as contagens de portas esperadas e as
razões de profundidade/CX contra a referência. Sem ela (R3): convergiu 3 de
12 = n/4, a borda do ramo "engaja e não converge". O que sobrevive sem
vazamento: 2 convergências a partir de falha SEMÂNTICA (`bv_4q`,
`qaoa_maxcut_4q_perturbed`) — o mecanismo funciona às vezes, não como regra.
**O número honesto do braço auto-hospedado, com a regra de informação
aplicada ao laço inteiro, é 6/16**, não 9/16. (Os braços anteriores rodaram
todos com o vazamento. O Luna é o menos afetado: acertou de primeira em
14-16/16, antes de qualquer feedback. O qwen 7B, com 1/16, não tinha para
onde cair muito.)

**O achado novo, e a evidência mais direta até agora para T090d**: o
verificador de recursos só roda DEPOIS de o semântico PASSAR
(`routing.route_after_semantic`). Em R3, `ResourceExcess` aparece no meio de
sequências que terminam em falha semântica — ou seja, **o laço CHEGOU a um
circuito funcionalmente correto três vezes** (`dj_balanced_4q` nas
iterações 2 e 4, profundidade 8,75× a da referência e 9× os CX;
`dj_constant_4q_perturbed` na 2, profundidade 27×) — e o PERDEU: com a nota
neutra "excede o orçamento de recursos", o gerador regenerou do zero e errou
a física. Em R2, as razões vazadas o levaram direto ao circuito enxuto.
Isto é exatamente o que T090d trata, e na forma mais limpa possível: um
artefato CORRETO que só precisava ser ENXUGADO foi descartado pela
regeneração. "Otimize este circuito correto" pede edição; o laço atual só sabe
re-planejar (F32).

**Para a decisão sobre T090d (a próxima da sequência)**: a população-alvo
agora está medida em dois modos — (a) as alternâncias estático↔semântico de
R2 (5 tarefas), e (b) circuitos corretos perdidos ao otimizar (3 ocorrências
em 2 tarefas, R3). O segundo é o caso de maior valor: o laço já tinha a
resposta.

---

### PREDIÇÃO REGISTRADA — T090d (reparo por edição) medido como R4 = R3 + T090d, escrita antes de implementar (2026-09-30)

Substitui, para o braço RunPod, a predição de T090d mais antiga (H-inc, acima):
aquela foi escrita antes de F31/F32 e mede oscilação em um laço que ainda não
re-planejava.

**A mudança**: a partir da tentativa 2, o gerador recebe o CÓDIGO da tentativa
anterior junto do erro, com instrução de EDITAR — manter o que funciona e
alterar só o que falhou —, e não de reescrever. Tentativa 1 inalterada. Para
`ResourceExcess` (circuito funcionalmente correto, acima do orçamento) a
instrução é explícita: o circuito está correto; reduza-o sem mudar o que ele
computa.

**O que R4 NÃO testa, e o relatório tem de dizer**: T090d muda o GERADOR, não o
crítico. A dica do crítico continua descrevendo a construção inteira (F32).
R4 mede portanto "editar o código anterior COM uma dica que re-planeja", não
reparo estrito puro. Uma queda ou ausência de ganho não refuta reparo
incremental em si; refuta esta forma dele.

**Direção prevista: MAIOR que 6/16, mas modesta.** Primeira predição neste
ciclo em que o viés esperado é para cima — razão a mais para declarar as
condições de erro antes. Faixa: 7 a 9 de 16. Acima de 9 eu trataria como
suspeito (R2 tinha o vazamento e chegou a 9).

**Métrica primária (população-alvo medida em R3)**: dos 3 circuitos corretos
perdidos ao otimizar (`dj_balanced_4q` ×2, `dj_constant_4q_perturbed` ×1),
quantos terminam em sucesso após `ResourceExcess`. Previsto: a maioria (≥2 de
3); é o caso em que o laço já tinha a resposta. Secundária: alternâncias
estático↔semântico (5 em R2) e reincidência de um `error_type` já resolvido.

**Controles de ORDEM**: `compila@1` = 11 e tentativa 1 idêntica em 16/16 (não há
código anterior na tentativa 1). Qualquer desvio é contaminação (F15/F16) e
invalida a leitura.

**Condições de refutação, declaradas antes:**

1. **Os circuitos corretos continuarem sendo perdidos** (≤1 de 3 recuperado):
   o problema não era regeneração, e sim o modelo não saber enxugar.
2. **Sucesso subir sem a população-alvo melhorar**: efeito difuso de mais
   contexto, não do mecanismo; não creditar T090d.
3. **Ancoragem**: reincidência cai e o sucesso não sobe, ou convergências
   SEMÂNTICAS caem abaixo das 2 de R3 (`bv_4q`, `qaoa_maxcut_4q_perturbed`) —
   o código anterior impede abandonar uma abordagem errada. Resultado
   distinto, a reportar como tal; é o risco que a dica re-planejadora deveria
   mitigar e que R4 não consegue separar.
4. **Sucesso abaixo de 6/16**: piora líquida; T090d não se justifica nesta forma.

**Sobre a ordem**: R4 é medido no mesmo pod/tipo de GPU (A5000), mesmo
subconjunto e protocolo de R3. A linha de base local completa só roda depois,
com o laço final.

---

### RESULTADO — R4 (T090d: reparo por edição), `c2c9727e85a436c3`, 2026-10-06 — ACIMA DA FAIXA PREVISTA: 10/16

Pod `n3wqj9dx0eyd7g`: RTX A5000, CA-MTL-1, US$ 0,27/h, Ollama 0.34.4, 20 GB,
100% GPU, mesmo tipo de GPU de R3. Braço em ~15 min (00:04–00:19 UTC).
**Custo ≈ US$ 0,31** (pod de ~69 min): o pod ficou ~45 min ocioso depois do
fim do braço porque meu aguardador (`pgrep` casando consigo mesmo) não
terminou — erro operacional meu, não do protocolo; custo do braço em si ≈ US$ 0,07.
Pod encerrado; 0 pods restantes verificados.

| | R2 (vazamento) | R3 (T118) | **R4 (T118 + T090d)** |
|---|---|---|---|
| sucesso | 9/16 | 6/16 | **10/16** |
| tentativa 1 idêntica a R3 (CONTROLE) | — | — | **16/16** ✅ |
| laço engajado | 12 | 12 | 12 |
| convergiu | 6 (5 sem.) | 3 (2 sem.) | **7 (6 sem.)** |

**Contra o registro**: a predição era 7–9 e "acima de 9, suspeito". **10 caiu
acima da faixa.** Os controles de ordem passaram (desfecho da tentativa 1
idêntico em 16/16, sem código anterior a editar), então não há contaminação
detectável; o desvio é de magnitude, não de direção. Com n=16 e uma semente, 10
vs. 6 são 4 tarefas — todas na população-alvo ou perto dela — e o número deve
ser lido com essa largura, não como estimativa precisa.

**População-alvo — o resultado mais fino, e menos limpo que o número**: as 3
tarefas que R3 perdeu (`dj_constant_4q`, `dj_constant_4q_perturbed`,
`dj_balanced_4q`) voltaram a SUCESSO em R4. Mas **só uma passou por
`ResourceExcess`** (`dj_constant_4q_perturbed`: ResourceExcess → WrongGate →
sucesso na 4ª; o corte foi seguido de um erro semântico e depois corrigido). As
outras duas convergiram por reparo SEMÂNTICO na 2ª tentativa, sem nunca chegar
ao verificador de recursos. Portanto "o laço enxuga o circuito correto em vez
de descartá-lo" tem **uma** ocorrência direta, não três; a condição de
refutação 1 (≤1 de 3 recuperado) não é acionada pela contagem por tarefa (3 de
3), mas o MECANISMO específico (aparar) está fracamente evidenciado.
Ganho adicional não previsto: `ising_weighted_maxcut_4q` (semântico, converge
na 3ª).

**Âncoragem (condição 3) — sinal parcial, não refutação**: as convergências
semânticas de R3 (`bv_4q`, `qaoa_maxcut_4q_perturbed`) se mantiveram, então o
critério declarado não dispara. Mas `grover_3q` terminou com 5×
`HallucinatedSymbol` seguidas (em R3 oscilava com WrongGate): editar o código
anterior pode PRENDER o gerador no mesmo símbolo inventado. Registrado como
hipótese a olhar na análise por erro, não medida aqui.

**O que NÃO se pode concluir**: (1) R4 mede edição COM dica re-planejadora (F32),
não reparo estrito; (2) uma semente, um modelo, 16 tarefas; (3) a faixa prevista
foi excedida, então a minha calibração para este tipo de mudança estava
conservadora, o que não valida o mecanismo — a evidência do mecanismo é a
população-alvo acima, que é menor que o número agregado.

---

### R4 — CONTROLE FORTE refeito retroativamente, e as DUAS faces de T090d (2026-10-06)

**Controle de ordem (byte a byte, sem nova execução).** A premissa de que o
código da tentativa 1 é recuperável do trace **não se sustenta**: o trace
(T112) guarda `{node: generator, iteration}`, não o código. O que existe, e é
função determinística do código da tentativa 1: (a) `final_code`, nas 3 tarefas
que passam na tentativa 1 (`bell_phi_plus_2q`, `ghz_5q`, `qft_5q`) — comparação
byte a byte do CÓDIGO; (b) nas demais, o `ErrorRecord` da tentativa 1 completo
(mensagem exata, sequência de portas gerada, contagens, descrição do
artefato). **Resultado: R3 vs R4 idênticos em 16/16** (1 rejeitada na entrada
conta como idêntica trivialmente), e o trace de planner+retriever ANTES da
primeira chamada ao gerador é idêntico em 16/16 (as divergências posteriores,
em 7 tarefas, são re-recuperações depois do erro, esperadas). Isto é mais forte
que "mesmo desfecho", mas continua sendo prova indireta para as 12 tarefas
(registro do erro, não o código); um circuito diferente com registro de erro
byte-idêntico é implausível, não impossível. **O 10/16 se sustenta como
atribuível a T090d.**

**Correção ao raciocínio do registro.** Eu havia tratado "acima de 9" como
suspeito porque o 9 de R2 incluía o vazamento. Isso confundia dois eixos: R2→R3
isola o efeito do vazamento (única mudança: T118) e vale −3 tarefas, ou seja, o
vazamento AJUDOU, e não menos do que se supunha. R4 não contradiz isso: T090d é
outra intervenção, e 9 era o teto de um laço regenerativo com vazamento, não de
qualquer laço. A heurística de teto estava errada; o controle é o que decide, e
ele passou.

**A face que o 10/16 esconde: oscilação trocada por repetição.** Por tarefa,
sobre os erros de geração (sem o planner), R3 vs R4:

| | R3 | R4 |
|---|---|---|
| alternâncias A→B→A | **11** | **1** |
| mesmo `error_type` em sequência | 11 | 15 |
| MESMA mensagem em sequência (mesmo símbolo/erro idêntico) | 5 | **11** |

T090d praticamente eliminou a oscilação e **mais que dobrou as repetições
idênticas**. Das 5 tarefas que falham nos dois braços, 4 repetem mais o mesmo
erro exato (`simon_6q_perturbed` 0→1, `grover_3q` 1→4, `grover_4q` 0→2,
`ising_field_coupling_4q_perturbed` 2→3); `qpe_4q` é misto (2→1 idênticas, mas
tipo repetido 2→3). Nenhuma dessas 5 foi resgatada pela edição. A condição de
refutação 3 (âncoragem) foi **declarada em termos de convergências semânticas
caírem abaixo de R3**, o que NÃO ocorreu (2 → 6); o critério declarado não
dispara. Mas o fenômeno que ela descrevia — o código anterior prende o modelo
numa abordagem errada — **aparece nas tarefas que não convergem**. As duas
faces têm de ser reportadas juntas: T090d converge mais onde o erro é
corrigível por edição e **prende** onde exigiria abandonar a abordagem.
Reforça o que F32 apontava: o que falta nesses casos é re-planejar, e a edição
tira essa opção do gerador.

---

### PREDIÇÃO REGISTRADA — linha de base local completa (qwen2.5-coder:7b, 120 tarefas, `seeds: [1]`), escrita antes de rodar (2026-10-06)

Substitui como número do braço local a execução de 2026-09-26 (`9e19fa12…`:
sucesso 1/120, `compila@1` 20/120, veredito semântico 34/120, MAX_ITER 119/120),
feita ANTES de T115, T116, T117, T118 e T090d. Uma linha de base só, com o
código final do laço.

**Direção prevista: sucesso continua baixo, no máximo uma melhora modesta.**
Faixa: **1 a 6 de 120 (≤ 5%)**. Razão: o gargalo do 7B é compilar (S3: 2/16
`compila@1`, 1/16 de sucesso no subconjunto), e as melhorias recentes atuam
depois da tentativa 1 sobre falhas SEMÂNTICAS, que o 7B quase não alcança. O
ganho de R4 foi medido com o 30B, que compila (12/16 `compila@1`); não se
transfere por si só.

- **veredito semântico alcançado**: ≥ 28% (não cai; T115 só ajuda).
- **MAX_ITER esgotado**: ≥ 90%.
- **`compila@1` NÃO é controle de ordem aqui**: T116 reescreveu 52 enunciados,
  então a tentativa 1 pode mudar por causa da suíte. Registrado para não ler
  uma mudança nele como contaminação nem como efeito do laço.
- **Refutação**: sucesso > 10/120 (8%) contradiz a leitura "o gargalo do 7B é
  compilar" e passaria a pedir análise por tarefa antes de qualquer manchete.

---

### RESULTADO — linha de base local completa (qwen2.5-coder:7b, `1bf505bf84beb040`, 2026-10-06)

Commit `d1eab80` (predição) + código de T090d; 120 runs, `seeds: [1]`, 0 erros
de infraestrutura, 0 de harness. **Tempo de parede 72 min** (01:21–02:33 UTC),
dentro do teto de SC-007 (3 h). Custo US$ 0.

| métrica | 2026-09-26 (`9e19fa12`) | **agora** | IC 95% Wilson (agora) |
|---|---|---|---|
| sucesso | 1/120 (0,8%) | **7/120 (5,8%)** | [2,9%, 11,6%] |
| `compila@1` | 20/120 (16,7%) | **20/120 (16,7%)** | [11,1%, 24,3%] |
| `verificado@1` | 0/120 | 0/120 | — |
| terminou em `failed_*` (esgotou) | 119/120 | **112/120 (93%)** | [87%, 97%] |
| terminou com veredito semântico (sucesso + `failed_semantic`) | 34/120 | **58/120 (48%)** | [40%, 57%] |

Status: 61 `failed_static`, 51 `failed_semantic`, 7 `success`, 1 `aborted`
(`ghz_linear5_mixed_perturbed`, 5 iterações terminando em `ResourceExcess`).
Por tier: t1 5,6%, t2 8,3%, t3 0,0%, t4 8,3%. Sucessos: `ghz_3q`, `ghz_5q`,
`vqe_h2_r055`, `vqe_h2_r055_perturbed`, `vqe_h2_r130_perturbed`,
`ghz_linear5_endpoints`, `ghz_linear5_scattered_even`. Iterações até sucesso:
3,29 em média; **nenhum sucesso na tentativa 1** (`verificado@1` 0).

**Contra o registro**: a predição era 1–6 de 120; **7 ficou um acima da faixa**,
e abaixo da linha de refutação (> 10). A leitura "o gargalo do 7B é compilar"
se mantém: `compila@1` é **idêntico** ao de 2026-09-26 (20/120), apesar de
T116 ter reescrito 52 enunciados — a tentativa 1 não se moveu em contagem. O
ganho (1 → 7) vem inteiro do laço, depois da tentativa 1, e o IC [2,9%, 11,6%]
não exclui um efeito pequeno; é uma melhoria de sucesso de poucas tarefas, não
uma mudança de regime.

**Ressalvas que o relatório tem de carregar**: (1) o 48% de "veredito
semântico" usa a definição acima (estado final); a de 2026-09-26 (28,3%) não
está reconstruída aqui, então a comparação 34 → 58 é indicativa, não
verificada; (2) não é comparável por tarefa com a execução anterior (T115, T117,
T118, T090d e a suíte T116 mudaram juntos) e esta rodada não separa o efeito de
cada um — só T090d tem medição isolada, e no 30B (R3 → R4); (3) uma semente,
um modelo; (4) este é o número do braço local de agora em diante — a execução
de 2026-09-26 passa a ser histórica.

---

### VERIFICAÇÕES SOBRE A LINHA DE BASE LOCAL (`1bf505bf84beb040`) — quatro, as duas primeiras bloqueantes (2026-10-06)

O resultado acima NÃO foi alterado; o que segue o qualifica.

**1. `ghz_linear5_mixed_perturbed` NÃO é uma tarefa quebrada — e a premissa
da checagem estava errada.** O run NÃO terminou em cinco `ResourceExcess`:
o histórico é `UnknownSymbol, MissingImport, UnknownSymbol,
WrongGateDecomposition, ResourceExcess`, ou seja, **um** `ResourceExcess`, na
5ª e última tentativa (e o único de todo o baseline de 120 runs). Isso é o que
`aborted` significa aqui: a última tentativa falhou no estágio de recursos.
O orçamento declarado é `max_depth_ratio = 2.0` sobre a profundidade do
circuito de referência transpilado (`cx_ratio` é reportado, não decide), com
`optimization_level=2`, `seed_transpiler=42`, `linear_5`:

| | profundidade | portas | CX |
|---|---|---|---|
| referência transpilada | 3 | 3 | 2 |
| teto (2,0×) | 6 | — | — |
| **circuito do 7B na tentativa 5** | **15** | — | 5 (razões 5,00 / 2,50) |

A referência cumpre o próprio orçamento por construção (razão 1,00). O que
mais importa é que implementações corretas NATURAIS também cumprem: `H(0);
CX(0,3); CX(3,4)`, `H(4); CX(4,3); CX(3,0)` e a estrela `H(0); CX(0,3);
CX(0,4)` dão profundidade 3, 2 CX e **razão 1,00 nos três**. O circuito do 7B
estava funcionalmente correto (`state_equiv` verdadeiro) mas carregava
`SwapGate`s, `RZ(π)`, `reverse_bits()` e `initialize()` — profundidade 15. A
tarefa é satisfazível e o fracasso é do gerador. **Não vai para as exclusões
por vacuidade; fica no denominador.**

**Defeito DIFERENTE nas outras `*_perturbed` de `linear_5` (o oposto do
critério pedido)**: o orçamento é relativo à referência TRANSPILADA, e em duas
perturbadas essa referência sai muito mais funda que a da gêmea não
perturbada — `ghz_linear5_full_perturbed` 25 (gêmea: 5) e
`ising_linear5_mixed_perturbed` 27 (gêmea: 7). O teto 2× vira 50 e 54: um
orçamento FROUXO, não estreito. Nenhuma referência excede seu orçamento,
então nenhuma cai no critério de exclusão enunciado; mas a checagem de
recursos nessas duas tarefas quase não discrimina. Registrado como defeito de
calibração, **sem exclusão aplicada**: decidir é do orientador. (No baseline
atual nenhuma das duas chegou ao estágio de recursos: `failed_semantic` e
`failed_static`.) Nas demais tarefas de `t4_hardware` a profundidade
transpilada da referência é igual ou próxima da bruta (diferença ≤ 1).

**2. `compila@1` 20/120 nos dois runs: NÃO é exatamente o mesmo conjunto.**
Sob a definição do código (`analysis/metrics.py::_first_attempt_reached`:
nenhum erro de estágio `static` na iteração 1), seed 1 nos dois:
**18 tarefas em comum**; só no run antigo: `ising_field_coupling_5q_perturbed`,
`ising_linear5_local_perturbed`; só no novo:
`field_coupling_linear5_scattered_perturbed`, `ising_linear5_mixed_perturbed`.
Troca de 2 por 2, ou seja, havia churn que se cancelava. **Mas é localizado**:
as 4 são `_perturbed` e as 4 têm o enunciado alterado desde o run antigo (53
arquivos de tarefa mudaram entre `df596b7` e o HEAD, todos `_perturbed`). Nas
**67 tarefas sem enunciado alterado: 13/120 em ambos, 0 trocas**; nas 53
alteradas: 7 → 7, 4 trocas. A atribuição ao enunciado é por construção, não
por intervenção isolada. A afirmação "o gargalo continua sendo compilar" se
sustenta **nesse sentido restrito** (conjunto idêntico onde o prompt é
idêntico), não como "as mesmas 20 tarefas".

**Os 7 sucessos**, compilou na tentativa 1 ou só após reparo estático:

| tarefa | iterações | compilou na 1ª | erros |
|---|---|---|---|
| `ghz_3q` | 3 | **não** | UnknownSymbol → WrongGate |
| `ghz_5q` | 4 | **não** | UnknownSymbol → WrongGate ×2 |
| `vqe_h2_r055` | 4 | **não** | UnknownSymbol → Conceptual → UnknownSymbol |
| `vqe_h2_r055_perturbed` | 2 | **não** | SyntaxError |
| `vqe_h2_r130_perturbed` | 2 | **não** | SyntaxError |
| `ghz_linear5_endpoints` | 4 | **sim** | NonUnitary → WrongGate ×2 |
| `ghz_linear5_scattered_even` | 4 | **não** | UnknownSymbol → WrongGate ×2 |

**6 de 7 só compilaram depois de reparo estático**; só 1 passou pela tentativa
1 sem erro estático. Isto sustenta a leitura de que o caminho do 7B até o
sucesso passa por consertar a compilação primeiro.

**3. Durações — três medições distintas, não uma "suíte completa".** Nenhum
número abaixo deve ser citado sem estes rótulos.

| | run A `99960870239e97e7` | run B `9e19fa1225e65c9d` | **run C `1bf505bf84beb040`** |
|---|---|---|---|
| data | 2026-09-22 | 2026-09-26 | 2026-10-06 |
| execuções | 360 (120 × 3 seeds) | 360 (120 × 3 seeds) | **120 (1 seed)** |
| tempo de parede | **205,8 min (3 h 26 min)** | 260 min 22 s | **72 min** |
| s por run (parede) | 34 | 43 | 36 |
| reset do servidor | uma vez (`reset_before_run`) | por run | por run |
| Ollama (host) | 0.34.1 | 0.34.4 | **0.35.1** |
| `containerized` | não gravado | `no` | `no` |
| pontos do corpus | 1019 | 875 | 875 |

Ambiente de B e C, gravado nos registros: Python no venv do sandbox
(`/home/agent/.venvs/qcagent`), host `claude-Quantum-RAG`, `fork`, `gpu_offload
100%`, Ollama no host alcançado por HTTP. O run A não gravava o ambiente; que
também rodou no venv do sandbox é a conclusão de F21, verificada depois por
comando, não por registro. O hardware de referência declarado em `plan.md` é
RTX 3070 8 GB, mas **não está nos registros** (`gpu_stack: unrecorded`,
`gpu_processor` ausente): "mesmo hardware" é declarado, não verificado.

**Qual citar**: para "a suíte como configurada hoje" (`config.yaml`,
`seeds: [1]`, reset por run), **72 min (run C)** — é a única medição dessa
configuração, e confirma a estimativa registrada de ~1 h 30 como teto
(a estimativa extrapolava de B). **3 h 26 min é a duração de 360 execuções
com 3 seeds e reset único**, protocolo que não é mais o corrente; é o número
ao qual SC-007 foi emendado (3 h → 4 h) e deve ser citado só como histórico
dessa emenda. **260 min é 3 seeds sob o protocolo atual.** Comparar 72 com
205,8 diretamente seria comparar 120 com 360 runs. (Eu mesmo disse, ao
lançar o run C, "165–206 min": extrapolação errada de execuções de 3 seeds.)

**Mudança de ambiente que o resultado da linha de base NÃO sinalizava: o
Ollama do host foi de 0.34.4 (run B) para 0.35.1 (run C).** O servidor local
não é fixado por versão (só o do pod é). Atenua, sem eliminar, o fato de a
tentativa 1 não ter mudado em nenhuma das 67 tarefas de prompt inalterado
(item 2); mas "mesmo sistema" não vale entre B e C, e 1 → 7 sucessos mistura
mudança de laço, de suíte e de servidor. Para o orientador: fixar a versão do
servidor local ou fazer o runner recusar divergência.

**4. 34 → 58: a definição JÁ era a mesma — o delta se confirma.** Os registros
do run B estão em disco. Aplicando a definição corrente (estado final
`success` ou `failed_semantic`) ao run B, seed 1: **34/120, exatamente o
número registrado em 2026-09-26 (28,3%)**; no run C: **58/120 (48,3%)**. A
ressalva "definição não reconstruída" do resultado acima cai. Duas definições
vizinhas, para não serem confundidas: "registro final tem `semantic`" dá
**34 → 59** (inclui o `aborted`, cujo semântico passou e que falhou em
recursos); e "chegou ao semântico em QUALQUER tentativa" dá **73 → 88**
(pergunta diferente). O delta citável é 34 → 58, com a ressalva de ambiente
do item 3.

---

### PREDIÇÃO REGISTRADA — run D: confound de versão do servidor (Ollama 0.34.4 vs 0.35.1), escrita antes de rodar (2026-10-06)

Run D = run C (`1bf505bf84beb040`) com TUDO igual — mesmo código do laço
(`d1eab80`), mesmos enunciados, mesma semente, `reset_per_run`, mesmo modelo —
exceto o servidor: Ollama **0.34.4** no host em vez de 0.35.1.

**Predição: 5 a 9 de 120.** Uma troca de versão menor de um servidor de
inferência, com pesos, temperatura e semente fixos, deveria mover pouco o
número. **Se 0.34.4 der 3 ou menos, ou 12 ou mais, a troca de servidor é um
confound material e o delta 1 → 7 não pode ser atribuído às mudanças do laço.**
Entre 4 e 11 sem estar em 5–9: leitura "mexeu, mas não decide", reportada como
tal.

---

### Run D NÃO foi executado: o Ollama está no host Windows, inalcançável pelo agente (2026-10-06)

Instalar 0.34.4 exige trocar o Ollama NATIVO do host; o agente só o alcança por
HTTP (`host.docker.internal:11434`) e não pode instalar nem desinstalar nada
lá. Instalar 0.34.4 no sandbox (sem GPU: `nvidia-smi` ausente) mudaria o
hardware, e rodar no pod mudaria GPU e servidor — nenhuma das duas é "tudo
igual ao run C". A predição acima fica registrada e **pendente**; o que falta
é o operador instalar 0.34.4 no host e rodar
`uv run python -m bench.runner --config config.yaml --allow-ollama-version-mismatch`
(a flag é necessária porque o novo gate, abaixo, recusa 0.34.4), com
`QCAGENT_GPU_MODEL` declarado, e restaurar 0.35.1 depois.

---

### Item 2 — controle de versão do servidor, aplicado (2026-10-06)

**O que já existia e o que faltava.** A versão do Ollama JÁ era gravada em todo
registro (`lib_versions["ollama"]`) e `analysis/compare.py` já RECUSAVA comparar
dois runs de versões diferentes. O que NÃO existia era recusar o RUN: o run C
rodou em 0.35.1 sem aviso, e a divergência só apareceu na leitura posterior.

- **Pin**: `bench/environment.yaml` — `ollama_version: "0.35.1"` e
  `gpu_model` (declarado em `plan.md`). É o documento canônico legível por
  máquina; D15 / apêndice de reprodutibilidade passam a apontar para ele.
- **Gate no início de `run_suite`** (`bench/runner.py::check_environment`):
  versão diferente do pin → **ABORTA**, com mensagem que nomeia as duas
  versões; servidor inalcançável ("unknown") conta como divergência. O aborto
  grava `ENVIRONMENT_MISMATCH.txt` no diretório do run (a recusa é um
  resultado, como no canário). Provedores de API: "não se aplica".
- **Override explícito**: `--allow-ollama-version-mismatch`. Entra na config
  (muda o `run_id`) e carimba CADA registro com
  `ollama_version_gate: "OVERRIDDEN: expected X, server is Y (...)"`; um run
  limpo grava `matched`. `ollama_expected` também gravado.
- **Braço RunPod**: `config.runpod.yaml` fixa o PRÓPRIO pin
  (`expected_ollama_version: "0.34.4"`, a versão que o pod instala), pois o
  pin do host não se aplica a ele.
- **GPU: continua DECLARADA, não verificada, e agora está rotulada assim.** A
  API HTTP do Ollama não expõe nome de dispositivo (verificado em
  `/api/version`, `/api/ps` e `/api/show`; `/api/system` e `/api/gpu` dão
  404) e `nvidia-smi` está no host. Não há como verificar daqui. O runner grava
  `gpu_model` (da declaração do operador, `QCAGENT_GPU_MODEL`, ou `unrecorded`)
  e `gpu_model_status: "declared by the operator, not verified…"`. Só uma
  declaração que CONTRADIZ o pin aborta; ausência é gravada como ausência.
  `analysis/compare.py` passou a tratar `gpu_model` como campo declarado (avisa
  se não declarado, recusa se declarado e diferente). **Para o orientador**: a
  única verificação real do modelo da GPU seria um endpoint no host, ou
  `nvidia-smi` exposto ao agente.
- Testes: `tests/unit/test_environment_gate.py` (8) — pass, mismatch com as
  duas versões na mensagem, `unknown`, override carimbado, pin próprio do pod,
  GPU declarada/ausente/contraditória, API sem servidor. Suíte unitária: 504
  passam.

---

### Item 3 — as duas tarefas irmãs: o perturbado É caro, a referência não é o defeito (2026-10-06)

Método do item 1: 4 implementações corretas NATURAIS por tarefa (todas
verificadas equivalentes à referência), passadas por `check_resources` com os
mesmos parâmetros (`linear_5`, opt 2, `seed_transpiler=42`). A referência de
ambas usa o bloco `QFT` da biblioteca como instrução opaca.

| `ghz_linear5_full_perturbed` (ref. transpilada: **25**) | profundidade | razão |
|---|---|---|
| GHZ em cadeia + bloco `QFT` (= referência) | 25 | 1,00 |
| GHZ em cadeia + `QFT(5).decompose()` | 25 | 1,00 |
| GHZ em cadeia + QFT escrita à mão (H, CP, SWAPs) | 26 | 1,04 |
| GHZ centrado (árvore) + bloco `QFT` | 20 | 0,80 |

| `ising_linear5_mixed_perturbed` (ref. transpilada: **27**) | profundidade | razão |
|---|---|---|
| termos CX-RZ-CX + bloco `QFT` (= referência) | 27 | 1,00 |
| termos CX-RZ-CX + `QFT(5).decompose()` | 27 | 1,00 |
| termos CX-RZ-CX + QFT à mão | 27 | 1,00 |
| `PauliEvolutionGate` + bloco `QFT` | 23 | 0,85 |

**As implementações naturais caem PERTO da referência (20–27 contra 25 e 27).**
Pela regra enunciada, **nada muda**: a perturbação (QFT sobre 5 qubits numa
linha) custa de fato ~25 de profundidade, e a referência é uma implementação
natural. Nenhuma tarefa excluída, nenhuma referência trocada, suíte não
versionada, e os números históricos dessas duas tarefas continuam valendo sob
o mesmo orçamento.

**Correção ao que escrevi na verificação anterior**: chamei esse orçamento de
"FROUXO, a checagem quase não discrimina". Isso comparava a profundidade da
perturbada com a da gêmea não perturbada, que é a comparação errada: o
referencial é uma solução natural DA PRÓPRIA tarefa, e contra ela o teto 2× é
tão estrito aqui quanto nas outras. Retratado; o defeito de calibração não
existe.

**Observação lateral, não corrigida**: `check_resources` transpila sem
`basis_gates`, então `cx_count` conta só portas `cx` literais — o `cp` da QFT
fica fora. Nas tarefas com QFT, `cx_ratio` mede só a parte GHZ/Ising. Não
decide aprovação (só a profundidade decide), mas o `cx_ratio` médio reportado
por `analysis.metrics` mistura as duas coisas.

---

### Item 4 — taxa de regressão, métrica derivada nova (2026-10-06)

**Definição** (`analysis/metrics.py`): entre as runs que chegaram a uma
checagem semântica em ALGUMA tentativa, a fração que terminou em
`failed_static` — o laço chegou a um circuito que compila e executa e o
perdeu. Mede dano do laço independentemente do número de sucessos. "Chegou à
checagem semântica" lê o TRACE (evento `semantic_check`, T112), e não
`error_history`: um `ParameterBindingError` levantado durante a checagem
semântica é arquivado com `stage="static"`, e um PASS semântico não deixa
erro algum. Reportada por run em `analysis.metrics` e `make report`.

**Confirmação dos seus números — um bate, o outro não:**

| | seu número | contagem por `error_history` (a que eu usei) | **por trace (definição final)** |
|---|---|---|---|
| run B (seed 1) | 39/73 | 39/73 ✓ | **40/74 = 54,1%** |
| run C | 30/88 | 29/88 | **29/88 = 33,0%** |

Run B: 39/73 reproduz sob a contagem por `error_history`, mas essa contagem
PERDE `vqe_h2_r055_perturbed` (tentativa 1: `ParameterBindingError` arquivado
como estático, embora o semântico tenha rodado; terminou `failed_static`), e o
trace corrige para **40/74**. Run C: **29/88, não 30/88** — nem pelo trace nem
pelo `error_history` consegui reproduzir 30; não vi o que o 30 contou
(o `aborted` terminou em recursos, não em estático). Taxas: **54,1% → 33,0%**,
ou seja, **a regressão caiu em ~21 pontos entre B e C**, na direção que T090d
pretendia, e os dois runs têm o mesmo denominador de tarefas.

---

### Reconciliação das figuras 1,8% / 84% / 331-de-335 (2026-10-06) — as três se re-derivam; uma está mal enunciada

**Origem**: o baseline T102, run **`ce9614fa3a6f60a6`**, 2026-09-19, sha `3ef5c21`,
Ollama 0.34.1, corpus 1019 pontos, `qwen2.5-coder:7b`, **120 tarefas × 3 seeds =
360 execuções**. Registros em disco; recontados hoje, sem reconstruir nada:

| figura | número exato | denominador | verificado |
|---|---|---|---|
| **1,8% de sucesso** | **6/341 = 1,76%** | 341 = 360 − 19 `harness_error` ("attempted") | ✓ |
| **84%** | **287/341 = 84,16%** terminam em `failed_static` | os mesmos 341 | ✓ (mas ver abaixo: o ENUNCIADO é impreciso) |
| **331 de 335** | **335 = 341 − 6 sucessos** (287 + 44 `failed_semantic` + 4 `rejected_input`); **331** esgotaram 5 iterações | falhas dentre os 341; as outras 4 são `rejected_input` (0 iterações, nunca geraram código) | ✓ |

Por que pareciam incompatíveis: **1,8% NÃO é 1/120 nem 6/360** (esse seria 1,67%)
— é 6/341, depois de excluir 19 runs em que o nosso próprio harness quebrou. E
**335 NÃO é "falhas em 360"**: é falhas em 341. Os três números são do mesmo
run e do mesmo denominador; o que faltava era dizê-lo. Além disso, **331/335
subestima o fato**: dos 331 que chegaram a gerar código, **331 (todos)**
esgotaram as cinco iterações; o "335" só entra porque inclui 4 recusas na
entrada.

**O que está ERRADO é o enunciado do 84%** ("param antes de chegar à
verificação funcional"). 84% é a fração que TERMINA em falha estática (a última
tentativa falhou na estática), não a que nunca chegou à verificação funcional.
O run não tem `trace` (T112 é posterior), então a medição exata não existe;
pelo `error_history` como proxy, **63 das 287 já tinham um erro de estágio
semântico/recursos em alguma tentativa** — chegaram à verificação funcional e a
perderam (é a "regressão" da métrica nova). O proxy subestima quem chegou, então
o que se pode afirmar é: **no máximo 224/341 = 65,7% nunca chegaram à
verificação funcional**; 84% é o teto de uma leitura que só vale para o ESTADO
FINAL. Enunciado correto: **"84% (287/341) terminam em falha estática"**.

**Validade do run, que continua limitando o uso das três**: pré-F28 (contaminação
entre tarefas), corpus 2.x (F24), 19 `harness_error`, três seeds que não são
sorteios independentes (F29), e substituído como número do braço local pelo
run C (`1bf505bf…`: 7/120). **Recomendação**: as três podem ser citadas
como descrição do baseline de 19/09, **com run e denominador inline**; nenhuma
deve aparecer como manchete do estado atual. Aplicado em
`roteiro-orientador-v2.md`, `relatorio-esqueleto.md` e
`relatorio-cap5-resultados.md`. (O "84% → 51%" do cap. 5 compara
287/341 com 61/120 = 50,8%: as duas são fração de `failed_static` final.)

---

### Perfis de backend do gerador (2026-10-07) — seleção sobre UM caminho de código

`generator_profiles.yaml` descreve cada gerador; `qcagent/llm/profiles.py` é o
único lugar que constrói o cliente (`build_client`) e classifica a
alcançabilidade (`probe`). UI, runner e ferramentas de mão usam os dois; não há
segundo caminho de geração nem de verificação.

- **Esquema**: `name`, `label`, `client_type` (`ollama` | `openai_compatible`),
  `base_url` (+ `base_url_env` opcional), `model`, `expected_server_version`
  (anulável), `credential_env` (NOME da variável, nunca o valor — o carregador
  rejeita qualquer coisa que não tenha forma de nome de variável),
  `determinism` (`reset_strategy`, `temperature`, `num_ctx`), `pricing`
  opcional, `setup_hint`. Perfil `ollama` é obrigado a fixar temperatura e
  `num_ctx` (F15, D10b). URL com usuário/senha/query é rejeitada.
- **`client_type` é a decisão estrutural**: `openai_compatible` é
  `OpenAICompatibleClient`, um `BaseLLMClient` como os demais (mesmo cache,
  retry, `InfrastructureError`), reusando o tratamento de requisição do
  `OpenRouterClient` sem o que é específico dele (pin de provedor, bloco de
  raciocínio, tabela de preços). Um endpoint novo nesse protocolo é só uma
  entrada no YAML; coberto por teste.
- **Gate de versão por perfil**: `local-7b` fixa 0.35.1, `runpod-30b` fixa
  0.34.4. Uma execução RunPod correta NÃO precisa mais de
  `--allow-ollama-version-mismatch` nem recebe o carimbo `OVERRIDDEN`. A flag
  continua existindo para exceções reais. `ollama_version` saiu de
  `bench/environment.yaml` (fica o `gpu_model`, declarado).
- **Alcançabilidade, três estados, sempre ao vivo**: configurado e alcançável /
  configurado e inalcançável / não configurado. Reavaliada ao carregar a
  página, ao selecionar, em "Re-check" e pelo servidor **antes de cada
  geração**; nada é cacheado no boot (a ordem natural é app, pod, túnel). Cada
  estado traz `checked_at`. Versão errada com servidor no ar = "alcançável, mas
  recusado" (a UI não oferece override).
- **Sem fallback silencioso**: perfil indisponível → o pedido é RECUSADO
  (evento `refused`) nomeando o perfil e o motivo, e nenhum outro perfil é nem
  consultado (teste: apenas o perfil pedido é sondado). `profile` é parâmetro
  obrigatório; ausente ou desconhecido também recusa, sem default.
- **Registro**: `profile`, `profile_client_type`, `model_resolved` (+
  `model_digest` quando o servidor informa), `server_version_reported` (o que o
  servidor DISSE, não o esperado), `determinism_*` e `ollama_version_gate`.
  `analysis/compare.py` recusa comparar perfis diferentes; dois runs históricos
  sem perfil continuam comparáveis entre si, mas "sem perfil" contra "com
  perfil" é recusado. O relatório de garantia e o painel da UI nomeiam o gerador
  ("Generated by: profile …").
- **Segredos**: o navegador só nomeia um perfil. `/api/profiles` devolve nome,
  rótulo, modelo, estado, motivo, versões e horário — nunca URL, credencial ou
  valor de variável; motivos passam por `redact`. Nenhum registro de teste
  contém URL ou chave (verificado também numa execução ao vivo de 1 tarefa).
  `RUNPOD_API_KEY` é usada só por `scripts/runpod_arm.py`; o app não a lê.
- **Fora de escopo, dito na própria UI**: o app não inicia, para nem
  provisiona pods e não gerencia cobrança; exige pod e túnel já de pé.
- **Limites honestos**: (1) não existe perfil `openai_compatible` ativo no
  arquivo (está comentado) — o estado "não configurado" é exercido por teste e
  aparece assim que um perfil nomeia uma variável de credencial ausente; (2) a
  recusa de versão errada não tem override pela UI, só pela CLI; (3)
  `bench/run_single.py` ainda constrói o cliente a partir de `settings`
  (ferramenta de mão, fora desta mudança); (4) o gate de GPU continua sendo
  declaração do operador.

---

### PREDIÇÃO REGISTRADA — controle de escala: qwen2.5-coder:1.5b, 120 tarefas, `seeds: [1]`, escrita antes de adicionar o perfil e de rodar (2026-10-22)

Mesma configuração da execução C (`1bf505bf…`, 7B: 7/120): mesmo código do laço,
mesmos enunciados, uma semente, `reset_per_run`, Ollama no host. Só o modelo muda.

**Previsto: 0 a 3 sucessos de 120, e `compila@1` em 10/120 ou menos.** Razão: o
gargalo do 7B é compilar, e um modelo 4,7x menor deve compilar bem menos.

**Refutação: 5 ou mais sucessos, ou `compila@1` acima de 15/120.** Isso também
enfraqueceria a conclusão do capítulo 5 de que o gargalo é o gerador, pois
indicaria que a escala entre 1,5B e 7B pouco importa para esta tarefa.

Faixas intermediárias (4 sucessos; `compila@1` de 11 a 15) não confirmam nem
refutam; serão relatadas como tais.

---

### PREDIÇÃO REGISTRADA — run E (7B no Ollama 0.40.8) e definições das execuções C, E, F; run D aposentado (2026-10-22)

**Definições** (tudo o mais idêntico nas três: mesmo código do laço, mesmos
enunciados, uma semente, `reset_per_run`, Ollama no host):

- **C** = qwen2.5-coder:7b, 120 tarefas, Ollama 0.35.1 — `1bf505bf84beb040`, 7/120. Já feita.
- **E** = qwen2.5-coder:7b, 120 tarefas, Ollama 0.40.8 [escrito 0.40.7 no momento do registro; corrigido, ver "Deriva do servidor do host"] — o mesmo arquivo de modelo
  (não foi baixado de novo desde C). **C vs E isola a VERSÃO DO SERVIDOR.**
- **F** = qwen2.5-coder:1.5b, 120 tarefas, Ollama 0.40.8 [idem]. **E vs F isola a ESCALA
  DO MODELO.** A predição de F é a registrada em `f8d3100` (0 a 3 sucessos,
  `compila@1` ≤ 10/120), antes escrita em termos de "C"; a comparação válida é
  com E. Duas comparações, relatadas SEPARADAS.

**Predição de E: 3 a 11 de 120.** Pesos, temperatura fixada e semente fixada
inalterados; cinco versões menores do servidor devem movê-lo pouco. **Fora de
3–11, a versão do servidor importa materialmente e a seção 5.7 do capítulo 5
precisa ser reescrita.** E também funciona como teste de fumaça do servidor
novo: 7/120 é um valor conhecido, e um resultado muito distante indica algo
quebrado, não algo interessante.

**Re-fixação do gate, decisão deliberada e registrada:** `expected_server_version`
de `local-7b` e `local-1.5b` passa de 0.35.1 para 0.40.7. O host derivou de 0.35.1
para 0.40.7 e o gate recusou ANTES de produzir um número — é a sexta instância
do padrão "estado ambiente herdado" e a primeira capturada de antemão. Nenhuma
execução usa `--allow-ollama-version-mismatch`.

**Run D aposentado.** C vs E o substitui: testa a sensibilidade à versão numa
distância maior (0.35.1 → 0.40.7, contra 0.34.4 → 0.35.1) e dispensa baixar a
versão do Ollama.

**Correção:** a instrução anterior de verificar o template primeiro (como causa
de uma diferença entre C e E) estava errada, e fica registrada como tal. O
template é propriedade do pull, não do servidor, e o 7B não foi baixado de novo
desde C; uma mudança entre C e E viria da renderização ou do caminho de
inferência do servidor, não de outro template.

**Captura do prompt:** os registros de C não têm o prompt; a partir de E, a
primeira chamada ao gerador de cada execução é gravada em
`results/<run_id>/first_prompt.json` (`system` + `prompt` como o cliente os
recebe; só gravação, não altera o que o modelo vê). Não ajuda C vs E
retroativamente: o diff de prompts entre E e F é o único possível agora, e as
duas execuções enviam o mesmo texto para a mesma tarefa, então só `input_tokens`
(contagem do servidor) pode revelar uma diferença de renderização entre servidores.

---

### Segunda re-fixação do gate: 0.40.7 → 0.40.8; a execução E foi recusada antes de rodar (2026-10-22)

Ao lançar E, o gate recusou: o servidor do host passou a reportar **0.40.8**
(atualização automática do host, confirmada pelo dono; a leitura anterior, 0.40.7,
foi feita ~37 min antes, às ~01:10 UTC). Nenhuma tarefa rodou e nenhum registro foi escrito. É a segunda
deriva do host no mesmo dia (0.35.1 → 0.40.7 → 0.40.8) e a segunda vez que o
gate a captura de antemão.

**Decisão do dono: re-fixar em 0.40.8.** As definições passam a ser: **E** =
7B no Ollama **0.40.8**; **F** = 1.5B no **0.40.8**; C continua em 0.35.1. Logo
**C vs E cobre 0.35.1 → 0.40.8** (e não 0.40.7); E vs F continua isolando a
escala. A predição de E (3 a 11 de 120) e a de F não mudam: ainda não foram
medidas, só o rótulo da versão mudou. Onde as notas acima dizem "0.40.7" para
E/F, vale 0.40.8.

---

### Run E (`82a2169098ea3783`) foi um REPLAY do cache de respostas de C — NÃO é medição (2026-10-22)

E terminou em 9 minutos de execução (C: 72 min) com 7/120, `compila@1` 20/120,
veredito semântico 57/120 e regressão 30/88, contra 7 / 20 / 58 / 29/88 de C.
Esses números são quase idênticos **porque o gerador não foi consultado**:
`.cache/llm` (F18) estava quente com as 1036 respostas de C (06/10), chaveadas
por `modelo|semente|system|prompt`, e os prompts de E são os mesmos. Evidência:
117 de 120 registros com `latency_s` < 5 s (máx. 28 s; C somou 66 min), e só 13
arquivos novos no cache em 22/10. Os 13 novos são as únicas chamadas que o
servidor 0.40.8 realmente respondeu, e o que as diferencia é uma pergunta
aberta, não um resultado.

**Falha minha de procedimento, não do gate:** F18 já dizia que medir exige
limpar `.cache/llm`; não limpei antes de lançar E. O gate de versão checou o
servidor e passou, mas ele não vê o cache. **Os números de E acima NÃO entram
em C vs E e a predição de E (3–11) NÃO foi testada** por eles; o diretório foi
preservado como evidência do replay. E será refeita com o cache movido para
fora (preservado, não apagado), depois de F.

F (1.5B) não é afetada: a chave inclui o `model_id`, então nenhuma chamada do
1.5B acerta o cache de C.

**Incidente menor:** uma primeira tentativa de F, lançada por engano 29 s antes
de E (o script só testava que E tinha terminado, não que tinha dado certo),
morreu na checagem de GPU sem gerar nada; não escreveu registros.

---

### RESULTADO — run F (qwen2.5-coder:1.5b, Ollama 0.40.8, `a6a6a63fb3611cb6`, 2026-10-22) — PREDIÇÃO CONFIRMADA, no limite (2026-10-22)

Digest `d7372fd828518a4d…`, perfil `local-1.5b`, gate `matched` (0.40.8),
`reset_per_run`, 1 semente, 120 tarefas, código do laço idêntico ao de C. Sem
`--allow-ollama-version-mismatch`. Execução fria para o 1.5B (a chave do cache
inclui o `model_id`). Tempo de parede 126,5 min (02:10:08 → 04:16:39 UTC, inclui
~6 min de verificação prévia); soma de `latency_s` 112 min.

| métrica | F (1.5B, 0.40.8) | C (7B, 0.35.1) |
|---|---|---|
| sucesso | **1/120** | 7/120 |
| `compila@1` | **10/120** | 20/120 |
| `failed_static` / `failed_semantic` / `aborted` | 107 / 11 / 0 | 61 / 51 / 1 |
| `rejected_input` | 1 (`w_state_5q_perturbed`, 0 iterações) | 0 |
| veredito semântico alcançado (success + failed_semantic) | 12/120 | 58/120 |
| alcançou checagem semântica em alguma tentativa (trace) | 16/120 | 88/120 |
| taxa de regressão | 4/16 (25,0%) | 29/88 (33,0%) |
| sucessos com `compila@1` | 0 | 1 |
| sucessos só após reparo estático | 1 (`qft_3q_perturbed`) | 6 |

Erros de F por tipo (todas as tentativas): SyntaxError 346, UnknownSymbol 103,
HallucinatedSymbol 62, WrongGateDecomposition 46, MissingImport 27,
DeprecatedAPI 4. Erros de harness: nenhum; o `rejected_input` é um status do
pipeline (a entrada foi rejeitada antes de gerar), não uma falha de infraestrutura.

**A predição (0 a 3 sucessos; `compila@1` ≤ 10/120) se confirmou:** 1 sucesso e
`compila@1` = 10, **exatamente no teto da faixa**, não folgado. Não houve
refutação (≥ 5 sucessos ou `compila@1` > 15). O padrão é o previsto: o 1.5B
quase não compila (SyntaxError domina) e quase não alcança a checagem semântica
(16 vs 88).

**Comparação válida é F vs E (mesma versão do servidor), não F vs C:** a coluna
C acima está em 0.35.1 e serve só de referência. E vs F fica pendente da
execução fria de E (a primeira E foi replay, ver acima).

---

### RESULTADO — run E refeita a frio (qwen2.5-coder:7b, Ollama 0.40.8, `7fd09e27763b34ee`, 2026-10-22) e as duas comparações, SEPARADAS (2026-10-22)

E refeita com `.cache/llm` movido para fora (988 arquivos novos; `latency_s`
somada 67 min contra 66 de C: geração real). Gate `matched` 0.40.8, perfil
`local-7b`, sem override, 1 semente, `reset_per_run`, mesmo código do laço.
Parede 81,7 min (04:16:54 → 05:38:37 UTC, inclui ~6 min de verificação).
Erros de harness: nenhum. Mesmo corpus (875 pontos).

| métrica | C (7B, 0.35.1) | E (7B, 0.40.8) | F (1.5B, 0.40.8) |
|---|---|---|---|
| sucesso | 7/120 | **5/120** | 1/120 |
| `compila@1` | 20/120 | **19/120** | 10/120 |
| `failed_static` / `failed_semantic` / `aborted` | 61 / 51 / 1 | 56 / 58 / 1 | 107 / 11 / 0 (+1 `rejected_input`) |
| veredito semântico (success + failed_semantic) | 58/120 | 63/120 | 12/120 |
| alcançou checagem semântica (trace) | 88/120 | 87/120 | 16/120 |
| taxa de regressão | 29/88 (33,0%) | 23/87 (26,4%) | 4/16 (25,0%) |
| sucessos com `compila@1` / só após reparo | 1 / 6 | 0 / 5 | 0 / 1 |
| parede | 72 min | 81,7 min | 126,5 min |

**Predição de E (3 a 11 de 120): confirmada, 5/120**, dentro da faixa. Pelo
critério registrado, a versão do servidor não move o AGREGADO materialmente, e a
seção 5.7 não precisa ser reescrita por causa do agregado.

**Comparação 1 — C vs E (isola a VERSÃO DO SERVIDOR, 0.35.1 → 0.40.8; mesmo
arquivo de modelo):** o agregado quase não se mexe (7→5, `compila@1` 20→19,
alcance 88→87). **O nível por tarefa muda muito:** só 84/120 tarefas têm o mesmo
status; só 18 têm código final idêntico; dos 7 sucessos de C e 5 de E, **apenas
3 são comuns** (`ghz_linear5_scattered_even`, `vqe_h2_r055`,
`vqe_h2_r130_perturbed`); o conjunto de `compila@1` coincide em 14, com 6 só em C
e 5 só em E. Leitura: a versão do servidor não desloca o agregado, mas
as tarefas individuais NÃO se reproduzem entre versões; com 1 semente e
7 vs 5 de 120, a diferença de agregado está dentro do que o ruído por tarefa
explica, e nenhuma conclusão POR TAREFA vale entre C e E.

**Comparação 2 — E vs F (isola a ESCALA DO MODELO, 7B → 1.5B, mesma versão):**
sucesso 5→1, `compila@1` 19→10, veredito semântico 63→12, alcance da checagem
semântica 87→16. O gargalo é compilar e ele piora com a escala: o 1.5B
alcança a checagem semântica em 16 de 120 tarefas, o 7B em 87. A predição de F
(0–3 sucessos, `compila@1` ≤ 10) se confirmou, no teto. Isto sustenta que a
escala entre 1,5B e 7B importa para esta tarefa (a refutação — 5+ sucessos ou
`compila@1` > 15 — não ocorreu).

**Prompt capturado:** a primeira chamada de cada execução é a do PLANEJADOR
("requirements-extraction stage"), não a do gerador. Em E e F o texto é
idêntico (mesmo `system` e `prompt`, modelos diferentes), como deveria. Não há
prompt de C para comparar. Indício indireto de renderização: das 18 tarefas
com mesmo status, iterações e código final em C e E, 12 têm `input_tokens`
idêntico e 6 diferem por poucos tokens (p.ex. `bell_phi_minus_2q_perturbed`
40161 vs 40171, `output_tokens` 895 vs 905), o que indica que TENTATIVAS
INTERMEDIÁRIAS diferem mesmo quando o código final coincide, ou que a contagem
do servidor mudou; com os registros atuais não se distingue as duas
hipóteses. Fica registrado como pergunta aberta, e a captura passa a existir
só a partir de E (e só a primeira chamada).

**Cache:** a execução replay (`82a2169098ea3783.REPLAY-of-C-not-a-measurement`)
e o cache de C (`.cache/llm.replay-source-C-2026-10-22`) foram preservados.

---

### Deriva do servidor do host: a cadeia completa e o que está fixado (2026-10-22)

Versões do Ollama do HOST nos registros, com data (UTC):

| execução | data | Ollama (host) |
|---|---|---|
| baselines T102 e execuções A/A2 (`99960870…`, `7de38e77…`) | 2026-09-17 a 09-22 | 0.34.1 |
| execução B (`9e19fa12…`) | 2026-09-26 | 0.34.4 |
| execução C (`1bf505bf…`) | 2026-10-06 | 0.35.1 |
| leitura ao criar o perfil `local-1.5b` (commit `a368d4b`, 01:10:42) | 2026-10-22 ~01:10 | **0.40.7** |
| recusa do gate ao lançar E (commit `5c18a58`, 01:48:14) | 2026-10-22 ~01:47 | **0.40.8** |
| E e F (`7fd09e27…`, `a6a6a63f…`); host ainda 0.40.8 às 18:37 | 2026-10-22 | 0.40.8 |

(O braço do pod, 30B, ficou em 0.34.4 por instalação fixada, não por deriva.)

**É uma terceira deriva real, não um erro de registro:** 0.34.4 → 0.35.1 →
0.40.7 → 0.40.8. Duas correções ao enunciado: (1) o intervalo de 0.34.4
(26/09) a 0.40.8 (22/10) é de **26 dias, ~3,7 semanas**, não 2,5; contando a
0.34.1 de 22/09 são quatro mudanças em 30 dias. (2) O último passo (0.40.7 →
0.40.8) ocorreu **dentro de ~37 minutos**, não "num dia": as duas leituras são
do mesmo dia UTC (noite de 21/10 no fuso local, UTC−3).

**Fixação commitada:** `local-7b` e `local-1.5b` fixam **0.40.8**
(`5c18a58`). 0.40.7 esteve fixado por ~10 minutos de histórico (`acce8aa`,
01:37 → 01:48) e nunca foi usado por uma execução. Os registros de E e F dizem
`server_version_reported: 0.40.8` e `ollama_version_gate: matched`: pino e
registros coincidem. (Os registros dos braços de API mostram `ollama: 0.34.4`
porque `collect_lib_versions` consulta o servidor local mesmo quando o modelo é
de API; é irrelevante para essas execuções.)

### Toda cifra medida leva a build do servidor (2026-10-22)

| execução | modelo | Ollama | sucesso | `compila@1` |
|---|---|---|---|---|
| T102 `ce9614fa…` (3 sementes, 360) | 7B | 0.34.1 | 6/360 | — |
| B `9e19fa12…` (3 sementes, 360) | 7B | 0.34.4 | 3/360 (1/120 por tarefa, semente 1) | 20/120 |
| **C** `1bf505bf…` (1 semente, 120) | 7B | **0.35.1** | **7/120** | 20/120 |
| **E** `7fd09e27…` (1 semente, 120) | 7B | **0.40.8** | **5/120** | 19/120 |
| **F** `a6a6a63f…` (1 semente, 120) | 1.5B | **0.40.8** | **1/120** | 10/120 |
| R0–R4 (16 tarefas) | 30B (pod) | 0.34.4 | 4, 9, 6, 10 de 16 | — |

Regra daqui em diante: "7/120" sem build não se escreve. C vs E mediu que o
mesmo arquivo de modelo, mesmo código do laço, mesma semente e mesmos
enunciados dão resultados **por tarefa** diferentes entre builds (ver abaixo),
então a forma sem qualificação é uma afirmação que medimos ser falsa.
Qualificados nos documentos: capítulo 5 (cabeçalhos das tabelas), roteiro do
orientador e esqueleto do relatório.

### Pergunta dos tokens, decidida pelos registros: nenhuma das 6 é "contagem do servidor" (2026-10-22)

Das 18 tarefas de C e E com mesmo status, iterações e código final, 12 têm
`input_tokens` idênticos e 6 diferem. **Nenhuma das 6 tem 1 iteração** (todas
têm 2 a 5), então a regra "1 iteração prova mudança de contagem" não se aplica;
usei os registros guardados:

| tarefa | iter. | Δ`input_tokens` | Δ`output_tokens` | erros C = E? | trace C = E? |
|---|---|---|---|---|---|
| `bell_phi_minus_2q_perturbed` | 5 | +10 | +10 | sim | não (dica do crítico difere) |
| `reversible_full_adder_5q_perturbed` | 5 | −45 | −45 | sim | sim |
| `qpe_4q` | 5 | −5 | −5 | sim | não (dica do crítico) |
| `qpe_4q_perturbed` | 5 | −24 | −40 | sim | não (dica e justificativa) |
| `vqe_h2_r055` | 4 | +8 | +12 | sim | não (requisitos do planejador) |
| `vqe_h2_r130_perturbed` | 2 | +2 | +1 | sim | não (requisitos do planejador) |

Os registros de erro são idênticos nas 6, o que pela regra apontaria para
contagem; **mas dois fatos independentes a contradizem:** (1) em três tarefas
Δentrada = Δsaída exatamente (+10/+10, −45/−45, −5/−5): os tokens a mais
gerados numa tentativa voltam como entrada na seguinte (o código anterior é
reapresentado, T090d), a assinatura de uma tentativa intermediária diferente, não
a de uma contagem diferente, que moveria entrada e saída por quantidades
independentes; (2) as 12 tarefas com entrada idêntica (todas de 5 iterações) mostram que
a contagem de prompt não mudou. E o texto guardado no trace difere em 5 das 6
(dicas e justificativas do crítico, requisitos do planejador) sem que o erro
final difira. **Decisão: as 6 sustentam "tentativas intermediárias
diferentes com o mesmo registro de erro", nenhuma sustenta "contagem
mudou".** O erro idêntico não prova código idêntico: o registro de erro é
insensível a mudanças que não alteram a mensagem.

**Achado associado, mais forte que a pergunta:** a entrada do PLANEJADOR é só o
enunciado da tarefa (+ prompt de sistema fixo); nada mudou em `nodes/`, `graph.py`,
`live.py`, `retrieval/` nem em `bench/tasks/` entre `6c379c2` e HEAD. Ainda
assim, **em 34 das 120 tarefas os requisitos que o planejador devolveu em C
(0.35.1) e em E (0.40.8) diferem** (p.ex. `vqe_h2_r055`: `output_format`
"numeric" em C, "fixed_circuit" em E). Mesma entrada, mesmos pesos, temperatura 0,
mesma semente, servidor reiniciado por execução: a saída muda com a build do
servidor. Isto é evidência direta de que a build é uma variável do experimento.

### Índice de recuperação: o que acontece sem ele, e o gate novo (2026-10-22)

**O que aconteceu e o que teria acontecido.** Qdrant parado há 7 dias: a E
inicial falhou ruidosamente (`Connection refused`, saída 1), não degradou em
silêncio, porque `require_populated_index` já consulta o Qdrant antes de rodar.
Por situação, ANTES deste commit: container parado → traceback e saída 1
(recusa, sem mensagem legível); coleção ausente → `EmptyIndexError` (recusa);
coleção vazia → `EmptyIndexError` (recusa); **coleção de TAMANHO ERRADO mas não
vazia (ingestão parcial, os 1019 de um 503) → passava**, só gravada em
`qdocs_points`, e uma comparação só era válida se alguém notasse. A UI mostra o
tamanho no painel de saúde, mas não o compara com nada e não recusa. Esse último
caso era a lacuna.

**Gate novo** (`check_retrieval_index`, mesmo formato do gate do Ollama): o pino
vive em `bench/environment.yaml` (`retrieval_index: {collection: qdocs,
expected_points: 875}`, o corpus de B, C, E e F), é sondado ao vivo antes de
cada execução e recusa por incompatibilidade, nomeando as duas contagens; Qdrant
inalcançável vira recusa em palavras. `--allow-index-mismatch` converte a recusa em
carimbo `qdocs_points_gate: OVERRIDDEN: expected 875, index has N`; passando,
grava `matched`. Escrito em `ENVIRONMENT_MISMATCH.txt` no diretório da execução,
como o gate de versão. **Não coberto:** o painel de saúde da UI (informa a
contagem, não recusa nem compara); a execução A (1019) não casa mais com o pino,
por desenho.

### Captura do prompt corrigida: agora é a primeira chamada do GERADOR (2026-10-22)

A captura anterior guardava a primeira chamada da execução, que é a do
planejador (`first_prompt.json` de E e F contém o prompt do planejador; ficam
como estão). Agora `AccountingLLM` seleciona pelo prompt de sistema do gerador e
grava `results/<run_id>/first_generator_prompt.json`. Vale a partir da próxima
execução; E e F não têm o prompt do gerador.

### Deriva de build e a precondição da destilação (2026-10-22)

**Precondição do experimento, não passo opcional:** a comparação base × ajustado
exige as duas execuções na MESMA build do servidor. Não se deve contar com a
execução F (1/120 no Ollama 0.40.8) como linha de base: o host já derivou quatro
vezes em 30 dias e C vs E mostrou que a build desloca resultados por tarefa.
**Imediatamente antes da execução destilada, refazer o 1.5B base na build vigente
naquele momento e comparar contra essa execução**, com `expected_server_version`
dos perfis ajustado deliberadamente para ela (e registrado). Orçamento: **126
minutos de relógio sem supervisão** para essa execução (a medida de F: 126,5 min
incluindo ~6 de verificações). Condições: cache `.cache/llm` frio (F18; note que a
chave NÃO inclui a build do servidor: uma refeita do 1.5B com os mesmos prompts
seria um replay das respostas de F, e o gate de versão não a vê); índice a 875
pontos (gate); mesmo código do laço e mesma semente. **Duas execuções, não
uma** (decisão de 2026-10-23): a repetição do 1,5B base (identidade de repetição,
como G × E para o 7B) sai de graça desse ponto; 2 × ~126 min de relógio. Gancho em
`relatorio-esqueleto.md` (lista de trabalhos futuros).

---

### Cap. 6.5 — o replay da primeira E, como instância de "medir o que se pensa estar medindo"; e o que mudou no instrumento (2026-10-23)

**A instância.** A primeira execução E (`82a2169098ea3783`) produziu 7/120,
`compila@1` 20/120, veredito semântico 57/120 — números plausíveis, quase iguais
aos de C — e eram um replay do cache de respostas de C. O cache (F18) era
chaveado por `modelo|semente|system|prompt`; o NOME do modelo não mudou, a build
do servidor sob ele sim (0.35.1 → 0.40.8). O gate de versão checou o servidor e
passou; não vê o cache. **Nada na saída mostrava o replay:** o tempo (9 min
contra 72) foi o único indício, e eu o li depois de já ter lançado a fila. Se
não tivesse sido notado, teria entrado como "C vs E: a build do servidor não
importa", justamente o oposto do que a E fria mediu (34 de 120 saídas do
planejador diferem entre as duas builds, com entrada idêntica). O perigo não
estava no cache: estava em ele ser invisível.

**O que mudou (2026-10-23):**

1. **Chave do cache** = tudo de que a resposta depende: `system`, `prompt`,
   semente, `max_tokens` e a *identidade de quem responde*
   (`BaseLLMClient.response_identity`): classe do cliente, modelo, e os atributos
   de amostragem/roteamento que ele tem (`temperature`, `num_ctx`, `effort`,
   `provider`, `send_temperature`, `headroom`, `thinking_headroom`, URL base nos
   clientes de API). O `OllamaClient` acrescenta, **consultados ao vivo a cada
   chamada**, a versão do servidor e o digest resolvido do modelo. Servidor que
   não diz o que é → a chamada não usa o cache (nem lê, nem grava): uma chave
   construída sobre um palpite é como nasce um acerto errado. Inclusão na chave
   basta para a segurança: mudança vira miss frio, não acerto errado.
   Efeito colateral: as entradas antigas deixam de casar (cache efetivamente frio
   para todos os modelos). Testes: build, digest, cada parâmetro de amostragem,
   `max_tokens`, semente e servidor mudo (`tests/unit/test_response_cache.py`).
2. **Taxa de acerto do cache em toda execução:** cada registro agora traz
   `llm_calls` e `cache_hits`; ao fim da suíte sai no stderr e em
   `results/<run_id>/cache_summary.json` uma linha como
   `response cache: 0/588 generator calls served from the cache (0.0%) — COLD`,
   com `PARTLY WARM` e `REPLAY: almost nothing was asked of the model; this is
   not a measurement` (≥ 90%). Lida de volta dos registros, não de um segundo
   contador. Uma execução tida como fria e 90% quente, ou o inverso, fica visível
   sem que ninguém precise lembrar de olhar. Não recusa a execução: um replay
   pode ser desejado (retomar uma execução interrompida).
3. **Painel de saúde da UI:** mostrava o tamanho do índice sem compará-lo com
   nada. Agora usa a MESMA comparação do gate do runner
   (`qcagent.retrieval.pin.index_status`): mostra "875 documents — matches the
   pin" ou "REFUSED — 1019 documents, the pin says 875 …", e `/api/run` recusa
   (evento `refused`, estado `index_mismatch|empty|missing|unreachable`) antes de
   consultar o gerador. O campo tem agora um consumidor que pode falhar.

**Fora de escopo, dito:** o painel e `/api/run` recusam em qualquer divergência
com o pino, sem opção de override na UI (o override existe só na linha de
comando, `--allow-index-mismatch`, carimbado no registro).

---

### Re-derivação do 0/360 (runs A e A2) e correção da atribuição no capítulo 5 (2026-10-23)

Re-derivado dos registros. **Qual execução:** A `99960870239e97e7` (2026-09-22
02:23–05:43 UTC) e A2 `7de38e77ac071bd3` (05:49–09:09), mesmo commit `3ef5c217`,
Ollama **0.34.1**, 360 registros cada (120 tarefas × sementes 1, 2, 3), corpus de
1.019 pontos, servidor descarregado **uma vez** por execução (não por run),
`temperature=0`, `num_ctx` fixado. **As quatro métricas:** status, classificação
da tentativa 1, `final_code` byte a byte, sequência de erros (iteração, estágio,
tipo, mensagem): 0/360 em cada; vetor de resultado por tarefa 0/120. Também
idênticos: iterações e tokens (360/360). Fora das métricas: o `qpy_sha256_16` do
*payload* de um `CircuitSerializationFailure` difere em 3 registros
(`ising_weighted_maxcut_4q`, sementes 1–3), com código final idêntico; não
investigado.

**O cache de respostas pode ter servido as 360?** Não: razão de tempo de parede
por tarefa A2/A com mediana 1,00 (mín. 0,98; 0 de 360 abaixo de 0,5); 200,1 min
de execução em cada; um replay por cache custou 3,7× menos em F18. As notas
dizem que `.cache/llm` foi limpo antes de ambas (não verificável hoje: o cache
atual não tem entradas anteriores a 29/09). Acertos DENTRO de uma execução não
esconderiam divergência entre as duas (a primeira ocorrência é real nas duas).

**Conclusão:** o zero NÃO é replay de cache; é **identidade de replay sob uma
sequência de chamadas fixa**, em UMA build (0.34.1), com um único
descarregamento, cache frio, mesmo host. Não mede independência entre tarefas
(F28) e não é o protocolo vigente (reset por execução é de 26/09). O capítulo 5
§5.3 atribuía o zero a um protocolo com `reset_per_run`: errado, corrigido. O
mesmo erro estava em dois comentários de `analysis/compare.py`, corrigidos.
**Medida sob o protocolo vigente:** na rodada B (0.34.4, reset por execução,
236 min de execução), as três sementes são byte-idênticas em status, código
final e sequência de erros em 120 de 120 tarefas; o verificador de protocolo
passou antes de C, E e F. Repetição da suíte completa sob o protocolo vigente,
na mesma build: não feita.

---

### O hash de QPY NÃO é identidade de circuito: o que varia, e as três divergências de A × A2 explicadas (2026-10-23)

**Teste** (mesmo circuito serializado duas vezes no mesmo processo; mesmo código executado duas vezes no mesmo processo; mesmo código em processos diferentes):

| caso | mesmo objeto, 2 `dump` | mesmo código 2×, 1 processo | entre processos |
|---|---|---|---|
| circuito sem nome (`QuantumCircuit(2)`) | idêntico | **difere** | igual só na mesma posição da sequência |
| circuito com `name=` fixo, sem parâmetros | idêntico | idêntico | idêntico |
| com `Parameter` | idêntico | **difere** | **difere** |
| com `ParameterVector` | idêntico | **difere** | **difere** |
| circuito de biblioteca composto (`WeightedAdder`) | idêntico | **difere** (57 bytes) | — |

**O que varia, nos bytes:** (1) o nome automático `circuit-N` usa um contador
global do processo (`circuit-160` contra `circuit-161`), então o mesmo código dá
bytes diferentes conforme a posição do circuito na vida do processo; (2) os
nomes das instruções de blocos de biblioteca carregam um sufixo hexadecimal
aleatório (`circuit-160_31746786` contra `circuit-163_983f8770`); (3) cada
`Parameter` é serializado com um UUID aleatório. O tamanho em bytes é
estável (2731 nas duas), o conteúdo não.

**As três divergências de A × A2** (`ising_weighted_maxcut_4q`, sementes 1–3) se
explicam assim: o código gerado (`WeightedAdder(4, [1,2,3,4])`) é idêntico; o
circuito de biblioteca composto serializa com nomes de instrução aleatórios; o
`qpy_sha256_16` do erro `CircuitSerializationFailure` difere. **Não é
divergência do gerador**: é a serialização. (Que esse circuito também não
sobreviva ao `qpy.load`, Bug 21, é independente.)

**Consequência para o pipeline de destilação:** o hash de QPY **deixa de ser
usado como identidade de circuito**. Ele identifica *esses bytes* (o que o
comentário do Bug 21 sempre disse), não o circuito. Substituto testado em
cenário de teste (não adotado no código): um *fingerprint* canônico = SHA-256 de
`[num_qubits, num_clbits, [(nome da operação, índices de qubit, índices de
clbit, parâmetros como texto com `Parameter` pelo nome)]]` calculado sobre o
circuito **depois de uma transpilação fixa** (`basis_gates=["cx","u"]`,
`optimization_level=0`, `seed_transpiler=42`). Estável nos quatro casos testados
(sem parâmetro, `Parameter`, `ParameterVector`, `WeightedAdder`); sobre as
operações cruas ele falha para o bloco de biblioteca. Identifica estrutura, não
equivalência. Para o pipeline: identidade da amostra = hash do TEXTO do código;
identidade do circuito = o fingerprint canônico; QPY, se guardado, como carga
útil para reconstrução, nunca como chave.

---

### Run G (repetição de E) — predição, e por que E foi fria (2026-10-23)

**O buraco:** o §5.3 não tem uma repetição completa do protocolo vigente numa só
build. G fecha isso: 7B, 120 tarefas, uma semente, **Ollama 0.40.8**,
`reset_per_run`, mesmo código do laço e enunciados, comparada com E
(`7fd09e27763b34ee`), que já existe.

**A taxa de acerto do cache de E não foi gravada** (o relato por execução veio
depois). O argumento de que E foi fria é o mesmo usado para A2: tempo de parede.
E levou 81,7 min de relógio (04:16:54–05:38:37 UTC, inclui ~6 min de verificação)
e 67,2 min de execução, contra 66,1 min de C. A razão por tarefa E/C tem mediana
**1,04**; só 6 de 118 tarefas ficam abaixo de 0,5, e as 6 terminaram em caminhos
diferentes (p.ex. `ghz_linear5_mixed`: C esgotou 5 tentativas e E teve sucesso
na 3ª; `ising_field_coupling_3q`: 312 s contra 29 s, ambos em falha estática na 5ª),
não em acertos de cache. O contraste é a primeira E, que **foi** um replay: 2,4
min de execução (9 min de relógio), razão E/C com mediana 0,01 e 115 de 118
tarefas abaixo de 0,5; e F18 mediu 3,7× mais rápido num piloto de 20 tarefas.
Além disso `.cache/llm` tinha sido movido para fora antes da E fria.

**Predição de G:** **0 de 120 diferenças** nas quatro métricas — status,
classificação da tentativa 1, `final_code` byte a byte, sequência de erros —
entre G e E, e também nas iterações. **Refutação:** qualquer tarefa diferente
(uma é suficiente para negar identidade de repetição sob o protocolo vigente
nessa build; então se analisa onde, no planejador ou depois). Esperado também: o
cache de G aparece como `COLD` (0 acertos, ou só repetições de prompt dentro da
própria execução); as chaves de E são do formato antigo e não podem casar com as
atuais.

---

### Destilação, fase 1: professor roteado no OpenRouter — decisões e o que foi implementado (2026-10-23)

**Decidido:** (1) as opções de roteamento entram na chave do cache (um *miss* custa
dinheiro e se repara re-rodando; um acerto errado custa a história de licença do
conjunto e não se repara); (2) campo tipado `provider_options` (só chaves
nomeadas), máquina de estados de recusa, bloco de proveniência; (3) a validação
de perfil recusa construir um professor sem a garantia, e perfis de professor
levam o marcador explícito `role: teacher`; (4) **campos não confirmados**: a
resposta tem seus metadados sem conteúdo guardados por inteiro e os campos
nomeados são derivados deles; chave ausente = `"unavailable"`, valor `null` na
resposta = `"returned-null"`, nunca `None`; nada se apoia em `data["provider"]`
até uma resposta real mostrá-lo; (5) **requisito dos construtores de oráculo**:
todo construtor de uma família de treino repousa em DUAS implementações
independentes (a mesma disciplina das 120 referências, que pegou cinco erros de
método); construtor cujas duas implementações discordam não é usado até a
discordância ser resolvida e registrada — é isso que dá sentido ao rótulo
`verified_against_oracle`; (6) **corte de escopo do piloto**: CINCO famílias
fora do conjunto retido, cobrindo os quatro tipos de oráculo, ~20 variações cada
(100 enunciados); as demais esperam o piloto; (7) **modelo**: consultar a lista
de modelos destiláveis na hora de gerar, pegar o mais forte cujo preço caiba, e
deixar a aceitação por família do piloto decidir se fica ou se tenta o próximo;
registrar uma vez os termos de licença do autor do modelo (URL, data, hash do
texto); toda a demais permissão é confirmada por chamada, pelo código.

**Implementado** (commit `6167467`; nada gerado, nada gasto): `ProviderOptions`
(`enforce_distillable_text`, nada mais); `Profile.role` e `Profile.provider_options`
com validação (professor ⇒ API hospedada, credencial, garantia ligada) e segunda
checagem em `build_client`; `OpenAICompatibleClient` envia o objeto `provider` e
trata uma escolha com erro como erro (antes viraria texto vazio, e seria
cacheado); `LLMResponse.provenance` (guardada no cache com a resposta); chave do
cache com as opções; `qcagent/distill/teacher.py` com os estados terminais
`RESPONDED / REFUSED / PROVIDER_ERROR / NONCONFORMING / INFRASTRUCTURE_FAILED /
HARD_STOP`, `RefusalBreaker` (10 recusas seguidas ou qualquer `HARD_STOP`
interrompem o pipeline) e a regra de que 429/5xx são re-tentados com o MESMO corpo
(a bandeira não pode cair). Perfis de professor não aparecem na interface nem
rodam na suíte. 14 testes novos com transporte HTTP simulado que conta as
requisições.

**Limites registrados:** (a) o formato do erro HTTP quando nenhum modelo
qualifica NÃO está documentado nas páginas alcançadas: a recusa é classificada
por status e o corpo bruto é guardado; (b) o campo do provedor servido NÃO está
confirmado; (c) o caminho da listagem de preços/endpoints NÃO foi confirmado
(a página consultada devolveu 404); (d) a chave do cache guarda o modelo
PEDIDO, de modo que um acerto devolve a resposta do provedor que a produziu na
primeira vez: estabilidade desejada para construir o conjunto, e NÃO evidência de
reprodutibilidade; (e) **a geração não é reprodutível como processo**: uma API
hospedada não dá build do servidor para fixar nem garantia de semente. O conjunto
é reprodutível **como dado**: prompt, resposta bruta, modelo pedido e servido,
provedor, preço, opções enviadas e veredito de cada exemplo estão guardados. Esta é
a afirmação a fazer na documentação do conjunto.

**Imperfeição de proveniência na run G (repetição de E):** o processo foi
lançado antes de este commit e carregou os módulos de antes dele; os registros
trazem o `git_sha` da árvore no momento em que a suíte gravou o `run_id`
(`8e2ed92`, posterior; o commit `6167467` é o que mudou o código). A diferença entre o código que rodou (`09047ca`) e o
carimbado só toca a máquina do professor, a proveniência, os papéis de perfil e a
chave de cache de clientes hospedados: nada em `nodes/`, no grafo, na
recuperação nem no caminho de requisição do Ollama.

---

### RESULTADO — run G (repetição de E), `f64b946466e0ba65`, 2026-10-23 — PREDIÇÃO CONFIRMADA (2026-10-23)

7B, Ollama **0.40.8**, `reset_before_each_run`, 120 tarefas, uma semente, gate
`matched`, verificador de protocolo passou, índice a 875. Estampa
`git_sha=8e2ed92` (o processo carregou os módulos de `09047ca`; ver acima).
Tempo: 02:15:54–03:39:46 UTC (83,9 min de relógio; 68,1 min de execução).

**G × E: 0/120** em status, classificação da tentativa 1, `final_code` byte a
byte e sequência de erros (iteração, estágio, tipo, mensagem); também 0/120 em
iterações, tokens de entrada, tokens de saída e *trace* inteiro. Sucesso: 5/120
(`qaoa_maxcut_4q_perturbed`, `vqe_h2_r055`, `vqe_h2_r130_perturbed`,
`ghz_linear5_mixed`, `ghz_linear5_scattered_even`), os mesmos 5 de E. Única
diferença do `error_history` completo: o `qpy_sha256_16` de erros de serialização
em `ising_weighted_maxcut_5q` (artefato de QPY, não do gerador).

**Taxa de acerto do cache de G: 112/1.064 = 10,5%** (`PARTLY WARM`), contra a
predição de "COLD, ou só repetições de prompt dentro da própria execução". A
predição se sustenta no conteúdo e não no rótulo: dos 112 acertos, 12 são o
verificador de protocolo (o que a predição não previu: ele roda antes da suíte,
com a semente 1, as duas tarefas de controle, e a suíte as encontra no cache —
`dj_constant_4q` 9/9 e `qaoa_maxcut_4q_perturbed` 3/3) e 100 são prompts
idênticos repetidos dentro de execuções de tarefa (63 de 120 tarefas, 1 a 3
acertos). Verificação de que nenhum veio de E: as chaves de E são do formato
antigo (`modelo|semente|system|prompt`, as de G são JSON com identidade); havia
988 arquivos antes de G (os de E) e 988 gravados depois (952 faltas + 36 chamadas
do verificador de protocolo, 12 por semente), batendo com 1.064 − 112 = 952.

**Limite do instrumento, registrado e não corrigido** (o arnês está encerrado):
o resumo de cache não distingue acertos em entradas criadas NESTA execução de
acertos em entradas pré-existentes. Os dois significam coisas diferentes (o
primeiro é inofensivo; o segundo é o replay). Aqui a distinção foi reconstruída
por contagem de arquivos e por formato de chave.

**Para a destilação:** a repetição do 1,5B vem de graça no ponto em que a
precondição já exige refazer o 1,5B base imediatamente antes da execução
ajustada: **duas execuções em vez de uma**, e a repetição (identidade entre as
duas) sai dali, a ~126 min de relógio cada.

---

### Modelo de chat: 7B e 1.5B têm o MESMO template (hash), e o que os registros guardam do prompt (2026-10-22)

Comparação feita por programa, não a olho: `POST /api/show` no Ollama do host
(versão do servidor NÃO consultada nesse momento: estava entre 0.40.7 e 0.40.8; o
template é propriedade do pull, então não depende dela), campo `template`, SHA-256 do texto.

| modelo | digest | tamanho do template | SHA-256 do template |
|---|---|---|---|
| `qwen2.5-coder:7b` | `dae161e27b0e90dd…` | 1615 caracteres | `1e65450c30670713aa47fe23e8b9662bdf4065e81cc8e3cbfaa98924fcc0d320` |
| `qwen2.5-coder:1.5b` | `d7372fd828518a4d…` | 1615 caracteres | `1e65450c30670713aa47fe23e8b9662bdf4065e81cc8e3cbfaa98924fcc0d320` |

Hashes idênticos; o `system` padrão do Modelfile também é o mesmo ("You are
Qwen, created by Alibaba Cloud…"). Ambos são `family: qwen2`. A variante
instruct-vs-base do 1.5b NÃO é lida de um campo: o que se sabe é que o
template é o de chat (com marcadores de turno) e idêntico ao do 7B.

**O template é propriedade do pull, não do servidor.** O 7B não foi baixado de
novo desde a execução C (`modified_at` 2026-09-02). Logo, se C e uma nova
execução do 7B divergirem, a causa está na renderização ou no caminho de
inferência do servidor, não num template diferente. Isto vale para o template
guardado no modelo; não exclui que versões diferentes do servidor renderizem o
MESMO template de modo diferente.

**O que os registros guardam do prompt:** os registros da execução C NÃO contêm
o prompt (nem o enviado nem o renderizado). Há `input_tokens` por execução
(soma de `prompt_eval_count` do servidor sobre as iterações), que serve de
impressão digital só entre execuções com o mesmo caminho de iterações. O
prompt renderizado pelo servidor nunca é devolvido por `/api/chat`; só as
mensagens (`system`, `prompt`) que o cliente envia estão ao alcance.

---

### Taxa de regressão do baseline T102 (`ce9614fa3a6f60a6`, 2026-09-19) — 63/113 = 55,8% (limite inferior) (2026-10-06)

Mesma definição dos runs B e C: runs que chegaram a uma checagem semântica ou de
recursos em alguma tentativa e terminaram em `failed_static`, sobre os que
chegaram a uma. **Este run é anterior ao trace (T112): a contagem vem de
`error_history`** (+ `semantic`/`resource` presentes no registro; `success` conta
como chegou), e é **limite inferior**.

- **Denominador (chegaram a semântico/recursos) = 113** dos 341 válidos: 44
  `failed_semantic` + 6 `success` + 63 `failed_static`. Não há `aborted` neste run.
- **Numerador = 63.** **Taxa = 63/113 = 55,8%.**

**Por que é limite inferior da TAXA** (e não só das contagens): o proxy só pode
perder runs que chegaram ao semântico e terminaram em `failed_static` — um
sucesso e um `failed_semantic` sempre aparecem, e um PASS semântico seguido de
falha estática não deixa erro semântico (nem de recursos, se o recurso passou), e
um `ParameterBindingError` levantado no semântico é arquivado como estático.
Cada run perdido entra no numerador E no denominador, o que só sobe a taxa
enquanto ela for < 100%. Sensibilidade: se 10 / 50 / 100 dos 224 `failed_static`
não detectados tivessem de fato chegado, a taxa seria 59,3% / 69,3% / 76,5%
(teto 85,2% = 287/337).

| run | método | regressão | |
|---|---|---|---|
| T102 `ce9614fa` (19/09, 3 seeds, 341 válidos) | `error_history` (≥) | **63/113 = 55,8%** | |
| B `9e19fa12` (26/09, seed 1) | trace | 40/74 = 54,1% | (53,4% pelo mesmo proxy: 39/73) |
| C `1bf505bf` (06/10, 1 seed) | trace | **29/88 = 33,0%** | |

**Leitura: o número mostra o que se esperava, com ressalvas.** A taxa é estável
entre os dois estados anteriores — 55,8% e 54,1% (53,4% like-for-like pelo
proxy) — e cai para 33,0% no run C. Como o T102 é limite inferior, o valor
verdadeiro dele é ≥ 55,8%, ou seja, a queda B → C não encolhe com a correção.
Ressalvas que o relatório deve carregar: (1) **os dois estados anteriores
diferem em protocolo, corpus e contaminação (F24, F28)** — a estabilidade entre
eles é entre sistemas diferentes que coincidem na taxa, não um mesmo sistema
medido duas vezes; (2) **o T102 tem 3 seeds não independentes** (por seed:
10/19 = 52,6%, 35/55 = 63,6%, 18/39 = 46,2%) — o intervalo de 46–64% é o ruído
que o pooling esconde; (3) **a composição do denominador mudou**: chegar ao
semântico passou de 113/341 (33%) no T102 e 74/120 (62%) em B para 88/120 (73%)
em C, então a taxa mede o dano sobre uma população maior e mais difícil; (4) a
queda B → C continua confundida com a versão do servidor (0.34.4 → 0.35.1; run D
pendente) e mistura T115/T116/T117/T118/T090d.

---

### BASELINE — primeira execução completa da suíte ao vivo (T102, 2026-09-19)

**Este é o ponto de referência do Princípio III**: o número contra o qual toda
mudança futura é medida. Registrado como medido, sem nenhuma correção aplicada
depois de observá-lo — inclusive os defeitos nossos que ele expôs.

Identificação (do próprio `runs.jsonl`, não de anotação à mão):

| campo | valor |
|---|---|
| `run_id` | `ce9614fa3a6f60a6` |
| `git_sha` | `3ef5c217` |
| modelo | `qwen2.5-coder:7b`, 100% GPU confirmado antes da largada |
| `qdocs_points` | 1019 (ver F13 — corpus não reprodutível; comparações exigem este número igual) |
| qiskit / langgraph / fastembed | 1.2.4 / 0.2.76 / 0.3.6 |
| configuração | 120 tarefas × 3 seeds (1,2,3), `max_iter=5` |

**SC-007: aprovado NESTA MEDIÇÃO, mas a medição está contaminada.** 165 min
03 s (2 h 45 min) de parede contra o teto de 3 h, incluindo os 2 min 54 s da
pré-condição do Princípio IV. Margem de 15 min.

**Ressalva descoberta depois, e é séria**: esta execução rodou com o cache de
respostas em disco parcialmente quente (F18) — havia smokes e pilotos antes
dela. A primeira execução com cache DELIBERADAMENTE frio anda a ~31 s por run
contra os 18-21 s das execuções anteriores, o que projeta ~3,1 h. Ou seja
**SC-007 pode falhar com cache frio**, e o "aprovado" acima mede um sistema
parcialmente em replay. A execução de piso de ruído (D20) é a primeira
completa e fria e vai dar o número honesto. Até então, o tempo de parede de
QUALQUER execução registrada antes dela não é citável.

A margem de 15 min, lida assim, não era folga: era o cache.

**Distribuição por tier** (runs; `completed_unverified` e `aborted` foram zero
em todos os tiers e estão omitidos):

| tier | success | failed_semantic | failed_static | rejected_input | harness_error | total |
|---|---|---|---|---|---|---|
| t1 | 4 | 13 | 87 | 1 | 3 | 108 |
| t2 | 1 | 10 | 93 | 2 | 2 | 108 |
| t3 | 0 | 10 | 54 | 1 | 7 | 72 |
| t4 | 1 | 11 | 53 | 0 | 7 | 72 |
| **todos** | **6** | **44** | **287** | **4** | **19** | **360** |

**Taxas** (denominador = 341 "attempted", exclui os 19 `harness_error`):

| métrica | valor |
|---|---|
| taxa de sucesso | 1,8% |
| sucesso por tier | t1 3,8% · t2 0,9% · t3 0,0% · t4 1,5% |
| compila@1 | 10,9% |
| verificado@1 | **0,0%** |
| `completed_unverified` | 0,0% |
| iterações até sucesso (média) | 3,33 |
| latência média por run | 26,8 s |
| custo | US$ 0 (gerador local, D10) |

**MAX_ITER contra outros modos de falha** — o número mais informativo da
execução inteira:

- **331 das 335 falhas esgotaram as 5 iterações.**
- As outras 4 são `rejected_input`, que nem chega a gerar.
- Ou seja: **quando o laço de reparo entra, ele praticamente nunca sai por
  sucesso** — sai por esgotamento. Combinado com `verificado@1 = 0,0%`, o laço
  não está resgatando casos difíceis; está gastando cinco chamadas de LLM para
  chegar ao mesmo lugar. Cada falha custa o máximo possível, o que é também a
  explicação direta de por que SC-007 ficou apertado.

**Por que `failed_static` (287 runs = 84% dos attempted), classificado pelo
erro da ÚLTIMA tentativa:**

| causa | runs | % dos failed_static |
|---|---|---|
| **import faltando** (`NameError` sobre símbolo que EXISTE em Qiskit/numpy) | **112** | **39,0%** |
| símbolo inexistente (`ImportError`/`ModuleNotFoundError`) | 112 | 39,0% |
| `TypeError` | 28 | 9,8% |
| `QiskitError` | 12 | 4,2% |
| `CircuitError` | 11 | 3,8% |
| `AttributeError` | 5 | 1,7% |
| resto (ValueError, símbolo obsoleto, timeout, sintaxe) | 7 | 2,4% |

O import faltando é estável entre tiers — 46,0% / 36,6% / 33,3% / 37,7% dos
`failed_static` de t1/t2/t3/t4 — ou seja, não é artefato de uma família de
tarefa.

**A distinção que importa e que o roteamento não fazia**: as duas linhas de
39% parecem a mesma coisa e são opostas. `ImportError: cannot import name
'CNOTGate'` é símbolo que NÃO EXISTE — `retry_retrieval` é a ação certa, mais
documentação pode corrigir. `NameError: name 'QuantumCircuit' is not defined`
é símbolo que EXISTE e só não foi importado — **nenhuma quantidade de
documentação recuperada acrescenta uma linha de `import`**. Os dois estavam
classificados como `HallucinatedSymbol` e roteados para `retry_retrieval`,
então 112 runs gastaram cinco iterações numa ação que estruturalmente não
podia resolver a falha. É F3 no laço de reparo: o diagnóstico manda o modelo
por um caminho que não endereça o problema.

**Nossos próprios defeitos, contados à parte (19 runs, 5,3%)** — o baseline
NÃO é limpo, e `analysis/metrics.py` diz isso antes de qualquer taxa:

| bug | runs | o quê |
|---|---|---|
| 19 | 15 | `ParameterExpression` não ligado levanta `TypeError`, fora do `except QiskitError` |
| 17 | 3 | `_parse_hint_response` sem tratamento de JSON malformado |
| 20 | 1 | `NonUnitaryCircuit` emitido mas ausente de `_RETRY_GENERATION_ERRORS` |

Concentrados em t3/t4 (7 e 7 de 72) porque é lá que vivem os ansätze
parametrizados (VQE/QAOA/QUBO), que disparam o bug 19.

**Ressalvas para citar junto do número:**

1. `qdocs_points=1019`, não 1020 — uma página caiu por 503 na ingestão (F13).
   Comparação com outra execução exige este campo igual.
2. 19 runs não mediram o sistema, mediram bugs nossos. As taxas acima têm
   denominador 341, e os 19 aparecem separados, nunca diluídos.
3. `verificado@1 = 0,0%` sobre 341 runs é um zero real, não ausência de dado.
4. **Precisão (corrigida 2026-09-26, F29)**: as 341 runs NÃO são 341
   sorteios independentes — são ~3 por tarefa em 119 tarefas, e a tarefa é a
   unidade de amostragem. Isto vale qualquer que seja o resultado da predição
   `9ce9b42`: seeds de uma mesma tarefa são correlacionados de qualquer modo;
   se forem redundantes, o n efetivo é exatamente o número de tarefas.
   Intervalos de 95%, sorteio independente vs. bootstrap por tarefa (5.000
   reamostragens):

   | taxa | independente (n=341) | por tarefa | n efetivo |
   |---|---|---|---|
   | sucesso 6/341 = 1,8% | [0,8%, 3,8%] | [0,3%, 3,8%] | ≈206 |
   | `compila@1` 37/341 = 10,9% | [8,0%, 14,6%] | [7,3%, 14,6%] | ≈259 |
   | `verificado@1` 0/341 | [0, 1,1%] | [0, 3,1%] (Wilson, 119 tarefas) | 119 |
   | esgotou MAX_ITER 331/341 | [94,7%, 98,4%] | [94,7%, 98,8%] | ≈250 |
   | import faltando, 112/287 `failed_static` | [33,6%, 44,8%] | [34,9%, 43,3%] | ≥287 |
   | `ImportError`, 112/287 `failed_static` | [33,6%, 44,8%] | [33,9%, 44,3%] | ≈340 |

   Nenhum intervalo tinha sido reportado para estas taxas; o que se corrige
   é a precisão IMPLÍCITA de reportá-las sobre 341 como se fossem sorteios.
   O n efetivo das taxas de desfecho (~200-260) fica ENTRE 119 e 341 porque,
   no protocolo antigo, os seeds variavam — e variavam em parte pela
   contaminação de F28, de modo que mesmo esse n efetivo descreve um processo
   contaminado. As proporções da distribuição de falhas quase não mudam: a
   causa da falha varia pouco dentro de uma tarefa. **O resultado de
   determinismo não é afetado**: ali cada duplicata testa replay, que é o que
   ele afirma. Regra daqui em diante: toda taxa desta suíte é reportada com
   intervalo POR TAREFA.
4. Fidelidade média sai `n/a`: nenhum oráculo distribucional chegou a rodar,
   consequência de 84% parar em `failed_static`.


### Gerador local — benchmark de throughput (2026-08-12, RTX 3070 8 GB)

| | qwen2.5-coder:7b | qwen3-coder:30b |
|---|---|---|
| Tamanho | 4,7 GB | 19 GB |
| Processor (`ollama ps`) | **100% GPU** | 67%/33% CPU/GPU |
| Prefill | **492 tok/s** | 36 tok/s |
| Geração | **74,7 tok/s** | 14,1 tok/s |
| Por chamada C5 (~5k in / 400 out) | ~15,6 s | ~167 s |
| Braço local extrapolado (1.800 exec. × 2,5 chamadas) | **~20 h** | **~209 h** |

O 30B fica ~10× fora do orçamento contra a meta de 72 h da matriz completa
— **rejeitado por tempo de execução, não por qualidade**, distinção que
deve constar no relatório (D10).

**Ressalva — artefato de aquecimento**: a primeira medição do 7B deu **8
tok/s** de prefill e sugeriu falsamente execução em CPU. Causa:
`load_duration` de 23 s contaminando o número (modelo ainda não quente em
VRAM). Toda medição de throughput citada neste relatório exige
aquecimento prévio confirmado — o número acima (492 tok/s) é pós-aquecimento.
Registrar esse artefato explicitamente na seção de metodologia experimental
como um cuidado de medição, não só como nota de rodapé.

**Fonte**: `research.md` D10; `estado-e-aprendizados.md` §4.

### WorkerPool — amortização do custo de `import qiskit`

Medido via `scripts/bench_pool.py`, 20 submits sequenciais, um único
worker, dentro do container Linux (D15/fork):

| | wall_time_s | exec_time_s | overhead_s |
|---|---|---|---|
| submit #1 | **1,5829** | 0,0011 | 1,5818 |
| submits #2–20 (média) | **0,0007** | 0,0005 | 0,0002 |

Extrapolado para as ~27.000 chamadas da matriz completa (5.400 execuções
base × até ~5 tentativas): pagar 1,58 s por chamada custaria **~11,9 h**
contra a meta de 72 h — exatamente o custo que o pool existe para evitar.

**Ressalva**: este resultado depende de `fork` (Linux/container) e NÃO vale
sob `spawn` nativo do Windows — razão estrutural (não só de conveniência)
por trás de D15 exigir que desenvolvimento e matriz experimental rodem
sempre no mesmo ambiente containerizado.

**Fonte**: `research.md` D1b.

### Retrieval — recall@8 e MRR, evolução ao longo da expansão do corpus

| Etapa | chunks | recall@8 | MRR | Nota |
|---|---|---|---|---|
| Piloto (corpus pequeno) | 186 | 0,9000 | 0,657 | validação de mecanismo, não previsão de escala |
| Corpus expandido, antes de qualquer correção | 1.020 | **0,7302** | 0,5300 | M1 (≥0,85) FALHA aqui |
| + prefixo de registro (`[class]`/`[method]`/`[migration]`) | 1.020 | **0,7619** | 0,5336 | ganho real do prefixo: modesto |
| + correção de ground truth (`also_correct`) | 1.020 | **0,9524** | 0,7275 | M1 PASSA |

**Decomposição por tipo de consulta, número final** (`make eval-retrieval`,
1.020 chunks, prefixo + gabarito corrigido):

| query_type | n | recall@8 | MRR |
|---|---|---|---|
| exact_identifier | 13 | 1,0000 | 0,9487 |
| intent_phrasing | 50 | 0,9400 | 0,6700 |

**Ressalva importante para o relatório**: a maior parte da queda aparente
de 0,90 para 0,73 NÃO era degradação real do sistema de recuperação — era
subestimação do gabarito de avaliação. Checagem sistemática (não por
amostragem) contra os 44 alvos `intent_phrasing` do tipo
`QuantumCircuit.<método>` mostrou que **26 de 44 (59%)** tinham um chunk
irmão `[class]` legitimamente correto (ex.: `RXGate` para a consulta
"rotate about X axis", quando o gabarito só reconhecia
`QuantumCircuit.rx`) que o corpus pequeno original nunca continha como
distrator — o gabarito nunca precisou distinguir os dois até o corpus
crescer. O ganho REAL atribuível ao prefixo de registro (isolando o efeito
da correção de gabarito) foi de **0,7302 → 0,7619** — os dois efeitos
precisam ser reportados separadamente, nunca como um número único.

**Falsos negativos genuínos remanescentes** (2 de 50, não explicados por
ambiguidade de gabarito): "rotate about X axis" retorna
`Quaternion.from_axis_rotation` no topo em vez de `QuantumCircuit.rx`/
`RXGate`; "rotate about Y axis" retorna `RZXGate`. Ambos defeitos genuínos
do ramo denso, candidatos a exemplo qualitativo na seção de limitações.

**Fonte**: `research.md` D17, D17-1.

### Exemplo trabalhado, NÃO medição: o caso `u3` como lacuna de corpus rastreada

**Nenhum tamanho de efeito é afirmado a partir daqui, e a razão é dupla.** O
que segue é um MECANISMO rastreado, com a causa identificada e a correção
verificada — não uma medição de quanto o RAG ajuda.

Duas execuções da mesma tarefa (`bench/tasks/t1_primitives/ghz_3q.json`),
antes e depois de a recuperação estar ativa:

- **Sem RAG**: três de quatro falhas eram API inexistente —
  `qiskit.extensions` (removido no Qiskit 1.0), `cx_decompose` e `u3`
  (nunca existiram como método de `QuantumCircuit`).
- **Com RAG**: zero erros de `DeprecatedAPI` em cinco tentativas. Nenhum
  dos três símbolos reapareceu.

O caso do `u3` é o mais forte dos três, porque a CAUSA é rastreável, não só
correlação: confirmado como lacuna de CORPUS (o texto de correção `u3 → u`
não estava no índice na primeira ingestão — verificado por busca de texto
direta), corrigido na ingestão seguinte (`_GATE_DEPRECATED_RE`/
`_GATE_REPLACEMENT_METHOD_RE` em `chunking.py` passaram a marcar
`deprecated=True, replacement="QuantumCircuit.u()"`), e não voltou a
aparecer depois da correção.

**Por que a contagem "3 de 4 falhas" e "zero em cinco tentativas" NÃO é um
efeito medido** (revisto em 2026-09-23, depois de F15/F19/F20):

1. **As execuções são anteriores à correção de F15.** `temperature` não
   estava fixada, logo os dois braços rodaram no regime em que duas execuções
   idênticas divergiam em 26% das saídas da tentativa 1. Não é só que o seed
   diferia do da suíte — **os dois lados da comparação eram
   não-determinísticos**.
2. **n = 1**: uma tarefa, um seed, num sistema que agora sabemos oscilar
   fortemente entre seeds — `ghz_3q` converge só no seed 2 e falha em 1 e 3.

Meu argumento anterior de que "a comparação interna sobrevive" vale para o
DESENHO (os dois braços usaram o mesmo caminho) e não para o PODER
ESTATÍSTICO. Com n=1 sob não-determinismo, a diferença observada é compatível
com variação sozinha. Apresentar isso como evidência de magnitude seria usar
uma medição fora do regime em que ela foi obtida — precisamente o erro que
F19 nomeia, cometido no próprio documento que o registra.

**O que sobrevive, e é forte**: o caso `u3` tem CAUSA IDENTIFICADA, não
correlação. Foi confirmado como lacuna de corpus por busca direta no índice
(o texto de correção `u3 → u` não estava lá), corrigido na ingestão seguinte
com a mudança nomeada em `chunking.py`, e não reapareceu depois. Isso é um
mecanismo demonstrado ponta a ponta: sintoma → causa no corpus → correção →
desaparecimento do sintoma. Vale no relatório como EXEMPLO TRABALHADO de como
uma falha de RAG se diagnostica, e é independente de qualquer tamanho de
efeito.

**A versão medida ficou barata e está disponível** (não feita aqui; a
interface tem prioridade): a suíte é replay-idêntica (0/360 sob sequência
de chamadas fixa), `analysis/compare.py` já faz comparação por tarefa com
recusa quando as condições diferem, e o nó de recuperação pode ser
desligado. Duas execuções completas sob o protocolo controlado dariam o
efeito do RAG com o mesmo rigor que qualquer outro número deste projeto.
**[Corrigido, F28: "qualquer diferença observada seria real" exige
`reset_per_run`; desligar o retrieval muda todos os prompts, e no protocolo
antigo cada tarefa carregaria o efeito das anteriores.]**

**Fonte**: `estado-e-aprendizados.md` §5 — este achado NÃO está registrado
em `research.md`; recuperado do único outro documento de estado do projeto
ao escrever este arquivo.

---
