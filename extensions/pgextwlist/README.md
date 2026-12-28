# pgextwlist candidate (PG18, Windows x64)

Candidate-only staging work. This is not a formal pgextwin inclusion,
not a publication, and not an official upstream release.

- Upstream: `dimitri/pgextwlist`, tag `v1.20`
- Pinned commit: `729f8bf99a38d43004750d8debfd28de2fca936d`
- Pinned tree: `ff62f8cdc3c094fd850f3292caf4adeecbdd2130`
- License: PostgreSQL Licence, declared in upstream `README.md` and
  source headers (Copyright Dimitri Fontaine, 2011-2013). Upstream ships
  no separate LICENSE file; `licenses/LICENSE` records the declaration
  and reproduces the PostgreSQL Licence text upstream refers to.
- Shape: preload plugin only. There is no `.control` file and no
  `CREATE EXTENSION pgextwlist`; the DLL goes to `lib/plugins/` and is
  loaded via `local_preload_libraries` / `session_preload_libraries`
  with `extwlist.extensions` naming the whitelist.
- Scope of this frame: one PostgreSQL 18 Windows x64 candidate build
  with a disposable-cluster smoke (whitelisted untrusted `dblink`
  installs for a non-superuser via the superuser-override path,
  non-whitelisted `postgres_fdw` falls through to PostgreSQL's own
  permission check and is refused). PG15-17 and PG19
  are later frames.

## Windows build approach

Upstream source (`pgextwlist.c`, `utils.c`) is compiled with MSVC.
Additions: `compat/unistd.h`, found through an extra include
directory, supplying `access()`/`F_OK`/`R_OK`/`X_OK`/`S_ISDIR` for
MSVC, which has no `<unistd.h>`. The only source modification is
`patches/windows-stat-include.patch`: upstream includes
`<sys/stat.h>` before `postgres.h`, which redefines `struct stat`
against PostgreSQL's `port/win32_port.h` under MSVC, so the patch
removes that include (PostgreSQL's headers provide `stat`) and is
applied at build time to a copy of the pinned tree.

The candidate ZIP embeds `source/pgextwlist-1.20-source.zip` (complete
upstream tree at the pinned commit plus the pgextwin additions) and
carries `LICENSE`, `THIRD-PARTY-NOTICES.md` and `package-info.txt` at
its root. `build-candidate.ps1` performs the pinned-identity check,
MSVC build, export verification, smoke (`tests/smoke.sql`) and
packaging, and asserts the ZIP membership.
