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

# Candidate-only central 4-argument build adapter contract for pg_tokenizer (0.1.1, pgrx 0.16.1).
# Grounded in staging PR #1781 (PG15-18 matrix pass; PG19 unsupported due to upstream pgrx =0.16.1 pin).
$supportedMajors = @(15, 16, 17, 18)
if ($PostgreSqlMajor -notin $supportedMajors) {
    throw "Unsupported PostgreSQL major for pg_tokenizer central candidate: $PostgreSqlMajor (PG19 unsupported due to upstream pgrx =0.16.1 pin)."
}

$expectedUpstreamCommit = "2a3afc523353eff623b56aa8f911637476eabaf9"
$actualCommit = (& git -C $UpstreamDir rev-parse HEAD 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $actualCommit -cne $expectedUpstreamCommit) {
    throw "Upstream pg_tokenizer commit mismatch: expected $expectedUpstreamCommit, got $actualCommit"
}

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$candidateBuilder = Join-Path $repoRoot "extensions\pg_tokenizer\build-candidate.ps1"
if (-not (Test-Path -LiteralPath $candidateBuilder)) {
    throw "Candidate builder not present in current checkout ($candidateBuilder). Stack or materialize #1781 assets (including drop-gemma2b-wiki-tocken-models.patch and win32-exec-backend-pg-init.patch) before central execution."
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
    throw "pg_tokenizer candidate builder exited with code $LASTEXITCODE"
}

$zip = Join-Path $scratchDist "pg_tokenizer-0.1.1-pg$PostgreSqlMajor-windows-x64-candidate.zip"
if (-not (Test-Path -LiteralPath $zip -PathType Leaf)) { throw 'Candidate ZIP missing' }
$unpacked = Join-Path $BuildOutputDir 'candidate-unpacked'
Expand-Archive -LiteralPath $zip -DestinationPath $unpacked
$members = @('lib/pg_tokenizer.dll', 'share/extension/pg_tokenizer.control', 'share/extension/pg_tokenizer--0.1.1.sql', 'share/extension/pg_tokenizer--0.1.0--0.1.1.sql')
foreach ($member in $members) {
    $source = Join-Path $unpacked $member
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "ZIP member missing: $member" }
    Copy-Item -LiteralPath $source -Destination (Join-Path $releaseDir (Split-Path -Leaf $member)) -Force
}

# Supply the existing build-output notice location without changing the upstream notice.
$licenseOut = Join-Path $BuildOutputDir 'licenses'
New-Item -ItemType Directory -Path $licenseOut -Force | Out-Null
foreach ($name in @('LICENSE','THIRD-PARTY-NOTICES.md')) {
    $ref = Join-Path $PSScriptRoot "licenses/$name"
    $packed = Join-Path $unpacked $name
    if ((Get-FileHash -LiteralPath $ref).Hash -cne (Get-FileHash -LiteralPath $packed).Hash) {
        throw "Static candidate license reference differs from ZIP: $name"
    }
    Copy-Item -LiteralPath $packed -Destination (Join-Path $licenseOut $name)
}
