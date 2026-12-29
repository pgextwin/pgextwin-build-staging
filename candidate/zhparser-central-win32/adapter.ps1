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

# Candidate-only central 4-argument build adapter contract for zhparser (v2.3 + static SCWS 1.2.3).
# Grounded in staging PR #1782 (PG18 baseline) and #1791 (PG15/16/17/19 single-slot follow-on).
$expectedMajors = @(15, 16, 17, 18, 19)
if ($PostgreSqlMajor -notin $expectedMajors) {
    throw "Unsupported PostgreSQL major for zhparser central candidate: $PostgreSqlMajor"
}

$expectedUpstreamCommit = "dd292fd591edbcb7ebee79d3c3cdc969e9cddced"
$expectedScwsCommit = "a04ef5e655213eb6b07fb57761d0eac72c281ad4"

$actualCommit = (& git -C $UpstreamDir rev-parse HEAD 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $actualCommit -cne $expectedUpstreamCommit) {
    throw "Upstream zhparser commit mismatch: expected $expectedUpstreamCommit, got $actualCommit"
}

$scwsDir = $env:ZHPARSER_SCWS_DIR
if ([string]::IsNullOrWhiteSpace($scwsDir)) {
    $scwsDir = Join-Path (Split-Path -Parent $UpstreamDir) "upstream-scws"
}
if (-not (Test-Path -LiteralPath $scwsDir)) {
    throw "Pinned SCWS 1.2.3 checkout not found at $scwsDir (set ZHPARSER_SCWS_DIR or provide sibling upstream-scws)."
}

$actualScwsCommit = (& git -C $scwsDir rev-parse HEAD 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $actualScwsCommit -cne $expectedScwsCommit) {
    throw "Upstream SCWS commit mismatch: expected $expectedScwsCommit, got $actualScwsCommit"
}

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$candidateBuilder = Join-Path $repoRoot "extensions\zhparser\build-candidate.ps1"
if (-not (Test-Path -LiteralPath $candidateBuilder)) {
    throw "Candidate builder not present in current checkout ($candidateBuilder). Stack or materialize #1782/#1791 assets before central execution."
}

$releaseDir = Join-Path $BuildOutputDir "Release"
New-Item -ItemType Directory -Path $releaseDir -Force | Out-Null

$scratchDist = Join-Path $BuildOutputDir "candidate-dist"
New-Item -ItemType Directory -Path $scratchDist -Force | Out-Null

& $candidateBuilder `
    -PgRoot $PgRoot `
    -PgMajor $PostgreSqlMajor `
    -UpstreamDir $UpstreamDir `
    -ScwsDir $scwsDir `
    -DistDir $scratchDist

if ($LASTEXITCODE -ne 0) {
    throw "zhparser candidate builder exited with code $LASTEXITCODE"
}

$buildInfo = Get-Content -LiteralPath (Join-Path $scratchDist 'build-info.json') -Raw | ConvertFrom-Json
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [IO.Compression.ZipFile]::OpenRead((Join-Path $scratchDist $buildInfo.zip))
try {
    $members = @($archive.Entries | Where-Object { $_.FullName.Replace('\','/') -ceq 'lib/zhparser.dll' })
    if ($members.Count -ne 1) { throw 'Expected one lib/zhparser.dll in candidate ZIP' }
    $member = $members[0]
    [IO.Compression.ZipFileExtensions]::ExtractToFile($member, (Join-Path $releaseDir 'zhparser.dll'), $true)
} finally { $archive.Dispose() }
