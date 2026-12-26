# Frozen `095ebfc6` 296-Slot RBAC / Least-Privilege Role & Non-Superuser Extension ACL Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot RBAC / least-privilege role & non-superuser extension ACL audit direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `8c4c5a4281c754a3aec36b89508d757465e0376fbc9e4b2745d735a8bfc5b8f9`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`

## Contents
1. `formal296-rbac-least-privilege.jsonl`: 296 canonical direct-input rows with least-privilege `NOSUPERUSER` test role DDL, schema `USAGE` grants, `SET ROLE` non-superuser `CREATE EXTENSION` probes, `pg_extension`/`has_schema_privilege` owner & ACL audit SQL, cleanup DDL, provenance pins, and zeroed receipt templates.
2. `formal296-rbac-least-privilege-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_rbac_least_privilege.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `rbacProbeExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
