[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$BuildInfraDir,
 [Parameter(Mandatory=$true)][string]$UpstreamDir,
 [Parameter(Mandatory=$true)][string]$BuildOutputDir,
 [Parameter(Mandatory=$true)][string]$OwnedRoot,
 [Parameter(Mandatory=$true)][string]$MaterializedSourceDir,
 [Parameter(Mandatory=$true)][System.Collections.IDictionary]$Tokens,
 [Parameter(Mandatory=$true)]$AdapterObservation
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
# Candidate-only packaging diagnostic. No complete distributed license
# closure or independently pinned generated NOTICE is asserted by this path.
$zipInput=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'candidate-zip-input.json') | ConvertFrom-Json
$k=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'k4-auth0-pg18-input.json') | ConvertFrom-Json
$decl=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'extension.template.json') | ConvertFrom-Json -AsHashtable
if (-not $zipInput.candidateOnly -or $zipInput.persistentAggregateSupplied -or $zipInput.completeCentralPackageVerified -or
    -not $decl.candidateOnly -or $decl.centralRuntimeReady -or $decl.aggregateNoticeOriginalSupplied -or
    -not $AdapterObservation.success -or $AdapterObservation.aggregateNoticeOriginalSupplied) { throw 'candidate-only ZIP scope differs' }
