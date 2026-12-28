# pgagent candidate (PG18, Windows x64)

Candidate-only staging evaluation and probe build of pgAgent 4.2.3
(`pgadmin-org/pgagent`, tag `pgagent-4.2.3`, commit
`5b10c3d435d3f92ccc2f05b69ff10516ef3154e0`, tree
`19a74e50635b7c43f6ee132ca8be50232ffc8abe`) for PostgreSQL 18 on Windows
x64. This is not a formal pgextwin inclusion, not an official upstream
release, and not published anywhere; the CI artifact is the only output.

## Archived / Deprecated Upstream Risk

> **WARNING**: Upstream `pgadmin-org/pgagent` is **archived** (read-only)
> and marked **`[DEPRECATED] pgAgent - A job scheduler for PostgreSQL`**.
> Its final `master` commit (`c12a23056987e23f8b2c14e7f30d736af63f2812`,
> 2026-06-16) states: *"WARNING: pgAgent is deprecated and will not
> receive any further updates. We recommend using pg_cron
> (https://github.com/citusdata/pg_cron) instead."*
>
> `pg_cron` is already available in `pgextwin-build-staging`
> (`extensions/pg_cron`). Because upstream is archived, pgAgent will
> receive no future security patches (note that 4.2.3 itself was a fix for
> CVE-2025-0218) and no compatibility updates for future PostgreSQL or
> Windows/Boost versions.

## Inclusion-Form Judgment

pgAgent is **not** a plain PostgreSQL extension: it consists of a pure-SQL
extension schema (`pgagent.control` with `default_version = '4.2'`,
`pgagent--4.2.sql`, and upgrade scripts) paired with an external resident
daemon executable (`bin/pgagent.exe`, C++/libpq/Boost, with Win32 service
control code in `win32.cpp`) and a Windows Event Log message resource DLL
(`bin/pgaevent.dll`).

- **Candidate artifact form**: Extension SQL/control (`share/extension/*`)
  + standalone SQL (`share/pgagent.sql`) + daemon executable
  (`bin/pgagent.exe`) + Event Log message DLL (`bin/pgaevent.dll`) bundled
  in a single candidate ZIP. **Windows service registration
  (`pgagent.exe INSTALL ...`), Event Log registry configuration, and
  Windows Scheduled Task setup are NOT included**; those require
  Administrator privileges and site-specific database credentials and
  remain the operator's responsibility.
- **Formal inclusion judgment**: While technically buildable and testable
  on PG18 Windows x64, **formal inclusion in pgextwin is NOT recommended**
  without an explicit owner override accepting both (1) the
  unmaintained/archived upstream security risk when `pg_cron` already
  covers job scheduling in pgextwin, and (2) the operational scope of
  shipping an external resident daemon rather than an in-process
  PostgreSQL extension.

## License, Dependencies, and Dictionaries

- **pgAgent 4.2.3**: PostgreSQL License (`PostgreSQL`,
  `Copyright (C) 2002 - 2024, The pgAdmin Development Team`).
  `licenses/LICENSE` is byte-identical to upstream `LICENSE` (git blob
  `34e41f0c924afe3471c4b859778558e930381868`, verified in CI against the
  pinned tree).
- **pgaevent.dll**: Adapted from PostgreSQL `src/bin/pgevent`; PostgreSQL
  License.
- **Boost 1.93.0** (statically linked into `bin/pgagent.exe`): Boost
  Software License 1.0 (`BSL-1.0`). Pinned to `boost-1.93.0-b2-nodocs.7z`
  (SHA256 verified in CI); verbatim `LICENSE_1_0.txt` reproduced in
  `licenses/boost-LICENSE_1_0.txt` (repo and ZIP).
- **Dynamic runtime dependencies (not bundled)**: `libpq.dll` (and its
  TLS/crypto DLLs) from PostgreSQL 18 `bin/`, plus MSVC runtime and
  standard Windows system DLLs.
- **Dictionaries / data files**: None. See `licenses/THIRD-PARTY-NOTICES.md`.

## Build and Smoke Test

- Upstream source is unmodified. Build additions: `windows-compat.h`
  (force-included `<winsock2.h>`, `<windows.h>` with `WIN32_LEAN_AND_MEAN`,
  and `<boost/predef/os/windows.h>`), direct MSVC compilation with
  `_WIN32_WINNT=0x0601` (upstream CMake uses `0x0501`), statically linked
  Boost 1.93.0, and unmodified upstream `cmake/MakeExt.cmake` to produce
  `pgagent--4.2.sql` and `pgagent.control`.
- Build/smoke/package: `build-candidate.ps1`, driven by
  `.github/workflows/pgagent-candidate.yml` (`windows-2022`, Chocolatey
  `postgresql18` 18.7.1, MSVC).
- Smoke:
  1. `tests/smoke.sql` against a disposable PG18 cluster (`CREATE EXTENSION
     pgagent`, `pgagent_schema_version()`, seeded `pga_jobclass`,
     `pga_is_leap_year()`, job/step/schedule insert triggering
     `pga_next_schedule()`).
  2. Harmless invocation of the built `pgagent.exe` (`pgagent.exe DEBUG -v`
     and `pgagent.exe` with no arguments) with PostgreSQL 18 `bin/` on
     `PATH`, capturing version and usage output without registering any
     Windows service.
- Remaining conditions before any formal inclusion: explicit owner
  decision on archived/deprecated upstream risk and daemon-packaging
  policy, PG15-17/PG19 frames, catalog/registry integration, signing, and
  publication decisions.
