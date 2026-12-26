# Frozen `095ebfc6` 296-Slot Windows TLS/SSL & `SCRAM-SHA-256` Connectivity Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows TLS/SSL & `SCRAM-SHA-256` connectivity smoke-test direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `2e102645a1c7fa026c98c85460212b0a24a21d56cb8699f4f684e82072c05260`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - Connectivity policy: `sslmode=require`, `scram-sha-256`, minimum `TLSv1.2`

## Contents
1. `formal296-tls-ssl-scram-connectivity.jsonl`: 296 canonical direct-input rows with `psql.exe` `sslmode=require` probe templates querying `pg_stat_ssl`, `pg_hba_file_rules` `scram-sha-256`/`hostssl` audit SQL, extension readability SQL over TLS, provenance pins, and zeroed receipt templates.
2. `formal296-tls-ssl-scram-connectivity-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_tls_ssl_scram_connectivity.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `tlsScramExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
