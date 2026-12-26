# Frozen `095ebfc6` 296-Slot Windows Parallel Query & Parallel Workers Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows parallel query & parallel workers safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `4dcc2b22633715d4e2b33fdea11b866712cb4180cab69862a6e957f55294a34d`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-parallel-query-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot 20,000-row table + `PARALLEL SAFE` SQL function (`proparallel = 's'`), `max_parallel_workers` / `max_parallel_workers_per_gather` checks, serial (`= 0`) vs parallel (`= 2`) aggregate parity (`sum(x*2) = 400020000`), `EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)` `Gather`/parallel worker plan verification, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-parallel-query-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_parallel_query_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `parallelQueryExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
