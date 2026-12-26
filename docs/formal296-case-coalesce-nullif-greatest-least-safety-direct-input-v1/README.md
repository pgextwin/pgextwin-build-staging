# Frozen `095ebfc6` 296-Slot Windows `CASE` / `COALESCE` / `NULLIF` / `GREATEST` / `LEAST` Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `CASE` / `COALESCE` / `NULLIF` / `GREATEST` / `LEAST` safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `ea664e21500a426b7b647e186c35c161aa690e0aedf42d25348eaf6d307f8cac`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-case-coalesce-nullif-greatest-least-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot searched/simple `CASE` short-circuit evaluation, `COALESCE` fallback, `NULLIF` division-by-zero guard, `GREATEST`/`LEAST` NULL-ignoring semantics, combined conditional expressions, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-case-coalesce-nullif-greatest-least-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_case_coalesce_nullif_greatest_least_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `caseCoalesceNullifGreatestLeastExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
