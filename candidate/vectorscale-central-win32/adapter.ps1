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

# Candidate-only central 4-argument build adapter contract for vectorscale (0.9.1, pgrx =0.16.1).
# Grounded in staging PRs #1777 (PG17 PASS), #1804 (PG18 PASS), #1809 (PG16 PASS),
# #1816 (PG15 PASS), #1859 (generated Cargo.lock 306 crates inventory), #1862, #1867, and #1874.
$supportedMajors = @(15, 16, 17, 18)
if ($PostgreSqlMajor -notin $supportedMajors) {
    throw "Unsupported PostgreSQL major for vectorscale central candidate: $PostgreSqlMajor (PG19 unsupported due to upstream pgrx =0.16.1 pin)."
}

$expectedUpstreamCommit = "9d9851ce9966f01cdbbdc80e510d4938e3cd26bf"
$actualCommit = (& git -C $UpstreamDir rev-parse HEAD 2>&1 | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $actualCommit -cne $expectedUpstreamCommit) {
    throw "Upstream pgvectorscale commit mismatch: expected $expectedUpstreamCommit, got $actualCommit"
}

$pgConfig = Join-Path $PgRoot "bin\pg_config.exe"
if (-not (Test-Path -LiteralPath $pgConfig)) {
    throw "pg_config.exe not found under $PgRoot"
}

$manifestPath = Join-Path $UpstreamDir "pgvectorscale\Cargo.toml"
if (-not (Test-Path -LiteralPath $manifestPath)) {
    throw "Expected pgvectorscale Cargo.toml not found at $manifestPath"
}

# Verify generated Cargo.lock SHA-256 matches #1859/#1874 pinned 306-crate lock when present.
$expectedLockSha256 = "d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e"
$lockFile = Join-Path $UpstreamDir "Cargo.lock"
if (Test-Path -LiteralPath $lockFile -PathType Leaf) {
    $actualLockSha256 = (Get-FileHash -LiteralPath $lockFile -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actualLockSha256 -cne $expectedLockSha256) {
        throw "vectorscale Cargo.lock SHA-256 mismatch: expected $expectedLockSha256, got $actualLockSha256"
    }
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
    throw "vectorscale cargo pgrx package exited with code $LASTEXITCODE (features=$featureFlag)"
}

foreach ($artifactName in @("vectorscale.dll", "vectorscale.control", "vectorscale--0.9.1.sql")) {
    $found = Get-ChildItem -LiteralPath $scratchDist -Filter $artifactName -Recurse | Select-Object -First 1
    if ($null -eq $found) {
        throw "Expected $artifactName not produced under $scratchDist"
    }
    Copy-Item -LiteralPath $found.FullName -Destination (Join-Path $releaseDir $artifactName) -Force
}

$upgradeSql = Join-Path $UpstreamDir "pgvectorscale\sql\vectorscale--0.9.0--0.9.1.sql"
if (Test-Path -LiteralPath $upgradeSql -PathType Leaf) {
    Copy-Item -LiteralPath $upgradeSql -Destination (Join-Path $releaseDir "vectorscale--0.9.0--0.9.1.sql") -Force
}
