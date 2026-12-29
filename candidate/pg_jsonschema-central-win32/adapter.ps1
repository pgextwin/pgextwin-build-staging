[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$PgRoot,

    [Parameter(Mandatory = $true)]
    [string]$UpstreamDir,

    [Parameter(Mandatory = $true)]
    [string]$BuildOutputDir,

    [Parameter(Mandatory = $true)]
    [int]$PostgreSqlMajor
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Candidate-only central 4-argument build adapter contract for pg_jsonschema (v0.3.4, pgrx 0.16.1).
# Grounded in staging PRs #1776 (PG17 PASS), #1801 (PG18 PASS), #1806 (PG16 PASS),
# #1810 (PG15 PASS), #1862 (B4 unconfirmed resolution), #1867 (functional guarantee),
# and #1871 (PG18 functional assurance SQL and Test Contract v2).
$supportedMajors = @(15, 16, 17, 18)
if ($PostgreSqlMajor -notin $supportedMajors) {
    throw "Unsupported PostgreSQL major for pg_jsonschema central candidate: $PostgreSqlMajor (PG19 unsupported due to upstream pgrx =0.16.1 pin)."
}

$expectedUpstreamCommit = "cbe74b570d38aa0c4d42914e7a118bcb3adaee7a"
$actualCommit = (& git -C $UpstreamDir rev-parse HEAD 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $actualCommit -cne $expectedUpstreamCommit) {
    throw "Upstream pg_jsonschema commit mismatch: expected $expectedUpstreamCommit, got $actualCommit"
}

$pgConfig = Join-Path $PgRoot "bin\pg_config.exe"
if (-not (Test-Path -LiteralPath $pgConfig)) {
    throw "pg_config.exe not found under $PgRoot"
}

$manifestPath = Join-Path $UpstreamDir "Cargo.toml"
if (-not (Test-Path -LiteralPath $manifestPath)) {
    throw "Expected pg_jsonschema Cargo.toml not found at $manifestPath"
}

$releaseDir = Join-Path $BuildOutputDir "Release"
New-Item -ItemType Directory -Path $releaseDir -Force | Out-Null

$scratchDist = Join-Path $BuildOutputDir "candidate-dist"
New-Item -ItemType Directory -Path $scratchDist -Force | Out-Null

$featureFlag = "pg$PostgreSqlMajor"
& cargo pgrx package `
    --manifest-path $manifestPath `
    --pg-config $pgConfig `
    --no-default-features `
    --features $featureFlag `
    --out-dir $scratchDist

if ($LASTEXITCODE -ne 0) {
    throw "pg_jsonschema cargo pgrx package exited with code $LASTEXITCODE (features=$featureFlag)"
}

foreach ($artifactName in @("pg_jsonschema.dll", "pg_jsonschema.control", "pg_jsonschema--0.3.4.sql")) {
    $found = Get-ChildItem -LiteralPath $scratchDist -Filter $artifactName -Recurse | Select-Object -First 1
    if ($null -eq $found) {
        throw "Expected $artifactName not produced under $scratchDist"
    }
    Copy-Item -LiteralPath $found.FullName -Destination (Join-Path $releaseDir $artifactName) -Force
}
