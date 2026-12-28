# pg_clickhouse Windows candidate probe (PG17 x64)

Candidate only; no formal inclusion, publication, or upstream contact.

- Upstream: `ClickHouse/pg_clickhouse` v0.11.1
  (commit `36c797a8a07af7656dbaef2c57677072f63ed23c`), Apache-2.0.
  SQL extension version 0.11 (`pg_clickhouse.control` default_version).
  Vendored header-only libraries at the submodule pins recorded by
  upstream: `pg-clickhouse-c` `153d3e6abf483816f1d8ecd2dabff265aed37a2e`,
  `clickhouse-c` `084498e63a8e814d8f8ab9a32b923d7d6c3c7d9f` (both Apache-2.0).
- HTTP driver: `libcurl` **static link + Windows Schannel TLS**, same
  policy as the existing `http` extension
  (`extensions/http/adapter.ps1` in pgextwin/build): curl 8.24.0,
  tarball SHA-256
  `879678355aba249bff88332d297dae28c606dbd435720faa52d166c2abf15ef4`
  (matches the http adapter pin; re-measured 2026-12-28 from the
  curl/curl GitHub release asset), `CURL_USE_SCHANNEL=ON`,
  `CURL_USE_OPENSSL=OFF`, static CRT off (dynamic CRT to match PG).
- Native (binary) driver compression: LZ4 v1.12.0
  (`36f36d0f3e59668936da3d2b3a48e85cd1613062`, lib is BSD-2-Clause) and
  Zstandard v1.6.0 (`916e8e70b33317d469a41ee837e47317807815c8`,
  BSD-3-Clause), both static.
- PostgreSQL: EDB `postgresql-17.12-4-windows-x64-binaries.zip`,
  SHA-256 `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`
  (measured 2026-12-28; 386,261,230 bytes).
- Win32 port: `win32-port.patch`.
  - Winsock TCP for the native driver (`clickhouse-posix-io.h` gains a
    Winsock backend: `WSAPoll`/`recv`/`send`, QPC monotonic clock).
  - **No OpenSSL anywhere**: upstream links OpenSSL only for native
    driver TLS. The Windows candidate does not carry OpenSSL, so a
    secure native connection fails loudly with a hint to use the HTTP
    driver (Schannel TLS) or a plain native connection. It never
    silently downgrades to plaintext.
  - Query-id UUID via Rpcrt4 (`UuidCreate`/`UuidToStringA`) instead of
    libuuid.
- Probe goals: `pg_clickhouse.dll` generation, `dumpbin /dependents`
  (no OpenSSL DLL), `LOAD` + `CREATE EXTENSION pg_clickhouse` smoke,
  `pgch_version()`, and the THIRD-PARTY-NOTICES bundle contents.

## Notices (candidate bundle)

`THIRD-PARTY-NOTICES.txt` assembled by the workflow contains:

1. pg_clickhouse 0.11.1 Apache-2.0 text (`LICENSE.md`).
2. pg-clickhouse-c and clickhouse-c Apache-2.0 texts (vendored pins).
3. curl 8.24.0 license text (`COPYING` in the pinned tarball).
4. LZ4 1.12.0 `lib/LICENSE` (BSD-2-Clause; only `lib/` is linked).
5. Zstandard 1.6.0 `LICENSE` (BSD-3-Clause).

No OpenSSL is linked or redistributed. Remaining functional
restriction to decide before any formal inclusion: native-driver TLS
(Schannel SSPI implementation vs. HTTP-driver-only TLS).
