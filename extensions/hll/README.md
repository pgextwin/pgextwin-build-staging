# hll candidate (PG15-19, Windows x64)

Candidate-only staging build of hll 2.21 (citusdata/postgresql-hll,
tag v2.21, commit 2ea763a879b129101eccd7a48639f8da7fbe2354) for
PostgreSQL 15-19 on Windows x64. This is not a formal pgextwin inclusion,
not an official upstream release, and not published anywhere; the CI
artifact is the only output.

- License: Apache-2.0 (`licenses/LICENSE`, byte-identical to upstream;
  no upstream NOTICE file). Bundled MurmurHash3 is public domain
  (Austin Appleby). See `licenses/THIRD-PARTY-NOTICES.md`.
- Upstream source is unmodified. Windows additions: `windows-shim/`
  (byteswap.h, MurmurHash3.h declaration restatement, windows-compat.h),
  a generated .def export list, and the IFPARALLEL expansion of
  `hll--2.14--2.15.sql` for PostgreSQL >= 10.
- Build/smoke/package: `build-candidate.ps1`, driven by
  `.github/workflows/hll-candidate.yml` (windows-2022, Chocolatey
  postgresql<major> pinned 15.20.4/16.16.4/17.12.4/18.7.1/19.0.1, MSVC). Smoke: `tests/smoke.sql` against a
  disposable cluster (CREATE EXTENSION, cardinality, aggregate, union).
- Remaining conditions before any formal inclusion:
  catalog/registry integration, signing and publication decisions.
