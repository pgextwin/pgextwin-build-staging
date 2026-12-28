# pg_uuidv7 v1.8.0 — Windows x64 Candidate (PG15–19)

Staging candidate packaging for `pg_uuidv7` on Windows x64 across PostgreSQL 15–19 in `pgextwin/pgextwin-build-staging`. Following the 2026-12-28 owner decision to proceed toward formal pgextwin inclusion, this directory holds candidate build definitions and formal-inclusion inputs only; there is no formal publication, signing, or merge to build or catalog `main` yet.

## Upstream Pin

- **Upstream**: `fboulnois/pg_uuidv7` tag `v1.8.0` (ships Linux/source assets only; no official Windows DLL)
- **Commit**: `a1632a27e8de149c5bad4a40e11d0c4a8db41804`
- **Tree**: `1a6d44954a01b37cf101ae681d62008bb20b511c`
- **Control / SQL version**: `1.8`
- **License**: `MPL-2.0` (`licenses/LICENSE` is byte-identical to upstream `LICENSE` blob `a612ad9813b006ce81d1ee438dd784da99a54007`)

## Candidate Frames

Built via `.github/workflows/pg-uuidv7-candidate.yml` on `windows-2022` (Windows x64):

| PostgreSQL | Chocolatey Package |
| --- | --- |
| `15.20` | `15.20.1` |
| `16.16` | `16.16.1` |
| `17.12` | `17.12.4` |
| `18.7` | `18.7.1` |
| `19.0` | `19.0.1` |

- **PG18 frame**: passed — Run `52298144056` (success, smoke `9/9`, upstream byte-exact blobs `4/4`).
- **PG15–19 matrix run**: result recorded in draft PR #1747.

## Build and Verification

- Upstream source is compiled unmodified with MSVC.
- A single addition, `windows-clock-shim.h`, is force-included to map `clock_gettime(CLOCK_REALTIME, ...)` onto C11 `timespec_get(TIME_UTC)`.
- Verification checks 11 DLL exports and runs `tests/smoke.sql` (9 checks: `CREATE EXTENSION`, generation version/variant and recency, upstream known-vector extraction, zeroed construction vectors, and round trips).

## Candidate Package Layout

Each matrix job produces `pg_uuidv7-1.8.0-pg{major}-windows-x64-candidate.zip` using a layout aligned with formal packaging conventions:

- `lib/pg_uuidv7.dll`
- `share/extension/pg_uuidv7.control`
- `share/extension/pg_uuidv7--1.8.sql`
- `LICENSE` (verbatim upstream `MPL-2.0` text)
- `NOTICE` (origin)
- `MODIFICATIONS.md` (changes)
- `package-info.txt`
- `SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip` (complete upstream tree at commit `a1632a27e8de149c5bad4a40e11d0c4a8db41804` plus `pgextwin/` additions: `windows-clock-shim.h`, `build-candidate.ps1`, `MODIFICATIONS.md`, and `NOTICE`)

## Formal-Inclusion Inputs

`extensions/pg_uuidv7/formal-inputs.json` records the inputs required for the formal build (adapter, `extension.json`, test-contract), registry, signed feed, and install grant, alongside fields populated only at formal time (formal ZIP hashes, SBOM/SLSA assets, Release/asset IDs, approval digest, and grant sequence).
