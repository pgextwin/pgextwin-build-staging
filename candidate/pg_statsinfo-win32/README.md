# pg_statsinfo monitoring-set Windows candidate

Owner decision 2026-12-28: monitoring set (agent + daemon + reporter), not storage-only.
Candidate only; no formal inclusion, publication, or upstream contact yet.

## Verified (PG18, windows-latest, EDB PostgreSQL 18.7)

- Run 52318097970 (2026-12-28): agent DLL + pg_statsinfod.exe + pg_statsinfo.exe
  (reporter) all build and link with MSVC.
- PostgreSQL starts with shared_preload_libraries='pg_statsinfo';
  launcher bgworker spawns pg_statsinfod (DAEMON_SPAWN_OK).
- Daemon auto-installs statsinfo/statsrepo schemas.
- statsinfo.snapshot() produces a repository snapshot
  (statsrepo.snapshot count = 1).
- Reporter `pg_statsinfo -l` lists the snapshot (432 KiB in the probe run).

## Porting patch (win32-port.patch, against ossc-db/pg_statsinfo 18.0
## commit add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7)

- MSVC guards: __attribute__, unistd/sys headers, wait macros, FILETIME math.
- Windows OS stats: GetSystemTimes CPU, GlobalMemoryStatusEx memory,
  registry CPU name/MHz; loadavg returns NULL (no Windows equivalent);
  diskstats/device I/O sampling unavailable (parse_diskstats no-op);
  memory buffers/cached/dirty = 0, swap from pagefile;
  cpuinfo threads/cores = 0, sockets = 1, vendor empty.
- Daemon spawn: PROGRAM_NAME pg_statsinfod.exe on Windows, binary-mode
  option pipe, lock/PID file in the data directory (not /run/pg_statsinfo),
  maintenance command via cmd.exe, win_waitpid via OpenProcess.
- No fork inheritance on Windows: shmem_startup hook installed in every
  backend process so sil_state / wait_sampling / last_xact_activity attach
  to shared memory per process; executor/emit_log hooks installed per backend.
- stderr kept in log_destination on Windows (csvlog still forced).
- Frontend (daemon/reporter) links a PostgreSQL common/port subset compiled
  from PG 18.7 source plus a minimal strptime (%Y %m %d %H %M %S).

## Notice / packaging scope (to finalize before formal inclusion)

- Bundle: pg_statsinfo.dll, pg_statsinfod.exe, pg_statsinfo.exe (reporter),
  pg_statsinfo.sql, pg_statsrepo.sql, pg_statsrepo_alert.sql and uninstall SQLs.
- pg_statsinfo licence: BSD-style, Copyright 2009-2026 NTT, Inc.; portions
  PostgreSQL Global Development Group 1996-2025; Regents of the University
  of California 1994. Binary redistribution must reproduce the copyright
  notice, conditions and disclaimer in documentation/materials.
- PostgreSQL common/port subset compiled into daemon/reporter also requires
  the PostgreSQL licence notice in the bundle.
- No other third-party components apparent in the monitoring set.

## Remaining before formal inclusion

- PG15-17 and PG19 matrix builds + spawn/snapshot verification.
- Reporter report generation verification (probe step added).
- Final ZIP layout, NOTICE file, catalog metadata, limitation notes
  (loadavg NULL, disk I/O sampling unavailable, cpuinfo partial).
