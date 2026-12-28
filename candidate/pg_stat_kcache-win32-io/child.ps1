# Runs as NT AUTHORITY\LOCAL SERVICE (non-elevated) via a scheduled task.
# Stage dir is $args[0], contains pgsql\ (patched DLL installed, plus
# pg_stat_kcache-unpatched.dll for isolation) and test.sql.
$ErrorActionPreference = 'Continue'
$stage = $args[0]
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
function Ping([string]$label) {
  return Run-Psql $label 45 @('-w','-h','127.0.0.1','-p','55432','-U','postgres','-d','postgres',
                               '-v','ON_ERROR_STOP=1','-c','SELECT(1)')
}
function Invoke-PgCtl([string]$label, [string[]]$ctlArgs) {
  # Redirect to files, not a PowerShell pipe: the postmaster inherits the
  # handle and a pipe would never reach EOF, hanging the caller forever.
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
function Start-Server([string[]]$extraConf) {
  $extraConf | Add-Content -LiteralPath "$data\postgresql.conf" -Encoding ascii
  Log "start conf: $($extraConf -join '; ')"
  return Invoke-PgCtl 'start' @('-D', $data, '-l', "$stage\pg.log", '-w', '-t', '60', 'start')
}
function Stop-Server([string]$mode = 'immediate') {
  [void](Invoke-PgCtl 'stop' @('-D', $data, '-m', $mode, '-t', '60', '-w', 'stop'))
  Start-Sleep -Seconds 2
}
try {
  Log "whoami: $(whoami)"
  & "$pg\bin\initdb.exe" -D $data -U postgres --auth=trust -E UTF8 *>> $log
  if ($LASTEXITCODE -ne 0) { throw "initdb failed ($LASTEXITCODE)" }
  @"
port = 55432
listen_addresses = '127.0.0.1'
compute_query_id = on
max_parallel_workers_per_gather = 0
log_connections = on
io_method = sync
"@ | Add-Content -LiteralPath "$data\postgresql.conf" -Encoding ascii
  $env:PGCONNECT_TIMEOUT = '10'

  # Variant A: patched DLL, planning tracking off (diagnostic-equivalent config)
  if (-not (Start-Server @("shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'",
                            "pg_stat_kcache.track_planning = off"))) { throw 'start A failed' }
  $pingA = Ping 'ping-a-patched-noplan'
  if ($pingA) {
    $phase1Ok = Run-Psql 'phase1' 120 @('-w','-a','-h','127.0.0.1','-p','55432','-U','postgres',
                                       '-d','postgres','-v','ON_ERROR_STOP=1','-f',"$stage\phase1.sql")
    if (-not $phase1Ok) { Stop-Server; throw 'phase1 failed' }
    Stop-Server 'fast'
    if (-not (Start-Server @("shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'",
                              "pg_stat_kcache.track_planning = off"))) { throw 'restart A failed' }
    $probeOk = Run-Psql 'probe' 180 @('-w','-a','-h','127.0.0.1','-p','55432','-U','postgres',
                                       '-d','postgres','-v','ON_ERROR_STOP=1','-f',"$stage\test.sql")
    Stop-Server
    if ($probeOk) {
      # Variant B: same, planning tracking on
      if (Start-Server @("pg_stat_kcache.track_planning = on")) {
        $pingB = Ping 'ping-b-patched-plan'
        Log "VARIANT_B ping=$pingB"
        Stop-Server
      }
      Log '--- pg.log tail ---'
      Get-Content "$stage\pg.log" -Tail 40 -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
      Set-Content -LiteralPath $result -Value 'PASS' -Encoding ascii
      return
    }
    throw 'probe failed in variant A'
  }
  Stop-Server

  # Isolation: pg_stat_statements only, then unpatched kcache DLL
  if (Start-Server @("shared_preload_libraries = 'pg_stat_statements'")) {
    Log "VARIANT_PGSS_ONLY ping=$(Ping 'ping-pgss-only')"
    Stop-Server
  }
  Copy-Item "$pg\lib\pg_stat_kcache-unpatched.dll" "$pg\lib\pg_stat_kcache.dll" -Force
  if (Start-Server @("shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'",
                      "pg_stat_kcache.track_planning = off")) {
    Log "VARIANT_UNPATCHED ping=$(Ping 'ping-unpatched')"
    Stop-Server
  }
  Log '--- pg.log tail ---'
  Get-Content "$stage\pg.log" -Tail 60 -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
  Set-Content -LiteralPath $result -Value 'FAIL variant A ping timed out (see isolation variants)' -Encoding ascii
} catch {
  Log "CHILD_ERROR: $($_.Exception.Message)"
  Get-Content "$stage\pg.log" -Tail 60 -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
  Set-Content -LiteralPath $result -Value "FAIL $($_.Exception.Message)" -Encoding ascii
}
