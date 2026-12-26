# Frozen `095ebfc6` 296-Slot Windows Advisory Locks & Explicit Locking Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows advisory locks & explicit locking safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `98223fd24e50fe132e91d211b64690db9982d2ab45e66b5f9335bd40533cf332`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-advisory-explicit-locking-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot session advisory locks (`pg_try_advisory_lock`/`pg_advisory_unlock`), transaction advisory locks (`pg_try_advisory_xact_lock`), explicit table locks (`LOCK TABLE ... IN SHARE MODE NOWAIT`), row-level explicit locks (`FOR UPDATE SKIP LOCKED`, `FOR SHARE NOWAIT`, `FOR NO KEY UPDATE NOWAIT`, `FOR KEY SHARE SKIP LOCKED`), `pg_locks` catalog visibility, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates (distinct from `#1140` multi-session `pgbench` concurrency).
2. `formal296-advisory-explicit-locking-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_advisory_explicit_locking_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `advisoryExplicitLockingExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
