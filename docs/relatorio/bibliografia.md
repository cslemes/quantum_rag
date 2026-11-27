# Bibliografia do capítulo 2 — verificada entrada por entrada

Verificação feita em 2026-10-29 (UTC). Regra: nenhuma entrada foi incluída sem ter sido aberta; título, autores, local
e ano foram conferidos contra a página citada em "verificado contra". Os campos BibTeX foram escritos a partir desses
campos conferidos, nada de memória (onde a lista de autores é longa, `and others`, e isso é dito).

**Como ler `read_level`.** `abstract` = li o resumo na página (por busca com resumidor automático: o texto é
paráfrase, não citação). `title-only` = só os metadados foram conferidos (título, autores, local, ano); **não citar no
texto do capítulo**, estão na seção "Candidatos a ler". Nenhuma entrada é `full`: ninguém leu um artigo inteiro aqui;
para duas entradas da área 4 consultei também seções do texto completo, anotado nelas.

**Contagem.** 23 entradas verificadas: área 1, 6; área 2, 5 (todas citáveis); área 3, 5 (4 citáveis); área 4, 7. Citáveis no texto: 21.
Duas retidas, bloqueadas por acesso institucional (Dig & Johnson 2006, `title-only`; Weyuker 1982, só resumo). Mais abaixo: um candidato aberto só como resultado de busca e uma entrada
**excluída** por DOI errado.

**Regras de uso no texto do capítulo.**
1. **Nada dos resumos pode ser citado entre aspas, só parafraseado com a entrada citada:** os resumos e as seções
   consultadas passaram por um resumidor automático, então o que está registrado aqui é paráfrase, não o texto do autor.
   Para citar literalmente, abrir a fonte e copiar de lá.
2. **Não citar nada `title-only`** (Dig & Johnson 2006) **nem Weyuker 1982** (resumo lido, texto completo não):
   ambos bloqueados por acesso institucional, com a Cris. Na prática, **21 das 23 entradas são citáveis no texto.**
   Ver "Candidatos a ler".
3. **QCircuitBench não é caracterizado em nenhum sentido** quanto à verificação de suas referências: o método não foi
   lido. Afirmar que ele verifica, ou que não verifica, é igualmente proibido. Nota: a revisão de Merilehto diz que **não
   afirma** como os oráculos dele foram validados; isso é sobre o texto da revisão, não sobre o QCircuitBench.

## Resultado da área 4 (leia antes das entradas)

A hipótese de que **não existe benchmark público de geração de circuitos quânticos é falsa**. Existem pelo menos três,
todos abertos por mim: Qiskit HumanEval (101 tarefas), QuanBench (44 tarefas) e QCircuitBench (25 algoritmos). O que o
capítulo 2 pode afirmar é mais estreito, e só até onde li:

- **O que as páginas dizem sobre verificação das referências.** Qiskit HumanEval: tarefas escritas e revisadas por um
  painel de especialistas ("revisadas ao menos uma vez por cada membro do painel"); o artigo não descreve verificação
  independente sistemática das soluções canônicas, e alguns testes comparam vetor de estado (consultado no texto
  completo). QuanBench: soluções vindas de repositórios e do Stack Overflow, validadas "com casos de teste" contra o
  programa original, e a pontuação inclui fidelidade de processo. QCircuitBench: o resumo diz "validação e verificação
  automáticas"; **não li como as referências são verificadas**.
