# Frozen `095ebfc6` 296-Slot Windows Transaction Isolation Levels & MVCC Snapshot Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows transaction isolation levels & MVCC snapshot safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `381e62e5abb1397efd3794bd82031c7824522c4f90e86b29774d9c814967baf4`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-transaction-isolation-mvcc-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `BEGIN`/`COMMIT`/`ROLLBACK`, `READ COMMITTED` + `pg_current_xact_id()`, `REPEATABLE READ` + `pg_current_snapshot()`, `SERIALIZABLE` write/rollback atomicity, `SERIALIZABLE READ ONLY DEFERRABLE`, `SET LOCAL` transaction-scoped GUC revert, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates (distinct from `#1165` cursor/savepoint, `#1140` multi-session locks, and `#1156` 2PC).
2. `formal296-transaction-isolation-mvcc-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_transaction_isolation_mvcc_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `transactionIsolationMvccExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
