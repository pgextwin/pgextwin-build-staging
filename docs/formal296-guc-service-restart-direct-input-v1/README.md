# Frozen `095ebfc6` 296-Slot Windows Service / `pg_ctl` Restart & GUC Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows service/`pg_ctl` restart & GUC (`ALTER SYSTEM` / `shared_preload_libraries`) direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `1f7d986c51a37c0c12bedef369fc084cef2c0ed35b55ca39bee8d5813a2bbaa9`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`

## Contents
1. `formal296-guc-service-restart.jsonl`: 296 canonical direct-input rows containing baseline `pg_settings` snapshot SQL, `ALTER SYSTEM SET shared_preload_libraries` templates, `pg_ctl.exe restart` and Windows `Restart-Service` command templates, post-restart `pending_restart` verification SQL, `ALTER SYSTEM RESET` rollback SQL, provenance pins, and zeroed receipt templates.
2. `formal296-guc-service-restart-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_guc_service_restart.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `serviceRestartExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
