# Treinador com divisao congelada

train_qlora.py recebe --frozen-split e --frozen-split-sha256 juntos. Exige todos os IDs exatos, sem duplicacao/sobreposicao/faltantes/extras. main_ recusa sorteio historico. Qualquer exclusao por comprimento bloqueia o modo congelado. Identidade do split no manifesto e split.json. Validacao antes dos imports CUDA.

27 testes passaram, revisao sem problemas criticos/importantes. Menor adiado: smoke registra IDs de origem e smoke=true, mas nao os64/8 selecionados. Decisao: exigir hash explicito vincula o arquivo ao pacote selado; hash incorreto impede o treino e exige corrigir a chamada.

Ultimo snapshot: remainder1647/2104 aceitos,1678respostas,31rejeicoes,USD1.140152965 contabilizados no lote. Com piloto200+calibracao96 sao1943 solucoes verificadas; conjunto ainda nao liquidado. quantum-main-remainder-v2 e quantum-main-finalize-v1 ativos; tetoGLOBALUSD10. Nenhum treino iniciado.

RTX3070 total8192MiB/livre4762MiB na consulta. qcagent-train:latest existe. Cache Docker hf-cache contem model.safetensors e tokenizer em hub/models--Qwen--Qwen2.5-Coder-1.5B-Instruct/snapshots/2e1fd397ee46e1388853d2af2c993145b0f1098a. Integridade/carregamento ainda nao verificados. Nao inicializar de ft-v2 merged.

Original D:/Projects/Quantum-RAG/runs/ft-v2/manifest.json confirma baseQwen2.5-Coder-1.5B-Instruct,max_len12288,n_train2273,n_val122,lr0.0002,r16,alpha32,epochs2. Novo limite exige medir prompts reais.

Pendentes: concluir coleta/consolidacao; exportador de composicao usando attempt1_messages com planner-base/retriever reais e identidade fixa; validar ambiente/indice; preflightcomprimentos; smokeGPU; novo adapter com split2280/120. Exportador historico exige registry/familias antigas. protocol.yaml ainda draft com bindings vazios. Nenhuma inferencia no benchmark final.
