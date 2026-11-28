# Deploy da demonstração no Google Cloud (Terraform)

Interface, verificador e índice Qdrant fixado rodam no **Cloud Run** (CPU, escala até zero). A geração vai para um endpoint **RunPod Serverless** com o modelo `cslemes/qweniskit-coder-1.5b-merged` (vLLM, bf16).

```
navegador ──► Cloud Run (qcagent-web)            ──► RunPod Serverless (GPU)
              UI + verificador + Qdrant (1020 pts)     qweniskit-coder-1.5b-merged
```

## Credenciais

Use `.	f.ps1 <comando>` no lugar de `terraform <comando>`: o script passa ao Terraform um token temporário da conta ativa do `gcloud` (as Application Default Credentials podem ser de outra conta) e o `CLOUDFLARE_API_TOKEN` do `.env`, só para aquela execução.

## Passos

1. **Imagem.** Construir e enviar ao Artifact Registry (o repositório `qcagent` é criado/importado pelo Terraform):
   ```bash
   docker build -f Dockerfile.cloudrun -t us-central1-docker.pkg.dev/puc-classroom-sync/qcagent/qcagent-web:v1 .
   gcloud auth configure-docker us-central1-docker.pkg.dev
   docker push us-central1-docker.pkg.dev/puc-classroom-sync/qcagent/qcagent-web:v1
   ```
2. **Variáveis.** `cp terraform.tfvars.example terraform.tfvars` e preencher o id do endpoint RunPod.
3. **Segredo.** Criar o segredo e adicionar a chave do RunPod (a chave nunca entra no estado do Terraform):
   ```bash
   terraform init
   terraform apply -target=google_secret_manager_secret.runpod_api_key
   gcloud secrets versions add runpod-api-key --data-file=- --project puc-classroom-sync   # cole a chave, Ctrl+D
   ```
4. **Deploy.**
   ```bash
   .\tf.ps1 plan
   .\tf.ps1 apply
   .\tf.ps1 output url
   ```

Nova versão da aplicação: construir e enviar com outra tag (`v2`), `terraform apply -var image_tag=v2`.

## Custos

- Cloud Run: escala até zero e cobra CPU só durante requisições (`cpu_idle = true`); o uso de uma avaliação cabe no nível grátis.
- Artifact Registry: armazenamento da imagem (a política de limpeza mantém só as 2 mais recentes).
- RunPod: segundos de GPU por execução. A URL é pública; `run_limit_per_hour` (30) limita o gasto.
- Para desligar tudo: `terraform destroy` (as APIs continuam habilitadas).

## Domínio próprio (qweniskit.cris.run)

1. Verificar a posse de `cris.run` no Google: `gcloud domains verify cris.run` (Search Console, verificação por registro TXT).
2. Colocar o valor no `terraform.tfvars`: `google_site_verification = "google-site-verification=..."` e rodar `.\tf.ps1 apply -target=cloudflare_record.google_site_verification`; clicar em Verificar no Search Console.
3. `.\tf.ps1 apply`: cria o mapeamento no Cloud Run e o CNAME `qweniskit` → `ghs.googlehosted.com` (sem proxy). O certificado gerenciado leva de 15 a 60 min.
