# Frozen `095ebfc6` 296-Slot Windows `MERGE` & `INSERT ... ON CONFLICT` (UPSERT) Safety Direct-Input Pack

- **Theme switch note**: Switched from `collation / ICU collation safety` (already covered by `#1144` UTF-8 encoding, locale/collation & Unicode round-trip) to unimplemented **`MERGE` & `INSERT ... ON CONFLICT` (UPSERT) safety**.
- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `MERGE` & `INSERT ... ON CONFLICT` safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `0dbf98ea27f2d75b6e4e4110ed122b39b5506ac9b00d72c1c2ef066f1f7cf227`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - PG 17–19 `MERGE ... RETURNING` eligible slots: `176`
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-merge-upsert-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `INSERT ... ON CONFLICT DO UPDATE` / `DO NOTHING`, `MERGE INTO ... WHEN MATCHED (DELETE/UPDATE) / WHEN NOT MATCHED (INSERT)`, deterministic post-merge rowcount (`3`) and sum (`26 = 16 + 3 + 7`) checks, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-merge-upsert-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_merge_upsert_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `mergeUpsertExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
