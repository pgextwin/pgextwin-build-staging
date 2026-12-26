# Frozen `095ebfc6` 296-Slot Windows BRIN / GiST / GIN Index Safety Direct-Input Pack

- **Scope distinction**: Distinct from `#1152` (which covers `autovacuum`, `VACUUM ANALYZE`, and `REINDEX` maintenance); this pack specifically validates non-B-tree index access methods (`USING brin`, `USING gist`, `USING gin`), `brin_summarize_new_values`, `int4range` GiST containment `@>`, and `text[]` GIN containment `@>` under `enable_seqscan = off`.
- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows BRIN/GiST/GIN index safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `351005ac175f37f3bd08616352e2a21f998ce09ec02c09e637a20b67ad8bc37b`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-brin-gist-gin-index-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot BRIN (`pages_per_range = 1`), GiST (`int4range`), and GIN (`text[]`) index creation, `pg_am` catalog check, `brin_summarize_new_values`, index-forced range/containment probes, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-brin-gist-gin-index-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_brin_gist_gin_index_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `brinGistGinExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
