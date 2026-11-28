output "url" {
  description = "Public URL of the demo."
  value       = google_cloud_run_v2_service.qcagent.uri
}

output "image" {
  description = "Image the service runs."
  value       = local.image
}

output "custom_url" {
  description = "Custom-domain URL (works once the managed certificate is issued, 15-60 min after apply)."
  value       = local.domain_enabled ? "https://${var.custom_domain}" : null
}