- **A revisão de escopo (Merilehto, arXiv:2603.16216), lida pelo HTML com perguntas dirigidas.** Ela lista 5 conjuntos de
  dados (quantum-circuits-8k, graph-data-quantum-rl, QASMBench, QCircuitBench, QuantumLLMInstruct) e 13 sistemas, e usa
  o Qiskit HumanEval como benchmark. Sobre verificação das referências, a revisão **não descreve, para nenhum dos cinco
  conjuntos nem para o Qiskit HumanEval, procedimento de revisão por especialistas, reimplementação independente ou
  checagem de equivalência das referências** (o resumidor devolveu "não afirmado" para cada um). Isso é o que a
  **revisão** diz, e tem dois limites: (a) ausência de descrição na revisão não é ausência do procedimento nas fontes
  (no Qiskit HumanEval o artigo original descreve revisão por painel, o que a revisão não repete); (b) a própria revisão
  declara triagem por um único revisor e que as alegações de avaliação são aceitas "ao pé da letra" onde não houve como
  replicar (§7.5). Ela também registra o custo da checagem de equivalência (memória exponencial; sem verificador
  polinomial geral conhecido). **A revisão não lista o QuanBench** (arXiv:2510.16779, outubro de 2025, achado numa única busca), nem o dos cinco
  conjuntos o inclui. A melhor revisão disponível do campo é, portanto, **incompleta**, e o silêncio dela sobre métodos
  de verificação vale ainda menos do que o limite (a)-(b) já indica: não prova nada sobre o que ela não listou.
- **Portanto:** "nenhum benchmark verifica as referências por uma segunda construção independente" **não está
  estabelecida e não será afirmada**. O que o capítulo 2 pode dizer é descritivo: o Qiskit HumanEval descreve revisão por
  painel e não descreve verificação independente das soluções; o QuanBench validou as referências com casos de teste
  contra os programas originais; **nenhum dos dois é uma segunda construção independente**, e dizer como diferem é o
  conteúdo da contribuição. A contribuição é de **método**, não de precedência (ver `relatorio-esqueleto.md`, §1.5).
- QuanBench critica explicitamente o Qiskit HumanEval como focado em conformidade de API e sintaxe, o que apoia a
  distinção entre executar e acertar a semântica (a cascata do capítulo 3).

## Área 1 — Geração de código por LLM e seus modos de falha

### chen2021codex
Chen, M. et al. (58 autores; lista completa na página). *Evaluating Large Language Models Trained on Code.* arXiv:2107.03374,
2021. Preprint, sem local de publicação listado.
- verificado contra: https://arxiv.org/abs/2107.03374 · read_level: abstract
- apoia: LLMs geram código plausível avaliado por testes funcionais (origem do HumanEval e do pass@k) no capítulo 2.1.
```bibtex
@misc{chen2021codex, title={Evaluating Large Language Models Trained on Code}, author={Chen, Mark and Tworek, Jerry and Jun, Heewoo and Yuan, Qiming and others}, year={2021}, eprint={2107.03374}, archivePrefix={arXiv}}
```

### liu2024hallucination
Liu, F.; Liu, Y.; Shi, L.; Yang, Z.; Zhang, L.; Lian, X.; Li, Z.; Ma, Y. *Beyond Functional Correctness: Exploring
Hallucinations in LLM-Generated Code.* arXiv:2404.00971, 2024 (v3 de 2026-01-21); a página diz "Accepted by TSE".
- verificado contra: https://arxiv.org/abs/2404.00971 · read_level: abstract
- apoia: modelos de código "geram alucinações" que divergem da intenção ou do conhecimento do mundo real.
- nota: o título que eu tinha em mente ("Exploring and Evaluating Hallucinations in LLM-Powered Code Generation") **não
  é o da página atual**; usar o título da página.
```bibtex
@misc{liu2024hallucination, title={Beyond Functional Correctness: Exploring Hallucinations in LLM-Generated Code}, author={Liu, Fang and Liu, Yang and Shi, Lin and Yang, Zhen and Zhang, Li and Lian, Xiaoli and Li, Zhongqi and Ma, Yuchi}, year={2024}, eprint={2404.00971}, archivePrefix={arXiv}}
```

