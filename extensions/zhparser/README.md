# zhparser candidate (PG18, Windows x64)

Candidate-only staging build of `zhparser` `v2.3` (`amutu/zhparser`,
tag `v2.3`, commit `dd292fd591edbcb7ebee79d3c3cdc969e9cddced`,
tree `6219ed2b63cde58fea4c5ef800f72f2d8ef4bd81`) with statically linked
SCWS `1.2.3` (`hightman/scws`, tag `1.2.3`,
commit `a04ef5e655213eb6b07fb57761d0eac72c281ad4`,
tree `668fac3b12492fb0bfae5f432c856e4c6fa6565e`) for PostgreSQL 18 on
Windows x64. This is not a formal pgextwin inclusion, not an official
upstream release, and not published anywhere; the CI artifact is the
only output.

## Upstream pin & versioning oddity

- **Pin verification**: The stale tag `zhparser-0.1.4`
  (`2d1bf73e46ebb82393610afbeb3af271f1056488`, 2013-11-03) appears first
  alphabetically in GitHub's tags list, but the latest stable tag and
  GitHub release of `amutu/zhparser` is **`v2.3`**
  (`dd292fd591edbcb7ebee79d3c3cdc969e9cddced`, 2025-01-24). Likewise,
  `v2.3`'s README, CI, and Dockerfiles build against **SCWS `1.2.3`**
  (latest official tag on `hightman/scws`), superseding the 2013 README's
  `1.2.2` note.
- **Versioning oddity across upstream**:
  - PGXN still lists only `0.1.4` (`default_version = '1.0'`).
  - At pinned tag `v2.3`, `zhparser.control` sets `default_version = '2.3'`,
    while `META.json` was left stale at `"version": "0.2.0"` pointing to
    `zhparser--1.0.sql`. Upstream's `Makefile` `DATA` list contains 9 SQL
    files (`1.0`, `unpackaged--1.0`, `1.0--2.0`, `2.0`, `2.0--2.1`, `2.1`,
    `2.1--2.2`, `2.2`, `2.3`) with no `zhparser--2.2--2.3.sql` upgrade path.
  - On untagged `master` (post-`v2.3`, 2026-06 through 2026-11), upstream
    has added `2.4` security/robustness hardening (`zhparser--2.3--2.4.sql`,
    `zhparser--2.4.sql`, `default_version = '2.4'`, `META.json` `2.4.0`) and
    a PG19 header fix, but no `v2.4` tag/release exists yet.
- **What this candidate installs**: `zhparser.control` (`default_version = '2.3'`)
  plus all 9 SQL files from `v2.3`'s `Makefile` `DATA` list, byte-exact from
  pinned `v2.3`, so `CREATE EXTENSION zhparser` installs `2.3` cleanly
  (matching upstream `make install` at `v2.3`), plus `dict.utf8.xdb` (14.3 MB)
  and `rules.utf8.ini` installed to `share/tsearch_data/`.

## Build & Windows compatibility shims

- Neither `amutu/zhparser` nor `hightman/scws` upstream files are modified.
- `libscws` (`1.2.3`, 10 `.c` files) is compiled with MSVC into a static
  library and linked directly into `zhparser.dll` so no extra SCWS DLL ships
  (verified via `dumpbin /dependents`).
- Added build-only shims in `extensions/zhparser/compat/`:
  - `compat/windows-compat.h`: force-included before `zhparser.c` for PG
    header ordering and `PGDLLEXPORT` forward declarations (MSVC C2375).
  - `compat/scws-compat.h`: force-included before `libscws/*.c` to rename
    SCWS's `pstrdup` to `scws_pstrdup` (avoiding collision with PostgreSQL's
    `pstrdup`), force `_O_BINARY` on `open()` in `xdb.c` (preventing Windows
    text-mode corruption of `dict.utf8.xdb`), and pre-include `<math.h>` and
    `<windows.h>` ahead of `config_win32.h`.
  - `compat/scws/unistd.h`: include-path shim for `libscws` only, satisfying
    `libscws/xdict.c`'s unconditional `#include <unistd.h>`.
  - Generated `version.h` (from `libscws/version.h.in`) and `.def` export list.

## License & dictionary data

- `zhparser`: PostgreSQL License (`licenses/LICENSE`, byte-identical to
  upstream `COPYRIGHT`, verified in CI).
- `scws`: BSD-3-Clause (`licenses/scws-COPYING`, byte-identical to upstream
  `COPYING`, verified in CI). Note that `libscws/lock.c` and `lock.h` carry
  PHP License v3.01 and University of Washington (1997) notices; see
  `licenses/THIRD-PARTY-NOTICES.md`.
- `rules.utf8.ini` and `dict.utf8.xdb`: bundled byte-exact from pinned
  `amutu/zhparser` `v2.3` into `share/tsearch_data/`. See
  `licenses/THIRD-PARTY-NOTICES.md` for upstream provenance and the formal
  confirmation caveats regarding `dict.utf8.xdb` and `libscws/lock.c`.

## Build, smoke, and remaining conditions

- Driven by `.github/workflows/zhparser-candidate.yml` (`windows-2022`,
  Chocolatey `postgresql18` `18.7.1`, MSVC).
- Smoke test: `tests/smoke.sql` against a disposable UTF-8 cluster verifying
  `CREATE EXTENSION zhparser`, `ts_token_type('zhparser')` UTF-8 descriptions,
  `dict.utf8.xdb` multi-word Chinese segmentation (`ts_parse`), `rules.utf8.ini`
  special-word handling (`C++`), `CREATE TEXT SEARCH CONFIGURATION` +
  `to_tsvector @@ to_tsquery` matching, `zhparser.punctuation_ignore` GUC, and
  clean `DROP EXTENSION`.
- Remaining conditions before any formal inclusion: PG15-17/PG19 frames,
  formal legal review of `dict.utf8.xdb` redistribution provenance and
  `libscws/lock.c` (PHP-3.01), tracking upstream's upcoming `v2.4` security
  hardening release, and separate catalog/registry/signing/publication
  decisions.
