#Requires -Version 7.0
[CmdletBinding()]
param(
 [Parameter(Mandatory)][string]$PgRoot,
 [Parameter(Mandatory)][int]$PgPort,
 [Parameter(Mandatory)][int]$PostgreSqlMajor
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if ($PostgreSqlMajor -ne 18) { throw 'PG18 candidate only' }
$bin=Join-Path $PgRoot 'bin'
$v=(& (Join-Path $bin 'pg_config.exe') --version).Trim()
if ($LASTEXITCODE -ne 0 -or $v -cne 'PostgreSQL 18.7') { throw 'Wrong PG18 host' }
$root=[IO.Directory]::CreateTempSubdirectory('redis-fdw-central-smoke-').FullName
$data=Join-Path $root 'data'
$log=Join-Path $root 'pg.log'
$ready=Join-Path $root 'ready.json'
$stop=Join-Path $root 'stop'
$metrics=Join-Path $root 'metrics.json'
$sqlPath=Join-Path $root 'smoke.sql'
$pgCtl=Join-Path $bin 'pg_ctl.exe'
$python=(Get-Command python -CommandType Application | Select-Object -First 1).Source
$server=$null;$pgStarted=$false;$fixtureStopped=$false;$facts=$null;$checks=@()
function Quote-Args([string[]]$Values) {
 if (@($Values | Where-Object {$_.Contains('"')}).Count) {throw 'Unexpected quoted argument'}
 return ($Values | ForEach-Object {'"'+$_+'"'}) -join ' '
}
function Run-Bounded([string]$Exe,[string[]]$Arg,[int]$Seconds,[string]$Name) {
 $out=Join-Path $root "$Name.stdout"
 $err=Join-Path $root "$Name.stderr"
 $proc=Start-Process -FilePath $Exe -ArgumentList (Quote-Args $Arg) -PassThru -NoNewWindow -RedirectStandardOutput $out -RedirectStandardError $err
 try {
   if (!$proc.WaitForExit($Seconds*1000)) {$proc.Kill($true);$proc.WaitForExit();throw "$Name timed out"}
   if ($proc.ExitCode -ne 0) {Get-Content -LiteralPath $err -Tail 25 | Out-Host;throw "$Name failed ($($proc.ExitCode))"}
 } finally {$proc.Dispose()}
}
try {
 $server=Start-Process -FilePath $python -ArgumentList (Quote-Args @('-B',(Join-Path $PSScriptRoot 'resp_fixture.py'),'--ready',$ready,'--stop',$stop,'--metrics',$metrics)) -PassThru -NoNewWindow -RedirectStandardOutput (Join-Path $root 'resp.stdout') -RedirectStandardError (Join-Path $root 'resp.stderr')
 $timer=[Diagnostics.Stopwatch]::StartNew()
 while (!(Test-Path -LiteralPath $ready)) {
  if ($server.HasExited -or $timer.Elapsed.TotalSeconds -gt 10) {throw 'RESP fixture not ready'}
  Start-Sleep -Milliseconds 100
 }
 $port=(Get-Content -LiteralPath $ready -Raw | ConvertFrom-Json).port
 if (($port -isnot [long] -and $port -isnot [int]) -or $port -lt 1 -or $port -gt 65535) {throw 'RESP fixture port invalid'}
 Run-Bounded (Join-Path $bin 'initdb.exe') @('-D',$data,'-U','postgres','--auth=trust','-E','UTF8') 120 'initdb'
 @("port=$PgPort","listen_addresses='127.0.0.1'") | Add-Content -LiteralPath (Join-Path $data 'postgresql.conf') -Encoding ascii
 $pgStarted=$true
 Run-Bounded $pgCtl @('-D',$data,'-l',$log,'-w','-t','30','start') 45 'pg-start'
 (Get-Content -LiteralPath (Join-Path $PSScriptRoot 'fixture.sql') -Raw).Replace('__REDIS_PORT__',"$port") | Set-Content -LiteralPath $sqlPath -Encoding utf8NoBOM
 Run-Bounded (Join-Path $bin 'psql.exe') @('-X','-w','-h','127.0.0.1','-p',"$PgPort",'-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-A','-t','-q','-f',$sqlPath) 120 'sql'
 $checks=@(Get-Content -LiteralPath (Join-Path $root 'sql.stdout') | Where-Object {$_ -cmatch '^REDIS_ASSERT:'} | ForEach-Object {$_.Substring(13)})
 $expected=@((Get-Content -LiteralPath (Join-Path $PSScriptRoot '../input.json') -Raw | ConvertFrom-Json).functionalAssertions)
 if ($checks.Count -ne $expected.Count -or (Compare-Object $checks $expected -CaseSensitive)) {throw 'SQL assertion markers differ'}
 Run-Bounded $pgCtl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop'
 $pgStarted=$false
} finally {
 try {
  if ($pgStarted -and (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid'))) {
   Run-Bounded $pgCtl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop-cleanup'
  }
 } finally {
  if ($server) {
   try {
    if (!$server.HasExited) {New-Item -ItemType File -Path $stop | Out-Null}
    if (!$server.WaitForExit(12000)) {$server.Kill($true);$server.WaitForExit();throw 'RESP fixture stop timeout'}
    if ($server.ExitCode -ne 0) {throw 'RESP fixture exit failure'}
    $fixtureStopped=$true
    if (Test-Path -LiteralPath $metrics) {$facts=Get-Content -LiteralPath $metrics -Raw | ConvertFrom-Json}
   } finally {$server.Dispose()}
  }
  if (!(Test-Path -LiteralPath (Join-Path $data 'postmaster.pid'))) {
    Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction Stop
  }
 }
}
if (!$fixtureStopped -or !$facts -or $facts.select -lt 1 -or $facts.dbsize -lt 1 -or $facts.scan -lt 1 -or $facts.get -lt 1 -or $facts.set -lt 2 -or $facts.delete -lt 1 -or $facts.rejected -ne 0 -or $facts.writePresent) {
 throw 'Incomplete loopback FDW protocol witness'
}
[ordered]@{status='pass';pgMajor=18;functionalAssertions=$checks;respLoopback=$facts;fixtureStopped=$fixtureStopped;pgScratchRemoved=(!(Test-Path -LiteralPath $root));liveRedisServiceTested=$false} |
 ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $PSScriptRoot '../build/redis-functional.json') -Encoding utf8NoBOM
