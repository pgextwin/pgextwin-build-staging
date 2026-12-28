# pg_hashids candidate (PG15-19, Windows x64)

Candidate-only staging build of pg_hashids 1.2.1 (iCyberon/pg_hashids,
tag v1.2.1, commit 16907249ccbc300b31c89c3eccd6042c5674505f) for
PostgreSQL 15-19 on Windows x64. This is not a formal pgextwin inclusion,
not an official upstream release, and not published anywhere; the CI
artifact is the only output.

- License: MIT (`licenses/LICENSE`, byte-identical to upstream;
  Copyright (c) 2013 Magnus Persson). Bundled hashids.c 1.1.3
  (Copyright (C) 2014 Latchezar Tzvetkoff, MIT) carries no header in the
  upstream tree and is not mentioned in the upstream LICENSE, so its MIT
  text is reproduced in `licenses/hashids.c-LICENSE`. See
  `licenses/THIRD-PARTY-NOTICES.md`.
- Upstream tree is unmodified, with one disclosed build-time patch applied
  to a copy of `pg_hashids.c`: `palloc(bytes_encoded)` becomes
  `palloc(bytes_encoded + VARHDRSZ)` at both encode sites (the original
  under-allocates by VARHDRSZ and corrupts the heap on Windows, breaking
  salted round trips). Other build additions: `windows-compat.h`/
  `hashids-compat.h` (force-included PGDLLEXPORT declarations and ssize_t
  typedef; MSVC C2375/C2065 otherwise) and a generated .def export list.
- Build/smoke/package: `build-candidate.ps1`, driven by
  `.github/workflows/pg_hashids-candidate.yml` (windows-2022, Chocolatey
  postgresql<major> pinned 15.20.4/16.16.4/17.12.4/18.7.1/19.0.1, MSVC). Smoke: `tests/smoke.sql` against a
  disposable cluster (CREATE EXTENSION, encode/decode vectors).
- Remaining conditions before any formal inclusion:
  catalog/registry integration, signing and publication decisions.