### spracklen2025package
Spracklen, J.; Wijewickrama, R.; Sakib, A H M N.; Maiti, A.; Viswanath, B.; Jadliwala, M. *We Have a Package for You! A
Comprehensive Analysis of Package Hallucinations by Code Generating LLMs.* arXiv:2406.10279; "to appear" no USENIX
Security Symposium 2025.
- verificado contra: https://arxiv.org/abs/2406.10279 · read_level: abstract
- apoia: pacotes/APIs inexistentes inventados por LLMs de código são um modo de falha medido, não anedótico (capítulo 2.1).
```bibtex
@misc{spracklen2025package, title={We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs}, author={Spracklen, Joseph and Wijewickrama, Raveen and Sakib, A H M Nazmus and Maiti, Anindya and Viswanath, Bimal and Jadliwala, Murtuza}, year={2025}, eprint={2406.10279}, archivePrefix={arXiv}, note={To appear, USENIX Security Symposium 2025}}
```

### dou2024wrong
Dou, S. et al. (17 autores). *What's Wrong with Your Code Generated by Large Language Models? An Extensive Study.*
arXiv:2407.06153, 2024; a página diz "Accepted by Science China Information Sciences".
- verificado contra: https://arxiv.org/abs/2407.06153 · read_level: abstract
- apoia: há estudo sistemático dos erros de código gerado por LLM, além da taxa de acerto (capítulo 2.1).
```bibtex
@misc{dou2024wrong, title={What's Wrong with Your Code Generated by Large Language Models? An Extensive Study}, author={Dou, Shihan and Jia, Haoxiang and Wu, Shenxi and Zheng, Huiyuan and others}, year={2024}, eprint={2407.06153}, archivePrefix={arXiv}}
```

### liu2023evalplus
Liu, J.; Xia, C. S.; Wang, Y.; Zhang, L. *Is Your Code Generated by ChatGPT Really Correct? Rigorous Evaluation of Large
Language Models for Code Generation.* arXiv:2305.01210, 2023. A página não lista local de publicação.
- verificado contra: https://arxiv.org/abs/2305.01210 · read_level: abstract
- apoia: casos de teste insuficientes deixam passar código errado; relevante para "plausível e errado" e para o oráculo (2.1 e 2.2).
```bibtex
@misc{liu2023evalplus, title={Is Your Code Generated by ChatGPT Really Correct? Rigorous Evaluation of Large Language Models for Code Generation}, author={Liu, Jiawei and Xia, Chunqiu Steven and Wang, Yuyao and Zhang, Lingming}, year={2023}, eprint={2305.01210}, archivePrefix={arXiv}}
```

### ji2023survey
Ji, Z.; Lee, N.; Frieske, R.; Yu, T.; Su, D.; Xu, Y.; Ishii, E.; Bang, Y. J.; Madotto, A.; Fung, P. *Survey of
Hallucination in Natural Language Generation.* ACM Computing Surveys 55(12), 1–38, 2023.
- verificado contra: https://api.crossref.org/works/10.1145/3571730 (metadados) e resumo via Semantic Scholar · read_level: abstract
- apoia: define alucinação em geração de linguagem natural, o termo que 2.1 estende a código.
- nota: Semantic Scholar data a primeira versão em 2022; o volume do periódico é 2023.
```bibtex
@article{ji2023survey, title={Survey of Hallucination in Natural Language Generation}, author={Ji, Ziwei and Lee, Nayeon and Frieske, Rita and Yu, Tiezheng and Su, Dan and Xu, Yan and Ishii, Etsuko and Bang, Ye Jin and Madotto, Andrea and Fung, Pascale}, journal={ACM Computing Surveys}, volume={55}, number={12}, pages={1--38}, year={2023}, doi={10.1145/3571730}}
```

## Área 2 — Test oracles e o problema do oráculo