if ($Tokens.extensionName -cne 'wrappers' -or $Tokens.pgMajor -ne 18 -or $Tokens.upstreamCommit -cne $k.source.commit) { throw 'candidate ZIP source scope differs' }
function N([string]$Exe,[string[]]$Argv) {
 & $Exe @Argv | Out-Host
 if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" }
}
function Sha([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }

# Reuse the previously measured source K4 materialization and the same-run
# generated aggregate. The temporary commit is a local readback anchor only,
# NOT a supply/approval of the historical original.
$pack=Join-Path $OwnedRoot 'wrappers-same-run-zip-reference'
$verifyStage=Join-Path $OwnedRoot 'wrappers-same-run-k4-stage'
$sourceStage=Join-Path $OwnedRoot 'wrappers-same-run-k4-sources'
$verifiedFile=Join-Path $OwnedRoot 'wrappers-same-run-k4-verified.json'
$config=Join-Path $OwnedRoot 'wrappers-same-run-k4-pins.json'
$map=Join-Path $OwnedRoot 'wrappers-same-run-package-map.json'
$packageStage=Join-Path $OwnedRoot 'wrappers-same-run-package-stage'
$packageK4=Join-Path $OwnedRoot 'wrappers-same-run-package-k4.json'
$zip=Join-Path $OwnedRoot 'wrappers-central-partial-candidate.zip'
New-Item -ItemType Directory -Path (Join-Path $pack 'licenses') | Out-Null
Set-Content -LiteralPath (Join-Path $pack '.gitattributes') -Value '* -text' -Encoding utf8NoBOM
$pins=@(Get-Content -Raw -LiteralPath (Join-Path $MaterializedSourceDir 'source-license-files.json') | ConvertFrom-Json)
if ($pins.Count -ne @($k.sourceLicensePins).Count) { throw 'materialized source reference count differs' }
foreach ($entry in $k.sourceLicensePins) {
 $src=Join-Path $MaterializedSourceDir $entry.repositoryPath
 if (-not (Test-Path -LiteralPath $src -PathType Leaf) -or (Sha $src) -cne $entry.sha256 -or
     (Get-Item -LiteralPath $src).Length -ne $entry.bytes) { throw 'materialized source original differs' }
 Copy-Item -LiteralPath $src -Destination (Join-Path $pack $entry.repositoryPath)
}
$noticeRel='Release/THIRD_PARTY_NOTICES.txt'
$noticeRepo='licenses/THIRD-PARTY-NOTICES.md'
$notice=Join-Path $BuildOutputDir $noticeRel
if (-not (Test-Path -LiteralPath $notice -PathType Leaf) -or (Get-Item -LiteralPath $notice).Length -le 0) { throw 'same-run generated aggregate missing' }
$noticeSha=Sha $notice
if ($noticeSha -cne $AdapterObservation.notices.noticeSha256) { throw 'same-run generated aggregate differs from adapter observation' }
Copy-Item -LiteralPath $notice -Destination (Join-Path $pack $noticeRepo)
$pins+=@(@{origin='build';repositoryPath=$noticeRepo;generatedSource='buildOutput';generatedPath=$noticeRel;sha256=$noticeSha})
# This digest is measured in this run, not substituted for the historical
# #1876 pin or the separately measured #1897 receipt.
$decl.packaging.files+=@(@{source='license';path=$noticeRepo;destination='THIRD-PARTY-NOTICES.md';targets=@('zip')})

N git @('-C',$pack,'init','-q')
N git @('-C',$pack,'config','core.autocrlf','false')
N git @('-C',$pack,'add','--','.gitattributes','licenses')
N git @('-C',$pack,'-c','user.name=pgextwin candidate fixture','-c','user.email=candidate@example.invalid','-c','commit.gpgsign=false','commit','-qm','Temporary same-run candidate license readback')
ConvertTo-Json -InputObject @($pins) -Depth 12 | Set-Content -LiteralPath $config -Encoding utf8NoBOM
N python @('-X','utf8',(Join-Path $BuildInfraDir 'scripts/verify-license-bytes.py'),'--license-files',$config,'--upstream-dir',$UpstreamDir,'--packaging-dir',$pack,'--stage-dir',$verifyStage,'--source-stage-dir',$sourceStage,'--verified-list',$verifiedFile)
$verified=Get-Content -Raw -LiteralPath $verifiedFile | ConvertFrom-Json
if ($verified.upstreamCommit -cne $k.source.commit -or @($verified.licenses).Count -ne $pins.Count) { throw 'same-run K4 readback count/commit differs' }
$decl.packaging['schemaVersion']=1
$decl.packaging['distribution']=$decl.build.distribution
$decl.packaging | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath $map -Encoding utf8NoBOM
. (Join-Path $BuildInfraDir 'scripts/windows-package.ps1')
$plan=Resolve-WindowsPackage $map $pack $UpstreamDir $BuildOutputDir $verifyStage $verified $Tokens -LicenseSourceStage $sourceStage
$zipFiles=@($plan.files | Where-Object { 'zip' -cin $_.targets })
$install=@($plan.files | Where-Object { 'install' -cin $_.targets })
if ($zipFiles.Count -ne ($install.Count+$pins.Count) -or $install.Count -ne 3) { throw 'partial central candidate placement differs' }
Write-WindowsPackageStage $plan $packageStage $packageK4
foreach ($f in $zipFiles) {
 if ((Sha (Join-Path $packageStage $f.destination)) -cne (Sha $f.source)) { throw 'candidate ZIP-stage file differs' }
}
$stageK4=Get-Content -Raw -LiteralPath $packageK4 | ConvertFrom-Json
if (@($stageK4.licenses).Count -ne $pins.Count) { throw 'same-run candidate license stage count differs' }
Compress-Archive -Path (Join-Path $packageStage '*') -DestinationPath $zip -CompressionLevel Optimal
$expected=@($zipFiles.destination)+@('PACKAGE-INFO.txt')
$z=[IO.Compression.ZipFile]::OpenRead($zip)
try {
 $members=@($z.Entries | Where-Object { $_.Name } | ForEach-Object { $_.FullName.Replace('\','/') })
 if ($members.Count -ne $expected.Count -or @($expected | Where-Object { $_ -cnotin $members }).Count -ne 0) { throw 'partial candidate ZIP member roster differs' }
 foreach ($dest in $expected) {
  $entry=@($z.Entries | Where-Object { $_.FullName.Replace('\','/') -ceq $dest })
  if ($entry.Count -ne 1) { throw 'partial candidate ZIP missing/duplicate member' }
  $stream=$entry[0].Open()
  try {
   if ((Get-FileHash -InputStream $stream -Algorithm SHA256).Hash.ToLowerInvariant() -cne (Sha (Join-Path $packageStage $dest))) { throw 'partial candidate ZIP member bytes differ' }
  } finally { $stream.Dispose() }
 }
} finally { $z.Dispose() }
N python @('-X','utf8','-B','-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); assert z.testzip() is None; z.close()',$zip)
return [ordered]@{
 candidateOnly=$true; partialCandidateZip=$true; completeCentralPackageVerified=$false;
 persistentAggregateSupplied=$false; aggregateNoticeOriginalSupplied=$false; formalRedistribution=$false;
 additionalNamedNoticeCoverageEstablished=$false; sameRunnerVerifiedLicenseRefs=$pins.Count;
 sourceLicenseRefs=@($k.sourceLicensePins).Count; sameRunGeneratedNoticeRefs=1;
 noticeSha256=$noticeSha; noticeBytes=(Get-Item -LiteralPath $notice).Length;
 historicalFunctionalNoticeSha256=$zipInput.historicalNotice.sha256;
 matchesHistoricalFunctionalNotice=($noticeSha -ceq $zipInput.historicalNotice.sha256);
 priorCentralNoticeSha256=$zipInput.priorCentralRun.noticeSha256;
 matchesPriorCentralNotice=($noticeSha -ceq $zipInput.priorCentralRun.noticeSha256);
 zipMembers=$members.Count; exactZipPlacements=$members.Count;
 zipBytes=(Get-Item -LiteralPath $zip).Length; zipSha256=(Sha $zip); zipCrcPassed=$true; zipUploaded=$false;
 formalIncluded=$false; signature=$false
}
