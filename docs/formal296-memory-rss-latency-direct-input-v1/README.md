# Frozen `095ebfc6` 296-Slot Windows Memory (`WorkingSet64`), `shmem` & Query-Latency Smoke-Benchmark Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows memory/`WorkingSet64`, `shmem` & query-latency smoke-benchmark direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `e25ecd44922918a2165755608d0d2ba8297132280d68c96ad71e42103960e9d3`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`

## Contents
1. `formal296-memory-rss-latency.jsonl`: 296 canonical direct-input rows with PowerShell `WorkingSet64` baseline probes, stopwatch query-latency commands, `pg_shmem_allocations` and `pg_backend_memory_contexts` SQL queries, provenance pins, and zeroed receipt templates.
2. `formal296-memory-rss-latency-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_memory_rss_latency.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `memoryLatencyExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
