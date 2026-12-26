# Frozen `095ebfc6` 296-Slot Windows `UNION` / `INTERSECT` / `EXCEPT` / `DISTINCT` Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `UNION` / `INTERSECT` / `EXCEPT` / `DISTINCT` safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `364743a6abd986eb197958ceff28849823f2f941e146cc9c35eff2aeaa4747e5`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-union-intersect-except-distinct-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `UNION` / `UNION ALL`, `INTERSECT` / `INTERSECT ALL`, `EXCEPT` / `EXCEPT ALL`, `SELECT DISTINCT` / `DISTINCT ON (...) ORDER BY`, and `IS [NOT] DISTINCT FROM NULL` verification SQL, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-union-intersect-except-distinct-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_union_intersect_except_distinct_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `unionIntersectExceptDistinctExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
