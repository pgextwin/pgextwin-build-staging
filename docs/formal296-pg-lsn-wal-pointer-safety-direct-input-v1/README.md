# Frozen `095ebfc6` 296-Slot Windows `pg_lsn` / WAL Pointer Safety Direct-Input Pack

- **Theme switch note**: Switched from `text/varchar/char & interval` (overlaps `#1144` UTF-8/collation and `#1175` date/time & interval) to **`pg_lsn` / WAL pointer safety** per priority order.
- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `pg_lsn` / WAL pointer safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `b978e2ceff46f74154ac06a6d98000e789d4550bca08ca3852d50886246acc63`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-pg-lsn-wal-pointer-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `pg_lsn` difference (`-`, `pg_wal_lsn_diff`), byte-offset arithmetic (`+`, `-`), ordering/aggregation (`min`/`max`), live WAL pointer checks (`pg_current_wal_lsn`, `pg_current_wal_insert_lsn`), `pg_walfile_name`/`pg_walfile_name_offset`, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-pg-lsn-wal-pointer-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_pg_lsn_wal_pointer_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `pgLsnWalPointerExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
