# Auditoria offline do conjunto principal — 19/11/2026

Resultado: **2400 pedidos admitidos**, 100 por contrato, 600 por grupo, com 200 pedidos originais do piloto e 2200 novos. Sem deficits e sem falhas da auditoria. Os 2200 novos pedidos ainda nao possuem respostas coletadas do professor.

## Evidencias
- Pool bruto: 9931; candidatos unicos: 9720; 211 repeticoes identicas removidas e contabilizadas.
- 24 contratos; R01 enumerado integralmente (3031 parametros), demais contratos com 300 tentativas deterministicas cada.
- 4330 verificacoes de referencia independente; 3910815 comparacoes funcionais.
- Rejeicoes: {"quota_full": 5590, "functional_duplicate": 1770, "benchmark_overlap": 160}. Quota cheia significa candidato excedente nao submetido a verificacao de referencia.
- Duracao da auditoria: 693.55 segundos, fora a geracao do pool.
- 110 testes aprovados em 117.72 s; Ruff aprovado.
- Hashes de fontes e artefatos reconferidos depois da execucao. Os 200 pedidos originais do piloto foram comparados campo a campo e permanecem intactos.
- SHA256 de admitted.jsonl: b21c9595d4a3adcb9120d8c1018cb988988996d46eeabdbe0dcacfe4030e627d.

## Escopo e limites
Estados puros e isometrias parciais sobre entradas computacionais, ate oito qubits. Comparacoes incluem renomeacoes/injecoes de fios, espectadores zero ou identidade e dominios iguais/aninhados, com uma fase global coerente. Nao certificam mudancas arbitrarias de base, canais ou distribuicoes.

A verificacao de instancias nao substitui a exclusao de esquemas completos reservados. Estado final: needs_schema_review; ready_for_paid_collection=false. Os 2400 sao pedidos admitidos offline, nao um dataset principal com 2400 solucoes verificadas. Nao houve treinamento nem inferencia do aluno no teste final.

## Correcoes e rastreabilidade
A primeira execucao foi interrompida e preservada em results/composition-main-offline-v1, sem relatorio final. O pool continha 211 IDs repetidos; a sequencia de angulos era artificialmente sincronizada entre contratos e gerava comparacoes excessivas. O gerador v2 remove repeticoes identicas com contagem explicita, bloqueia conflitos de conteudo e usa angulos escalares deterministas por contrato/indice/largura. A tolerancia e a comparacao funcional permanecem iguais. Nenhum caso foi selecionado por resposta do professor.

## Pendencias antes da coleta principal
1. Revisao completa dos esquemas reservados B e familias C.
2. Recalibracao lexical usando desenvolvimento; nao usar texto final para ajuste.
3. Integracao do coletor principal com despacho por schema_id e orcamento cumulativo duravel.
4. Definicao do split interno e preparacao do lote de calibracao de 96 pedidos.

Nao houve novas chamadas pagas nesta etapa. Gasto confirmado permanece USD 0.049404026; contabilizacao conservadora USD 0.121094778 do teto autorizado de USD 10.

## Artefatos
- results/composition-main-offline-v2/admitted.jsonl
- results/composition-main-offline-v2/audit.json
- results/composition-main-offline-v2/generation.json
- results/composition-main-offline-v2/verification.json
- results/composition-main-offline-v2/candidates.jsonl
