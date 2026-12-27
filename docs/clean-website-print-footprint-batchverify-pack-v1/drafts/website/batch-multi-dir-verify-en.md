# Batch Multi-Directory Offline Verification Sweep Guide

Last updated: {{LAST_UPDATED_DATE}}

Teams maintaining multiple staged bundles side by side—such as separate directories for PostgreSQL `15`–`19`, `x64`/`x86`, and `standalone` tools—often need to verify every archived folder in a single pass. This guide shows how to run a clean batch verification sweep using `pgextwin verify`.

## How `pgextwin verify` Operates per Directory

`pgextwin verify DIR` checks one complete staging directory against its completion receipt and signed catalog feed proof (`pgextwin.catalog.feed/v1`) with no architecture filter and no network access. To verify multiple bundles, iterate over each staging directory individually and capture each exit status and `--json` result.

## Example PowerShell Multi-Directory Verification Loop

```powershell
$root = "C:\pgextwin-archive"
Get-ChildItem -Path $root -Directory | ForEach-Object {
    $dir = $_.FullName
    $report = Join-Path "C:\pgextwin-reports" ("verify-" + $_.Name + ".json")
    pgextwin verify $dir --json | Set-Content -Encoding utf8 $report
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Verification failed for: $dir"
    }
}
```

## Investigating Any Failing Directory

If any folder fails during a batch sweep:

1. Do **not** overwrite or repair files inside the failing directory in place.
2. Inspect the saved per-directory `--json` report to identify missing or altered files (for example due to antivirus quarantine or partial media copy).
3. Re-stage into a brand-new ASCII `--output DIR` (no Windows reserved device names) or restore from a verified read-only archive, then re-run `pgextwin verify DIR`.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
