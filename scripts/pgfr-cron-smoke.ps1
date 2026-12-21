# The Private runner only. No legacy URL, extraction, or preinstalled library fallback.
function Install-PgfrLockedCron {
    [CmdletBinding()]
    param([string]$PgRoot,[int]$PostgreSqlMajor,[Collections.Generic.List[string]]$InstalledFiles)
    . (Join-Path $PSScriptRoot 'pgfr-context-bridge.ps1')
    Assert-PgfrSmokeContext -Layer isolated-smoke
    $stage = [Environment]::GetEnvironmentVariable('PGFR_CRON_STAGE','Process')
    if ([string]::IsNullOrEmpty($stage) -or -not [IO.Path]::IsPathFullyQualified($stage) -or
        [IO.Path]::GetFileName($stage) -cne 'pgfr-cron-lane') { throw 'Verified pgfr dependency stage is not bridged' }
    $m = Get-Content -LiteralPath (Join-Path $stage 'PGCRON-DEPENDENCY.json') -Raw | ConvertFrom-Json -AsHashtable
    if ($m.pgMajor -ne $PostgreSqlMajor -or $m.providerRun -ne 50730036850 -or $m.providerAttempt -ne 1 -or
        $m.scope -cne 'PRIVATE_UNSIGNED_NOT_FOR_RELEASE' -or $m.dependencyLockSHA256 -cne 'dace308bebf664974346612baa72ad2c86c060a85b9be9373cb1d5a09694f60d') {
        throw "Staged pg_cron is not the locked original for this PG lane"
    }
    if ($m.files.Count -ne 10) { throw 'Unexpected number of pg_cron dependency installation files' }
    foreach ($f in $m.files.Keys) {
        if ($f -cnotmatch '^(lib/pg_cron\.dll|share/extension/pg_cron(\.control|--[0-9.-]+\.sql))$') { throw "Unexpected dependency path: $f" }
        $dest=Join-Path $PgRoot $f
        if (Test-Path -LiteralPath $dest) { throw "Dependency already installed, refusing reuse: $f" }
        $source=Join-Path $stage $f
        $actual=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($actual -cne $m.files[$f]) { throw "Locked dependency changed before loading: $f" }
    }
    foreach ($f in $m.files.Keys) {
        $dest=Join-Path $PgRoot $f
        [System.IO.File]::Copy((Join-Path $stage $f),$dest,$false)
        $InstalledFiles.Add($dest)
        if ((Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLowerInvariant() -cne $m.files[$f]) {
            throw "Copied pg_cron dependency did not retain original bytes: $f"
        }
    }
    Write-Host "PGFR_LOCKED_CRON_USED RUN=$($m.providerRun) ARTIFACT=$($m.artifactId) PG=$($m.pgMajor) ZIP_SHA=$($m.originalZipSHA256) DLL_SHA=$($m.nativeSHA256)"
}
