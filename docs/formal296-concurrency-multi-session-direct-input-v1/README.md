# Frozen `095ebfc6` 296-Slot Windows Concurrency / Multi-Session `pgbench` & Lock-Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows concurrency / multi-session `pgbench` & lock-safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `3275c1dfeef9a18dd83f74c133d3a457a2f2a5867cdaa0e45d7a612775f20d3d`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - Concurrency profile: `4` clients × `10` transactions (`--jobs=2`, expected deadlock delta `0`)

## Contents
1. `formal296-concurrency-multi-session.jsonl`: 296 canonical direct-input rows with `pg_stat_database` deadlock baseline/delta SQL, `pgbench.exe` command templates, `pg_locks` post-run wait audit SQL, provenance pins, and zeroed receipt templates.
2. `formal296-concurrency-multi-session-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_concurrency_multi_session.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `concurrencyExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
