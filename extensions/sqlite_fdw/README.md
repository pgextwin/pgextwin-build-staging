# sqlite_fdw candidate (PG18, Windows x64)

Candidate-only staging work. This is not a formal pgextwin inclusion,
not a publication, and not an official upstream release.

- Upstream: `pgspider/sqlite_fdw`, tag `v2.5.0`
- Pinned commit: `8c98f1e556cadb43eac994de5db23ce8f14eba80`
- Pinned tree: `5ab764539ea71cf154040e892a8f6e2d1b22b1ad`
- Control default_version: `1.1` (installed via `sqlite_fdw--1.0.sql`
  plus the `1.0--1.1` upgrade script, as upstream ships them)
- License: PostgreSQL-style licence in upstream `License`
  (Copyright (c) 2018 TOSHIBA CORPORATION; 2011-2016 EnterpriseDB
  Corporation); `licenses/License` is byte-identical to upstream.
- Bundled component: SQLite amalgamation 3.46.0, statically linked
  into `sqlite_fdw.dll` (no runtime `sqlite3.dll` dependency).
  Upstream does not bundle SQLite; it links an external `sqlite3`
  library (Makefile `-lsqlite3`, `sqlite_fdw.vcxproj` expects a vcpkg
  `sqlite3.lib`). SQLite itself is public domain; see
  `licenses/SQLite-PUBLIC-DOMAIN.txt`. The amalgamation zip is pinned
  by SHA-256 in `build-candidate.ps1` and embedded in the candidate
  ZIP under `source/` for provenance.
- PG18 note: upstream v2.5.0's Makefile PGXS gate lists PG13-17 only,
  and its `deparse.c` uses `PathKey.pk_strategy`, replaced in
  PostgreSQL 18 by `pk_cmptype` (CompareType). The only source
  modification is `patches/pg18-api.patch` (PostgreSQL 18 API
  adaptation: `pk_strategy` -> `pk_cmptype` /
  `get_opfamily_member_for_cmptype` / `COMPARE_LT`, the new `width`
  argument of `create_foreignscan_path` / `create_foreign_join_path`
  / `create_foreign_upper_path`, and hoisting a `#if` out of
  `list_make4()` arguments for MSVC, `cost_sort` parallel_workers,
  `commands/explain_state.h` include), applied at build time to a
  copy of the pinned tree;
  the pinned checkout itself stays byte-exact. Upstream PG18 support
  is not claimed.
- Scope of this frame: one PostgreSQL 18 Windows x64 candidate build
  with a disposable-cluster smoke (CREATE EXTENSION, version, foreign
  table SELECT/INSERT/UPDATE/DELETE/aggregate against a real SQLite
  file). PG15-17 and PG19 are later frames.

`build-candidate.ps1` performs the pinned-identity check, amalgamation
download + SHA-256 verification, MSVC build, export/dependent
verification, smoke (`tests/smoke.sql`) and packaging, and asserts the
ZIP membership.
