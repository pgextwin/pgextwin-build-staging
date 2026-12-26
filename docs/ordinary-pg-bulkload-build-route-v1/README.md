# Ordinary `pg_bulkload` PG18 Private Native + CLI Diagnostic Route (`v1`)

## Scope
- **Target slot (1)**: `pg_bulkload|18` (`otherSlots[250]`, `knownAdditionalHOLD: null`, PostgreSQL `18.7` x64).
- **Upstream pin**: `ossc-db/pg_bulkload` ref `VERSION3_1_23` (version `3.1.23`, SQL `3.1.23`, commit `7e12cbee7afabf3a0fbdf12d62d6989e294d160e`).
- **Build mode**: `BUILD_COMPARE` unsigned diagnostic only (`dll-sql` + matching `bin/pg_bulkload.exe` CLI).
- **Runtime / formal status**: `actualRuntimeCertified: false`, `sharedPreloadRequired: false`, `formalBindingCount: 0`. No signing, no publication, no formal inclusion, no `workflow_dispatch`.

## Pinned Candidate Assets (`pgextwin/private-prep@3525b403ee04f0a4150b42670fbd0a0f23b75715`)
- `build/extensions/pg_bulkload/extension.json`: `2997` B, SHA-256 `06977c41b91c6520e5b17d6158f7fa13681c811a1e192ed2c42140293add4614`
- `build/extensions/pg_bulkload/adapter.ps1`: `29673` B, SHA-256 `d8fc9f59a9d015ecbbdb19adbf8a8fa017c26564b342f5094f453334e5d7df59`
- `build/extensions/pg_bulkload/build-inputs.json`: `932` B, SHA-256 `6aea167828a838c4847b15216ba879151a4f3351a1461ddd19daf5a2042e7d31`
- `build/extensions/pg_bulkload/postgresql-sources.json`: `191` B, SHA-256 `fe59f3e6bda394ee1b83172966c676447ef11f567c4e45eac9a0162e0bf39fa4`
- `build/extensions/pg_bulkload/generated/pg_bulkload.control`: `187` B, SHA-256 `7c63ffedf7c70f63766e90762abcef0e5a8d98e329c83dc733b86c871265bc82`
- `build/extensions/pg_bulkload/generated/pg_bulkload--3.1.23.sql`: `629` B, SHA-256 `37ec18b5b2a159260eb49fb5c100a7388fcb933e9c1d8f534ca9ce855e6fa858`
- `build/extensions/pg_bulkload/licenses/COPYRIGHT`: `1515` B, SHA-256 `c3d00282974d88228bb78e6ca21efa15909310f074706e3e923d097b60b676e1`
- `build/extensions/pg_bulkload/licenses/POSTGRESQL-COPYRIGHT`: `1198` B, SHA-256 `3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd`

## Verified Diagnostic Outputs
- **Install members (4)**: `lib/pg_bulkload.dll` (3 exact AMD64 PE exports: `Pg_magic_func`, `pg_bulkload`, `pg_finfo_pg_bulkload`), `bin/pg_bulkload.exe` (AMD64 PE CLI), `share/extension/pg_bulkload.control`, `share/extension/pg_bulkload--3.1.23.sql`.
- **Documentation members (4)**: `LICENSE`, `LICENSES/POSTGRESQL-COPYRIGHT`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`.
