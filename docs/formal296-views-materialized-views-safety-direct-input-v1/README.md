# Frozen `095ebfc6` 296-Slot Windows Views & Materialized Views Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows views & materialized views safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: Requested aggregate functions / `GROUPING SETS` / `ROLLUP` / `CUBE` safety overlaps with open draft PR `#1168` (`rehearsal/formal296-aggregate-window-safety-direct-input-v1`); switched to unimplemented views & materialized views safety.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `fbde316220a8f67679a3cde493d3ea1dc23cb9cffea39f96871ab01608ad6f22`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-views-materialized-views-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `CREATE VIEW ... WITH (security_invoker = true)` and `WITH LOCAL CHECK OPTION` updatable views, `CREATE MATERIALIZED VIEW ... WITH NO DATA`, `pg_matviews.ispopulated` inspection, `REFRESH MATERIALIZED VIEW`, unique-indexed `REFRESH MATERIALIZED VIEW CONCURRENTLY`, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-views-materialized-views-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_views_materialized_views_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `viewsMaterializedViewsExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
