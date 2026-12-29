[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$PgRoot,
 [Parameter(Mandatory=$true)][string]$UpstreamDir,
 [Parameter(Mandatory=$true)][string]$BuildOutputDir,
 [Parameter(Mandatory=$true)][int]$PostgreSqlMajor
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$repo=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$cfg=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'static-central-input.json') -Raw | ConvertFrom-Json
if ($PostgreSqlMajor -notin @(15,16,17,18,19)) { throw 'PG major outside fixed candidate scope' }
$builder=Join-Path $repo 'extensions/pg_jieba/build-candidate.ps1'
if (-not (Test-Path -LiteralPath $builder -PathType Leaf)) { throw 'Existing fixed candidate builder absent' }
if ((& git -C $UpstreamDir rev-parse HEAD).Trim() -cne $cfg.source.commit -or $LASTEXITCODE -ne 0) { throw 'Fixed upstream commit mismatch' }
if ((& git -C (Join-Path $UpstreamDir 'libjieba') rev-parse HEAD).Trim() -cne $cfg.source.submoduleCommit -or $LASTEXITCODE -ne 0) { throw 'Fixed submodule commit mismatch' }
$dist=Join-Path $BuildOutputDir 'candidate-dist'
$release=Join-Path $BuildOutputDir 'Release'
if (Test-Path -LiteralPath $dist) { throw 'Candidate output directory already exists' }
if (Test-Path -LiteralPath $release) { throw 'Existing central output directory' }
New-Item -ItemType Directory -Path $BuildOutputDir -Force | Out-Null
# The common execution host captures its own stdout/stderr. Keep the unchanged
# #1780 builder and its PG subprocesses in a bounded file-backed child.
$builderArgs=@('-NoProfile','-NonInteractive','-File',$builder,'-PgRoot',$PgRoot,'-UpstreamDir',$UpstreamDir,'-DistDir',$dist,'-PgMajor',[string]$PostgreSqlMajor)
if (@($builderArgs | Where-Object { $_.Contains('"') }).Count) { throw 'Unexpected quoted process argument' }
$stdout=Join-Path $BuildOutputDir 'builder.stdout'
$stderr=Join-Path $BuildOutputDir 'builder.stderr'
$quoted=($builderArgs | ForEach-Object { '"' + $_ + '"' }) -join ' '
$child=Start-Process -FilePath (Join-Path $PSHOME 'pwsh.exe') -ArgumentList $quoted -NoNewWindow -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
try {
 if (-not $child.WaitForExit(1500*1000)) {
  $child.Kill($true)
  $null=$child.WaitForExit(30000)
  throw 'Fixed candidate builder timed out'
 }
 if ($child.ExitCode -ne 0) {
  Get-Content -LiteralPath $stdout -Tail 35 -ErrorAction SilentlyContinue | Out-Host
  Get-Content -LiteralPath $stderr -Tail 35 -ErrorAction SilentlyContinue | Out-Host
  throw "Fixed candidate builder failed ($($child.ExitCode))"
 }
} finally { $child.Dispose() }
$info=Get-Content -LiteralPath (Join-Path $dist 'build-info.json') -Raw | ConvertFrom-Json
if ($info.zip -cne ('pg_jieba-2.0.1-pg'+$PostgreSqlMajor+'-windows-x64-candidate.zip') -or
    $info.postgresqlMajor -ne $PostgreSqlMajor -or $info.upstreamCommit -cne $cfg.source.commit -or
    $info.submoduleLibjieba.commit -cne $cfg.source.submoduleCommit -or $info.smokeChecksPassed -ne 11) {
 throw 'Original builder receipt differs from the fixed candidate'
}
$zipPath=Join-Path $dist $info.zip
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $zipPath).Hash.ToLowerInvariant() -cne $info.zipSha256) { throw 'Original scratch ZIP hash mismatch' }
$expected=@($cfg.installDestinations)+@($cfg.licenseRefs | ForEach-Object zipPath)+@($cfg.originalCandidateMetadata)
$archive=[IO.Compression.ZipFile]::OpenRead($zipPath)
try {
 $entries=@($archive.Entries | Where-Object { $_.Name } | ForEach-Object { $_.FullName.Replace('\','/') })
 if ($entries.Count -ne $cfg.originalZipMembers -or @($expected | Where-Object { $_ -cnotin $entries }).Count -ne 0) { throw 'Original scratch ZIP member mismatch' }
 foreach ($destination in $cfg.installDestinations) {
  $match=@($archive.Entries | Where-Object { $_.FullName.Replace('\','/') -ceq $destination })
  if ($match.Count -ne 1) { throw "Expected one ZIP member: $destination" }
  $target=Join-Path $release $destination
  New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
  [IO.Compression.ZipFileExtensions]::ExtractToFile($match[0],$target,$false)
  $installed=Join-Path $PgRoot $destination
  if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -cne (Get-FileHash -LiteralPath $installed -Algorithm SHA256).Hash) {
   throw "Original installed file differs from extracted candidate: $destination"
  }
 }
} finally { $archive.Dispose() }
