# Runs as NT AUTHORITY\LOCAL SERVICE (non-elevated) via a scheduled task.
# Args: $args[0] = stage dir (contains pgsql\ with the candidate package
# installed, test.sql, phase1.sql), $args[1] = PostgreSQL major.
$ErrorActionPreference = 'Continue'
$stage = $args[0]
$pgMajor = [int]$args[1]
$pg = Join-Path $stage 'pgsql'
$data = Join-Path $stage 'data'
$log = Join-Path $stage 'child.log'
$result = Join-Path $stage 'result.txt'
function Log([string]$m) { Add-Content -LiteralPath $log -Value $m -Encoding utf8 }
function Run-Psql([string]$label, [int]$timeoutSec, [string[]]$psqlArgs) {
  $outFile = Join-Path $stage "psql-$label.out"
  $errFile = Join-Path $stage "psql-$label.err"
  $proc = Start-Process -FilePath "$pg\bin\psql.exe" -ArgumentList $psqlArgs -PassThru -NoNewWindow `
            -RedirectStandardOutput $outFile -RedirectStandardError $errFile
  if (-not $proc.WaitForExit($timeoutSec * 1000)) {
    Log "PSQL_TIMEOUT label=$label after=${timeoutSec}s"
    try { $proc.Kill($true) } catch {}
    Get-Content $outFile -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
    Get-Content $errFile -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
    return $false
  }
  Get-Content $outFile -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
  Get-Content $errFile -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
  Log "PSQL_DONE label=$label exit=$($proc.ExitCode)"
  return ($proc.ExitCode -eq 0)
}
function Invoke-PgCtl([string]$label, [string[]]$ctlArgs) {
  $outFile = Join-Path $stage "pgctl-$label.out"
  $errFile = Join-Path $stage "pgctl-$label.err"
  $proc = Start-Process -FilePath "$pg\bin\pg_ctl.exe" -ArgumentList $ctlArgs -PassThru -NoNewWindow `
            -RedirectStandardOutput $outFile -RedirectStandardError $errFile
  if (-not $proc.WaitForExit(90000)) {
    Log "PGCTL_TIMEOUT label=$label"
    try { $proc.Kill($true) } catch {}
    return $false
  }
  Get-Content $outFile -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
  Get-Content $errFile -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
  Log "pg_ctl $label exit=$($proc.ExitCode)"
  return ($proc.ExitCode -eq 0)
}
function Start-Server {
  return Invoke-PgCtl 'start' @('-D', $data, '-l', "$stage\pg.log", '-w', '-t', '60', 'start')
}
function Stop-Server([string]$mode = 'fast') {
  [void](Invoke-PgCtl 'stop' @('-D', $data, '-m', $mode, '-t', '60', '-w', 'stop'))
  Start-Sleep -Seconds 2
}
try {
  Log "whoami: $(whoami) pgMajor=$pgMajor"
  & "$pg\bin\pg_config.exe" --version *>> $log
  & "$pg\bin\initdb.exe" -D $data -U postgres --auth=trust -E UTF8 *>> $log
  if ($LASTEXITCODE -ne 0) { throw "initdb failed ($LASTEXITCODE)" }
  $conf = @"
port = 55432
listen_addresses = '127.0.0.1'
compute_query_id = on
max_parallel_workers_per_gather = 0
log_connections = on
shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'
pg_stat_kcache.track_planning = on
"@
  if ($pgMajor -ge 18) {
    # io_method=worker (PG18+ default): heap reads run in AIO worker
    # processes and are not attributed to the query backend.
    $conf += "`nio_method = sync`n"
  }
  $conf | Add-Content -LiteralPath "$data\postgresql.conf" -Encoding ascii
  Log "conf: $($conf -replace "`n", '; ')"
  $env:PGCONNECT_TIMEOUT = '10'

  if (-not (Start-Server)) { throw 'start phase1 failed' }
  $phase1Ok = Run-Psql 'phase1' 120 @('-w','-a','-h','127.0.0.1','-p','55432','-U','postgres',
                                       '-d','postgres','-v','ON_ERROR_STOP=1','-f',"$stage\phase1.sql")
  if (-not $phase1Ok) { Stop-Server 'immediate'; throw 'phase1 failed' }
  Stop-Server 'fast'
  if (-not (Start-Server)) { throw 'restart probe failed' }
  $probeOk = Run-Psql 'probe' 180 @('-w','-a','-h','127.0.0.1','-p','55432','-U','postgres',
                                     '-d','postgres','-v','ON_ERROR_STOP=1','-f',"$stage\test.sql")
  Stop-Server 'fast'
  Log '--- pg.log tail ---'
  Get-Content "$stage\pg.log" -Tail 40 -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
  if (-not $probeOk) { throw 'probe failed' }
  Set-Content -LiteralPath $result -Value 'PASS' -Encoding ascii
} catch {
  Log "CHILD_ERROR: $($_.Exception.Message)"
  Get-Content "$stage\pg.log" -Tail 60 -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
  Set-Content -LiteralPath $result -Value "FAIL $($_.Exception.Message)" -Encoding ascii
}
