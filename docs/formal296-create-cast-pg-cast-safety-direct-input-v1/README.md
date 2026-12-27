# Frozen `095ebfc6` 296-Slot Windows `CREATE CAST` & `pg_cast` Catalog Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `CREATE CAST` & `pg_cast` catalog safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Duplication check**: Verified open PRs through `#1280`; priority candidate (1) **`CREATE CAST` & `pg_cast` catalog safety** had zero overlap (no theme switch required).
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `0f71c9eb4e62b1540e8e0e83490483cb2dc3acacff91384b4acdee030a8f9456`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-create-cast-pg-cast-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot composite types, `CREATE CAST ... WITH FUNCTION` (explicit) and `AS ASSIGNMENT` casts, `pg_cast` (`castcontext`/`castmethod`) catalog visibility, explicit and assignment cast evaluation probes, `DROP CAST` cleanup verification, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-create-cast-pg-cast-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_create_cast_pg_cast_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `createCastExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
