# CI Integration Guide

Best practices for integrating `pgextwin` CLI 1.0 (`{{CLI_RELEASE_VERSION}}`) into Windows CI/CD pipelines for reproducible package acquisition and verification.

## 1. Pin Explicit Filter Flags

Always specify `--origin`, `--pg`, and `--arch` explicitly in CI jobs so pipeline runs remain deterministic:

```powershell
pgextwin --version
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output ci_pg17_x64 --json
```

- Use a fresh `--output DIR` folder name per job using only ASCII letters/digits, hyphens (`-`), and underscores (`_`) (no Windows reserved device names).

## 2. Enforce `pgextwin verify` as a Mandatory Pipeline Gate

Run `pgextwin verify DIR --json` immediately after downloading and abort the pipeline on any non-zero exit code:

```powershell
$verifyOut = pgextwin verify ci_pg17_x64 --json
if ($LASTEXITCODE -ne 0) {
    Write-Error "Verification failed; stopping CI pipeline."
    exit 1
}
$verifyOut | Out-File -Encoding utf8 ci-verify-report.json
```

## 3. Archive Verification Evidence

Upload `ci-verify-report.json` alongside the downloaded folder's saved receipt and signed feed proof as CI build artifacts (see API Reference: `{{API_REFERENCE_URL}}` and Quality Assurance Guide: `{{WEBSITE_QA_EN_URL}}`).
