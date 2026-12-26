# Frozen `095ebfc6` 296-Slot Windows Logical Replication & `pg_replication_slots` Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows logical replication (`wal_level=logical`, `CREATE PUBLICATION`, `pg_logical_slot_peek_changes`) & `pg_replication_slots` safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `dd3a20b7ab568a2941f21a7ba74ca0a9c3a0d3c4cc159316809419f4d06591d9`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`
  - Version-aware slot inspection: `PG 15–16` inspect standard `pg_replication_slots` columns + `pg_stat_replication_slots`; `PG 17–19` additionally inspect `failover` and `synced` columns.

## Contents
1. `formal296-logical-replication-slots.jsonl`: 296 canonical direct-input rows with `wal_level=logical` GUC prerequisites, `CREATE PUBLICATION` / `pg_create_logical_replication_slot` / `pg_logical_slot_peek_changes` / `pg_drop_replication_slot` SQL templates, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-logical-replication-slots-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_logical_replication_slots.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `logicalReplicationExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
