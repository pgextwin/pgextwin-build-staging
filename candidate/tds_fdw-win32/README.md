# tds_fdw Windows candidate probe (PG17 x64)

Candidate only; no formal inclusion, publication, or upstream contact.
Input: staging PR #1760 component B2 direct input (tds_fdw section).

- Upstream: tds-fdw/tds_fdw v2.0.6
  (commit 15d8d5179a853cc07de67b4ea1366c12d5d1a0c9), PostgreSQL License.
- Client library: FreeTDS 1.6.7 (commit
  c66eb9eb569f13a6b5f2785e217cdff5777c9b6b), LGPL-2.0-or-later,
  built from source and shipped as a separate dynamic DLL
  (`sybdb.dll`, installed into `bin/` because PostgreSQL's library
  directory is not in the Windows DLL search path) so it can be
  replaced (LGPL relinking).
- TLS: FreeTDS has no Windows Schannel TLS backend (its SSPI support
  is authentication only; TLS backends are OpenSSL/GnuTLS in
  `src/tds/tls.c`).  Per the B2 input fallback, FreeTDS is therefore
  linked dynamically against the EDB PostgreSQL-bundled OpenSSL;
  no OpenSSL DLL is redistributed by this package.
- iconv: EDB-bundled libiconv dynamically if present in the EDB ZIP,
  otherwise pinned win-iconv 0.0.10 statically inside `sybdb.dll`
  (see ICONV_MODE in the CI log).
- PostgreSQL: EDB 17.12-1 Windows x64 binaries ZIP, SHA-256 pinned
  in the workflow.
- Probe: build `tds_fdw.dll` + `sybdb.dll`, `dumpbin /dependents`,
  `LOAD 'tds_fdw'`, `CREATE EXTENSION tds_fdw` smoke test.
- Notices: the workflow assembles `THIRD-PARTY-NOTICES.txt` with the
  tds_fdw license, the full FreeTDS LGPL-2.0 text
  (`COPYING_LIB.txt`), the pinned FreeTDS version, and its source
  location (https://github.com/FreeTDS/freetds/releases/tag/v1.6.7).
- Remaining conditions: real SQL Server / Sybase connection test,
  MSDBLIB on/off decision, freetds.conf placement on Windows,
  PG15/16/18/19 frames.
