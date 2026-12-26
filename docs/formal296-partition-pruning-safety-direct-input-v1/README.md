# Frozen `095ebfc6` 296-Slot Windows Partition Pruning Safety Direct-Input Pack

- **Scope distinction**: Distinct from `#1164` (which covers DDL `PARTITION BY RANGE`, `ATTACH`/`DETACH PARTITION`, and `INHERITS`/`pg_inherits`); this pack specifically covers planner/executor **partition pruning** (`enable_partition_pruning`, static compile-time pruning via `EXPLAIN (COSTS OFF)`, and run-time `Subplans Removed` pruning under `plan_cache_mode = force_generic_plan`).
- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows partition pruning safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `04facdf8a3910b9314012025765f3ea629c979996da98c0ca1fec7b39c3dbbd1`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-partition-pruning-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `PARTITION BY LIST` parent + 3 child partitions, `SHOW enable_partition_pruning`, static pruning `EXPLAIN (COSTS OFF)`, runtime pruning via `force_generic_plan` + `PREPARE`/`EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF) EXECUTE`/`DEALLOCATE`, result accuracy checks, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-partition-pruning-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_partition_pruning_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `partitionPruningExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
