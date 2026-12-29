[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$PgRoot,
 [Parameter(Mandatory=$true)][string]$UpstreamDir,
 [Parameter(Mandatory=$true)][string]$BuildOutputDir,
 [Parameter(Mandatory=$true)][string]$OwnedRoot,
 [Parameter(Mandatory=$true)][string]$PgVersion
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$repo=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$cfg=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'candidate-input.json') | ConvertFrom-Json
$decl=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'extension.template.json') | ConvertFrom-Json -AsHashtable
if (-not $cfg.candidateOnly -or $cfg.formalPackageReady -or -not $cfg.persistentAggregateSupplied -or $cfg.formalRedistribution) { throw 'Candidate scope differs' }
function N([string]$Exe,[string[]]$Argv) {
 & $Exe @Argv | Out-Host
 if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" }
}
function Sha([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
if ((& git -C $UpstreamDir rev-parse HEAD).Trim() -cne $cfg.sourceCommit -or $LASTEXITCODE -ne 0) { throw 'Upstream identity mismatch' }
$release=Join-Path $BuildOutputDir 'Release'
$sourceLic=Join-Path $release 'licenses'
$pack=Join-Path $OwnedRoot 'central-reference'
$verifiedStage=Join-Path $OwnedRoot 'central-k4-stage'
$sourceStage=Join-Path $OwnedRoot 'central-k4-sources'
$verifiedFile=Join-Path $OwnedRoot 'central-k4-verified.json'
$config=Join-Path $OwnedRoot 'central-k4-pins.json'
$map=Join-Path $OwnedRoot 'central-package-map.json'
$packageStage=Join-Path $OwnedRoot 'central-package-stage'
$packageK4=Join-Path $OwnedRoot 'central-package-k4.json'
$centralZip=Join-Path $OwnedRoot 'vectorscale-central-candidate.zip'
New-Item -ItemType Directory -Path (Join-Path $pack 'licenses') | Out-Null
Set-Content -LiteralPath (Join-Path $pack '.gitattributes') -Value '* -text' -Encoding utf8NoBOM

# Exact pre-existing #1893 upstream reference bytes. Retain root originals, not generated replacements.
$pins=@($decl.license.files)
foreach ($ref in $cfg.persistentRefsSource.references) {
 $local=Join-Path $PSScriptRoot ('licenses/'+$ref.name)
 $actual=Join-Path $sourceLic $ref.actualAdapterPath
 if ((& git -C $UpstreamDir rev-parse ('HEAD:'+$ref.name)).Trim() -cne $ref.gitBlob -or $LASTEXITCODE -ne 0 -or
     (& git hash-object -- $local).Trim() -cne $ref.gitBlob -or $LASTEXITCODE -ne 0 -or
     (Sha $local) -cne $ref.sha256 -or (Get-Item -LiteralPath $local).Length -ne $ref.bytes -or
     (Sha $actual) -cne $ref.sha256) { throw "Fixed upstream reference differs: $($ref.name)" }
 Copy-Item -LiteralPath $local -Destination (Join-Path $pack ('licenses/'+$ref.name))
}
# The exact generated aggregate from the successful candidate Run is now a
# committed K4 build-origin reference. The named copyright/notice files remain
# measured generated references; no formal redistribution or release is claimed.
$runtimeLicenseFiles=@(Get-ChildItem -LiteralPath $sourceLic -File | Where-Object { $_.Name -cnotin @('UPSTREAM-LICENSE','NOTICE') } | Sort-Object Name)
$aggregate=@($runtimeLicenseFiles | Where-Object Name -CEQ 'THIRD_PARTY_NOTICES.txt')
if ($aggregate.Count -ne 1 -or $aggregate[0].Length -le 0) { throw 'Actual generated aggregate absent' }
$aggregateSha=Sha $aggregate[0].FullName
$ref=$cfg.persistentAggregateReference
$localAggregate=Join-Path $PSScriptRoot $ref.repositoryPath
$aggregateEvidence=Get-Content -LiteralPath (Join-Path $PSScriptRoot $ref.bindingPath) -Raw | ConvertFrom-Json
if ((Sha $localAggregate) -cne $ref.sha256 -or (Get-Item -LiteralPath $localAggregate).Length -ne $ref.bytes -or
    (& git hash-object --no-filters -- $localAggregate).Trim() -cne $ref.gitBlob -or $LASTEXITCODE -ne 0 -or
    $aggregateSha -cne $ref.sha256 -or $aggregateEvidence.noticeSha256 -cne $ref.sha256 -or
    $aggregateEvidence.head -cne $ref.runHead -or $aggregateEvidence.runId -ne $ref.runId -or
    -not $aggregateEvidence.persistentAggregateSupplied -or $aggregateEvidence.formalRedistribution) {
 throw 'Persistent aggregate differs from actual verified candidate generation'
}
foreach ($f in $runtimeLicenseFiles) {
 $rel='licenses/'+$f.Name
 if ($f.Length -le 0) { throw "Empty generated license: $($f.Name)" }
 if ($f.Name -ceq 'THIRD_PARTY_NOTICES.txt') {
  Copy-Item -LiteralPath $localAggregate -Destination (Join-Path $pack $rel)
  if (@($pins | Where-Object { $_.repositoryPath -ceq $rel -and $_.sha256 -ceq $aggregateSha }).Count -ne 1 -or
      @($decl.packaging.files | Where-Object { $_.source -ceq 'license' -and $_.path -ceq $rel -and $_.destination -ceq $rel }).Count -ne 1) {
   throw 'Persistent aggregate K4 placement is not unique'
  }
 } else {
  Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $pack $rel)
  $pins+=@(@{repositoryPath=$rel;origin='build';generatedSource='buildOutput';generatedPath=('Release/'+$rel);sha256=(Sha $f.FullName)})
  $decl.packaging.files+=@(@{source='license';path=$rel;destination=$rel;targets=@('zip')})
 }
}

# Preserve all exact emitted upgrade files from the measured package, not just
# the one declared by the earlier central template. The adapter validated every
# emitted non-base SQL against the fixed upstream worktree.
$known=@($decl.packaging.files | Where-Object { $_.source -ceq 'buildOutput' } | ForEach-Object destination)
foreach ($f in @(Get-ChildItem -LiteralPath (Join-Path $release 'share/extension') -File -Filter 'vectorscale--*.sql' | Sort-Object Name)) {
 $dest='share/extension/'+$f.Name
 if ($dest -cnotin $known) {
  $decl.packaging.files+=@(@{source='buildOutput';path=('Release/'+$dest);destination=$dest;targets=@('install','zip')})
 }
}
N git @('-C',$pack,'init','-q')
N git @('-C',$pack,'config','core.autocrlf','false')
N git @('-C',$pack,'add','--','.gitattributes','licenses')
N git @('-C',$pack,'-c','user.name=pgextwin candidate fixture','-c','user.email=candidate@example.invalid','-c','commit.gpgsign=false','commit','-qm','Temporary exact candidate license inputs')
ConvertTo-Json -InputObject @($pins) -Depth 12 | Set-Content -LiteralPath $config -Encoding utf8NoBOM
N python.exe @('-B',(Join-Path $repo 'scripts/verify-license-bytes.py'),'--license-files',$config,'--upstream-dir',$UpstreamDir,'--packaging-dir',$pack,'--stage-dir',$verifiedStage,'--source-stage-dir',$sourceStage,'--verified-list',$verifiedFile)
$verified=Get-Content -Raw -LiteralPath $verifiedFile | ConvertFrom-Json
if ($verified.upstreamCommit -cne $cfg.sourceCommit -or @($verified.licenses).Count -ne $pins.Count) { throw 'Existing K4 readback differs' }
$decl.packaging['schemaVersion']=1
$decl.packaging['distribution']=$decl.build.distribution
$decl.packaging | ConvertTo-Json -Depth 16 | Set-Content -LiteralPath $map -Encoding utf8NoBOM
. (Join-Path $repo 'scripts/windows-package.ps1')
$tokens=@{extensionName='vectorscale';upstreamRepository='timescale/pgvectorscale';upstreamRef='0.9.1';upstreamCommit=$cfg.sourceCommit;version='0.9.1';pgMajor=18;pgTested=$PgVersion;architecture='Windows x64'}
$plan=Resolve-WindowsPackage $map $pack $UpstreamDir $BuildOutputDir $verifiedStage $verified $tokens -LicenseSourceStage $sourceStage
$install=@($plan.files | Where-Object { 'install' -cin $_.targets })
$zipFiles=@($plan.files | Where-Object { 'zip' -cin $_.targets })
$actualPayload=@(Get-ChildItem -LiteralPath (Join-Path $release 'lib') -File)+@(Get-ChildItem -LiteralPath (Join-Path $release 'share/extension') -File)
$actualPaths=@($actualPayload | ForEach-Object { [IO.Path]::GetRelativePath($release,$_.FullName).Replace('\','/') })
if ($install.Count -ne $actualPaths.Count -or @($actualPaths | Where-Object { $_ -cnotin $install.destination }).Count -ne 0 -or
    'lib/vector.dll' -in $zipFiles.destination -or @($zipFiles | Where-Object { $_.destination -like 'share/extension/vector--*' }).Count) { throw 'Central candidate placement differs from adapter or bundles pgvector' }
if ($zipFiles.Count -ne ($install.Count+$pins.Count)) { throw 'Central candidate package source count differs' }
# Real existing central placement into the owned PG SDK used for the unchanged functional fixture.
Copy-PackageFiles $plan $PgRoot install
Write-WindowsPackageStage $plan $packageStage $packageK4
foreach ($f in $install) {
 if ((Sha (Join-Path $PgRoot $f.destination)) -cne (Sha $f.source)) { throw "Central install bytes differ: $($f.destination)" }
}
foreach ($f in $zipFiles) {
 if ((Sha (Join-Path $packageStage $f.destination)) -cne (Sha $f.source)) { throw "Central ZIP stage bytes differ: $($f.destination)" }
}
$k4=Get-Content -Raw -LiteralPath $packageK4 | ConvertFrom-Json
if (@($k4.licenses).Count -ne $pins.Count) { throw 'Central verified-license placement count mismatch' }
Compress-Archive -Path (Join-Path $packageStage '*') -DestinationPath $centralZip -CompressionLevel Optimal
$expected=@($zipFiles.destination)+@('PACKAGE-INFO.txt')
$z=[IO.Compression.ZipFile]::OpenRead($centralZip)
try {
 $members=@($z.Entries | Where-Object { $_.Name } | ForEach-Object { $_.FullName.Replace('\','/') })
 if ($members.Count -ne $expected.Count -or @($expected | Where-Object { $_ -cnotin $members }).Count -ne 0) { throw 'Central scratch ZIP member mismatch' }
 foreach ($dest in $expected) {
  $entry=@($z.Entries | Where-Object { $_.FullName.Replace('\','/') -ceq $dest })
  if ($entry.Count -ne 1) { throw "Central duplicate/missing member: $dest" }
  $stream=$entry[0].Open()
  try { if ((Get-FileHash -InputStream $stream -Algorithm SHA256).Hash.ToLowerInvariant() -cne (Sha (Join-Path $packageStage $dest))) { throw "Central ZIP byte mismatch: $dest" } }
  finally { $stream.Dispose() }
 }
} finally { $z.Dispose() }
N python.exe @('-B','-c','import sys,zipfile; z=zipfile.ZipFile(sys.argv[1]); assert z.testzip() is None; z.close()',$centralZip)
return [ordered]@{
 candidateOnly=$true; formalPackageReady=$false; formalRedistribution=$false;
 centralResolverUsed=$true; productionApplied=$false; existingK4=$true;
 persistentUpstreamReferences=@($cfg.persistentRefsSource.references).Count;
 sameRunnerVerifiedLicenseReferences=$pins.Count; aggregateSameRunnerSha256=$aggregateSha;
 historicalAggregateNoticeMatch=($aggregateSha -ceq $cfg.historicalAggregateNoticeSha256);
 persistentAggregateSupplied=$true; sourceTextExported=$false; distributedClosureApproved=$false;
 installMembers=$install.Count; exactInstallPlacements=$install.Count;
 zipMembers=$members.Count; exactZipPlacements=$members.Count; zipSha256=(Sha $centralZip);
 zipBytes=(Get-Item -LiteralPath $centralZip).Length; zipCrcPassed=$true; zipUploaded=$false;
 prerequisiteBundled=$false
}
