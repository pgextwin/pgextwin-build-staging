[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidateSet('17')][string]$PgMajor,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{40}$')][string]$ExpectedCommit
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$runnerTemp=$env:RUNNER_TEMP
if(-not $runnerTemp){throw 'RUNNER_TEMP missing'}
$root=Join-Path $runnerTemp ('pgextwlist-pg17-'+[Guid]::NewGuid().ToString('N'))
$receiptPath=Join-Path $runnerTemp 'pgextwlist-pg17-receipt.json'
$receipt=[ordered]@{
    status='fail';phase='preflight';pgMajor=17;candidateCommit=$null;sourceCommit=$null
    sdkSha256=$null;sdkBytes=$null;postgres=$null;dllSha256=$null;zipSha256=$null
    zipBytes=$null;zipEntries=0;sourceZipEntries=0;smokeChecksTrue=0;exportsVerified=0
    aclChecks=0;cleanup=$false;originalUpload=$false;formalRedistribution=$false;candidateOnly=$true
}
$problem=$null;$owned=$false;$aclStarted=$false;$pg=$null
function Run-Native([string]$Exe,[string[]]$ArgsList){
    & $Exe @ArgsList | Out-Host
    if($LASTEXITCODE -ne 0){throw "$Exe failed ($LASTEXITCODE)"}
}
function Run-Bounded([string]$Exe,[string[]]$ArgsList,[int]$Seconds,[string]$Label){
    if(@($ArgsList|Where-Object{$_.Contains('"')}).Count){throw 'Unexpected quoted process argument'}
    $quoted=($ArgsList|ForEach-Object{'"'+$_+'"'}) -join ' '
    $stdout=Join-Path $root "$Label.stdout";$stderr=Join-Path $root "$Label.stderr"
    $p=Start-Process -FilePath $Exe -ArgumentList $quoted -NoNewWindow -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
    try {
        if(-not $p.WaitForExit($Seconds*1000)){
            $p.Kill($true);$null=$p.WaitForExit(30000);throw "$Label timed out"
        }
        if($p.ExitCode -ne 0){
            Get-Content -LiteralPath $stdout -Tail 35 -ErrorAction SilentlyContinue|Out-Host
            Get-Content -LiteralPath $stderr -Tail 35 -ErrorAction SilentlyContinue|Out-Host
            throw "$Label failed ($($p.ExitCode))"
        }
    } finally {$p.Dispose()}
}
try {
    New-Item -ItemType Directory -Path $root|Out-Null;$owned=$true
    $pins=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'pins.json') -Raw|ConvertFrom-Json -AsHashtable
    $repo=(& git rev-parse --show-toplevel).Trim()
    if($LASTEXITCODE -ne 0){throw 'Cannot resolve candidate root'}
    $head=(& git -C $repo rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $head -cne $ExpectedCommit -or $head -cne $env:GITHUB_SHA){throw 'Candidate commit mismatch'}
    $receipt.candidateCommit=$head
    & git -C $repo merge-base --is-ancestor $pins.previousSuccessful.head $head
    if($LASTEXITCODE -ne 0){throw 'PG16-success baseline not an ancestor'}
    & git -C $repo diff --quiet $pins.previousSuccessful.head $head -- extensions/pgextwlist ':(exclude)extensions/pgextwlist/build-candidate.ps1'
    if($LASTEXITCODE -ne 0){throw 'Successful license/source/test baseline changed'}
    & git -C $repo diff --quiet HEAD -- extensions/pgextwlist
    if($LASTEXITCODE -ne 0){throw 'Candidate working tree changed'}
    if(Get-LocalUser -Name 'pgextmeasure' -ErrorAction SilentlyContinue){throw 'Scratch ACL test user already exists'}

    $receipt.phase='sdk-download'
    $sdk=$pins.sdk
    if($sdk.pgMajor -ne 17 -or $sdk.file -cne 'postgresql-17.12-4-windows-x64-binaries.zip' -or $sdk.sha256 -cnotmatch '^[0-9a-f]{64}$'){throw 'Invalid fixed SDK pin'}
    $sdkZip=Join-Path $root $sdk.file
    Invoke-WebRequest -Uri ('https://get.enterprisedb.com/postgresql/'+$sdk.file) -OutFile $sdkZip -TimeoutSec 300
    $sha=(Get-FileHash -LiteralPath $sdkZip -Algorithm SHA256).Hash.ToLowerInvariant()
    if($sha -cne $sdk.sha256){throw 'SDK SHA mismatch'}
    $receipt.sdkSha256=$sha;$receipt.sdkBytes=(Get-Item -LiteralPath $sdkZip).Length
    $unpack=Join-Path $root 'edb'
    Expand-Archive -LiteralPath $sdkZip -DestinationPath $unpack
    $pg=Join-Path $unpack 'pgsql'
    $pgConfig=Join-Path $pg 'bin\pg_config.exe'
    $version=(& $pgConfig --version).Trim()
    if($LASTEXITCODE -ne 0 -or $version -cne 'PostgreSQL 17.12'){throw "Unexpected PG version: $version"}
    $receipt.postgres=$version
    $prefix=[IO.Path]::GetFullPath($pg).TrimEnd('\')+'\'
    foreach($flag in @('--includedir-server','--includedir','--libdir','--pkglibdir','--sharedir','--bindir')){
        $dir=(& $pgConfig $flag).Trim()
        if($LASTEXITCODE -ne 0 -or -not [IO.Path]::GetFullPath($dir).StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase) -or
           -not(Test-Path -LiteralPath $dir -PathType Container)){throw "SDK $flag outside scratch or missing"}
    }

    $receipt.phase='source'
    $src=Join-Path $root 'upstream'
    Run-Native 'git' @('-c','core.autocrlf=false','clone','--no-checkout','--quiet','https://github.com/dimitri/pgextwlist.git',$src)
    Run-Native 'git' @('-C',$src,'config','core.autocrlf','false')
    Run-Native 'git' @('-C',$src,'checkout','--detach','--quiet',$pins.upstream.commit)
    $sourceHead=(& git -C $src rev-parse HEAD).Trim()
    if($LASTEXITCODE -ne 0 -or $sourceHead -cne $pins.upstream.commit){throw 'Source pin mismatch'}
    $receipt.sourceCommit=$sourceHead

    $dist=Join-Path $root 'dist'
    $env:RUNNER_TEMP=$root
    try {
        $receipt.phase='build-smoke-package'
        Run-Bounded (Join-Path $PSHOME 'pwsh.exe') @('-NoProfile','-NonInteractive','-File',(Join-Path $repo 'extensions\pgextwlist\build-candidate.ps1'),'-PgRoot',$pg,'-UpstreamDir',$src,'-DistDir',$dist,'-PgMajor','17') 1200 'build-smoke-package'
        $receipt.phase='acl-probe'
        $aclStarted=$true
        Run-Bounded (Join-Path $PSHOME 'pwsh.exe') @('-NoProfile','-NonInteractive','-File',(Join-Path $repo 'extensions\pgextwlist\tests\measure-acl.ps1'),'-PgRoot',$pg,'-DistDir',$dist) 300 'acl-probe'
    } finally {$env:RUNNER_TEMP=$runnerTemp}
    $acl=Get-Content -LiteralPath (Join-Path $dist 'acl-measure.txt') -Raw
    $markers=@('users_write=false','users_read_execute=true','general_user_write_exit_pgextwlist.dll=3','general_user_write_exit_postgresql.conf=3','general_user_write_denied=true','postgres_start_with_restrictive_acl=true','whitelist_ok=true')
    foreach($m in $markers){if($acl -notmatch [regex]::Escape($m)){throw "Existing ACL observation missing: $m"}}
    $receipt.aclChecks=$markers.Count

    $receipt.phase='verify-scratch-zip'
    $info=Get-Content -LiteralPath (Join-Path $dist 'build-info.json') -Raw|ConvertFrom-Json -AsHashtable
    $zipName='pgextwlist-1.20-pg17-windows-x64-candidate.zip'
    if($info.zip -cne $zipName -or $info.postgresqlMajor -ne 17 -or $info.postgresql -cne $version -or
       $info.upstreamCommit -cne $pins.upstream.commit -or $info.upstreamTree -cne $pins.upstream.tree -or
       $info.smokeChecksTrue -ne 9 -or $info.exportsVerified -ne 2 -or -not $info.candidateOnly){throw 'Candidate evidence mismatch'}
    $zip=Join-Path $dist $zipName
    $hash=(Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash.ToLowerInvariant()
    if($hash -cne $info.zipSha256){throw 'Scratch ZIP SHA mismatch'}
    $receipt.dllSha256=$info.dllSha256;$receipt.zipSha256=$hash;$receipt.zipBytes=(Get-Item -LiteralPath $zip).Length
    $receipt.zipEntries=@($info.zipEntries).Count;$receipt.sourceZipEntries=@($info.sourceZipEntries).Count
    $receipt.smokeChecksTrue=$info.smokeChecksTrue;$receipt.exportsVerified=$info.exportsVerified
    $receipt.phase='complete';$receipt.status='pass'
} catch {
    $problem=$_;Write-Host "Probe failed at $($receipt.phase): $($_.Exception.Message)"
} finally {
    try {
        if($owned){
            foreach($name in @('pgextwlist-candidate-work','pgextwlist-acl-measure')){
                $data=Join-Path (Join-Path $root $name) 'data'
                if($pg -and (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid'))){
                    Run-Bounded (Join-Path $pg 'bin\pg_ctl.exe') @('-D',$data,'-m','immediate','-w','-t','30','stop') 45 ('cleanup-'+$name)
                }
                if(Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')){throw 'Scratch PostgreSQL did not stop'}
            }
            if($aclStarted -and (Get-LocalUser -Name 'pgextmeasure' -ErrorAction SilentlyContinue)){
                Remove-LocalUser -Name 'pgextmeasure'
            }
            if($aclStarted -and (Get-LocalUser -Name 'pgextmeasure' -ErrorAction SilentlyContinue)){throw 'Scratch ACL user cleanup failed'}
            Remove-Item -LiteralPath $root -Recurse -Force
            $receipt.cleanup=-not(Test-Path -LiteralPath $root)
        }
    } catch {$receipt.cleanup=$false;$receipt.status='fail';$receipt.phase='cleanup';if(-not $problem){$problem=$_}}
    if(-not $receipt.cleanup){$receipt.status='fail';if(-not $problem){$problem='Scratch cleanup not confirmed'}}
    $receipt|ConvertTo-Json -Depth 4|Set-Content -LiteralPath $receiptPath -Encoding utf8NoBOM
}
if($problem){throw $problem}
Write-Host 'PG17 pgextwlist smoke and ACL PASS; receipt only'
