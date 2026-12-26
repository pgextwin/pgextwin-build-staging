# Ordinary `timescaledb` PG16–18 Private Native (Apache-2.0 Only) Diagnostic Route (`v1`)

## Scope
- **Target slots (3)**: `timescaledb|16`, `timescaledb|17`, `timescaledb|18` (`otherSlots[231..233]`, `knownAdditionalHOLD: null`).
- **Upstream pin**: `timescale/timescaledb` ref `2.32.2` (version `2.32.2`, SQL `2.32.2`, commit `7cd6caa4ba4916c2d22cade9c55fbef3035ee770`).
- **Build mode**: `BUILD_COMPARE` unsigned diagnostic only via CMake + MSVC x64 with `-DAPACHE_ONLY:BOOL=ON` permanently enforced; zero Timescale License (TSL) code or binaries (`timescaledb-tsl-*.dll`) permitted.
- **Runtime / formal status**: `actualRuntimeCertified: false`, `sharedPreloadRequired: true`, `formalBindingCount: 0`. No signing, no publication, no formal inclusion, no `workflow_dispatch`.

## Pinned Candidate Assets (`pgextwin/private-prep@3525b403ee04f0a4150b42670fbd0a0f23b75715`)
- `extensions/timescaledb/extension.json`: `4088` bytes, SHA-256 `3d2f4c12ea4d53349ebc51be644cc3e2eeaf6492d668befa0c7175587c5c019e`
- `extensions/timescaledb/adapter.ps1`: `12413` bytes, SHA-256 `e868e0cf0b2af4cc189abfefef4c68649dcce98ca524e68e6dfeffa072865e67`
- `extensions/timescaledb/licenses/LICENSE`: `10174` bytes, SHA-256 `0d542e0c8804e39aa7f37eb00da5a762149dc682d7829451287e11b938e94594` (verified against upstream `LICENSE-APACHE`)
- `extensions/timescaledb/licenses/NOTICE`: `2468` bytes, SHA-256 `662ab6f419fbb458ca8802ad8fc8da7b2a79d850f4d0b5194dab78accb581e04` (verified against upstream `NOTICE`)
- `extensions/timescaledb/README.md`: `393` bytes, SHA-256 `06e8d338c747ce29c1734d157b283d34024e7b5c3dcf37f3b1370b84ee66457a` (`PGEXTWIN-README.md`)

## Verified Diagnostic Outputs
- **Install members (82)**: `lib/timescaledb.dll`, `lib/timescaledb-2.32.2.dll`, `share/extension/timescaledb.control`, and 79 generated `share/extension/timescaledb--*.sql` files (including `timescaledb--2.32.2.sql`, `timescaledb--2.32.1--2.32.2.sql`, `timescaledb--2.9.0--2.32.2.sql`).
- **Documentation members (4)**: `LICENSE`, `NOTICE`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`.
- **Fail-closed guards**: Rejects any TSL artifact in the package ZIP or SDK `lib/`, verifies AMD64 PE export table (`Pg_magic_func`) on both DLLs, and verifies zero pre-existing install before build.
