# Frozen `095ebfc6` 296-Slot Windows JOIN Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows JOIN safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `5905d56ede4fd5341ed2c7a79ecaa5138047603eb785d822de88bbdd7f2389cd`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-join-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `INNER`/`LEFT`/`RIGHT`/`FULL OUTER`/`CROSS JOIN`, `ON`/`USING`/`NATURAL JOIN`, `LEFT JOIN LATERAL`, self-join, join order & predicate placement (`ON` vs `WHERE`) safety SQL, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-join-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_join_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `joinSafetyExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
