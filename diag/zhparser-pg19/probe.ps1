[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$PgRoot)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
function Stamp([string]$Msg) { Write-Host ("[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss.fff'), $Msg) }
$root = Join-Path $env:RUNNER_TEMP 'zhdiag'
$data = Join-Path $root 'data'
$log  = Join-Path $root 'postgres.log'
$bin  = Join-Path $PgRoot 'bin'
$port = 15439
New-Item -ItemType Directory -Force -Path $root | Out-Null

function Run-Bounded([string]$Exe,[string[]]$ArgsList,[int]$Seconds,[string]$Label) {
  Stamp "START $Label"
  $stdout = Join-Path $root "$Label.stdout"; $stderr = Join-Path $root "$Label.stderr"
  $quoted = ($ArgsList | ForEach-Object { '"' + $_ + '"' }) -join ' '
  $proc = Start-Process -FilePath $Exe -ArgumentList $quoted -NoNewWindow -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
  if (-not $proc.WaitForExit($Seconds*1000)) {
    Stamp "TIMEOUT $Label after ${Seconds}s pid=$($proc.Id)"
    Get-Content -LiteralPath $stdout -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  out: $_" }
    Get-Content -LiteralPath $stderr -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  err: $_" }
    try { $proc.Kill($true) } catch { Write-Host "kill failed: $_" }
    $null = $proc.WaitForExit(10000)
    Stamp "KILLED $Label"
    return $false
  }
  Stamp "END $Label exit=$($proc.ExitCode)"
  Get-Content -LiteralPath $stdout -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  out: $_" }
  Get-Content -LiteralPath $stderr -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  err: $_" }
  return ($proc.ExitCode -eq 0)
}

try {
  Stamp "adapter start"
  & "$PWD/buildsrc/extensions/zhparser/adapter.ps1" -PgRoot $PgRoot -UpstreamDir "$PWD/buildsrc/upstream" -BuildOutputDir (Join-Path $root 'build') -PostgreSqlMajor 19
  Stamp "adapter done"
  Copy-Item (Join-Path $root 'build\zhparser.dll') (Join-Path $PgRoot 'lib\zhparser.dll') -Force
  Copy-Item "$PWD/buildsrc/upstream/zhparser.control" (Join-Path $PgRoot 'share\extension\zhparser.control') -Force
  Copy-Item "$PWD/buildsrc/upstream/zhparser--*.sql" (Join-Path $PgRoot 'share\extension\') -Force
  Copy-Item "$PWD/buildsrc/upstream/dict.utf8.xdb" (Join-Path $PgRoot 'share\tsearch_data\dict.utf8.xdb') -Force
  Copy-Item "$PWD/buildsrc/upstream/rules.utf8.ini" (Join-Path $PgRoot 'share\tsearch_data\rules.utf8.ini') -Force
  Stamp "files placed"
  $env:PGUSER='postgres'; $env:PGCLIENTENCODING='UTF8'
  [void](Run-Bounded (Join-Path $bin 'initdb.exe') @('-D',$data,'-U','postgres','--auth=trust','-E','UTF8','--no-instructions') 120 'initdb')
  [void](Run-Bounded (Join-Path $bin 'pg_ctl.exe') @('-D',$data,'-l',$log,'-o',"-p $port -c listen_addresses=127.0.0.1",'-w','-t','45','start') 65 'pg-start')
  $psql = Join-Path $bin 'psql.exe'
  $stmts = [ordered]@{
    'version'       = "SELECT version();"
    'create-ext'    = "CREATE EXTENSION zhparser;"
    'token-types'   = "SELECT count(*) FROM ts_token_type('zhparser');"
    'parse-ascii'   = "SELECT * FROM ts_parse('zhparser', 'hello world');"
    'parse-zh-short'= "SELECT * FROM ts_parse('zhparser', '保障房建设');"
    'parse-zh-long' = "SELECT * FROM ts_parse('zhparser', 'hello world! 2010年保障房建设在全国范围内获全面启动');"
    'baseline-file' = $null
  }
  foreach ($k in $stmts.Keys) {
    if ($k -eq 'baseline-file') {
      $ok = Run-Bounded $psql @('-X','-w','-h','127.0.0.1','-p',"$port",'-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-At','-c',"SET statement_timeout='20s';",'-f',"$PWD/buildsrc/extensions/zhparser/tests/baseline-smoke.sql") 40 $k
    } else {
      $ok = Run-Bounded $psql @('-X','-w','-h','127.0.0.1','-p',"$port",'-U','postgres','-d','postgres','-v','ON_ERROR_STOP=1','-At','-c',"SET statement_timeout='20s'; $($stmts[$k])") 40 $k
    }
    if (-not $ok) {
      Stamp "statement $k did not complete; dumping pg_stat_activity"
      [void](Run-Bounded $psql @('-X','-w','-h','127.0.0.1','-p',"$port",'-U','postgres','-d','postgres','-At','-c',"SELECT pid,state,wait_event_type,wait_event,now()-query_start,left(query,120) FROM pg_stat_activity;") 20 'activity')
      Get-Process postgres -ErrorAction SilentlyContinue | ForEach-Object { Write-Host ("proc postgres pid={0} cpu={1} ws={2}" -f $_.Id,$_.CPU,$_.WorkingSet64) }
      break
    }
  }
} finally {
  Stamp "cleanup: pg_ctl stop immediate"
  if (Test-Path (Join-Path $data 'postmaster.pid')) {
    [void](Run-Bounded (Join-Path $bin 'pg_ctl.exe') @('-D',$data,'-m','immediate','-w','-t','20','stop') 35 'pg-stop')
  }
  Get-Process postgres -ErrorAction SilentlyContinue | ForEach-Object { Write-Host ("remaining postgres pid={0} cpu={1}" -f $_.Id,$_.CPU) }
  if (Test-Path $log) { Write-Host '--- postgres.log tail ---'; Get-Content $log -Tail 40 | ForEach-Object { Write-Host $_ } }
  Stamp "probe finished"
}
