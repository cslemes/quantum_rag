# Custom domain: Google must know the apex is ours (Search Console TXT), then Cloud Run maps the
# hostname and issues a managed certificate. The CNAME must stay DNS-only (not proxied) for that.

locals {
  domain_enabled = var.custom_domain != ""
  apex           = join(".", slice(split(".", var.custom_domain), length(split(".", var.custom_domain)) - 2, length(split(".", var.custom_domain))))
  subdomain      = trimsuffix(var.custom_domain, ".${local.apex}")
}

resource "cloudflare_record" "google_site_verification" {
  count   = var.google_site_verification != "" ? 1 : 0
  zone_id = var.cloudflare_zone_id
  name    = "@"
  type    = "TXT"
  content = var.google_site_verification
  ttl     = 300
  comment = "Google Search Console ownership (Cloud Run domain mapping)"
}

resource "google_cloud_run_domain_mapping" "qcagent" {
  count    = local.domain_enabled ? 1 : 0
  location = var.region
  name     = var.custom_domain

  metadata {
    namespace = var.project_id
    labels    = var.labels
  }

  spec {
    route_name = google_cloud_run_v2_service.qcagent.name
  }

  depends_on = [cloudflare_record.google_site_verification]
}

resource "cloudflare_record" "qcagent" {
  count   = local.domain_enabled ? 1 : 0
  zone_id = var.cloudflare_zone_id
  name    = local.subdomain
  type    = "CNAME"
  content = "ghs.googlehosted.com"
  proxied = false # Google issues the certificate; a proxied record would hide it
  ttl     = 300
  comment = "qcagent demo on Cloud Run (managed by Terraform in deploy/gcp)"
}
