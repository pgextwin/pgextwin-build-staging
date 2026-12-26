# Frozen `095ebfc6` 296-Slot Windows Prepared Statements & Plan Cache Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows prepared statements & plan cache safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `9a444cee6ecfa8a63da227447e4dfcf34259c7845d292bf1f13ba9a8ad5d705b`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-prepared-statements-plan-cache-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `PREPARE`/`EXECUTE`/`DEALLOCATE`, `plan_cache_mode` (`force_custom_plan` vs `force_generic_plan`), `pg_prepared_statements` (`custom_plans`, `generic_plans`, `parameter_types`, `from_sql`), cross-session non-visibility check, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-prepared-statements-plan-cache-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_prepared_statements_plan_cache_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `preparedStatementsExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
