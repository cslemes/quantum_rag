# Hosted demo of qcagent: the web UI, the verifier and the pinned Qdrant index run on Cloud Run
# (CPU only, scale to zero); generation goes to a RunPod Serverless GPU endpoint. See README.md.

locals {
  services = [
    "run.googleapis.com",
    "artifactregistry.googleapis.com",
    "secretmanager.googleapis.com",
  ]
  image = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.qcagent.repository_id}/qcagent-web:${var.image_tag}"
}

resource "google_project_service" "apis" {
  for_each           = toset(local.services)
  service            = each.value
  disable_on_destroy = false
}

# The repository was created by hand before this configuration existed; import it instead of
# recreating it (Terraform >= 1.5).
import {
  to = google_artifact_registry_repository.qcagent
  id = "projects/${var.project_id}/locations/${var.region}/repositories/qcagent"
}

resource "google_artifact_registry_repository" "qcagent" {
  repository_id = "qcagent"
  location      = var.region
  format        = "DOCKER"
  description   = "TCC qcagent hosted image"
  labels        = var.labels

  # Storage is the only standing cost: keep the two newest images, drop the rest.
  cleanup_policies {
    id     = "keep-two-newest"
    action = "KEEP"
    most_recent_versions {
      keep_count = 2
    }
  }
  cleanup_policies {
    id     = "delete-older"
    action = "DELETE"
    condition {
      tag_state = "ANY"
    }
  }

  depends_on = [google_project_service.apis]
}

# The RunPod API key lives in Secret Manager. Terraform creates the secret but NOT its value, so
# the key never enters the Terraform state; add the value with `gcloud secrets versions add`
# (README.md, step 3).
resource "google_secret_manager_secret" "runpod_api_key" {
  secret_id = "runpod-api-key"
  labels    = var.labels

  replication {
    auto {}
  }

  depends_on = [google_project_service.apis]
}

# Dedicated runtime identity: it can read this one secret and nothing else.
resource "google_service_account" "qcagent_run" {
  account_id   = "qcagent-run"
  display_name = "qcagent Cloud Run runtime"
}

resource "google_secret_manager_secret_iam_member" "run_reads_runpod_key" {
  secret_id = google_secret_manager_secret.runpod_api_key.id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.qcagent_run.email}"
}

resource "google_cloud_run_v2_service" "qcagent" {
  name                = "qcagent"
  location            = var.region
  ingress             = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false
  labels              = var.labels

  template {
    service_account                  = google_service_account.qcagent_run.email
    timeout                          = "900s" # a cold RunPod worker can take ~3 min on the first call
    max_instance_request_concurrency = 8

    scaling {
      min_instance_count = 0 # nothing runs (and nothing is billed) while idle
      max_instance_count = var.max_instances
    }

    containers {
      image = local.image

      ports {
        container_port = 8080
      }

      resources {
        limits = {
          cpu    = var.cpu
          memory = var.memory
        }
        cpu_idle          = true # CPU billed only while a request is being served
        startup_cpu_boost = true
      }

      env {
        name  = "RUNPOD_QWENISKIT_BASE_URL"
        value = var.runpod_base_url
      }
      env {
        name  = "RUNPOD_QWENISKIT_HEALTH_URL"
        value = var.runpod_health_url
      }
      env {
        name  = "RUN_LIMIT_PER_HOUR"
        value = tostring(var.run_limit_per_hour)
      }
      env {
        name = "RUNPOD_API_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.runpod_api_key.secret_id
            version = "latest"
          }
        }
      }

      startup_probe {
        tcp_socket {
          port = 8080
        }
        initial_delay_seconds = 5
        period_seconds        = 5
        failure_threshold     = 24 # Qdrant restore + app start, up to ~2 min
      }
    }
  }

  depends_on = [
    google_project_service.apis,
    google_secret_manager_secret_iam_member.run_reads_runpod_key,
  ]

  lifecycle {
    # The API reports a service-level scaling block this configuration never sets (scaling lives
    # in the template); without this every plan shows a no-op change.
    ignore_changes = [scaling]
  }
}

# Public demo: anyone with the URL can open it (the hourly run limit caps GPU spend).
resource "google_cloud_run_v2_service_iam_member" "public" {
  name     = google_cloud_run_v2_service.qcagent.name
  location = google_cloud_run_v2_service.qcagent.location
  role     = "roles/run.invoker"
  member   = "allUsers"
}
