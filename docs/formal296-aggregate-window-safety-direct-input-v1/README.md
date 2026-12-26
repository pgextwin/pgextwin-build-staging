# Frozen `095ebfc6` 296-Slot Windows Aggregate & Window Function Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows aggregate (`GROUP BY`/`FILTER`/`HAVING`, `pg_aggregate`) & window function (`ROW_NUMBER`/`RANK`/`SUM OVER`) safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme-selection note**: Switched from candidate (1) index safety to candidate (2) **aggregate & window function safety** to avoid adjacency/overlap with `#1152` (`autovacuum, VACUUM ANALYZE & REINDEX maintenance`). Note `#1078` only contains the English word "aggregate" for a NOTICE receipt and has zero overlap with SQL aggregate/window functions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `e12eb56bebde13311f3f4c883678f2bda04d95fd0f7cb19cdf37067e26e52965`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-aggregate-window-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `GROUP BY`/`FILTER`/`HAVING`, `row_number()`/`rank()`/`sum() OVER (...)`, `pg_aggregate`, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-aggregate-window-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_aggregate_window_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `aggregateWindowExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
