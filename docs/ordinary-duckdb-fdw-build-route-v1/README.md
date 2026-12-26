# Ordinary `duckdb_fdw` PG15–19 Private Native Diagnostic Route (`v1`)

## Scope
- **Target slots (5)**: `duckdb_fdw|15`, `duckdb_fdw|16`, `duckdb_fdw|17`, `duckdb_fdw|18`, `duckdb_fdw|19` (`otherSlots[10..14]`, `knownAdditionalHOLD: null`).
- **Upstream pin**: `alitrack/duckdb_fdw` ref `v2.0.2` (version `2.0.2`, SQL `2.0.2`, commit `4c444d19f80eace50bc09fa3ec766e8ca2cf667d`).
- **Pinned DuckDB shared runtime**: `duckdb/duckdb` `v2.0.1` (`duckdb-shared-libs-windows-amd64.tar.gz`, SHA-256 `d51f23831423b82418ee1d5bae324484f9fbe4a2c2424fa5b6be3392453c62ce`).
- **Build mode**: `BUILD_COMPARE` unsigned diagnostic only (`dll-sql`, MSVC x64 with delay-loaded `duckdb.dll`).
- **Runtime / formal status**: `actualRuntimeCertified: false`, `sharedPreloadRequired: false`, `formalBindingCount: 0`. No signing, no publication, no formal inclusion, no `workflow_dispatch`.

## Pinned Candidate Assets (`pgextwin/private-prep@3525b403ee04f0a4150b42670fbd0a0f23b75715`)
- `extensions/duckdb_fdw/extension.json`: `3728` bytes, SHA-256 `b641895f36e39eb4234ba21068f6b86317529d2057312353d77ead7d8f7e04a7`
- `extensions/duckdb_fdw/adapter.ps1`: `9675` bytes, SHA-256 `ec05fcaf3f0bb2978133056594afc1bd5ba608e328cb50c9fb921db220d9bb4e`
- `extensions/duckdb_fdw/README.md`: `397` bytes, SHA-256 `a7825021e0f237e19b8f43af053db56dbcde72dc991d40a28876d04d09def803`
- `extensions/duckdb_fdw/licenses/LICENSE`: `1067` bytes, SHA-256 `8e5677216194baf8c7e9089dae6df93d261bcef0319a2d74354599da93afac03`
- `extensions/duckdb_fdw/licenses/LICENSE-duckdb`: `1072` bytes, SHA-256 `075c33400ffcb0c586dd106a029d3e733e9da3693f8fcb9cebfc651c8a2f14e3`
- Patches (3): `pg19-compat.patch`, `win32-delayload-duckdb.patch`, `win32-pgdllexport.patch`

## Verified Diagnostic Outputs
- **Install members (14)**: `lib/duckdb_fdw.dll` (18 exact AMD64 PE exports), `lib/duckdb.dll`, `share/extension/duckdb_fdw.control`, and 11 `share/extension/duckdb_fdw--*.sql` files.
- **Documentation members (4)**: `LICENSE`, `LICENSE-duckdb`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`.
