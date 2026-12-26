# Frozen `095ebfc6` 296-Slot Windows Event Log / PostgreSQL Error-Log & `pg_stat_activity` Observability Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows Event Log / PostgreSQL error-log & `pg_stat_activity` observability direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `4f074e4170ffe51da357b925a035cc482d98538363c54d3eb9c0ef05bebbc245`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - Forbidden critical log patterns checked: `5`

## Contents
1. `formal296-log-telemetry-observability.jsonl`: 296 canonical direct-input rows containing `pg_stat_activity` / `pg_stat_database` observability queries, PowerShell PostgreSQL log-file critical-pattern scans, Windows Application Event Log checks, provenance pins, and zeroed receipt templates.
2. `formal296-log-telemetry-observability-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_log_telemetry_observability.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `observabilityExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
