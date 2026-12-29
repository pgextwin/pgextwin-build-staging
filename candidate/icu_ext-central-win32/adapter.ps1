#Requires -Version 7.0
[CmdletBinding()]
param(
 [Parameter(Mandatory)][string]$PgRoot,
 [Parameter(Mandatory)][string]$UpstreamDir,
 [Parameter(Mandatory)][string]$BuildOutputDir,
 [Parameter(Mandatory)][int]$PostgreSqlMajor
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$c=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'input.json') -Raw | ConvertFrom-Json
if ($PostgreSqlMajor -ne 18 -or !$c.candidateOnly -or $c.formalInclusion -or $c.formalRedistribution) {throw 'PG18 candidate only'}
$v=(& (Join-Path $PgRoot 'bin/pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $v -cne 'PostgreSQL 18.7') {throw 'Wrong PG18 host'}
& (Join-Path $PSScriptRoot 'build-candidate.ps1') -PgRoot $PgRoot -UpstreamDir $UpstreamDir -DistDir $BuildOutputDir -PgMajor 18 -CentralBuildOnly
$build=Get-Content -LiteralPath (Join-Path $BuildOutputDir 'icu_ext-build.json') -Raw | ConvertFrom-Json
if ($build.upstreamCommit -cne $c.sourceCommit -or $build.upstreamTree -cne $c.sourceTree -or $build.exportsVerified -ne $c.previous.exportsVerified -or $build.extensionSqlCount -ne 14 -or $build.icuArchiveSha256 -cne $c.icuBuildTime.archiveSha256 -or $build.icuArchiveBytes -ne $c.icuBuildTime.archiveBytes -or $build.icuLicenseSha256 -cne $c.icuBuildTime.license.sha256 -or $build.icuMajor -ne 77 -or $build.icuRedistributed -or (Compare-Object @($c.icuBuildTime.runtimeDlls) @($build.runtimeDlls) -CaseSensitive)) {throw 'Existing pinned build differs'}
foreach ($entry in $c.priorTextMembers) {
 if ($entry.name -ceq 'LICENSE.md') {continue}
 $path=if ($entry.name -cin @('ICU-LICENSE.txt','NOTICE.md','THIRD-PARTY-NOTICES.md')) {Join-Path $BuildOutputDir ('licenses/'+$entry.name)} else {Join-Path $BuildOutputDir (Split-Path -Leaf $entry.name)}
 if ((Get-Item -LiteralPath $path).Length -ne $entry.bytes -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -cne $entry.sha256) {throw "Prior exact text bytes differ: $($entry.name)"}
}
