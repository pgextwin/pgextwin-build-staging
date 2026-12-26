# Frozen `095ebfc6` 296-Slot Windows `EXPLAIN (ANALYZE, BUFFERS)` & Catalog-Introspection Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `EXPLAIN (ANALYZE, BUFFERS)` & `pg_available_extensions`/`pg_depend` catalog-introspection direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `1cb66f84c368ec14cd46b90ca6a0d474ba15209eb6577205a51408b060867118`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`

## Contents
1. `formal296-explain-catalog-introspection.jsonl`: 296 canonical direct-input rows containing `pg_available_extensions` catalog queries, `pg_depend` extension-object counts, `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)` query-plan SQL and `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-explain-catalog-introspection-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_explain_catalog_introspection.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `introspectionExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