### barr2015oracle
Barr, E. T.; Harman, M.; McMinn, P.; Shahbaz, M.; Yoo, S. *The Oracle Problem in Software Testing: A Survey.* IEEE
Transactions on Software Engineering 41(5), 507–525, 2015.
- verificado contra: https://api.crossref.org/works/10.1109/TSE.2014.2372785 (a página da IEEE devolveu vazio) e resumo via Semantic Scholar · read_level: abstract
- apoia: o problema do oráculo (julgar se uma saída está correta) como obstáculo à automação do teste (2.2).
```bibtex
@article{barr2015oracle, title={The Oracle Problem in Software Testing: A Survey}, author={Barr, Earl T. and Harman, Mark and McMinn, Phil and Shahbaz, Muzammil and Yoo, Shin}, journal={IEEE Transactions on Software Engineering}, volume={41}, number={5}, pages={507--525}, year={2015}, doi={10.1109/TSE.2014.2372785}}
```

### segura2016metamorphic
Segura, S.; Fraser, G.; Sanchez, A. B.; Ruiz-Cortés, A. *A Survey on Metamorphic Testing.* IEEE TSE 42(9), 805–824, 2016.
- verificado contra: https://api.crossref.org/works/10.1109/TSE.2016.2532875 e resumo via Semantic Scholar · read_level: abstract
- apoia: quando não há oráculo de saída, relações metamórficas são o substituto; base para as variantes perturbadas da suíte (2.2).
- nota: o Crossref grafa "Ruiz-Cortes" sem acento; a forma com acento é a do meu BibTeX e não foi conferida contra a página.
```bibtex
@article{segura2016metamorphic, title={A Survey on Metamorphic Testing}, author={Segura, Sergio and Fraser, Gordon and Sanchez, Ana B. and Ruiz-Cort{\'e}s, Antonio}, journal={IEEE Transactions on Software Engineering}, volume={42}, number={9}, pages={805--824}, year={2016}, doi={10.1109/TSE.2016.2532875}}
```

### schafer2023unittests
Schäfer, M.; Nadi, S.; Eghbali, A.; Tip, F. *An Empirical Evaluation of Using Large Language Models for Automated Unit
Test Generation.* arXiv:2302.06527, 2023 (v4). A página não lista local de publicação.
- verificado contra: https://arxiv.org/abs/2302.06527 · read_level: abstract
- apoia: testes escritos por LLM são uma fonte de critério de aceitação, com o risco de circularidade que o capítulo 6 documenta (2.2).
```bibtex
@misc{schafer2023unittests, title={An Empirical Evaluation of Using Large Language Models for Automated Unit Test Generation}, author={Sch{\"a}fer, Max and Nadi, Sarah and Eghbali, Aryaz and Tip, Frank}, year={2023}, eprint={2302.06527}, archivePrefix={arXiv}}
```

### miranskyy2019testing
Miranskyy, A.; Zhang, L. *On Testing Quantum Programs.* Proc. 41st International Conference on Software Engineering:
New Ideas and Emerging Results (ICSE-NIER), 2019, pp. 57–60. arXiv:1812.09261.
- verificado contra: https://arxiv.org/abs/1812.09261 · read_level: abstract (só as duas primeiras frases foram lidas)
- apoia: testar programas quânticos tem dificuldades próprias; situa o oráculo quântico na engenharia de software (2.2).
```bibtex
@inproceedings{miranskyy2019testing, title={On Testing Quantum Programs}, author={Miranskyy, Andriy and Zhang, Lei}, booktitle={Proceedings of the 41st International Conference on Software Engineering: New Ideas and Emerging Results}, pages={57--60}, year={2019}}
```

