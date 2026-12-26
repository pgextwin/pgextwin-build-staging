# Ordinary `pg_repack` PG15–19 Private Native + CLI Diagnostic Route (`v1`)

## Scope
- **Target slots (5)**: `pg_repack|15`, `pg_repack|16`, `pg_repack|17`, `pg_repack|18`, `pg_repack|19` (`otherSlots[96..100]`, `knownAdditionalHOLD: null`).
- **Upstream pin**: `reorg/pg_repack` ref `ceda969343edc6884cb7e12af157b1e72eace3d5` (version `1.5.3`, SQL `1.5.3`, commit `ceda969343edc6884cb7e12af157b1e72eace3d5`).
- **Build mode**: `BUILD_COMPARE` unsigned diagnostic only (`dll-sql` + `bin/pg_repack.exe` CLI statically linking PostgreSQL frontend sources pinned in `postgresql-sources.json`).
- **Runtime / formal status**: `actualRuntimeCertified: false`, `sharedPreloadRequired: false`, `formalBindingCount: 0`. No signing, no publication, no formal inclusion, no `workflow_dispatch`.

## Pinned Candidate Assets (`pgextwin/private-prep@3525b403ee04f0a4150b42670fbd0a0f23b75715`)
- `extensions/pg_repack/extension.json`: `3188` B, SHA-256 `1f43cf65e183cbef81158e1d3ce7a46db6a8cdc6369ad7c466ef55d784447fa2`
- `extensions/pg_repack/adapter.ps1`: `27957` B, SHA-256 `cb2981313e49afcf5c5e2bc2a51ae6906c135fd83bf63ded32ebf73bd877438c`
- `extensions/pg_repack/postgresql-sources.json`: `949` B, SHA-256 `dfc94adf620d3cdadcb6fd921271d7ad8bfc0bb0ca99b7bee40f90a02b4f0543`
- `extensions/pg_repack/licenses/COPYRIGHT`: `1662` B, SHA-256 `f9a17efcfc958fa7707aa2cdd541de3e98920358ccf41fded0566278e90dc38c`
- `extensions/pg_repack/licenses/COPYRIGHT.postgresql`: `1198` B, SHA-256 `3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd`

## Verified Diagnostic Outputs
- **Install members (4)**: `bin/pg_repack.exe` (AMD64 PE CLI), `lib/pg_repack.dll` (21 exact AMD64 PE exports), `share/extension/pg_repack.control`, `share/extension/pg_repack--1.5.3.sql`.
- **Documentation members (3)**: `COPYRIGHT`, `UPSTREAM-README.rst`, `POSTGRESQL-COPYRIGHT`.
