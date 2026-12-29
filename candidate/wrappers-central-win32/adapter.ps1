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

# Candidate-only central 4-argument build adapter contract for wrappers (v0.6.4, pgrx =0.19.2).
# Grounded in staging PRs #1836 (PG18 PASS), #1847 (PG17 PASS), #1851 (PG16), #1852 (PG15),
# #1854 (PG19 experiment-only), #1862 (B4 unconfirmed resolution), #1867 (functional guarantee),
# and #1876 (PG18 Auth0-only functional assurance candidate).
$supportedMajors = @(15, 16, 17, 18)
if ($PostgreSqlMajor -notin $supportedMajors) {
    throw "Unsupported formal PostgreSQL major for wrappers central candidate: $PostgreSqlMajor (PG19 is experimental-only per #1854/#1876 until owner approval)."
}

$expectedUpstreamCommit = "1f5b3f6905bd5b2c5d0299957c374994297cf373"
$actualCommit = (& git -C $UpstreamDir rev-parse HEAD 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $actualCommit -cne $expectedUpstreamCommit) {
    throw "Upstream wrappers commit mismatch: expected $expectedUpstreamCommit, got $actualCommit"
}

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$candidateProbe = Join-Path $repoRoot "candidate\wrappers-win32\probe.ps1"
if (-not (Test-Path -LiteralPath $candidateProbe)) {
    throw "Candidate probe builder not present in current checkout ($candidateProbe). Stack or materialize #1876 candidate assets before central execution."
}

$pgConfig = Join-Path $PgRoot "bin\pg_config.exe"
if (-not (Test-Path -LiteralPath $pgConfig)) {
    throw "pg_config.exe not found under $PgRoot"
}

$releaseDir = Join-Path $BuildOutputDir "Release"
New-Item -ItemType Directory -Path $releaseDir -Force | Out-Null

$scratchDist = Join-Path $BuildOutputDir "candidate-dist"
New-Item -ItemType Directory -Path $scratchDist -Force | Out-Null

# Candidate scope builds only pg<major>,auth0_fdw (formal FDW feature set awaits owner decision).
$featureFlag = "pg$PostgreSqlMajor,auth0_fdw"
$manifestPath = Join-Path $UpstreamDir "wrappers\Cargo.toml"
if (-not (Test-Path -LiteralPath $manifestPath)) {
    throw "Expected wrappers Cargo.toml not found at $manifestPath"
}

& cargo pgrx package `
    --manifest-path $manifestPath `
    --pg-config $pgConfig `
    --no-default-features `
    --features $featureFlag `
    --out-dir $scratchDist

if ($LASTEXITCODE -ne 0) {
    throw "wrappers cargo pgrx package exited with code $LASTEXITCODE (features=$featureFlag)"
}

foreach ($artifactName in @("wrappers.dll", "wrappers.control", "wrappers--0.6.4.sql")) {
    $found = Get-ChildItem -LiteralPath $scratchDist -Filter $artifactName -Recurse | Select-Object -First 1
    if ($null -eq $found) {
        throw "Expected $artifactName not produced under $scratchDist"
    }
    Copy-Item -LiteralPath $found.FullName -Destination (Join-Path $releaseDir $artifactName) -Force
}
