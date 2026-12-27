# Frozen `095ebfc6` 296-Slot Windows `CREATE RULE` (`DO INSTEAD` / `DO ALSO` / `DO INSTEAD NOTHING`) & `pg_rules` Catalog Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `CREATE RULE` (`DO INSTEAD`/`DO ALSO`/`DO INSTEAD NOTHING`) & `pg_rules` catalog safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: All 5 candidate themes already exist in open draft PRs (`#1149` tablespace, `#1145`/`#1201` WAL/archiving/pg_lsn, `#1204` COPY, `#1167` foreign key & trigger, `#1197` enum/domain/composite & `#1173` array/range/multirange); switched to unimplemented **Windows `CREATE RULE` (`DO INSTEAD` / `DO ALSO` / `DO INSTEAD NOTHING`) & `pg_rules` catalog safety**.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `186ebb2c60a1aee174835c9bfb5fac52ae5198d9564908e086f1c0e2520bb1c5`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-rewrite-rules-pg-rules-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `CREATE RULE ... DO INSTEAD`, `DO ALSO`, and `DO INSTEAD NOTHING` rewrite rules on views and base tables, `pg_rules` catalog visibility, rewrite execution probes, `DROP RULE` cleanup verification, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-rewrite-rules-pg-rules-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_rewrite_rules_pg_rules_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `rewriteRulesExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
