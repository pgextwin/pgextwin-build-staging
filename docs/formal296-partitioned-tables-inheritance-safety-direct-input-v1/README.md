# Frozen `095ebfc6` 296-Slot Windows Partitioned Tables & Inheritance Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows partitioned tables (`PARTITION BY RANGE`, `ATTACH`/`DETACH PARTITION`) & inheritance safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme-selection note**: Switched from advisory locks / `pg_locks` to **partitioned tables / inheritance safety** because `#1140` already covers Windows concurrency / multi-session `pgbench` & lock-safety (`0/296 -> 296/296`). Note that `#1083` (`muse/formal-ready296-partition-audit-v1`) audits input-file partitioning of the 296 plan rows and does not cover PostgreSQL declarative table partitioning or `INHERITS`.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `ee3a140b4720842c47520cf17727de8e4a8028f3b9d936b72f9a7a30b6373045`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-partitioned-tables-inheritance-safety.jsonl`: 296 canonical direct-input rows covering `PARTITION BY RANGE`, `ATTACH`/`DETACH PARTITION`, `INHERITS`, `pg_inherits` verification, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-partitioned-tables-inheritance-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_partitioned_tables_inheritance_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `partitionInheritanceExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
