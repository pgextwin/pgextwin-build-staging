# Runs as NT AUTHORITY\LOCAL SERVICE (non-elevated) via a scheduled task.
# PostgreSQL refuses administrative tokens, and this also proves the I/O
# counters need no special privilege. Stage dir is passed as $args[0] and
# contains pgsql\ (with patched DLL installed) and test.sql.
$ErrorActionPreference = 'Continue'
$stage = $args[0]
$pg = Join-Path $stage 'pgsql'
$data = Join-Path $stage 'data'
$log = Join-Path $stage 'child.log'
$result = Join-Path $stage 'result.txt'
function Log([string]$m) { Add-Content -LiteralPath $log -Value $m -Encoding utf8 }
try {
  Log "whoami: $(whoami)"
  & "$pg\bin\initdb.exe" -D $data -U postgres --auth=trust -E UTF8 *>> $log
  if ($LASTEXITCODE -ne 0) { throw "initdb failed ($LASTEXITCODE)" }
  @"
port = 55432
listen_addresses = '127.0.0.1'
shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'
pg_stat_kcache.track_planning = on
pg_stat_kcache.linux_hz = 64
compute_query_id = on
max_parallel_workers_per_gather = 0
log_connections = on
"@ | Add-Content -LiteralPath "$data\postgresql.conf" -Encoding ascii
  & "$pg\bin\pg_ctl.exe" -D $data -l "$stage\pg.log" -w start *>> $log
  if ($LASTEXITCODE -ne 0) { throw "pg_ctl start failed ($LASTEXITCODE)" }
  try {
    $env:PGCONNECT_TIMEOUT = '10'
    & "$pg\bin\psql.exe" -w -h 127.0.0.1 -p 55432 -U postgres -d postgres `
        -v ON_ERROR_STOP=1 -c 'SELECT 1 AS ping' *>> $log
    if ($LASTEXITCODE -ne 0) { throw "psql ping failed ($LASTEXITCODE)" }
    & "$pg\bin\psql.exe" -w -a -h 127.0.0.1 -p 55432 -U postgres -d postgres `
        -v ON_ERROR_STOP=1 -f "$stage\test.sql" *>> $log
    if ($LASTEXITCODE -ne 0) { throw "psql probe failed ($LASTEXITCODE)" }
  } finally {
    & "$pg\bin\pg_ctl.exe" -D $data -m fast -t 30 -w stop *>> $log
  }
  Log '--- pg.log tail ---'
  Get-Content "$stage\pg.log" -Tail 40 -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
  Set-Content -LiteralPath $result -Value 'PASS' -Encoding ascii
} catch {
  Log "CHILD_ERROR: $($_.Exception.Message)"
  Get-Content "$stage\pg.log" -Tail 60 -ErrorAction SilentlyContinue | Add-Content -LiteralPath $log -Encoding utf8
  Set-Content -LiteralPath $result -Value "FAIL $($_.Exception.Message)" -Encoding ascii
}
