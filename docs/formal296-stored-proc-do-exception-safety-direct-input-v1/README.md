# Frozen `095ebfc6` 296-Slot Windows Stored Procedures (`CALL`), Functions & `DO` Block `EXCEPTION` Trapping Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows stored procedures (`CALL`), SQL/PLpgSQL functions & `DO` block `EXCEPTION` trapping safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: All 4 requested/fallback candidates already exist in open draft PRs (`#1165` cursor/savepoint, `#1159` LISTEN/NOTIFY, `#1161` temporary tables, `#1167` foreign key/trigger); switched to unimplemented **Windows stored procedures (`CALL`), SQL/PLpgSQL functions & `DO` block `EXCEPTION` trapping safety**.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `fe15255292ab0efe4593127f085c72e27fc774c46d4d2f17136540140d2cbe4c`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-stored-proc-do-exception-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `IMMUTABLE STRICT` SQL functions, `CREATE PROCEDURE` + `CALL`, `DO $$ ... EXCEPTION WHEN division_by_zero ... GET STACKED DIAGNOSTICS $$` subtransaction rollback verification, `pg_proc` `search_path` pinning check, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-stored-proc-do-exception-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_stored_proc_do_exception_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `storedProcDoExceptionExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
