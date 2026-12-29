[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [int]$Major,

    [Parameter(Mandatory = $false)]
    [string]$ChocolateyPackage = '',

    [Parameter(Mandatory = $false)]
    [string]$ChocolateyVersion = '',

    [Parameter(Mandatory = $true)]
    [int]$TestPort
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $false

# Staging PostgreSQL acquisition via verified versions.json + EDB ZIP
# auto-resolution (proven in Run 52443275559 for PG15-19; staging #1903).
# Enforces versions.json + versions.rss cross-check, mandatory .sha256
# sidecar and ZIP SHA-256 verification, default rejection of supported:false
# (EOL) majors, and explicit logging of resolved version and SHA-256.
# Legacy Chocolatey .exe and hardcoded fallback tables are removed.
$resolver = Join-Path $PSScriptRoot 'resolve-postgresql.ps1'
if (-not (Test-Path -LiteralPath $resolver -PathType Leaf)) {
    throw "resolve-postgresql.ps1 not found next to install-postgresql.ps1."
}

$baseTemp = if ($env:RUNNER_TEMP) { $env:RUNNER_TEMP } else { [IO.Path]::GetTempPath() }
$dest = Join-Path $baseTemp ("pg-auto-$Major-" + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $dest -Force | Out-Null
$receiptPath = Join-Path $dest 'receipt.json'

& $resolver download --major $Major --dest-dir $dest --receipt $receiptPath
if ($LASTEXITCODE -ne 0) {
    throw "PostgreSQL PG$Major auto-resolution/download failed with exit code $LASTEXITCODE."
}
if (-not (Test-Path -LiteralPath $receiptPath -PathType Leaf)) {
    throw "Expected resolution receipt not found: $receiptPath"
}

Write-Host "=== PostgreSQL PG$Major resolution receipt ==="
Get-Content -LiteralPath $receiptPath | ForEach-Object { Write-Host $_ }

# Non-blocking CI pin diff warning (owner decision 2026-12-29 13:30 JST).
# Compares versions.json-resolved minor against metadata/postgresql.json;
# emits ::warning + GITHUB_STEP_SUMMARY only, never auto-updates or fails the build.
try {
    $warnScript = Join-Path $PSScriptRoot 'warn_postgresql_pin_diff.py'
    $metadataFile = Join-Path $PSScriptRoot '..\metadata\postgresql.json'
    $pythonCmd = $null
    foreach ($cand in @('python', 'python3', 'py')) {
        $found = Get-Command $cand -ErrorAction SilentlyContinue
        if ($found) { $pythonCmd = $found.Source; break }
    }
    if ($pythonCmd -and (Test-Path -LiteralPath $warnScript -PathType Leaf)) {
        & $pythonCmd $warnScript --major $Major --metadata $metadataFile --receipt $receiptPath
        if ($LASTEXITCODE -ne 0) {
            Write-Host "::warning title=PostgreSQL pin check error (PG$Major)::warn_postgresql_pin_diff.py exited $LASTEXITCODE; continuing build."
        }
    } else {
        Write-Host "::warning title=PostgreSQL pin check skipped (PG$Major)::Python or warn_postgresql_pin_diff.py unavailable; continuing build."
    }
} catch {
    Write-Host "::warning title=PostgreSQL pin check error (PG$Major)::$($_.Exception.Message); continuing build."
}

$zips = @(Get-ChildItem -LiteralPath $dest -Filter '*.zip' -File)
if ($zips.Count -ne 1) {
    throw "Expected exactly one verified EDB ZIP in $dest, found $($zips.Count)."
}

$sdkDir = Join-Path $dest 'sdk'
Expand-Archive -LiteralPath $zips[0].FullName -DestinationPath $sdkDir -Force
$pgRoot = Join-Path $sdkDir 'pgsql'

if (-not (Test-Path -LiteralPath (Join-Path $pgRoot 'include\server\postgres.h') -PathType Leaf)) {
    throw "PostgreSQL server headers were not found: $pgRoot\include\server\postgres.h"
}
if (-not (Test-Path -LiteralPath (Join-Path $pgRoot 'lib\postgres.lib') -PathType Leaf)) {
    throw "PostgreSQL import library was not found: $pgRoot\lib\postgres.lib"
}
foreach ($relative in @('bin\postgres.exe', 'bin\pg_config.exe', 'bin\initdb.exe',
                        'bin\pg_ctl.exe', 'bin\pg_isready.exe', 'bin\psql.exe',
                        'share\extension\plpgsql.control')) {
    if (-not (Test-Path -LiteralPath (Join-Path $pgRoot $relative) -PathType Leaf)) {
        throw "Required PostgreSQL component missing after EDB ZIP extraction: $relative"
    }
}

$postgresVer = (& (Join-Path $pgRoot 'bin\postgres.exe') -V).Trim()
if ($LASTEXITCODE -ne 0 -or $postgresVer -notmatch ('^postgres \(PostgreSQL\)\s+' + $Major + '(?:\.|\s|$)')) {
    throw "Unexpected postgres.exe -V output for PG$Major: $postgresVer"
}
Write-Host "Verified binary: $postgresVer"

$version = (& (Join-Path $pgRoot 'bin\pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $version -notmatch ('^PostgreSQL\s+' + $Major + '(?:\.|\s|$)')) {
    throw "Unexpected pg_config.exe --version output for PG$Major: $version"
}
Write-Host "Verified pg_config: $version"

"PGROOT=$pgRoot" >> $env:GITHUB_ENV
"PGPORT=$TestPort" >> $env:GITHUB_ENV
"$pgRoot\bin" >> $env:GITHUB_PATH

Write-Host "PGROOT=$pgRoot"
Write-Host "PGPORT=$TestPort"
Write-Host "Added PostgreSQL bin directory to subsequent-step PATH: $pgRoot\bin"
