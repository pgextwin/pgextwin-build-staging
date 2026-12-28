# pg_uuidv7 candidate (PG18, Windows x64)

Candidate-only staging work. This is not a formal pgextwin inclusion,
not a publication, and not an official upstream release.

- Upstream: `fboulnois/pg_uuidv7`, tag `v1.8.0`
- Pinned commit: `a1632a27e8de149c5bad4a40e11d0c4a8db41804`
- Pinned tree: `1a6d44954a01b37cf101ae681d62008bb20b511c`
- License: MPL-2.0 (`licenses/LICENSE` is byte-identical to the upstream
  `LICENSE` blob `a612ad9813b006ce81d1ee438dd784da99a54007`)
- Upstream ships Linux/source assets only; there is no official Windows DLL.
- Scope of this frame: one PostgreSQL 18 Windows x64 candidate build with
  SQL generation/extraction smoke. PG19 is a later frame; PG15-17 only
  after a demand check.

## Windows build approach

Upstream source is compiled unmodified with MSVC. The single addition is
`windows-clock-shim.h`, force-included ahead of `pg_uuidv7.c`, mapping
`clock_gettime(CLOCK_REALTIME, ...)` (absent in MSVC) onto the C11
`timespec_get(TIME_UTC)` MSVC provides.

## MPL-2.0 corresponding source

The candidate ZIP embeds `source/pg_uuidv7-1.8.0-source.zip` containing
the complete upstream tree at the pinned commit plus the pgextwin build
additions under `pgextwin/` (shim, build script, `MODIFICATIONS.md`,
`NOTICE.md`). The candidate ZIP root also carries `LICENSE` (verbatim),
`NOTICE.md` (origin) and `MODIFICATIONS.md` (change description).

`build-candidate.ps1` performs the pinned-identity check, MSVC build,
export verification, disposable-cluster smoke (`tests/smoke.sql`) and
packaging, and asserts the ZIP membership listed above.
