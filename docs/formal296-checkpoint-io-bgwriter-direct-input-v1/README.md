# Frozen `095ebfc6` 296-Slot Windows `CHECKPOINT`, `pg_stat_bgwriter`/`pg_stat_checkpointer` & `pg_stat_io` Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows checkpoint, `pg_stat_bgwriter`/`pg_stat_checkpointer` & `pg_stat_io` I/O-pressure direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `b5f20f77a17b96715740512150620c946c3bf1640899d64ae92e7066edf43de0`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - Version-aware views: `PG 15` uses `pg_stat_bgwriter` + `pg_statio_user_tables`; `PG 16` adds `pg_stat_io`; `PG 17–19` use `pg_stat_checkpointer` + `pg_stat_io`.

## Contents
1. `formal296-checkpoint-io-bgwriter.jsonl`: 296 canonical direct-input rows with `CHECKPOINT;` triggers, PG-version-aware `pg_stat_bgwriter`/`pg_stat_checkpointer` & `pg_stat_io` SQL, `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-checkpoint-io-bgwriter-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_checkpoint_io_bgwriter.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `checkpointIoExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
