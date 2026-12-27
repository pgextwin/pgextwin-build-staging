# Frozen `095ebfc6` 296-Slot Windows `CREATE INDEX CONCURRENTLY`, Partial/Expression & Covering (`INCLUDE`) B-Tree Index Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `CREATE INDEX CONCURRENTLY`, partial/expression & covering (`INCLUDE`) B-tree index safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: Requested `PREPARE / EXECUTE` & plan-cache safety already exists in open draft PR `#1215` (`rehearsal/formal296-prepared-statements-plan-cache-safety-direct-input-v1`), and the suggested fallback two-phase commit (`PREPARE TRANSACTION / COMMIT PREPARED / ROLLBACK PREPARED`) already exists in open draft PR `#1156` (`rehearsal/formal296-prepared-xact-2pc-direct-input-v1`); switched to unimplemented **Windows `CREATE INDEX CONCURRENTLY`, partial/expression & covering (`INCLUDE`) B-tree index safety**.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `ffa546dca712204e5177e4478f6d21d1d6ed244431860714b199be47d24c2bb5`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-btree-concurrent-partial-include-index-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `CREATE INDEX CONCURRENTLY` with `WHERE` partial predicates and `INCLUDE` covering columns, `CREATE UNIQUE INDEX CONCURRENTLY` on expressions (`lower(email)`), `pg_index.indisvalid`/`indisready` & `pg_get_indexdef` verification, lookup probes, `DROP INDEX CONCURRENTLY` cleanup verification, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-btree-concurrent-partial-include-index-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_btree_concurrent_partial_include_index_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `btreeIndexExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
