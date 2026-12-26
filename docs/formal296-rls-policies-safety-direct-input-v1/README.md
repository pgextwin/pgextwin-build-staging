# Frozen `095ebfc6` 296-Slot Windows Row-Level Security (RLS) & Policies Safety Direct-Input Pack

- **Scope distinction**: Distinct from `#1136` (which covers RBAC / non-superuser `CREATE EXTENSION` ACL); this pack specifically validates PostgreSQL **Row-Level Security (RLS)** (`ENABLE`/`FORCE ROW LEVEL SECURITY`, `CREATE POLICY ... USING ... WITH CHECK ...`, `NOBYPASSRLS` tenant role isolation, and `pg_class`/`pg_policies` catalog checks).
- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows row-level security (RLS) & policies safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `72121f6a8980e2838564ee49854c7339a7b0f0f7f590b928d6d9b58599e413a0`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-rls-policies-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `NOBYPASSRLS` tenant roles, `ENABLE`/`FORCE ROW LEVEL SECURITY`, `CREATE POLICY` (`USING` + `WITH CHECK`), `pg_class.relrowsecurity`/`relforcerowsecurity`, `pg_policies`, tenant-A/tenant-B isolation probes, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-rls-policies-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_rls_policies_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `rlsPoliciesExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
