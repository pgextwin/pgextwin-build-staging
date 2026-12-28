# mysql_fdw Windows candidate probe (PG17 x64)

Candidate only; no formal inclusion, publication, or upstream contact.
Input: staging PR #1760 component B2 direct input (mysql_fdw section)
and the owner decision to use MariaDB Connector/C.

- Upstream: EnterpriseDB/mysql_fdw REL-2_10_0
  (commit de822edd6c1229677d9a9174d2d3b10082d59d24),
  PostgreSQL License.
- Client library: MariaDB Connector/C 3.4.12 (commit
  660ebb9518d6aad20d2aa09386909880a3d6ae06), LGPL-2.1, built from
  source and shipped as a separate dynamic DLL (`libmariadb.dll`),
  loaded at runtime exactly like the upstream POSIX `dlopen`
  design (Windows patch maps it to LoadLibrary/GetProcAddress,
  searching the extension DLL's own directory as a fallback).
  MySQL Connector/C (GPL-2.0) is not used, not linked, and not
  redistributed, so no GPL static-linking issue arises.
- TLS: Windows Schannel (`WITH_SSL=SCHANNEL`); no OpenSSL DLL
  redistributed.
- PostgreSQL: EDB 17.12-1 Windows x64 binaries ZIP, SHA-256 pinned
  in the workflow.
- Probe: build `mysql_fdw.dll` + `libmariadb.dll`,
  `dumpbin /dependents`, `LOAD 'mysql_fdw'` (this runs `_PG_init`,
  which loads `libmariadb.dll` and resolves every symbol),
  `CREATE EXTENSION mysql_fdw` smoke test.
- Notices: the workflow assembles `THIRD-PARTY-NOTICES.txt` with
  the mysql_fdw license, the full MariaDB Connector/C LGPL-2.1
  text, the pinned version, and its source location
  (https://github.com/mariadb-corporation/mariadb-connector-c/releases/tag/v3.4.12).
- Remaining conditions: real MySQL/MariaDB connection test,
  authentication plugin coverage (caching_sha2_password etc.),
  PG15/16/18/19 frames.
