# Frozen `095ebfc6` 296-Slot Windows `UNLOGGED` Tables, `TRUNCATE` & `TABLESAMPLE` Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `UNLOGGED` tables, `TRUNCATE` & `TABLESAMPLE` safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: All 5 priority candidates already exist in open draft PRs (`#1136` GRANT/REVOKE & RBAC, `#1170` sequences/identity, `#1152` VACUUM/ANALYZE/REINDEX, `#1155` logical replication, `#1163` FDW/foreign tables); switched to unimplemented **Windows `UNLOGGED` tables, `TRUNCATE` & `TABLESAMPLE` safety**.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `ce75235ade1b1e00b77c5f3bd2688c6ba409325dbbd0c047a30fc63cd87a5875`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-unlogged-truncate-tablesample-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `CREATE UNLOGGED TABLE`, `pg_class.relpersistence` verification, `ALTER TABLE ... SET LOGGED` / `SET UNLOGGED`, `TABLESAMPLE SYSTEM (100)` / `BERNOULLI (100) REPEATABLE (42)` / `BERNOULLI (0) REPEATABLE (42)`, `TRUNCATE TABLE ... CONTINUE IDENTITY` vs `RESTART IDENTITY`, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-unlogged-truncate-tablesample-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_unlogged_truncate_tablesample_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `unloggedTruncateTablesampleExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
