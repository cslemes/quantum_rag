# Run Terraform for deploy/gcp with the credentials it needs, for this process only:
#   - Google: a short-lived access token of the ACTIVE gcloud account (not the Application Default
#     Credentials, which may belong to another account);
#   - Cloudflare: CLOUDFLARE_API_TOKEN read from the project's .env.
# Nothing is written to disk or printed.
#
#   .\tf.ps1 plan
#   .\tf.ps1 apply
param([Parameter(ValueFromRemainingArguments = $true)] [string[]] $TfArgs)

$ErrorActionPreference = "Stop"
$envFile = Join-Path $PSScriptRoot "..\..\.env"

$env:GOOGLE_OAUTH_ACCESS_TOKEN = (gcloud auth print-access-token)
if (-not $env:GOOGLE_OAUTH_ACCESS_TOKEN) { throw "gcloud auth print-access-token returned nothing; run 'gcloud auth login'" }

$line = Get-Content $envFile | Where-Object { $_ -match '^CLOUDFLARE_API_TOKEN=' } | Select-Object -First 1
if (-not $line) { throw "CLOUDFLARE_API_TOKEN not found in $envFile" }
$env:CLOUDFLARE_API_TOKEN = $line.Split('=', 2)[1].Trim().Trim('"')

try {
    terraform @TfArgs
} finally {
    Remove-Item Env:GOOGLE_OAUTH_ACCESS_TOKEN, Env:CLOUDFLARE_API_TOKEN -ErrorAction SilentlyContinue
}
