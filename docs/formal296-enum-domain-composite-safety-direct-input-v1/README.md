# Frozen `095ebfc6` 296-Slot Windows Enum / Domain / Composite Type Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows enum/domain/composite type safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `9b914390ef42409df14605054abfdf1e4e09e6932262a11a7331369934589b99`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-enum-domain-composite-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `CREATE TYPE ... AS ENUM`, `CREATE DOMAIN ... CHECK`, `CREATE TYPE ... AS (...)` composite type, `enum_first`/`enum_last`/ordering, composite field access, `row_to_json`, `pg_enum` catalog check, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-enum-domain-composite-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_enum_domain_composite_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `enumDomainCompositeExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
