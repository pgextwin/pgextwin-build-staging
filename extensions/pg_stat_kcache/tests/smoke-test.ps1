#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$PgRoot,
    [Parameter(Mandatory)][int]$PgPort,
    [Parameter(Mandatory)][int]$PostgreSqlMajor
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
if ($PostgreSqlMajor -notin @(15,19) -or -not [System.OperatingSystem]::IsWindows() -or $PgPort -ne 55432) {
    throw 'Wrong Windows CPU-only smoke scope'
}
. (Join-Path $PSScriptRoot 'verify-standard-token.ps1')
$initdb = Join-Path $PgRoot 'bin/initdb.exe'
$ctl = Join-Path $PgRoot 'bin/pg_ctl.exe'
$psql = Join-Path $PgRoot 'bin/psql.exe'
$work = [IO.Directory]::CreateTempSubdirectory('pgextwin-pg-stat-kcache-').FullName
$data = Join-Path $work 'data'
$log = Join-Path $work 'postgres.log'
$pw = Join-Path $work 'pg-init-password.txt'
$role = 'pgextwin_kcache_test'
$pgPassword = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(24))
$oldPass = $env:PGPASSWORD
$opts = "-p $PgPort -c listen_addresses=127.0.0.1 -c shared_preload_libraries=pg_stat_statements,pg_stat_kcache -c compute_query_id=on"
$psqlArgs = @('-X','-h','127.0.0.1','-p',"$PgPort",'-U',$role,'-d','postgres','-v','ON_ERROR_STOP=1')
$phase = 'initdb'
$primaryFailure = $null
$cleanupFailure = $null
$serverStarted = $false
try {
    [IO.File]::WriteAllText($pw, $pgPassword + [Environment]::NewLine, [Text.ASCIIEncoding]::new())
    & $initdb -D $data -U $role -A scram-sha-256 "--pwfile=$pw" --encoding=UTF8 --no-locale
    if ($LASTEXITCODE) { throw 'Failed to initialize disposable SCRAM cluster' }
    Remove-Item -LiteralPath $pw -Force
    $phase = 'start'
    & $ctl -D $data -l $log -o $opts -w start
    if ($LASTEXITCODE) { throw 'Failed to start disposable loopback PostgreSQL' }
    $serverStarted = $true
    $phase = 'standard-token'
    $pidPath = Join-Path $data 'postmaster.pid'
    $serverPid = [int]([IO.File]::ReadLines($pidPath) | Select-Object -First 1)
    Assert-PgKcacheStandardToken -ProcessId $serverPid
    Write-Host "PGEXTWIN_KCACHE_STANDARD_TOKEN_OK pg=$PostgreSqlMajor elevated=false localAdmin=false"
    $phase = 'cpu-only-sql'
    $env:PGPASSWORD = $pgPassword
    & $psql @psqlArgs -v "pg_major=$PostgreSqlMajor" -f (Join-Path $PSScriptRoot 'functional.sql')
    if ($LASTEXITCODE) { throw 'CPU-only functional checks failed; no package admitted' }
} catch {
    $primaryFailure = $_
    Write-Host "PGEXTWIN_KCACHE_PRIMARY_FAIL pg=$PostgreSqlMajor phase=$phase type=$($_.Exception.GetType().Name)"
} finally {
    $env:PGPASSWORD = $oldPass
    $pgPassword = $null
    try {
        if (Test-Path -LiteralPath $pw) { Remove-Item -LiteralPath $pw -Force }
        $pidPath = Join-Path $data 'postmaster.pid'
        if ($serverStarted -or (Test-Path -LiteralPath $pidPath)) {
            & $ctl -D $data -m fast -t 25 -w stop
            $stopExit = $LASTEXITCODE
            if ($stopExit -ne 0 -or (Test-Path -LiteralPath $pidPath)) {
                Write-Host "PGEXTWIN_KCACHE_CLEANUP_FAIL pg=$PostgreSqlMajor stop_exit=$stopExit"
                # Only the disposable data directory is queried; never kill a PID or another cluster.
                & $ctl -D $data status
                Write-Host "PGEXTWIN_KCACHE_STATUS pg=$PostgreSqlMajor status_exit=$LASTEXITCODE pid_file=$(Test-Path -LiteralPath $pidPath)"
                if (Test-Path -LiteralPath $log) {
                    Get-Content -LiteralPath $log -Tail 24 |
                        Where-Object { $_ -match 'FATAL:|PANIC:|received fast shutdown request|database system is shut down' } |
                        ForEach-Object { Write-Host ("PGEXTWIN_KCACHE_SERVER_DIAG " + $_) }
                }
                throw 'Disposable test cluster shutdown could not be verified; data directory retained until the runner is cleaned'
            }
        }
        Remove-Item -LiteralPath $work -Recurse -Force
    } catch {
        $cleanupFailure = $_
        Write-Host "PGEXTWIN_KCACHE_CLEANUP_EXCEPTION pg=$PostgreSqlMajor type=$($_.Exception.GetType().Name)"
    }
}
if ($null -ne $primaryFailure) { throw $primaryFailure }
if ($null -ne $cleanupFailure) { throw $cleanupFailure }
Write-Host "PGEXTWIN_ADMISSION_SMOKE_OK extension=pg_stat_kcache pg=$PostgreSqlMajor"
