[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$PgRoot,
 [Parameter(Mandatory=$true)][int]$PgPort,
 [Parameter(Mandatory=$true)][int]$PostgreSqlMajor
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root=$env:RUNNER_TEMP
if (-not $root -or $PostgreSqlMajor -ne 18 -or $PgPort -ne 15558 -or
    [IO.Path]::GetFullPath($PgRoot) -ine [IO.Path]::GetFullPath((Join-Path $root 'edb/pgsql'))) {
 throw 'Expected only the owned PG18 candidate smoke frame'
}
$data=Join-Path $root 'pg_jieba-candidate-work/data'
if (-not (Test-Path -LiteralPath (Join-Path $data 'PG_VERSION') -PathType Leaf) -or
    (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid'))) { throw 'Owned stopped fixture cluster unavailable' }
$log=Join-Path $root 'pg_jieba-functional-postgres.log'
# Preserve the previous file-backed process bounds inside the common test host.
function Run-Bounded([string]$Exe,[string[]]$ArgsList,[int]$Seconds,[string]$Label) {
 if (@($ArgsList | Where-Object { $_.Contains('"') }).Count) { throw 'Unexpected quoted process argument' }
 $quoted=($ArgsList | ForEach-Object { '"' + $_ + '"' }) -join ' '
 $stdout=Join-Path $root "$Label.stdout"
 $stderr=Join-Path $root "$Label.stderr"
 $proc=Start-Process -FilePath $Exe -ArgumentList $quoted -NoNewWindow -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
 try {
  if (-not $proc.WaitForExit($Seconds*1000)) {
   $proc.Kill($true)
   $null=$proc.WaitForExit(30000)
   throw "$Label timed out"
  }
  if ($proc.ExitCode -ne 0) {
   Get-Content -LiteralPath $stdout -Tail 35 -ErrorAction SilentlyContinue | Out-Host
   Get-Content -LiteralPath $stderr -Tail 35 -ErrorAction SilentlyContinue | Out-Host
   throw "$Label failed ($($proc.ExitCode))"
  }
 } finally { $proc.Dispose() }
}
# These are the same explicit, non-secret loopback test settings as the prior direct smoke.
$env:PGUSER='postgres'
$env:PGCLIENTENCODING='UTF8'
$pgCtl=Join-Path $PgRoot 'bin/pg_ctl.exe'
$passed=$false
try {
 Run-Bounded $pgCtl @('-D',$data,'-l',$log,'-o',"-p $PgPort -c listen_addresses=127.0.0.1",'-w','-t','45','start') 65 'functional-start'
 Run-Bounded (Join-Path $PgRoot 'bin/psql.exe') @('-h','127.0.0.1','-p',([string]$PgPort),'-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-c','CREATE DATABASE pg_jieba_contract') 45 'functional-db'
 # Keep the original #1877 functional assertions, SQL and database path exactly.
 Run-Bounded (Join-Path $PSHOME 'pwsh.exe') @('-NoProfile','-NonInteractive','-File',(Join-Path $PSScriptRoot 'smoke-test.ps1'),'-PgRoot',$PgRoot,'-Port',([string]$PgPort),'-Database','pg_jieba_contract') 120 'functional-smoke'
 $result=Get-Content -LiteralPath (Join-Path $root 'functional-smoke.stdout') -Raw
 if ($result -notmatch '\[pg_jieba\] All 9 functional guarantee assertions passed\.') { throw 'Functional assertion result mismatch' }
 $passed=$true
} finally {
 if (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')) {
  Run-Bounded $pgCtl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'functional-stop'
 }
 if (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid')) { throw 'Owned functional PG server did not stop' }
}
if (-not $passed) { throw 'Functional assertion result absent' }
$observation=[ordered]@{checks=9;scenarios=3;serverStopped=$true;usedBuilderOwnedCluster=$true;freshDatabase=$true;loopbackOnly=$true;candidateOnly=$true}
Write-Output ('PGEXTWIN_CENTRAL_RESULT='+($observation | ConvertTo-Json -Compress))
