[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$PgRoot,

    [Parameter(Mandatory = $true)]
    [string]$UpstreamDir,

    [Parameter(Mandatory = $true)]
    [string]$BuildOutputDir,

    [Parameter(Mandatory = $true)]
    [int]$PostgreSqlMajor,

    [string]$PinnedWinFlexArchive = $env:PGEXTWIN_PINNED_WINFLEX_ARCHIVE
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. (Join-Path $PSScriptRoot '..\..\scripts\msvc-direct-build.ps1')

$config = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'extension.json') -Raw | ConvertFrom-Json
$expected = [string]$config.upstream.commit
if ($expected -cnotmatch '^[a-f0-9]{40}$' -or $config.upstream.repository -cne 'aws/pg_tle') {
    throw 'Invalid upstream identity'
}
$actual = (& git -C $UpstreamDir rev-parse HEAD).Trim().ToLowerInvariant()
if ($LASTEXITCODE -ne 0 -or $actual -cne $expected) {
    throw "Upstream commit mismatch: $actual"
}

if ($PostgreSqlMajor -notin @(15, 16, 17, 18, 19)) {
    throw "Unsupported PostgreSQL major: $PostgreSqlMajor"
}
$pgVersion = (& (Join-Path $PgRoot 'bin/pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $pgVersion -notmatch '^PostgreSQL\s+(15|16|17|18|19)(?:\.|\s)') {
    throw "Unsupported PostgreSQL version: $pgVersion"
}
$pgMajor = [int]$Matches[1]
if ($pgMajor -ne $PostgreSqlMajor) {
    throw "PostgreSQL major mismatch: pg_config reports $pgMajor, expected $PostgreSqlMajor"
}

$expectedVersion = [string]$config.upstream.version
$expectedRef = 'v' + $expectedVersion
if ($expectedVersion -cnotmatch '^[0-9]+\.[0-9]+\.[0-9]+$' -or
    [string]$config.upstream.ref -cne $expectedRef) {
    throw 'Invalid or mismatched pinned pg_tle version'
}
$expectedSqlVersion = [string]$config.packaging.sqlVersion
if ([string]::IsNullOrWhiteSpace($expectedSqlVersion)) {
    throw 'Missing packaging.sqlVersion in extension.json'
}

$makefilePath = Join-Path $UpstreamDir 'Makefile'
$makefileText = Get-Content -LiteralPath $makefilePath -Raw
$escapedVersion = [regex]::Escape($expectedVersion)
if ($makefileText -cnotmatch "(?m)^EXTVERSION\s*=\s*$escapedVersion\s*$") {
    throw "Upstream Makefile EXTVERSION disagrees with pinned version ($expectedVersion)"
}
if ($makefileText -cnotmatch "(?m)^SCHEMA\s*=\s*pgtle\s*$") {
    throw "Upstream Makefile SCHEMA does not match expected 'pgtle'"
}

$controlTemplatePath = Join-Path $UpstreamDir 'pg_tle.control.in'
if (-not (Test-Path -LiteralPath $controlTemplatePath -PathType Leaf)) {
    throw "Control template missing: $controlTemplatePath"
}
$controlTemplate = Get-Content -LiteralPath $controlTemplatePath -Raw
$renderedControl = $controlTemplate.
    Replace('EXTVERSION', $expectedSqlVersion).
    Replace('EXTNAME', 'pg_tle').
    Replace('SCHEMA', 'pgtle')
$controlVersion = [regex]::Escape($expectedSqlVersion)
if ($renderedControl -cnotmatch "(?m)^default_version\s*=\s*'$controlVersion'\s*$") {
    throw "Rendered control default_version disagrees with packaging.sqlVersion ($expectedSqlVersion)"
}

# Rehearsal transplant of #550/#554/#558/#561-563.
# No PATH/Chocolatey fallback and no network from the isolated adapter; the
# trusted provisioning step must pass the exact admitted local original.
. (Join-Path $PSScriptRoot '..\..\scripts\final-ten-msvc.ps1')
$recipe = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'final-ten-input-lock.json') -Raw | ConvertFrom-Json -AsHashtable
Assert-FinalTenInput $recipe $PgRoot $pgMajor $expected
if ([string]::IsNullOrWhiteSpace($PinnedWinFlexArchive) -or -not [IO.Path]::IsPathFullyQualified($PinnedWinFlexArchive)) { throw 'HOLD_WIN_FLEX_ORIGINAL_PROVISIONING' }
Assert-FinalTenFact $PinnedWinFlexArchive $recipe.flex.archive
$patchResult = Invoke-FinalTenPatch $PSScriptRoot $UpstreamDir $pgMajor
$scanDir = [IO.Directory]::CreateTempSubdirectory('pg-tle-final-ten-flex-').FullName
try {
    # Exact raw original already verified; recheck on the actual extracted member.
    Expand-Archive -LiteralPath $PinnedWinFlexArchive -DestinationPath $scanDir
    $candidates = @(Get-ChildItem -LiteralPath $scanDir -Recurse -File -Filter 'win_flex.exe')
    $flex = Join-Path $scanDir 'win_flex.exe'
    if ($candidates.Count -ne 1 -or -not (Test-Path -LiteralPath $flex -PathType Leaf)) { throw 'Pinned WinFlex member roster' }
    Assert-FinalTenFact $flex $recipe.flex.exe
    $inp = Join-Path $UpstreamDir 'src\guc-file.l'
    $out = Join-Path $UpstreamDir 'src\guc-file.c'
    Assert-FinalTenFact $inp $recipe.flex.scannerInput
    if (Test-Path -LiteralPath $out) { throw 'Unexpected pre-generated scanner' }
    Push-Location -LiteralPath $UpstreamDir
    try {
        [void](Invoke-FinalTenNative $flex @('--wincompat',("--outfile="+$out),$inp) 'WINFLEX_GENERATE')
    } finally { Pop-Location }
    $scanner = Get-FinalTenFact $out
    if ($scanner.bytes -le 0 -or $scanner.bytes -gt (4MB)) { throw 'Invalid generated scanner size' }
    Assert-FinalTenFact $flex $recipe.flex.exe
    Assert-FinalTenFact $PinnedWinFlexArchive $recipe.flex.archive
} finally {
    Remove-Item -LiteralPath $scanDir -Recurse -Force -ErrorAction Stop
}
$verified = Invoke-FinalTenPatchedVerification $PSScriptRoot $UpstreamDir $pgMajor
$flags = @('/nologo','/O2','/MD','/TC','/std:c11','/DWIN32','/DWIN32_NO_STATUS','/D__WINDOWS__','/D_CRT_SECURE_NO_WARNINGS','/D_CRT_NONSTDC_NO_WARNINGS')
$includes = @((Join-Path $PgRoot 'include\server\port\win32_msvc'),(Join-Path $PgRoot 'include\server\port\win32'),(Join-Path $PgRoot 'include\server'),(Join-Path $PgRoot 'include'),(Join-Path $UpstreamDir 'include'),$UpstreamDir)
if ($recipe.translationUnits.Count -ne 7 -or $recipe.exports.Count -ne 37) { throw 'Locked pg_tle recipe roster mismatch' }
$result = Invoke-FinalTenCompile -Extension pg_tle -PgRoot $PgRoot -UpstreamDir $UpstreamDir -BuildOutputDir $BuildOutputDir -Recipe $recipe -Flags $flags -Includes $includes
$controlOutPath = Join-Path $BuildOutputDir 'pg_tle.control'
if (Test-Path -LiteralPath $controlOutPath) { throw 'Nonfresh control output' }
[IO.File]::WriteAllText($controlOutPath, $renderedControl.Replace("`r`n","`n"), [Text.UTF8Encoding]::new($false))
Write-FinalTenBuildReport $BuildOutputDir ([ordered]@{extension='pg_tle';pgMajor=$pgMajor;patch=$patchResult;sourceVerification=$verified;scanner=$scanner;scannerPrior=$recipe.flex.retainedScannerPrior[[string]$pgMajor];scannerNote='Raw generated-byte comparison required; no path normalization';compile=$result;runtimeExecuted=$false;formalBindingCount=0})
