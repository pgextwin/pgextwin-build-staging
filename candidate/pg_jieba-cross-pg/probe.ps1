[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidateSet('18')][string]$PgMajor,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{40}$')][string]$ExpectedCommit
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$runnerTemp = $env:RUNNER_TEMP
if (-not $runnerTemp) { throw 'RUNNER_TEMP is required' }
$receiptPath = Join-Path $runnerTemp 'pg-jieba-cross-pg-receipt.json'
$root = Join-Path $runnerTemp ('pg-jieba-pg' + $PgMajor + '-' + [Guid]::NewGuid().ToString('N'))
$receipt = [ordered]@{
    status='fail'; phase='preflight'; pgMajor=[int]$PgMajor; candidateCommit=$null
    sourceCommit=$null; sdkSha256=$null; sdkBytes=$null; postgres=$null
    dllSha256=$null; zipSha256=$null; zipBytes=$null; smokeChecksPassed=0
    exportsVerified=0; zipEntries=0; functionalContractPr=1877; functionalChecksPassed=0; functionalScenarioCount=0; cleanup=$false; originalUpload=$false
    formalRedistribution=$false; candidateOnly=$true
}
$problem = $null
$pg = $null
$owned = $false
function Run-Native([string]$Exe,[string[]]$ArgsList) {
    & $Exe @ArgsList | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "$Exe failed ($LASTEXITCODE)" }
}
function Run-Bounded([string]$Exe,[string[]]$ArgsList,[int]$Seconds,[string]$Label) {
    if (@($ArgsList | Where-Object { $_.Contains('"') }).Count) { throw 'Unexpected quoted process argument' }
    $quoted = ($ArgsList | ForEach-Object { '"' + $_ + '"' }) -join ' '
    $stdout = Join-Path $root "$Label.stdout"
    $stderr = Join-Path $root "$Label.stderr"
    $proc = Start-Process -FilePath $Exe -ArgumentList $quoted -NoNewWindow -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
    try {
        if (-not $proc.WaitForExit($Seconds*1000)) {
            $proc.Kill($true)
            $null = $proc.WaitForExit(30000)
            throw "$Label timed out"
        }
        if ($proc.ExitCode -ne 0) {
            Get-Content -LiteralPath $stdout -Tail 35 -ErrorAction SilentlyContinue | Out-Host
            Get-Content -LiteralPath $stderr -Tail 35 -ErrorAction SilentlyContinue | Out-Host
            throw "$Label failed ($($proc.ExitCode))"
        }
    } finally { $proc.Dispose() }
}
try {
    New-Item -ItemType Directory -Path $root | Out-Null
    $owned = $true
    $pins = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'pins.json') -Raw | ConvertFrom-Json -AsHashtable
    $sdk = $pins.sdk[$PgMajor]
    if (-not $sdk -or $sdk.sha256 -cnotmatch '^[0-9a-f]{64}$' -or
        $sdk.file -cnotmatch ('^postgresql-' + $PgMajor + '\.\d+-\d+-windows-x64-binaries\.zip$')) {
        throw 'Missing or invalid fixed SDK pin'
    }
    $repo = (& git rev-parse --show-toplevel).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'Cannot resolve candidate root' }
    $head = (& git -C $repo rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0 -or $head -cne $ExpectedCommit -or $head -cne $env:GITHUB_SHA) {
        throw 'Candidate commit mismatch'
    }
    $receipt.candidateCommit = $head
    & git -C $repo merge-base --is-ancestor $pins.baseline.head $head
    if ($LASTEXITCODE -ne 0) { throw 'PG18 successful baseline is not an ancestor' }
    & git -C $repo diff --quiet $pins.baseline.head $head -- extensions/pg_jieba
    if ($LASTEXITCODE -ne 0) { throw 'PG18 source/build/license baseline was changed' }
    & git -C $repo diff --quiet HEAD -- extensions/pg_jieba
    if ($LASTEXITCODE -ne 0) { throw 'Candidate build input working tree changed' }

    $receipt.phase = 'sdk-download'
    $zipIn = Join-Path $root $sdk.file
    Invoke-WebRequest -Uri ('https://get.enterprisedb.com/postgresql/' + $sdk.file) -OutFile $zipIn -TimeoutSec 300
    $actualSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $zipIn).Hash.ToLowerInvariant()
    if ($actualSha -cne $sdk.sha256) { throw 'EDB SDK SHA-256 mismatch' }
    $receipt.sdkSha256 = $actualSha
    $receipt.sdkBytes = (Get-Item -LiteralPath $zipIn).Length
    $unpack = Join-Path $root 'edb'
    Expand-Archive -LiteralPath $zipIn -DestinationPath $unpack
    $pg = Join-Path $unpack 'pgsql'
    $pgConfig = Join-Path $pg 'bin\pg_config.exe'
    $version = (& $pgConfig --version).Trim()
    if ($LASTEXITCODE -ne 0 -or $version -cne ('PostgreSQL ' + $sdk.version)) {
        throw "Unexpected PostgreSQL version: $version"
    }
    $receipt.postgres = $version
    # Verify the successful build script will target only this disposable SDK.
    $pgPrefix = [IO.Path]::GetFullPath($pg).TrimEnd('\') + '\'
    foreach ($arg in @('--includedir-server','--includedir','--libdir','--pkglibdir','--sharedir','--bindir')) {
        $dir = (& $pgConfig $arg).Trim()
        if ($LASTEXITCODE -ne 0 -or -not [IO.Path]::GetFullPath($dir).StartsWith($pgPrefix,[StringComparison]::OrdinalIgnoreCase) -or
            -not (Test-Path -LiteralPath $dir -PathType Container)) { throw "SDK $arg is outside extracted root or missing" }
    }

    $receipt.phase = 'source'
    $src = Join-Path $root 'upstream'
    Run-Native 'git' @('-c','core.autocrlf=false','clone','--no-checkout','--quiet','https://github.com/jaiminpan/pg_jieba.git',$src)
    Run-Native 'git' @('-C',$src,'config','core.autocrlf','false')
    Run-Native 'git' @('-C',$src,'checkout','--detach','--quiet',$pins.upstream.commit)
    Run-Native 'git' @('-c','core.autocrlf=false','-C',$src,'submodule','update','--init','--recursive')
    $sourceHead = (& git -C $src rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0 -or $sourceHead -cne $pins.upstream.commit) { throw 'Source checkout mismatch' }
    $receipt.sourceCommit = $sourceHead

    $central = Join-Path $repo 'candidate\pg_jieba-central-win32'
    Run-Native 'python.exe' @('-B',(Join-Path $central 'test_static_central_input.py'),'--source',$src)
    $receipt.phase = 'build-smoke-package'
    $centralOutput = Join-Path $root 'central-output'
    $dist = Join-Path $centralOutput 'candidate-dist'
    $script = Join-Path $central 'adapter.ps1'
    $env:RUNNER_TEMP = $root
    try {
        Run-Bounded (Join-Path $PSHOME 'pwsh.exe') @('-NoProfile','-NonInteractive','-File',$script,'-PgRoot',$pg,'-UpstreamDir',$src,'-BuildOutputDir',$centralOutput,'-PostgreSqlMajor',$PgMajor) 1500 'build-smoke-package'
    } finally { $env:RUNNER_TEMP = $runnerTemp }

    $receipt.phase = 'verify-scratch-zip'
    $info = Get-Content -LiteralPath (Join-Path $dist 'build-info.json') -Raw | ConvertFrom-Json -AsHashtable
    $zipName = 'pg_jieba-2.0.1-pg' + $PgMajor + '-windows-x64-candidate.zip'
    if ($info.zip -cne $zipName -or $info.postgresqlMajor -ne [int]$PgMajor -or $info.postgresql -cne $version -or
        $info.upstreamCommit -cne $pins.upstream.commit -or $info.submoduleLibjieba.commit -cne $pins.upstream.submoduleCommit -or
        $info.upstreamTree -cne $pins.upstream.tree -or $info.controlVersion -cne '1.1.0' -or
        $info.smokeChecksPassed -ne 11 -or $info.exportsVerified -ne 13 -or -not $info.candidateOnly) {
        throw 'Candidate evidence mismatch'
    }
    $zipPath = Join-Path $dist $zipName
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zipPath).Hash.ToLowerInvariant()
    if ($hash -cne $info.zipSha256) { throw 'Scratch ZIP hash mismatch' }
    $receipt.dllSha256 = $info.dllSha256
    $receipt.zipSha256 = $hash
    $receipt.zipBytes = (Get-Item -LiteralPath $zipPath).Length
    $receipt.smokeChecksPassed = $info.smokeChecksPassed
    $receipt.exportsVerified = $info.exportsVerified
    $receipt.zipEntries = @($info.zipEntries).Count
    $receipt.phase = 'static-central-candidate'
    $receipt.centralStatic = & (Join-Path $central 'central-static-verify.ps1') -UpstreamDir $src -BuildOutputDir $centralOutput -PayloadZip $zipPath -OwnedRoot $root -PgVersion $version

    # Reuse #1877 functional contract in a second database on the already built, owned PG18 SDK.
    # The original #1780 smoke ran and stopped its disposable server before this step.
    $receipt.phase = 'functional-contract'
    $contractRoot = Join-Path $repo 'candidate\pg_jieba-central-win32'
    $data = Join-Path $root 'pg_jieba-candidate-work\data'
    $port = 15540 + [int]$PgMajor
    $log = Join-Path $root 'pg_jieba-functional-postgres.log'
    $oldPgUser = $env:PGUSER
    $oldEncoding = $env:PGCLIENTENCODING
    $env:PGUSER = 'postgres'
    $env:PGCLIENTENCODING = 'UTF8'
    try {
        Run-Bounded (Join-Path $pg 'bin\pg_ctl.exe') @('-D',$data,'-l',$log,'-o',"-p $port -c listen_addresses=127.0.0.1",'-w','-t','45','start') 65 'functional-start'
        Run-Bounded (Join-Path $pg 'bin\psql.exe') @('-h','127.0.0.1','-p',([string]$port),'-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-c','CREATE DATABASE pg_jieba_contract') 45 'functional-db'
        Run-Bounded (Join-Path $PSHOME 'pwsh.exe') @('-NoProfile','-NonInteractive','-File',(Join-Path $contractRoot 'tests\smoke-test.ps1'),'-PgRoot',$pg,'-Port',([string]$port),'-Database','pg_jieba_contract') 120 'functional-smoke'
        $result = Get-Content -LiteralPath (Join-Path $root 'functional-smoke.stdout') -Raw
        if ($result -notmatch '\[pg_jieba\] All 9 functional guarantee assertions passed\.') { throw 'Functional assertion result mismatch' }
        $receipt.functionalChecksPassed = 9
        $receipt.functionalScenarioCount = 3
        Run-Bounded (Join-Path $pg 'bin\pg_ctl.exe') @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'functional-stop'
    } finally {
        $env:PGUSER = $oldPgUser
        $env:PGCLIENTENCODING = $oldEncoding
    }
    $receipt.status = 'pass'
    $receipt.phase = 'complete'
} catch {
    $problem = $_
    Write-Host "Candidate failed at $($receipt.phase): $($_.Exception.Message)"
} finally {
    try {
        if ($owned) {
            $data = Join-Path $root 'pg_jieba-candidate-work\data'
            if ($pg -and (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid'))) {
                Run-Bounded (Join-Path $pg 'bin\pg_ctl.exe') @('-D',$data,'-m','immediate','-w','-t','30','stop') 45 'pg-cleanup'
            }
            if (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')) { throw 'Disposable PG cluster did not stop' }
            Remove-Item -LiteralPath $root -Recurse -Force
            $receipt.cleanup = -not (Test-Path -LiteralPath $root)
        }
    } catch {
        $receipt.cleanup = $false
        $receipt.status = 'fail'
        $receipt.phase = 'cleanup'
        if (-not $problem) { $problem = $_ }
    }
    if (-not $receipt.cleanup) { $receipt.status = 'fail'; if(-not $problem){ $problem = 'Scratch cleanup not confirmed' } }
    $receipt | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $receiptPath -Encoding utf8NoBOM
}
if ($problem) { throw $problem }
Write-Host "PG$PgMajor scratch probe PASS; result receipt only"
