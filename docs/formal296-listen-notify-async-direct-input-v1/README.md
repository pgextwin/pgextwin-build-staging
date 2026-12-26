# Frozen `095ebfc6` 296-Slot Windows `LISTEN`/`NOTIFY` & `pg_notification_queue_usage` Async-Messaging Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `LISTEN`/`NOTIFY`, `pg_notify` & `pg_notification_queue_usage` async-messaging direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `1331a0ce5d18f7323a1c8b2c877eb4b91f7f29ef0198ac3f762016210f2251fc`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-listen-notify-async.jsonl`: 296 canonical direct-input rows with unique per-slot `LISTEN` / `pg_notify` / `pg_listening_channels` / `pg_notification_queue_usage` / `UNLISTEN` SQL contracts, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-listen-notify-async-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_listen_notify_async.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `listenNotifyExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
