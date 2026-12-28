# pg_hashids candidate (PG18, Windows x64)

Candidate-only staging build of pg_hashids 1.2.1 (iCyberon/pg_hashids,
tag v1.2.1, commit 16907249ccbc300b31c89c3eccd6042c5674505f) for
PostgreSQL 18 on Windows x64. This is not a formal pgextwin inclusion,
not an official upstream release, and not published anywhere; the CI
artifact is the only output.

- License: MIT (`licenses/LICENSE`, byte-identical to upstream;
  Copyright (c) 2013 Magnus Persson). Bundled hashids.c 1.1.3
  (Copyright (C) 2014 Latchezar Tzvetkoff, MIT) carries no header in the
  upstream tree and is not mentioned in the upstream LICENSE, so its MIT
  text is reproduced in `licenses/hashids.c-LICENSE`. See
  `licenses/THIRD-PARTY-NOTICES.md`.
- Upstream source is unmodified. Build additions: `windows-compat.h`/`hashids-compat.h`
  (force-included PGDLLEXPORT declarations; MSVC C2375 otherwise) and a
  generated .def export list.
- Build/smoke/package: `build-candidate.ps1`, driven by
  `.github/workflows/pg_hashids-candidate.yml` (windows-2022, Chocolatey
  postgresql18 18.7.1, MSVC). Smoke: `tests/smoke.sql` against a
  disposable cluster (CREATE EXTENSION, encode/decode vectors).
- Remaining conditions before any formal inclusion: PG15-17/PG19 frames,
  catalog/registry integration, signing and publication decisions.
