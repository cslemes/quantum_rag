output "url" {
  description = "Public URL of the demo."
  value       = google_cloud_run_v2_service.qcagent.uri
}

output "image" {
  description = "Image the service runs."
  value       = local.image
}