### weyuker1982nontestable
Weyuker, E. J. *On Testing Non-Testable Programs.* The Computer Journal 25(4), 465–470, 1982 (1 de novembro).
- verificado contra: https://academic.oup.com/comjnl/article/25/4/465/366384 (resumo na página do editor; texto completo só para assinantes) · read_level: **abstract** (promovido de title-only; o texto completo continua não lido)
- apoia: a suposição de oráculo confiável é muitas vezes irrealista; um programa é "não testável" quando não há oráculo ou conferir a saída exige esforço extraordinário (2.2). Só o que o resumo diz; nada do corpo do artigo.
- **BLOQUEADO POR ACESSO INSTITUCIONAL: vai para a Cris; a biblioteca da PUC-Rio deve ter, e DeepDyve aluga.** Não citar no texto do capítulo até o texto completo ser lido, mesmo com o resumo lido (decisão do autor, mais estrita que a regra de `title-only`). Quatro rotas tentadas, para ninguém repetir: (1) página do editor OUP (resumo sim, texto só para assinante); (2) cópia typeset.io/scispace (vazia); (3) ResearchGate (403); (4) Semantic Scholar, campo de acesso aberto (fechado, sem URL). Um PDF de curso e uma pesquisa de texto completo também não renderam texto legível.
```bibtex
@article{weyuker1982nontestable, title={On Testing Non-Testable Programs}, author={Weyuker, Elaine J.}, journal={The Computer Journal}, volume={25}, number={4}, pages={465--470}, year={1982}, doi={10.1093/comjnl/25.4.465}}
```

## Área 3 — Deriva de API e de biblioteca como causa de falha

### wang2025deprecated
Wang, C.; Huang, K.; Zhang, J.; Feng, Y.; Zhang, L.; Liu, Y.; Peng, X. *LLMs Meet Library Evolution: Evaluating
Deprecated API Usage in LLM-based Code Completion.* arXiv:2406.09834, 2024 (v3 de 2025-02-13); "Accepted by ICSE'25" segundo o campo de comentários.
- verificado contra: https://arxiv.org/abs/2406.09834 · read_level: abstract
- apoia: LLMs de código usam APIs obsoletas porque as bibliotecas mudam mais rápido que o treino (2.3).
```bibtex
@misc{wang2025deprecated, title={LLMs Meet Library Evolution: Evaluating Deprecated API Usage in LLM-based Code Completion}, author={Wang, Chong and Huang, Kaifeng and Zhang, Jian and Feng, Yebo and Zhang, Lyuye and Liu, Yang and Peng, Xin}, year={2024}, eprint={2406.09834}, archivePrefix={arXiv}, note={ICSE 2025 per arXiv comments}}
```

### liu2024codeupdatearena
Liu, Z. L.; Pandit, S.; Ye, X.; Choi, E.; Durrett, G. *CodeUpdateArena: Benchmarking Knowledge Editing on API Updates.*
arXiv:2407.06249, 2024. A página marca "Under Review".
- verificado contra: https://arxiv.org/abs/2407.06249 · read_level: abstract
- apoia: o conhecimento fixo de um modelo não acompanha mudanças de API (2.3).
```bibtex
@misc{liu2024codeupdatearena, title={CodeUpdateArena: Benchmarking Knowledge Editing on API Updates}, author={Liu, Zeyu Leo and Pandit, Shrey and Ye, Xi and Choi, Eunsol and Durrett, Greg}, year={2024}, eprint={2407.06249}, archivePrefix={arXiv}}
```

### wu2024versicode
Wu, T.; Wu, W.; Wang, X.; Xu, K.; Ma, S.; Jiang, B.; Yang, P.; Xing, Z.; Li, Y.-F.; Haffari, G. *VersiCode: Towards
Version-controllable Code Generation.* arXiv:2406.07411, 2024. Sem local listado.
- verificado contra: https://arxiv.org/abs/2406.07411 · read_level: abstract
- apoia: a geração de código ignora a versão da biblioteca; motiva a recuperação versionada do capítulo 3.4 (2.3).
```bibtex
@misc{wu2024versicode, title={VersiCode: Towards Version-controllable Code Generation}, author={Wu, Tongtong and Wu, Weigang and Wang, Xingyu and Xu, Kang and Ma, Suyu and Jiang, Bo and Yang, Ping and Xing, Zhenchang and Li, Yuan-Fang and Haffari, Gholamreza}, year={2024}, eprint={2406.07411}, archivePrefix={arXiv}}
```

