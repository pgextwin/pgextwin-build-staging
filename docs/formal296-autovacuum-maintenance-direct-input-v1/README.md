# Frozen `095ebfc6` 296-Slot Windows `autovacuum`, `VACUUM ANALYZE` & `REINDEX` Maintenance Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `autovacuum`, `VACUUM ANALYZE` & `REINDEX` maintenance direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `40dca3ec64c2d96176aec7b42167df12cddccd12f4b90e11c59bff3f4d108d20`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`

## Contents
1. `formal296-autovacuum-maintenance.jsonl`: 296 canonical direct-input rows with `autovacuum` `pg_settings` SQL, `vacuumdb.exe --analyze --verbose` templates, `pg_stat_user_tables` dead-tuple audit SQL, `reindexdb.exe` templates, provenance pins, and zeroed receipt templates.
2. `formal296-autovacuum-maintenance-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_autovacuum_maintenance.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `maintenanceExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
