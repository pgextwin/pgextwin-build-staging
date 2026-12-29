[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$UpstreamDir,
 [Parameter(Mandatory=$true)][string]$BuildOutputDir,
 [Parameter(Mandatory=$true)][string]$PayloadZip,
 [Parameter(Mandatory=$true)][string]$OwnedRoot,
 [Parameter(Mandatory=$true)][string]$PgVersion
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$repo=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$cfg=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'static-central-input.json') | ConvertFrom-Json
$decl=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'extension.template.json') | ConvertFrom-Json -AsHashtable
function N([string]$Exe,[string[]]$Argv) {
 & $Exe @Argv | Out-Host
 if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" }
}
$pack=Join-Path $OwnedRoot 'central-reference'
$stage=Join-Path $OwnedRoot 'central-license-stage'
$sourceStage=Join-Path $OwnedRoot 'central-source-stage'
$verified=Join-Path $OwnedRoot 'central-verified-licenses.json'
$config=Join-Path $OwnedRoot 'central-license-config.json'
$map=Join-Path $OwnedRoot 'central-package-map.json'
New-Item -ItemType Directory -Path (Join-Path $pack 'licenses') | Out-Null
$z=[IO.Compression.ZipFile]::OpenRead($PayloadZip)
try {
 foreach ($row in $cfg.licenseRefs) {
  $local=Join-Path (Join-Path $PSScriptRoot 'licenses') $row.name
  $original='HEAD:extensions/pg_jieba/licenses/'+$row.name
  if ((& git -C $repo rev-parse $original).Trim() -cne $row.baselineBlob -or $LASTEXITCODE -ne 0) { throw 'Original fixed candidate license blob mismatch' }
  if ((Get-FileHash -LiteralPath $local -Algorithm SHA256).Hash.ToLowerInvariant() -cne $row.sha256 -or (Get-Item -LiteralPath $local).Length -ne $row.bytes) { throw "Candidate license reference mismatch: $($row.name)" }
  $matching=@($z.Entries | Where-Object { $_.FullName.Replace('\','/') -ceq $row.zipPath })
  if ($matching.Count -ne 1 -or $matching[0].Length -ne $row.bytes) { throw "Candidate ZIP license member mismatch: $($row.zipPath)" }
  $stream=$matching[0].Open()
  try {
   if ((Get-FileHash -InputStream $stream -Algorithm SHA256).Hash.ToLowerInvariant() -cne $row.sha256) { throw "Candidate ZIP license bytes mismatch: $($row.zipPath)" }
  } finally { $stream.Dispose() }
  Copy-Item -LiteralPath $local -Destination (Join-Path (Join-Path $pack 'licenses') $row.name)
 }
} finally { $z.Dispose() }
N git @('-C',$pack,'init','-q')
N git @('-C',$pack,'config','core.autocrlf','false')
N git @('-C',$pack,'add','--','licenses')
N git @('-C',$pack,'-c','user.name=pgextwin candidate fixture','-c','user.email=candidate@example.invalid','-c','commit.gpgsign=false','commit','-qm','Candidate-only fixed public license references')
ConvertTo-Json -InputObject @($decl.license.files) -Depth 12 | Set-Content -LiteralPath $config -Encoding utf8NoBOM
N python.exe @('-B',(Join-Path $repo 'scripts/verify-license-bytes.py'),'--license-files',$config,'--upstream-dir',$UpstreamDir,'--packaging-dir',$pack,'--stage-dir',$stage,'--source-stage-dir',$sourceStage,'--verified-list',$verified)
$readback=Get-Content -Raw -LiteralPath $verified | ConvertFrom-Json
if ($readback.upstreamCommit -cne $cfg.source.commit -or @($readback.licenses).Count -ne 5) { throw 'Static candidate K4 reference count mismatch' }
$decl.packaging['schemaVersion']=1
$decl.packaging['distribution']=$decl.build.distribution
$decl.packaging | ConvertTo-Json -Depth 18 | Set-Content -LiteralPath $map -Encoding utf8NoBOM
. (Join-Path $repo 'scripts/windows-package.ps1')
$tokens=@{extensionName='pg_jieba';upstreamRepository='jaiminpan/pg_jieba';upstreamRef='v2.0.1';upstreamCommit=$cfg.source.commit;version='2.0.1';pgMajor=18;pgTested=$PgVersion;architecture='Windows x64'}
# Preserve every mandatory dictionary install destination. The existing resolver refuses it.
# Do not alter the shared install policy or claim that dropping the dictionary makes it ready.
$expected="Invalid install destination 'share/tsearch_data/jieba.dict.utf8'."
$blocked=$false
try {
 $null=Resolve-WindowsPackage $map $pack $UpstreamDir $BuildOutputDir $stage $readback $tokens -LicenseSourceStage $sourceStage
} catch {
 if ($_.Exception.Message -cne $expected) { throw }
 $blocked=$true
}
if (-not $blocked) { throw 'Existing resolver boundary changed; candidate scope requires review' }
return [ordered]@{
 staticLicenseReferences=5; exactZipLicenseBytes=5; originalCandidateInstallPositions=8;
 expectedCentralZipPayloadMembers=13; existingMapBlocked=$true; blockedDestinations=@($cfg.centralResolver.unacceptedInstallDestinations);
 formalCentralReady=$false; candidateOnly=$true; formalLicenseSelection=$false
}