### kuhar2025libevolutioneval
Kuhar, S.; Ahmad, W. U.; Wang, Z.; Jain, N.; Qian, H.; Ray, B.; Ramanathan, M. K.; Ma, X.; Deoras, A. *LibEvolutionEval:
A Benchmark and Study for Version-Specific Code Generation.* Proc. NAACL-HLT 2025, Albuquerque, 2025. arXiv:2412.04478.
- verificado contra: https://arxiv.org/abs/2412.04478 · read_level: abstract
- apoia: desenvolvedores usam bibliotecas que mudam rápido, e a geração tem de ser específica de versão (2.3).
```bibtex
@inproceedings{kuhar2025libevolutioneval, title={LibEvolutionEval: A Benchmark and Study for Version-Specific Code Generation}, author={Kuhar, Sachit and Ahmad, Wasi Uddin and Wang, Zijian and Jain, Nihal and Qian, Haifeng and Ray, Baishakhi and Ramanathan, Murali Krishna and Ma, Xiaofei and Deoras, Anoop}, booktitle={Proceedings of NAACL-HLT 2025}, year={2025}}
```

### dig2006apis  — **title-only, não citar no texto**
Dig, D.; Johnson, R. *How do APIs evolve? A story of refactoring.* Journal of Software Maintenance and Evolution:
Research and Practice 18(2), 83–107, 2006.
- verificado contra: https://api.crossref.org/works/10.1002/smr.328 (metadados; resumo ausente no Semantic Scholar) · read_level: title-only
- apoiaria: a evolução de APIs de bibliotecas é majoritariamente refatoração, causa clássica de quebra de clientes. Ler antes de citar.
```bibtex
@article{dig2006apis, title={How do {APIs} evolve? {A} story of refactoring}, author={Dig, Danny and Johnson, Ralph}, journal={Journal of Software Maintenance and Evolution: Research and Practice}, volume={18}, number={2}, pages={83--107}, year={2006}, doi={10.1002/smr.328}}
```

## Área 4 — Benchmarks de geração de código e de circuitos quânticos

### austin2021mbpp
Austin, J.; Odena, A.; Nye, M.; Bosma, M.; Michalewski, H.; Dohan, D.; Jiang, E.; Cai, C.; Terry, M.; Le, Q.; Sutton, C.
*Program Synthesis with Large Language Models.* arXiv:2108.07732, 2021. Sem local listado.
- verificado contra: https://arxiv.org/abs/2108.07732 · read_level: abstract
- apoia: benchmarks gerais de síntese de programas (MBPP) avaliados por testes (2.4).
```bibtex
@misc{austin2021mbpp, title={Program Synthesis with Large Language Models}, author={Austin, Jacob and Odena, Augustus and Nye, Maxwell and Bosma, Maarten and Michalewski, Henryk and Dohan, David and Jiang, Ellen and Cai, Carrie and Terry, Michael and Le, Quoc and Sutton, Charles}, year={2021}, eprint={2108.07732}, archivePrefix={arXiv}}
```

### jimenez2024swebench
Jimenez, C. E.; Yang, J.; Wettig, A.; Yao, S.; Pei, K.; Press, O.; Narasimhan, K. *SWE-bench: Can Language Models Resolve
Real-World GitHub Issues?* ICLR 2024. arXiv:2310.06770.
- verificado contra: https://arxiv.org/abs/2310.06770 · read_level: abstract
- apoia: avaliação em tarefas reais de engenharia de software por testes executáveis (2.4).
```bibtex
@inproceedings{jimenez2024swebench, title={{SWE-bench}: Can Language Models Resolve Real-World {GitHub} Issues?}, author={Jimenez, Carlos E. and Yang, John and Wettig, Alexander and Yao, Shunyu and Pei, Kexin and Press, Ofir and Narasimhan, Karthik}, booktitle={The Twelfth International Conference on Learning Representations (ICLR)}, year={2024}}
```

