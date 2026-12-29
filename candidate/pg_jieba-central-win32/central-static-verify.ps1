[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$PgRoot,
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
# The central native path may only install into the extracted, disposable PG SDK.
$expectedPg=Join-Path $OwnedRoot 'edb/pgsql'
if ([IO.Path]::GetFullPath($PgRoot) -ine [IO.Path]::GetFullPath($expectedPg) -or
    -not (Test-Path -LiteralPath $PgRoot -PathType Container) -or
    (Test-Path -LiteralPath (Join-Path $OwnedRoot 'pg_jieba-candidate-work/data/postmaster.pid'))) {
 throw 'Central installation must target the stopped owned candidate PG SDK'
}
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
# Candidate-only exact name+path scope; no production Build/Catalog/CLI change.
function Resolve-Plan([string]$MapPath,[hashtable]$TokenSet) {
 Resolve-WindowsPackage $MapPath $pack $UpstreamDir $BuildOutputDir $stage $readback $TokenSet -LicenseSourceStage $sourceStage
}
$plan=Resolve-Plan $map $tokens
$installFiles=@($plan.files | Where-Object { 'install' -cin $_.targets })
$zipFiles=@($plan.files | Where-Object { 'zip' -cin $_.targets })
$expectedInstall=@($cfg.installDestinations)
$expectedZip=$expectedInstall+@($cfg.licenseRefs | ForEach-Object zipPath)
if ($installFiles.Count -ne $expectedInstall.Count -or
    @($expectedInstall | Where-Object { $_ -cnotin $installFiles.destination }).Count -ne 0 -or
    $zipFiles.Count -ne $expectedZip.Count -or
    @($expectedZip | Where-Object { $_ -cnotin $zipFiles.destination }).Count -ne 0 -or
    @($plan.verifiedLicenses.licenses).Count -ne 5) { throw 'Resolved central candidate placement mismatch' }
$policy=$cfg.centralResolver
$approved=@($policy.approvedExactPairs.pg_jieba)
$inactive=@($policy.approvedExactPairs.zhparser)
if ($policy.activeCandidateExtension -cne 'pg_jieba' -or $approved.Count -ne 5 -or $inactive.Count -ne 2 -or
    @($approved | Where-Object { $_ -cnotin $installFiles.destination }).Count -ne 0) { throw 'Approved candidate path scope mismatch' }

# Exercise the actual resolver on otherwise valid maps with only the token or destination altered.
# All original guards must still reject unrelated names, both inactive zhparser paths, and unknown/case-changed paths.
$negativeMap=Join-Path $OwnedRoot 'central-scope-negative.json'
function Reject-Scope([string]$Extension,[string]$Destination) {
 $negativeTokens=$tokens.Clone()
 $negativeTokens.extensionName=$Extension
 $negativeDecl=Get-Content -LiteralPath $map -Raw | ConvertFrom-Json -AsHashtable
 $first=@($negativeDecl.files | Where-Object { $_.destination -ceq $approved[0] })
 if ($first.Count -ne 1) { throw 'Negative scope fixture could not isolate the selected row' }
 $first[0].destination=$Destination
 $negativeDecl | ConvertTo-Json -Depth 18 | Set-Content -LiteralPath $negativeMap -Encoding utf8NoBOM
 $expected="Invalid install destination '$Destination'."
 try { $null=Resolve-Plan $negativeMap $negativeTokens }
 catch {
  if ($_.Exception.Message -cne $expected) { throw }
  return
 }
 throw "Candidate resolver accepted an unapproved name/path pair: $Extension / $Destination"
}
$negativeCount=0
foreach ($name in @('other_extension','PG_JIEBA','zhparser')) {
 Reject-Scope $name $approved[0]
 $negativeCount++
}
foreach ($destination in ($inactive+@('share/tsearch_data/not-approved.utf8','share/tsearch_data/JIEBA.dict.utf8'))) {
 Reject-Scope 'pg_jieba' $destination
 $negativeCount++
}
foreach ($destination in $inactive) {
 Reject-Scope 'zhparser' $destination
 $negativeCount++
}

# Use the central placement/staging functions and existing finalizer compression form, without
# calling a signing/release/finalization workflow. All paths are inside the owned probe scratch.
$installStage=Join-Path $OwnedRoot 'central-install'
$packageStage=Join-Path $OwnedRoot 'central-package-stage'
$licenseList=Join-Path $OwnedRoot 'central-package-verified-list.json'
$centralZip=Join-Path $OwnedRoot 'central-candidate.zip'
New-Item -ItemType Directory -Path $installStage | Out-Null
Copy-PackageFiles $plan $installStage install
# Apply the same exact central plan to the disposable SDK consumed by the functional smoke.
Copy-PackageFiles $plan $PgRoot install
Write-WindowsPackageStage $plan $packageStage $licenseList
foreach ($file in $installFiles) {
 if ((Get-FileHash -LiteralPath (Join-Path $installStage $file.destination) -Algorithm SHA256).Hash -cne
     (Get-FileHash -LiteralPath $file.source -Algorithm SHA256).Hash -or
     (Get-FileHash -LiteralPath (Join-Path $PgRoot $file.destination) -Algorithm SHA256).Hash -cne
     (Get-FileHash -LiteralPath $file.source -Algorithm SHA256).Hash) { throw "Central install bytes mismatch: $($file.destination)" }
}
foreach ($file in $zipFiles) {
 if ((Get-FileHash -LiteralPath (Join-Path $packageStage $file.destination) -Algorithm SHA256).Hash -cne
     (Get-FileHash -LiteralPath $file.source -Algorithm SHA256).Hash) { throw "Central package stage bytes mismatch: $($file.destination)" }
}
$allInstalls=@(Get-ChildItem -LiteralPath $installStage -Recurse -File -Force)
$allStaged=@(Get-ChildItem -LiteralPath $packageStage -Recurse -File -Force)
if ($allInstalls.Count -ne 8 -or $allStaged.Count -ne 14) { throw 'Central staging file count mismatch' }
$licenseReadback=Get-Content -LiteralPath $licenseList -Raw | ConvertFrom-Json
if (@($licenseReadback.licenses).Count -ne 5) { throw 'Central package K4 list differs from verification' }
Compress-Archive -Path (Join-Path $packageStage '*') -DestinationPath $centralZip -CompressionLevel Optimal
$zipExpected=$expectedZip+@('PACKAGE-INFO.txt')
$centralArchive=[IO.Compression.ZipFile]::OpenRead($centralZip)
try {
 $zipActual=@($centralArchive.Entries | Where-Object { $_.Name } | ForEach-Object { $_.FullName.Replace('\','/') })
 if ($zipActual.Count -ne $zipExpected.Count -or
     @($zipExpected | Where-Object { $_ -cnotin $zipActual }).Count -ne 0) { throw 'Generated central ZIP exact member mismatch' }
 foreach ($destination in $zipExpected) {
  $entry=@($centralArchive.Entries | Where-Object { $_.FullName.Replace('\','/') -ceq $destination })
  if ($entry.Count -ne 1) { throw "Central ZIP duplicate/missing member: $destination" }
  $stream=$entry[0].Open()
  try {
   $digest=(Get-FileHash -InputStream $stream -Algorithm SHA256).Hash
   if ($digest -cne (Get-FileHash -LiteralPath (Join-Path $packageStage $destination) -Algorithm SHA256).Hash) {
    throw "Generated central ZIP member bytes mismatch: $destination"
   }
  } finally { $stream.Dispose() }
 }
} finally { $centralArchive.Dispose() }

N python.exe @('-B','-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); assert z.testzip() is None; z.close()',$centralZip)
return [ordered]@{
 staticLicenseReferences=5; exactZipLicenseBytes=5; originalCandidateInstallPositions=8;
 expectedCentralZipPayloadMembers=13; existingMapBlocked=$false;
 candidateExactPaths=$approved; approvedPairDefinitionCount=($approved.Count+$inactive.Count);
 rejectedOutOfScopePairs=$negativeCount; centralInstallPositions=$allInstalls.Count; centralSdkInstallPositions=$installFiles.Count;
 centralZipMembers=$zipActual.Count; centralZipSha256=(Get-FileHash -LiteralPath $centralZip -Algorithm SHA256).Hash.ToLowerInvariant();
 centralZipBytes=(Get-Item -LiteralPath $centralZip).Length; centralZipCrcPassed=$true;
 centralPackageGenerated=$true; centralZipUploaded=$false;
 productionBuildChanged=$false; productionGrantChanged=$false; productionCliChanged=$false;
 formalCentralReady=$false; candidateOnly=$true; formalLicenseSelection=$false; formalRedistribution=$false
}
