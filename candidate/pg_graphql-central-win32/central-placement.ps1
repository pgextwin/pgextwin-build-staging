[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Payload,
    [Parameter(Mandatory=$true)][string]$UpstreamDir,
    [Parameter(Mandatory=$true)][string]$PgRoot,
    [Parameter(Mandatory=$true)][int]$PgMajor,
    [Parameter(Mandatory=$true)][string]$OwnedRoot,
    [Parameter(Mandatory=$true)][string]$AboutJson
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$c=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'central-input.json') | ConvertFrom-Json
$decl=Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'extension.template.json') | ConvertFrom-Json -AsHashtable
$repoRoot=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
function N([string]$Exe,[string[]]$Argv) { & $Exe @Argv | Out-Host; if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" } }
function Digest([string]$p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
if ($PgMajor -ne $c.dispatchMajor -or (Digest $AboutJson) -cne $c.aboutJsonSha256) { throw 'Historical PG18 about JSON identity mismatch' }
$about=Get-Content -LiteralPath $AboutJson -Raw | ConvertFrom-Json
if (@($about.licenses).Count -ne $c.noticeTexts) { throw 'Historical license text count mismatch' }
$licenseRoot=Join-Path $Payload 'licenses'
if ((Digest (Join-Path $licenseRoot 'UPSTREAM-LICENSE')) -cne $c.licenseSha256 -or
    (Digest (Join-Path $licenseRoot 'THIRD_PARTY_NOTICES.txt')) -cne $c.noticeSha256) { throw 'Historical candidate license bytes mismatch' }
# Materialize only exact pinned references in an owned scratch Git repository.
# The named notice pin scope is the already measured whole lock, not a legal choice.
$packaging=Join-Path $OwnedRoot 'central-license-reference'
$stage=Join-Path $OwnedRoot 'central-verified-license-stage'
$sourceStage=Join-Path $OwnedRoot 'central-verified-sources'
$zipStage=Join-Path $OwnedRoot 'central-mapped-payload'
New-Item -ItemType Directory -Path (Join-Path $packaging 'licenses') | Out-Null
$entries=[Collections.Generic.List[object]]::new()
foreach ($row in $decl.license.files) { $entries.Add($row) }
$seen=@{}
foreach ($file in @(Get-ChildItem -LiteralPath $licenseRoot -File | Sort-Object Name)) {
    if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Nonregular license reference' }
    $path='licenses/'+$file.Name
    if ($seen.ContainsKey($path)) { throw 'Duplicate license reference' }
    $seen[$path]=$true
    if ($file.Name -cnotin @('UPSTREAM-LICENSE','THIRD_PARTY_NOTICES.txt')) {
        $pin=@($c.inventory.namedNoticePins | Where-Object name -CEQ $file.Name)
        if ($pin.Count -ne 1 -or $pin[0].sha256 -cne (Digest $file.FullName) -or $pin[0].bytes -ne $file.Length) {
            throw "Named notice does not match the fixed lock inventory: $($file.Name)"
        }
        $entries.Add([ordered]@{repositoryPath=$path;origin='build';generatedSource='buildOutput';generatedPath=$path;sha256=$pin[0].sha256})
    }
    Copy-Item -LiteralPath $file.FullName -Destination (Join-Path $packaging $path)
    $decl.packaging.files += ,([ordered]@{source='license';path=$path;destination=$path;targets=@('zip')})
}
$decl.license.files=$entries.ToArray()
if ($entries.Count -ne $seen.Count) { throw 'License reference roster incomplete' }
$decl | ConvertTo-Json -Depth 18 | Set-Content -LiteralPath (Join-Path $packaging 'extension.json') -Encoding utf8NoBOM
N git @('-C',$packaging,'init','-q')
N git @('-C',$packaging,'config','core.autocrlf','false')
N git @('-C',$packaging,'add','--','licenses','extension.json')
N git @('-C',$packaging,'-c','user.name=pgextwin candidate fixture','-c','user.email=candidate@example.invalid','-c','commit.gpgsign=false','commit','-qm','Temporary verified candidate license references')
$config=Join-Path $OwnedRoot 'central-license-pins.json'
$verifiedFile=Join-Path $OwnedRoot 'central-verified-blobs.json'
ConvertTo-Json -InputObject @($entries.ToArray()) -Depth 8 | Set-Content -LiteralPath $config -Encoding utf8NoBOM
N python.exe @('-B',(Join-Path $repoRoot 'scripts/verify-license-bytes.py'),'--license-files',$config,'--upstream-dir',$UpstreamDir,
    '--packaging-dir',$packaging,'--stage-dir',$stage,'--source-stage-dir',$sourceStage,'--verified-list',$verifiedFile)
$verified=Get-Content -LiteralPath $verifiedFile -Raw | ConvertFrom-Json
$packagingCommit=(& git -C $packaging rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $verified.upstreamCommit -cne $c.sourceCommit -or $verified.packagingCommit -cne $packagingCommit -or @($verified.licenses).Count -ne $entries.Count) { throw 'K4 exact identity mismatch' }
$map=Join-Path $OwnedRoot 'central-package-map.json'
$decl.packaging['schemaVersion']=1
$decl.packaging['distribution']=$decl.build.distribution
$decl.packaging | ConvertTo-Json -Depth 18 | Set-Content -LiteralPath $map -Encoding utf8NoBOM
. (Join-Path $repoRoot 'scripts/windows-package.ps1')
$majorKey=[string]$PgMajor
$tokens=@{extensionName='pg_graphql';upstreamRepository='supabase/pg_graphql';upstreamRef=$c.sourceTag;
    upstreamCommit=$c.sourceCommit;version=$c.version;pgMajor=$PgMajor;pgTested=$c.pgMinor.PSObject.Properties[$majorKey].Value;
    architecture='Windows x64'}
$plan=Resolve-WindowsPackage $map $packaging $UpstreamDir $Payload $stage $verified $tokens -LicenseSourceStage $sourceStage
$install=@($plan.files | Where-Object { 'install' -cin $_.targets })
$zip=@($plan.files | Where-Object { 'zip' -cin $_.targets })
if ($install.Count -ne 3 -or $zip.Count -ne $c.priorCandidateZipMembers) { throw 'Prior exact scratch candidate member layout mismatch' }
New-Item -ItemType Directory -Path $zipStage | Out-Null
Copy-PackageFiles $plan $zipStage zip
foreach ($entry in $zip) {
    $old=Join-Path $Payload $entry.destination
    $new=Join-Path $zipStage $entry.destination
    if ((Digest $old) -cne (Digest $new)) { throw "Central placement changed candidate bytes: $($entry.destination)" }
}
Copy-PackageFiles $plan $PgRoot install
foreach ($entry in $install) {
    if ((Digest (Join-Path $Payload $entry.destination)) -cne (Digest (Join-Path $PgRoot $entry.destination))) { throw "Install placement changed bytes: $($entry.destination)" }
}
# The actual driver calls Write-WindowsPackageStage (including PACKAGE-INFO
# and the verified-license list), not merely Copy-PackageFiles. Keep the
# historical 17-member candidate ZIP unchanged and inspect this separate scratch stage.
$driverStage=Join-Path $OwnedRoot 'central-driver-stage'
$driverLicenseList=Join-Path $OwnedRoot 'central-driver-license-list.json'
Write-WindowsPackageStage $plan $driverStage $driverLicenseList
foreach ($entry in $zip) {
    if ((Digest (Join-Path $driverStage $entry.destination)) -cne (Digest (Join-Path $zipStage $entry.destination))) { throw 'Central driver stage changed mapped bytes' }
}
$driverMembers=@(Get-ChildItem -LiteralPath $driverStage -Recurse -File)
$driverLicenses=Get-Content -Raw -LiteralPath $driverLicenseList | ConvertFrom-Json
if ($driverMembers.Count -ne ($zip.Count+1) -or
    -not (Test-Path -LiteralPath (Join-Path $driverStage 'PACKAGE-INFO.txt') -PathType Leaf) -or
    @($driverLicenses.licenses).Count -ne $entries.Count) { throw 'Actual driver stage layout differs' }
return [ordered]@{
    zipStage=$zipStage
    observations=[ordered]@{verifiedLicenseReferences=$entries.Count;namedCrateNoticeReferences=$entries.Count-2;
        installMembers=$install.Count;zipMembers=$zip.Count;exactZipPlacements=$zip.Count;exactInstallPlacements=$install.Count;
        existingK4=$true;existingCentralMap=$true;candidateLicensePolicyOnly=$true;formalPackageReady=$false;
        actualDriverStageMembers=$driverMembers.Count;actualDriverStageVerifiedLicenses=@($driverLicenses.licenses).Count;
        actualDriverStagePackageInfo=$true;actualFinalizerExecuted=$false}
}
