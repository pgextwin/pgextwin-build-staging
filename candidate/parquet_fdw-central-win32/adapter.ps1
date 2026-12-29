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

# Candidate-only central 4-argument build adapter contract for parquet_fdw (v0.2.1).
# Grounded in staging PR #1868 (dispatch input) and #1870 (isolated Windows x64 probe workflow).
$supportedMajors = @(15, 16, 17, 18, 19)
if ($PostgreSqlMajor -notin $supportedMajors) {
    throw "Unsupported PostgreSQL major for parquet_fdw central candidate: $PostgreSqlMajor"
}

$expectedUpstreamCommit = "086e567bdb0f2ce33602e9d290172c93e5053988"
$actualCommit = (& git -C $UpstreamDir rev-parse HEAD 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $actualCommit -cne $expectedUpstreamCommit) {
    throw "Upstream parquet_fdw commit mismatch: expected $expectedUpstreamCommit, got $actualCommit"
}

$vcpkgInstalled = $env:VCPKG_INSTALLED_DIR
if ([string]::IsNullOrWhiteSpace($vcpkgInstalled) -and -not [string]::IsNullOrWhiteSpace($env:VCPKG_INSTALLATION_ROOT)) {
    $vcpkgInstalled = Join-Path $env:VCPKG_INSTALLATION_ROOT "installed\x64-windows"
}
if ([string]::IsNullOrWhiteSpace($vcpkgInstalled) -or -not (Test-Path -LiteralPath $vcpkgInstalled)) {
    throw "vcpkg x64-windows installed root not found (set VCPKG_INSTALLED_DIR after installing arrow[parquet]:x64-windows)."
}

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$probeScript = Join-Path $repoRoot "candidate\parquet-fdw-win32\probe.ps1"
if (-not (Test-Path -LiteralPath $probeScript)) {
    throw "Candidate probe script not present in current checkout ($probeScript). Stack or materialize #1870 assets before central execution."
}

$releaseDir = Join-Path $BuildOutputDir "Release"
New-Item -ItemType Directory -Path $releaseDir -Force | Out-Null

Write-Host "[parquet_fdw] Verified commit $actualCommit, PG$PostgreSqlMajor, and vcpkg root $vcpkgInstalled."
Write-Host "[parquet_fdw] Candidate-only central adapter contract ready; formal central build remains gated on PG17 probe PASS and vcpkg DLL closure review."
