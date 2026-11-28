variable "project_id" {
  description = "GCP project that hosts the demo."
  type        = string
  default     = "puc-classroom-sync"
}

variable "region" {
  description = "Region for Cloud Run and Artifact Registry."
  type        = string
  default     = "us-central1"
}

variable "image_tag" {
  description = "Tag of qcagent-web in the Artifact Registry repository (built from Dockerfile.cloudrun)."
  type        = string
  default     = "v1"
}

variable "runpod_base_url" {
  description = "OpenAI-compatible URL of the RunPod Serverless endpoint: https://api.runpod.ai/v2/<id>/openai/v1"
  type        = string
}

variable "runpod_health_url" {
  description = "Health URL of the same endpoint: https://api.runpod.ai/v2/<id>/health"
  type        = string
}

variable "run_limit_per_hour" {
  description = "Generation runs allowed per hour (the URL is public; each run spends RunPod GPU time)."
  type        = number
  default     = 30
}

variable "max_instances" {
  description = "Upper bound on Cloud Run instances. 1 keeps the hourly run limit global."
  type        = number
  default     = 1
}

variable "cpu" {
  description = "vCPUs per instance."
  type        = string
  default     = "2"
}

variable "memory" {
  description = "Memory per instance (UI + Qiskit sandbox workers + Qdrant + embedding models)."
  type        = string
  default     = "4Gi"
}

variable "labels" {
  description = "Labels applied to every labelable resource."
  type        = map(string)
  default = {
    project = "qcagent"
    purpose = "tcc-demo"
  }
}

variable "custom_domain" {
  description = "Hostname that serves the demo (a CNAME in the Cloudflare zone). Empty disables it."
  type        = string
  default     = "qweniskit.cris.run"
}

variable "cloudflare_zone_id" {
  description = "Cloudflare zone id of the custom domain's apex (cris.run)."
  type        = string
  default     = "8387031ff63ecdf9300cdd1aa5aad49d"
}

variable "google_site_verification" {
  description = "TXT value from Search Console (google-site-verification=...) proving ownership of the apex domain to Google; required once for the Cloud Run domain mapping."
  type        = string
  default     = ""
}
