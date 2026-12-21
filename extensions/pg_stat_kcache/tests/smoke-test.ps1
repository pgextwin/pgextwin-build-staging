#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$PgRoot,
    [Parameter(Mandatory)][int]$PgPort,
    [Parameter(Mandatory)][int]$PostgreSqlMajor
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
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
try {
    [IO.File]::WriteAllText($pw, $pgPassword + [Environment]::NewLine, [Text.ASCIIEncoding]::new())
    & $initdb -D $data -U $role -A scram-sha-256 "--pwfile=$pw" --encoding=UTF8 --no-locale
    if ($LASTEXITCODE) { throw 'Failed to initialize disposable SCRAM cluster' }
    Remove-Item -LiteralPath $pw -Force
    & $ctl -D $data -l $log -o $opts -w start
    if ($LASTEXITCODE) { throw 'Failed to start disposable loopback PostgreSQL' }
    $pidPath = Join-Path $data 'postmaster.pid'
    $serverPid = [int]([IO.File]::ReadLines($pidPath) | Select-Object -First 1)
    Assert-PgKcacheStandardToken -ProcessId $serverPid
    Write-Host "PGEXTWIN_KCACHE_STANDARD_TOKEN_OK pg=$PostgreSqlMajor elevated=false localAdmin=false"
    $env:PGPASSWORD = $pgPassword
    & $psql @psqlArgs -v "pg_major=$PostgreSqlMajor" -f (Join-Path $PSScriptRoot 'functional.sql')
    if ($LASTEXITCODE) { throw 'CPU-only functional checks failed; no package admitted' }
    Write-Host "PGEXTWIN_ADMISSION_SMOKE_OK extension=pg_stat_kcache pg=$PostgreSqlMajor"
} finally {
    $env:PGPASSWORD = $oldPass
    $pgPassword = $null
    if (Test-Path -LiteralPath $pw) { Remove-Item -LiteralPath $pw -Force }
    if (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')) {
        & $ctl -D $data -m fast -w stop
        if ($LASTEXITCODE) { throw 'Disposable test cluster failed to stop; inspect before proceeding' }
    }
    Remove-Item -LiteralPath $work -Recurse -Force
}
