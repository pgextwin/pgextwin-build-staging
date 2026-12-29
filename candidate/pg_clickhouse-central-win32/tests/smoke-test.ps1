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
$root=[IO.Directory]::CreateTempSubdirectory('pg-clickhouse-central-smoke-').FullName
$data=Join-Path $root 'data'
$log=Join-Path $root 'pg.log'
$pgCtl=Join-Path $bin 'pg_ctl.exe'
$pgStarted=$false;$checks=@()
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
 Run-Bounded (Join-Path $bin 'initdb.exe') @('-D',$data,'-U','postgres','--auth=trust','-E','UTF8') 120 'initdb'
 @("port=$PgPort","listen_addresses='127.0.0.1'") | Add-Content -LiteralPath (Join-Path $data 'postgresql.conf') -Encoding ascii
 $pgStarted=$true
 Run-Bounded $pgCtl @('-D',$data,'-l',$log,'-w','-t','30','start') 45 'pg-start'
 Run-Bounded (Join-Path $bin 'psql.exe') @('-X','-w','-h','127.0.0.1','-p',"$PgPort",'-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-A','-t','-q','-f',(Join-Path $PSScriptRoot 'fixture.sql')) 120 'sql'
 $checks=@(Get-Content -LiteralPath (Join-Path $root 'sql.stdout') | Where-Object {$_ -cmatch '^CLICK_ASSERT:'} | ForEach-Object {$_.Substring(13)})
 $expected=@((Get-Content -LiteralPath (Join-Path $PSScriptRoot '../input.json') -Raw | ConvertFrom-Json).functionalAssertions)
 if ($checks.Count -ne $expected.Count -or (Compare-Object $checks $expected -CaseSensitive)) {throw 'SQL assertion markers differ'}
 Run-Bounded $pgCtl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop'
 $pgStarted=$false
} finally {
 if ($pgStarted -and (Test-Path -LiteralPath (Join-Path $data 'postmaster.pid'))) {
  Run-Bounded $pgCtl @('-D',$data,'-m','fast','-w','-t','30','stop') 45 'pg-stop-cleanup'
 }
 if (!(Test-Path -LiteralPath (Join-Path $data 'postmaster.pid'))) {
  Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction Stop
 }
}
if (Test-Path -LiteralPath $root) {throw 'PG scratch cleanup incomplete'}
[ordered]@{status='pass';pgMajor=18;functionalAssertions=$checks;pgScratchRemoved=$true;liveClickHouseConnectionTested=$false;nativeDriverTlsSupported=$false;nativeTlsFallback=$false;httpTlsHandshakeTested=$false} |
 ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $PSScriptRoot '../build/click-functional.json') -Encoding utf8NoBOM