### vishwakarma2024qiskithumaneval
Vishwakarma, S.; Harkins, F.; Golecha, S.; Bajpe, V. S.; Dupuis, N.; Buratti, L.; Kremer, D.; Faro, I.; Puri, R.;
Cruz-Benito, J. *Qiskit HumanEval: An Evaluation Benchmark For Quantum Code Generative Models.* arXiv:2406.14712, 2024.
Sem local listado.
- verificado contra: https://arxiv.org/abs/2406.14712 (resumo) e https://arxiv.org/html/2406.14712 (texto, seções consultadas) · read_level: abstract + seções do texto completo
- apoia: **existe** benchmark público de geração de código Qiskit: 101 tarefas (o resumo diz "mais de 100"), testes por execução; as soluções foram revisadas por um painel de especialistas, e o artigo não descreve verificação independente sistemática (2.4).
```bibtex
@misc{vishwakarma2024qiskithumaneval, title={Qiskit HumanEval: An Evaluation Benchmark For Quantum Code Generative Models}, author={Vishwakarma, Sanjay and Harkins, Francis and Golecha, Siddharth and Bajpe, Vishal Sharathchandra and Dupuis, Nicolas and Buratti, Luca and Kremer, David and Faro, Ismael and Puri, Ruchir and Cruz-Benito, Juan}, year={2024}, eprint={2406.14712}, archivePrefix={arXiv}}
```

### guo2025quanbench
Guo, X.; Wang, M.; Zhao, J. *QuanBench: Benchmarking Quantum Code Generation with Large Language Models.* arXiv:2510.16779,
2025; "accepted by ASE 2025" segundo a página.
- verificado contra: https://arxiv.org/abs/2510.16779 (resumo) e https://arxiv.org/html/2510.16779v1 (seções consultadas) · read_level: abstract + seções do texto completo
- apoia: 44 tarefas Qiskit, pontuação por Pass@K e fidelidade de processo; precisão geral abaixo de 40%; falhas comuns incluem **uso de API desatualizada** (apoia 2.3 no domínio quântico); critica o Qiskit HumanEval como focado em conformidade de API (2.4).
```bibtex
@misc{guo2025quanbench, title={QuanBench: Benchmarking Quantum Code Generation with Large Language Models}, author={Guo, Xiaoyu and Wang, Minggu and Zhao, Jianjun}, year={2025}, eprint={2510.16779}, archivePrefix={arXiv}, note={ASE 2025 per arXiv comments}}
```

### yang2024qcircuitbench
Yang, R.; Wang, Z.; Gu, Y.; Chen, T.; Liang, Y.; Li, T. *QCircuitBench: A Large-Scale Dataset for Benchmarking Quantum
Algorithm Design* (publicado como QCircuitNet em v1). arXiv:2410.07961, 2024 (v3 de 2025-12-16). A página não lista local.
- verificado contra: https://arxiv.org/abs/2410.07961 · read_level: abstract
- apoia: 3 conjuntos de tarefas, 25 algoritmos, 120.290 pontos de dados, validação automática; mostra que LLMs repetem erros consistentes (2.4). **Não li como as referências são verificadas.**
- nota: a busca devolveu também uma página de pôster do NeurIPS 2025 com este nome; não a abri.
```bibtex
@misc{yang2024qcircuitbench, title={QCircuitBench: A Large-Scale Dataset for Benchmarking Quantum Algorithm Design}, author={Yang, Rui and Wang, Ziruo and Gu, Yuntian and Chen, Tianyi and Liang, Yitao and Li, Tongyang}, year={2024}, eprint={2410.07961}, archivePrefix={arXiv}}
```

