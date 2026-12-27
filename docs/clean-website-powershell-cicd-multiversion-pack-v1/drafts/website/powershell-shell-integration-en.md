# PowerShell and Shell Integration Guide

This guide shows practical patterns for invoking **pgextwin** reliably from Windows PowerShell, PowerShell 7, and Command Prompt scripts without breaking JSON parsing or directory safety rules.

## Handling `--json` Output and Exit Codes in PowerShell

Always check `$LASTEXITCODE` before parsing `--json` output, and configure UTF-8 output encoding when redirecting files:

```powershell
$OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$raw = pgextwin list --pg 17 --arch x64 --json
if ($LASTEXITCODE -ne 0) {
    throw "pgextwin list failed with exit code $LASTEXITCODE"
}
$catalog = $raw | ConvertFrom-Json
```

## Generating Safe `--output DIR` Folder Names

Under the CLI 1.0 contract, `--output DIR` must be a **new** folder name composed strictly of ASCII letters, digits, hyphens (`-`), or underscores (`_`) inside an existing parent directory, avoiding Windows reserved device names:

```powershell
$parent = "C:\pgextwin_staging"
New-Item -ItemType Directory -Force -Path $parent | Out-Null

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$stageDir = Join-Path $parent "pg17_x64_$stamp"

pgextwin download --all --origin central --pg 17 --arch x64 --output $stageDir --json
if ($LASTEXITCODE -ne 0) {
    throw "pgextwin download failed"
}

pgextwin verify $stageDir --json
if ($LASTEXITCODE -ne 0) {
    throw "pgextwin verify failed"
}
```

## Command Prompt (`cmd.exe`) Pattern

When calling `pgextwin` from batch scripts, guard every step with `if errorlevel 1`:

```bat
pgextwin download <NAME> --pg 17 --arch x64 --output .\stage_pg17_x64 --json
if errorlevel 1 exit /b 1

pgextwin verify .\stage_pg17_x64 --json
if errorlevel 1 exit /b 1
```

## Non-Invasive Scripting Boundary

`pgextwin` never installs, upgrades, or uninstalls packages and never modifies PostgreSQL or Windows services. Keep file copying, service restarts, and SQL execution in separate, audited deployment scripts that run only after `pgextwin verify` exits with `0`.

## Related Guides

- CI/CD pipeline integration patterns: `{{CICD_PIPELINE_GUIDE_URL}}`
- Managing multiple PostgreSQL versions on Windows: `{{MULTI_VERSION_PG_GUIDE_URL}}`
- Exit status and JSON output contract: `{{EXIT_STATUS_JSON_GUIDE_URL}}`
- CLI and API reference: `{{CLI_REFERENCE_GUIDE_URL}}`
