[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$Payload,
 [Parameter(Mandatory=$true)][string]$BuildOutputDir,
 [Parameter(Mandatory=$true)][string]$UpstreamDir,
 [Parameter(Mandatory=$true)][string]$PgRoot,
 [Parameter(Mandatory=$true)][int]$PgMajor,
 [Parameter(Mandatory=$true)][string]$OwnedRoot,
 [Parameter(Mandatory=$true)][string]$AboutJson
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$c=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'central-input.json') -Raw | ConvertFrom-Json
$template=Join-Path $PSScriptRoot 'extension.template.json'
$decl=Get-Content -LiteralPath $template -Raw | ConvertFrom-Json -AsHashtable
$repoRoot=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
function N([string]$Exe,[string[]]$Argv) { & $Exe @Argv | Out-Host; if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" } }
function Digest($p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
function RepoBlob($rel,$expected) {
 $tree=(& git -C $repoRoot rev-parse "HEAD:$rel").Trim()
 if ($LASTEXITCODE -ne 0 -or $tree -cne $expected) { throw "fixed checkout blob mismatch: $rel" }
 $work=(& git -C $repoRoot hash-object "--path=$rel" -- (Join-Path $repoRoot $rel)).Trim()
 if ($LASTEXITCODE -ne 0 -or $work -cne $expected) { throw "fixed worktree blob mismatch: $rel" }
}
if ($PgMajor -ne 18 -or -not $c.candidateOnly -or $c.notice.persistentBodySupplied -or $c.notice.distributionPolicyApproved) { throw 'wrong candidate-only input' }
RepoBlob 'candidate/pg_jsonschema-central-win32/extension.template.json' $c.templateBlob
RepoBlob 'scripts/verify-license-bytes.py' $c.existingCommon.k4Blob
RepoBlob 'scripts/windows-package.ps1' $c.existingCommon.packageBlob
if ((git -C $UpstreamDir rev-parse HEAD).Trim() -cne $c.sourceCommit -or $LASTEXITCODE -ne 0) { throw 'source commit mismatch' }
if ((Digest (Join-Path $UpstreamDir 'Cargo.lock')) -cne $c.lockSha256 -or (Digest $AboutJson) -cne $c.notice.aboutJsonSha256) { throw 'historical lock/about digest mismatch' }
$about=Get-Content -LiteralPath $AboutJson -Raw | ConvertFrom-Json
if (@($about.licenses).Count -ne $c.notice.licenseTexts) { throw 'historical candidate license text count differs' }
$licenseRoot=Join-Path $Payload 'licenses'
$staticLicense=Join-Path $PSScriptRoot 'upstream-reference/LICENSE'
RepoBlob 'candidate/pg_jsonschema-central-win32/upstream-reference/LICENSE' $c.rootLicenseBlob
if ((Digest $staticLicense) -cne $c.rootLicenseSha256 -or (Digest (Join-Path $licenseRoot 'UPSTREAM-LICENSE')) -cne $c.rootLicenseSha256 -or
    (Digest (Join-Path $licenseRoot 'THIRD_PARTY_NOTICES.txt')) -cne $c.notice.aggregateSha256) { throw 'fixed root/aggregate license bytes differ' }
$packaging=Join-Path $OwnedRoot 'central-license-reference'
$stage=Join-Path $OwnedRoot 'central-verified-licenses'
$sourceStage=Join-Path $OwnedRoot 'central-verified-sources'
$zipStage=Join-Path $OwnedRoot 'central-mapped-payload'
New-Item -ItemType Directory -Path (Join-Path $packaging 'licenses'),(Join-Path $BuildOutputDir 'licenses') | Out-Null
$installRows=@($decl.packaging.files | Where-Object { $_.source -ceq 'buildOutput' })
if ($installRows.Count -ne 3 -or ($decl.license.files | Where-Object { $_.repositoryPath -ceq 'licenses/LICENSE' }).upstreamPath -cne 'LICENSE') { throw 'existing #1885 placement input differs' }
# The existing candidate template has a future .md aggregate placeholder. This runner map instead
# retains the historical measured ZIP .txt paths; it does not write or publish an adopted manifest.
$entries=[Collections.Generic.List[object]]::new()
$rows=[Collections.Generic.List[object]]::new()
foreach ($row in $installRows) { $rows.Add($row) }
$entries.Add(@{repositoryPath='licenses/LICENSE';upstreamPath='LICENSE'})
$rows.Add(@{source='license';path='licenses/LICENSE';destination='licenses/UPSTREAM-LICENSE';targets=@('zip')})
Copy-Item -LiteralPath $staticLicense -Destination (Join-Path $packaging 'licenses/LICENSE')
$seen=@{}
foreach ($file in @(Get-ChildItem -LiteralPath $licenseRoot -File | Sort-Object Name)) {
 if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint -or $seen.ContainsKey($file.Name)) { throw 'invalid or duplicate candidate license reference' }
 $seen[$file.Name]=$true
 if ($file.Name -ceq 'UPSTREAM-LICENSE') { continue }
 $path='licenses/'+$file.Name
 if ($file.Name -ceq 'THIRD_PARTY_NOTICES.txt') { $sha=$c.notice.aggregateSha256 } else {
  $pin=@($c.inventory.possibleNamedPins | Where-Object name -CEQ $file.Name)
  if ($pin.Count -ne 1 -or $file.Length -ne $pin[0].bytes) { throw "unobserved named notice: $($file.Name)" }
  $sha=$pin[0].sha256
 }
 if ((Digest $file.FullName) -cne $sha) { throw "candidate license reference SHA mismatch: $($file.Name)" }
 Copy-Item -LiteralPath $file.FullName -Destination (Join-Path $packaging $path)
 Copy-Item -LiteralPath $file.FullName -Destination (Join-Path $BuildOutputDir $path)
 $entries.Add(@{repositoryPath=$path;origin='build';generatedSource='buildOutput';generatedPath=$path;sha256=$sha})
 $rows.Add(@{source='license';path=$path;destination=$path;targets=@('zip')})
}
if ($entries.Count -ne $c.priorNative.licenseMembers -or $seen.Count -ne $entries.Count) { throw 'prior candidate license roster count differs' }
# K4 operates on checked Git bytes. Only the runner-owned scratch reference tree is committed.
'* -text' | Set-Content -LiteralPath (Join-Path $packaging '.gitattributes') -Encoding utf8NoBOM
N git @('-C',$packaging,'init','-q')
N git @('-C',$packaging,'config','core.autocrlf','false')
N git @('-C',$packaging,'add','--','.gitattributes','licenses')
N git @('-C',$packaging,'-c','user.name=pgextwin candidate fixture','-c','user.email=candidate@example.invalid','-c','commit.gpgsign=false','commit','-qm','Temporary exact candidate K4 references')
$pinFile=Join-Path $OwnedRoot 'central-license-pins.json'
$verifiedFile=Join-Path $OwnedRoot 'central-verified-licenses.json'
ConvertTo-Json -InputObject @($entries.ToArray()) -Depth 8 | Set-Content -LiteralPath $pinFile -Encoding utf8NoBOM
N python.exe @('-B',(Join-Path $repoRoot 'scripts/verify-license-bytes.py'),'--license-files',$pinFile,'--upstream-dir',$UpstreamDir,'--packaging-dir',$packaging,'--stage-dir',$stage,'--source-stage-dir',$sourceStage,'--verified-list',$verifiedFile)
$verified=Get-Content -LiteralPath $verifiedFile -Raw | ConvertFrom-Json
$packagingCommit=(& git -C $packaging rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $verified.upstreamCommit -cne $c.sourceCommit -or $verified.packagingCommit -cne $packagingCommit -or @($verified.licenses).Count -ne $entries.Count) { throw 'K4 identity/count mismatch' }
$map=Join-Path $OwnedRoot 'central-package-map.json'
@{schemaVersion=1;distribution='dll-sql';files=$rows.ToArray();packageInfo=@('pg_jsonschema {version}','Upstream repository: {upstreamRepository}','Upstream commit: {upstreamCommit}','PostgreSQL: {pgTested}','Architecture: {architecture}')} | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $map -Encoding utf8NoBOM
. (Join-Path $repoRoot 'scripts/windows-package.ps1')
$tokens=@{extensionName='pg_jsonschema';upstreamRepository=$c.upstreamRepo;upstreamRef=$c.sourceTag;upstreamCommit=$c.sourceCommit;version=$c.version;pgMajor=18;pgTested='18.7';architecture='Windows x64'}
$plan=Resolve-WindowsPackage $map $packaging $UpstreamDir $BuildOutputDir $stage $verified $tokens -LicenseSourceStage $sourceStage
$install=@($plan.files | Where-Object { 'install' -cin $_.targets });$zip=@($plan.files | Where-Object { 'zip' -cin $_.targets })
$expectedInstall=@($c.oldPaths | Sort-Object -CaseSensitive);$actualInstall=@($install | ForEach-Object destination | Sort-Object -CaseSensitive)
$oldFiles=@(Get-ChildItem -LiteralPath $Payload -Recurse -File | ForEach-Object { [IO.Path]::GetRelativePath($Payload,$_.FullName).Replace('\','/') } | Sort-Object -CaseSensitive)
$newFiles=@($zip | ForEach-Object destination | Sort-Object -CaseSensitive)
if ($install.Count -ne $c.priorNative.installMembers -or $zip.Count -ne $c.priorNative.zipMembers -or
    ($expectedInstall -join "`n") -cne ($actualInstall -join "`n") -or ($oldFiles -join "`n") -cne ($newFiles -join "`n")) { throw 'historical candidate layout changed' }
New-Item -ItemType Directory -Path $zipStage | Out-Null
Copy-PackageFiles $plan $zipStage zip
foreach ($entry in $zip) { if ((Digest (Join-Path $Payload $entry.destination)) -cne (Digest (Join-Path $zipStage $entry.destination))) { throw "central ZIP placement byte mismatch: $($entry.destination)" } }
Copy-PackageFiles $plan $PgRoot install
foreach ($entry in $install) { if ((Digest (Join-Path $Payload $entry.destination)) -cne (Digest (Join-Path $PgRoot $entry.destination))) { throw "central install placement byte mismatch: $($entry.destination)" } }
return [ordered]@{zipStage=$zipStage;observations=[ordered]@{
 existingK4=$true;existingCentralMap=$true;staticUpstreamReferences=1;verifiedSameRunnerReferences=$entries.Count;
 exactInstallPlacements=$install.Count;exactZipPlacements=$zip.Count;oldZipMembers=$oldFiles.Count;
 sameRunnerAggregateSha256=$c.notice.aggregateSha256;persistentAggregateSupplied=$false;formalPackageReady=$false}}