### dupuis2024qiskitcodeassistant
Dupuis, N.; Buratti, L.; Vishwakarma, S.; Viudes Forrat, A.; Kremer, D.; Faro, I.; Puri, R.; Cruz-Benito, J. *Qiskit Code
Assistant: Training LLMs for generating Quantum Computing Code.* arXiv:2405.19495, 2024. Sem local listado.
- verificado contra: https://arxiv.org/abs/2405.19495 · read_level: abstract
- apoia: código quântico é escasso e o campo muda rápido o bastante para exigir atualização frequente dos dados (apoia 2.3 no domínio quântico); modelo ajustado a Qiskit e avaliado em benchmark estilo HumanEval (2.4).
```bibtex
@misc{dupuis2024qiskitcodeassistant, title={Qiskit Code Assistant: Training LLMs for generating Quantum Computing Code}, author={Dupuis, Nicolas and Buratti, Luca and Vishwakarma, Sanjay and Viudes Forrat, Aitana and Kremer, David and Faro, Ismael and Puri, Ruchir and Cruz-Benito, Juan}, year={2024}, eprint={2405.19495}, archivePrefix={arXiv}}
```

### merilehto2026review
Merilehto, J. *Generative AI for Quantum Circuits and Quantum Code: A Technical Review and Taxonomy.* arXiv:2603.16216,
2026-03-17. Preprint de autor único, sem local listado.
- verificado contra: https://arxiv.org/abs/2603.16216 · read_level: **texto completo, pelo HTML (arxiv.org/html/2603.16216v1), por resumidor com perguntas dirigidas** (o PDF era ilegível para a ferramenta; as seções 1, 4–7 foram citadas nas respostas). Não li o artigo diretamente.
- apoia: panorama de 13 sistemas e 5 conjuntos de dados (revisão de escopo de jan.–fev. de 2026); nenhum reporta avaliação ponta a ponta em hardware; não descreve verificação independente das referências de nenhum dos conjuntos (limites no resultado da área 4 acima). Fonte secundária, preprint de um autor, triagem por um único revisor: tratar com cautela.
```bibtex
@misc{merilehto2026review, title={Generative AI for Quantum Circuits and Quantum Code: A Technical Review and Taxonomy}, author={Merilehto, Juhani}, year={2026}, eprint={2603.16216}, archivePrefix={arXiv}}
```

## Candidatos a ler (não citar no texto até ler)

- **dig2006apis**: `title-only`. **BLOQUEADO POR ACESSO INSTITUCIONAL: vai para a Cris** (biblioteca da PUC-Rio / acesso
  Wiley). Quatro rotas tentadas, todas sem texto, para ninguém repetir: (1) Wiley, DOI e página de resumo (403 nas
  duas); (2) Semantic Scholar (sem resumo, sem PDF aberto); (3) cópia em PDF de um site de curso da Kent State (binário
  ilegível para a ferramenta); (4) IDEALS/Illinois (403). Uma busca afirma que mais de 80% das mudanças que quebram são refatorações; **isso
  veio de resumo de busca, não foi aberto por mim, e não pode ser usado**. O artigo de 2005 (ICSM, "The Role of
  Refactorings in API Evolution") é um trabalho anterior e diferente: lê-lo não torna este lido.
- **QCircuitEval** (https://conductorquantum.com/qcircuiteval): aparece num resultado de busca com a descrição "código aberto,
  Qiskit/Cirq/PennyLane/CUDA-Q, verificação de comportamento contra um contrato versionado". **Não abri a página** e não
  achei listagem no arXiv; não é entrada verificada.
- As **fontes primárias** dos conjuntos listados em `merilehto2026review` (quantum-circuits-8k, graph-data-quantum-rl,
  QASMBench, QuantumLLMInstruct) e o método de verificação do QCircuitBench: a revisão é secundária e diz o que **ela**
  não descreve; só as fontes dizem o que os autores fizeram. Ler antes de afirmar qualquer ausência.

## Excluído por falha de verificação

- Uma entrada sobre teste baseado em propriedades de programas Q# (Honarvar et al.) foi **excluída**: o DOI que eu
  lembrava (10.1145/3387940.3392228) resolve no Crossref para um artigo sem relação ("Linecept: An Early Prototype of a
  Timeline-Based Design Coordination Tool"). Não foi encontrada a referência correta nesta sessão.
