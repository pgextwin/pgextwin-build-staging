# pg_stat_kcache Windows I/O counters candidate

Candidate only. Not a formal inclusion, release, or upstream submission.

## Problem

On Windows, `pg_stat_kcache` reported CPU time correctly but
`plan_reads`/`plan_writes`/`exec_reads`/`exec_writes` (and the other
getrusage-only counters) were always NULL.

Cause: upstream defines `HAVE_GETRUSAGE` for every platform except Windows
(PG16+), and PostgreSQL's Windows `struct rusage` stub only carries
`ru_utime`/`ru_stime`. With `HAVE_GETRUSAGE` undefined, the counters struct
has no reads/writes fields, nothing accumulates them, and the output
function emits NULLs.

## Patch

`pg_stat_kcache-win32-io.patch` against upstream 2.3.2
(commit `1e39814453ab747a3817cfdf4f6f6bd5c0fb9507`):

- On Windows, snapshot `GetProcessIoCounters(GetCurrentProcess(), ...)` at
  planner/executor start and end (same nesting levels as the rusage
  snapshots) and store the `ReadTransferCount`/`WriteTransferCount` delta
  in `reads`/`writes`. No special privilege is required, so this works for
  non-elevated services such as LocalService.
- Values are already bytes, so the Linux `RUSAGE_BLOCK_SIZE` scaling is not
  applied on Windows.
- The stats-file magic differs on Windows because `pgskEntry` grew; a stat
  file written by a CPU-only Windows build is ignored instead of misread.
  Other platforms keep the old magic and struct layout.
- Fixes MSVC warning C4273 (inconsistent dll linkage):
  `pgsk_counters_hook` was declared `PGDLLIMPORT` in the header even in the
  defining translation unit. The defining TU now defines
  `PGSK_BUILDING_EXTENSION`, and the variable is defined with
  `PGDLLEXPORT` so other extensions can actually set the hook (the build
  must also list `pgsk_counters_hook` in the `.def` exports).

## Semantic difference vs Linux (must be documented for users)

Linux `ru_inblock`/`ru_oublock` count physical block device I/O.
Windows `ReadTransferCount`/`WriteTransferCount` count process-wide I/O
transfer bytes: file, pipe and device I/O, **including reads served from
the OS cache**. So on Windows:

- `exec_reads`/`exec_writes` are real, non-NULL byte counts, but they are
  not "physical disk I/O" and are not directly comparable with Linux
  values; a fully cached scan still reports reads.
- Only the backend process is measured (same as Linux): writes performed
  by the checkpointer/background writer are not attributed to a query.
  Likewise, with PostgreSQL 18 `io_method=worker` (the default), heap
  reads are performed by AIO worker processes and are **not** attributed
  to the query backend (measured: `exec_reads=0` for a cold scan with the
  default, `exec_reads=5242880` for the same scan with `io_method=sync`).
  WAL writes by the backend itself are attributed in both cases.
- `minflts`, `majflts`, `nswaps`, `msgsnds`, `msgrcvs`, `nsignals`,
  `nvcsws`, `nivcsws` remain NULL on Windows (no equivalent split;
  `GetProcessMemoryInfo` only gives a combined page-fault count).

Suggested catalog/CLI limitation wording (JA):

> Windows では plan/exec の reads/writes は GetProcessIoCounters による
> プロセス I/O 転送バイト数です（OS キャッシュからの読み取りを含むため、
> Linux の物理ブロック I/O とは意味が異なります）。minflts 等の
> getrusage 専用カウンタは Windows では NULL です。

## Verification

`.github/workflows/kcache-win32-io-candidate.yml` (manual dispatch):
pinned EDB PostgreSQL 18.7 Windows binaries (SHA-256 checked), pinned
upstream source, unpatched compile to reproduce C4273, patch, MSVC build,
then a live probe (`test.sql`) asserting non-NULL, positive
`exec_writes` for an INSERT probe and positive `exec_reads` for a scan
probe, non-NULL plan counters, and NULL getrusage-only counters.
