# redis_fdw Windows candidate probe (PG17 x64)

Candidate only; no formal inclusion, publication, or upstream contact.

- Upstream: `pg-redis-fdw/redis_fdw` v3.0.0
  (commit `44cb2f1491ca31ad7d331f15516fdde16f5dac04`), PostgreSQL License.
  SQL extension version 2.1 (`redis_fdw.control` default_version).
- Client library: `redis/hiredis` v1.5.1
  (commit `644e39907c7722a992a51e54f892f4d416a910bd`), BSD-3-Clause,
  **static link, non-TLS** (`ENABLE_SSL=OFF`; no `hiredis_ssl`, no OpenSSL).
- PostgreSQL: EDB `postgresql-17.12-4-windows-x64-binaries.zip`,
  SHA-256 `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`
  (measured 2026-12-28 by downloading from get.enterprisedb.com;
  386,261,230 bytes).
- Win32 port: `win32-port.patch` (poll.h/unistd.h guards, `WSAPoll`,
  `REDIS_INVALID_FD` check). No other upstream change.
- Probe goals: `redis_fdw.dll` generation, `dumpbin /dependents`
  (no OpenSSL / no hiredis DLL), `LOAD` + `CREATE EXTENSION redis_fdw`
  smoke, version functions, and the THIRD-PARTY-NOTICES bundle contents.

## Notices (candidate bundle)

`THIRD-PARTY-NOTICES.txt` assembled by the workflow contains:

1. redis_fdw 3.0.0 PostgreSQL License text (`License` in upstream).
2. hiredis 1.5.1 BSD-3-Clause text (`COPYING` in hiredis), with the
   static-link note and source location
   (https://github.com/redis/hiredis/releases/tag/v1.5.1).

No OpenSSL is linked or redistributed in this non-TLS build. A future
TLS build would need a separate decision (EDB-bundled OpenSSL dynamic
link vs. staying non-TLS).
