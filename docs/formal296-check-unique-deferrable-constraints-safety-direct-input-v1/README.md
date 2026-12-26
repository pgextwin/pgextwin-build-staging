# Frozen `095ebfc6` 296-Slot Windows `CHECK` / `UNIQUE NULLS NOT DISTINCT` / `NOT VALID` / `DEFERRABLE` Constraints Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `CHECK`, `UNIQUE NULLS NOT DISTINCT`, `NOT VALID` & `DEFERRABLE` constraints safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: Triggers (`#1167` foreign key & trigger safety) and `VACUUM`/`ANALYZE`/`autovacuum` (`#1152` autovacuum/VACUUM/REINDEX maintenance) already exist in open draft PRs; switched to unimplemented **Windows `CHECK`, `UNIQUE NULLS NOT DISTINCT`, `NOT VALID` + `VALIDATE CONSTRAINT`, & `DEFERRABLE` constraints safety**.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `865d6d516058e21e41864a83bd415a2abd4ffc185f68b4bd816acb8bd030ac89`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-check-unique-deferrable-constraints-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `CHECK (...) NOT VALID` + `VALIDATE CONSTRAINT`, PG 15+ `UNIQUE NULLS NOT DISTINCT`, `UNIQUE ... DEFERRABLE INITIALLY DEFERRED` transactional value swap, `pg_constraint` catalog inspection, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-check-unique-deferrable-constraints-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_check_unique_deferrable_constraints_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `checkUniqueDeferrableConstraintsExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
