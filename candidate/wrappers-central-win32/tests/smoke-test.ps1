[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$PgRoot,
    [Parameter(Mandatory=$true)][int]$PgPort,
    [Parameter(Mandatory=$true)][ValidateSet(15,16,17,18)][int]$PostgreSqlMajor,
    [switch]$ExistingProbeServer,
    [string]$ExistingProbeDataDir = '',
    [string]$FixtureSourcePath = ''
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$bin = Join-Path $PgRoot 'bin'
$version = (& (Join-Path $bin 'pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $version -notmatch ('^PostgreSQL ' + $PostgreSqlMajor + '\.')) {
    throw "Wrong PostgreSQL major: $version"
}
$names = @(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'functional-cases.json') -Raw | ConvertFrom-Json)
if ($names.Count -lt 1 -or @($names | Sort-Object -Unique).Count -ne $names.Count) { throw 'Duplicate or empty expected functional case IDs' }
$sql = Join-Path $PSScriptRoot 'smoke.sql'
$root = $null
$data = $null
$ownedServerAttempted = $false
$receipt = $null
$fixtureProcess = $null
try {
    if ($ExistingProbeServer) {
        # This mode is only for the owned runner fixture, never a local user DB.
        $expected = Join-Path $env:RUNNER_TEMP 'bounded-probe-wrappers/data'
        if (-not $ExistingProbeDataDir -or [IO.Path]::GetFullPath($ExistingProbeDataDir) -ine [IO.Path]::GetFullPath($expected) -or
            -not (Test-Path -LiteralPath (Join-Path $ExistingProbeDataDir 'postmaster.pid'))) {
            throw 'existing server is not the owned probe cluster'
        }
        $actual = (& (Join-Path $bin 'psql.exe') -X -w -qAt -v ON_ERROR_STOP=1 -h 127.0.0.1 -p $PgPort -U postgres -d postgres -c 'SHOW data_directory').Trim()
        if ($LASTEXITCODE -ne 0 -or [IO.Path]::GetFullPath($actual) -ine [IO.Path]::GetFullPath($expected)) { throw 'existing server data directory differs' }
    } else {
        # Standalone candidate path needs the same authorized, fixed upstream
        # source. No live service, trust-store changes or source retrieval.
        if (-not $FixtureSourcePath) { $FixtureSourcePath = Join-Path (Split-Path -Parent $PSScriptRoot) 'build/fixture/auth0-source.py' }
        if (-not (Test-Path -LiteralPath $FixtureSourcePath -PathType Leaf)) { throw 'pinned Auth0 fixture source not supplied' }
        $fixtureBlob = (& git hash-object --no-filters -- $FixtureSourcePath).Trim()
        if ($LASTEXITCODE -ne 0 -or $fixtureBlob -cne '3280ee672fa64bd2b9b76970b6a9bfda86ebd327') { throw 'pinned Auth0 fixture bytes differ' }
        $launcher = Join-Path (Split-Path -Parent $PSScriptRoot) 'fixture_server.py'
        if (-not (Test-Path -LiteralPath $launcher -PathType Leaf)) { throw 'Auth0 fixture launcher not supplied' }
        $root = [IO.Directory]::CreateTempSubdirectory('pgextwin-wrappers-').FullName
        $python=(Get-Command python.exe -ErrorAction Stop).Source
        $fixtureProcess=Start-Process -FilePath $python -ArgumentList @('-u',('"'+$launcher+'"'),('"'+$FixtureSourcePath+'"')) -PassThru -NoNewWindow -RedirectStandardOutput (Join-Path $root 'fixture.stdout') -RedirectStandardError (Join-Path $root 'fixture.stderr')
        $ready=$false
        for ($i=0;$i -lt 30;$i++) {
            if ($fixtureProcess.HasExited) { throw 'local Auth0 fixture exited before ready' }
            try { $check=Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:3796/' -NoProxy -TimeoutSec 2; if ($check.StatusCode -eq 200) { $ready=$true;break } } catch { Start-Sleep -Seconds 1 }
        }
        if (-not $ready) { throw 'Auth0 fixture not ready' }
        $env:NO_PROXY='127.0.0.1,localhost'
        $data = Join-Path $root 'data'
        $log = Join-Path $root 'postgres.log'
        & (Join-Path $bin 'initdb.exe') -D $data -U postgres -A trust --encoding=UTF8 --no-locale | Out-Host
        if ($LASTEXITCODE -ne 0) { throw 'initdb failed' }
        # Same file-backed pg_ctl parent wait as successful #1801; no shared
        # pipe inherited by the PostgreSQL worker.
        $startOut = Join-Path $root 'pgctl-start.stdout'
        $startErr = Join-Path $root 'pgctl-start.stderr'
        $startArgs = @('-D',('"'+$data+'"'),'-l',('"'+$log+'"'),'-o',('"-h 127.0.0.1 -p '+$PgPort+'"'),'-t','60','-w','start')
        $ownedServerAttempted = $true
        $process = Start-Process -FilePath (Join-Path $bin 'pg_ctl.exe') -ArgumentList $startArgs -PassThru -NoNewWindow -RedirectStandardOutput $startOut -RedirectStandardError $startErr
        try {
            if (-not $process.WaitForExit(90000)) { throw 'pg_ctl parent did not exit after startup deadline' }
            if (Test-Path -LiteralPath $startOut) { Get-Content -LiteralPath $startOut | Out-Host }
            if (Test-Path -LiteralPath $startErr) { Get-Content -LiteralPath $startErr | Out-Host }
            if ($process.ExitCode -ne 0) { throw "pg_ctl start exit $($process.ExitCode)" }
        } finally { $process.Dispose() }
    }

    $rows = @(& (Join-Path $bin 'psql.exe') -X -w -qAt -v ON_ERROR_STOP=1 -h 127.0.0.1 -p $PgPort -U postgres -d postgres -f $sql)
    if ($LASTEXITCODE -ne 0) { throw 'wrappers functional SQL failed' }
    $matched = @($rows | Where-Object { $_ -cmatch '^FUNCTIONAL_OK:' })
    if ($matched.Count -ne $names.Count) { throw "Functional case count differs: $($matched.Count)/$($names.Count)" }
    foreach ($id in $names) {
        if (@($matched | Where-Object { $_ -ceq ('FUNCTIONAL_OK:'+$id) }).Count -ne 1) {
            throw "Missing or duplicate functional SQL result: $id"
        }
    }
    $rows | Where-Object { $_ } | Out-Host
    $receipt = [ordered]@{
        count=$names.Count; passed=$matched.Count; caseIds=@($names);
        sqlSha256=(Get-FileHash -LiteralPath $sql -Algorithm SHA256).Hash.ToLowerInvariant();
        loopbackOnly=$true; usedExistingProbeServer=[bool]$ExistingProbeServer;
        serverStopped=$null; txRolledBack=$true; feature='auth0_fdw'; liveService=$false; tlsPositiveVerified=$false
    }
} finally {
    try {
        if ($null -ne $fixtureProcess) {
            try { if (-not $fixtureProcess.HasExited) { $fixtureProcess.Kill(); if (-not $fixtureProcess.WaitForExit(10000)) { throw 'Auth0 fixture did not exit' } } }
            finally { $fixtureProcess.Dispose() }
        }
    } finally {
    if (-not $ExistingProbeServer -and $null -ne $root) {
        if ($ownedServerAttempted -and (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid'))) {
            & (Join-Path $bin 'pg_ctl.exe') -D $data -m fast -w stop | Out-Host
            if ($LASTEXITCODE -ne 0 -or (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid'))) {
                throw 'owned functional PostgreSQL server did not stop'
            }
        }
        Remove-Item -LiteralPath $root -Recurse -Force
        if ($null -ne $receipt) { $receipt.serverStopped = $true }
    }
    }
}
'WRAPPERS_SMOKE_RECEIPT:' + ($receipt | ConvertTo-Json -Depth 8 -Compress)
