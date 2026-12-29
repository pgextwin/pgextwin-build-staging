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

# Candidate-only central 4-argument build adapter contract for pg_jieba (v2.0.1).
# Grounded in staging PR #1780 (PG18 baseline) and #1792 (PG15/16/17/19 follow-on).
$expectedMajors = @(15, 16, 17, 18, 19)
if ($PostgreSqlMajor -notin $expectedMajors) {
    throw "Unsupported PostgreSQL major for pg_jieba central candidate: $PostgreSqlMajor"
}

$expectedUpstreamCommit = "8120aaf1f7ef70c0efbcdf22f0c9884141ad8b8b"
$expectedSubmoduleCommit = "45809955f5a345886ec3d49cbed3ec68ced70b1c"

$actualCommit = (& git -C $UpstreamDir rev-parse HEAD 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $actualCommit -cne $expectedUpstreamCommit) {
    throw "Upstream commit mismatch: expected $expectedUpstreamCommit, got $actualCommit"
}

$submoduleDir = Join-Path $UpstreamDir "libjieba"
$actualSubmodule = (& git -C $submoduleDir rev-parse HEAD 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $actualSubmodule -cne $expectedSubmoduleCommit) {
    throw "Submodule libjieba commit mismatch: expected $expectedSubmoduleCommit, got $actualSubmodule"
}

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$candidateBuilder = Join-Path $repoRoot "extensions\pg_jieba\build-candidate.ps1"
if (-not (Test-Path -LiteralPath $candidateBuilder)) {
    throw "Candidate builder not present in current checkout ($candidateBuilder). Stack or materialize #1780/#1792 assets before central execution."
}

$releaseDir = Join-Path $BuildOutputDir "Release"
New-Item -ItemType Directory -Path $releaseDir -Force | Out-Null

$scratchDist = Join-Path $BuildOutputDir "candidate-dist"
New-Item -ItemType Directory -Path $scratchDist -Force | Out-Null

& $candidateBuilder `
    -PgRoot $PgRoot `
    -PgMajor $PostgreSqlMajor `
    -UpstreamDir $UpstreamDir `
    -DistDir $scratchDist

if ($LASTEXITCODE -ne 0) {
    throw "pg_jieba candidate builder exited with code $LASTEXITCODE"
}

$builtDll = Get-ChildItem -LiteralPath $scratchDist -Filter "pg_jieba.dll" -Recurse | Select-Object -First 1
if ($null -eq $builtDll) {
    throw "Expected pg_jieba.dll not produced under $scratchDist"
}
Copy-Item -LiteralPath $builtDll.FullName -Destination (Join-Path $releaseDir "pg_jieba.dll") -Force
