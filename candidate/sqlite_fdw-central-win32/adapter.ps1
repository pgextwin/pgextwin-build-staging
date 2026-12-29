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
& (Join-Path $PSScriptRoot 'build-candidate.ps1') -PgRoot $PgRoot -UpstreamDir $UpstreamDir -DistDir $BuildOutputDir -CentralBuildOnly
$build=Get-Content -LiteralPath (Join-Path $BuildOutputDir 'sqlite_fdw-build.json') -Raw | ConvertFrom-Json
if ($build.upstreamCommit -cne $c.sourceCommit -or $build.upstreamTree -cne $c.sourceTree -or $build.exportsVerified -ne $c.previous.exportsVerified -or $build.extensionSqlCount -ne 2 -or !$build.staticSqlite -or $build.amalgamationSha256 -cne $c.sqlite.sha256 -or $build.amalgamationBytes -ne $c.sqlite.bytes -or $build.runtimeSqliteDll) {throw 'Existing pinned build differs'}
foreach ($entry in $c.priorTextMembers) {
 if ($entry.name -ceq 'License') {continue}
 $path=if ($entry.name -ceq 'THIRD-PARTY-NOTICES.md') {Join-Path $BuildOutputDir 'licenses/THIRD-PARTY-NOTICES.md'} elseif ($entry.name -ceq 'licenses/SQLite-PUBLIC-DOMAIN.txt') {Join-Path $BuildOutputDir $entry.name} else {Join-Path $BuildOutputDir (Split-Path -Leaf $entry.name)}
 if ((Get-Item -LiteralPath $path).Length -ne $entry.bytes -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -cne $entry.sha256) {throw "Prior exact text bytes differ: $($entry.name)"}
}
