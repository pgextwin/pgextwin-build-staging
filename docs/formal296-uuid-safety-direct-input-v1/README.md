# Frozen `095ebfc6` 296-Slot Windows UUID Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows UUID safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `2faed242effd8591339aa39c72b670978de591fba78c858e79e80c494c89e425`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`
  - Version-aware generation: All slots test `gen_random_uuid()` (v4) and deterministic UUIDv5 round-trip; `PG 18–19` additionally test `uuidv7()`.

## Contents
1. `formal296-uuid-safety.jsonl`: 296 canonical direct-input rows with unique deterministic UUIDv5 fixtures, `gen_random_uuid()` / `PG 18+` `uuidv7()` format probes, uniqueness verification, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-uuid-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_uuid_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `uuidExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
