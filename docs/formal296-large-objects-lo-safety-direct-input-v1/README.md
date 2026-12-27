# Frozen `095ebfc6` 296-Slot Windows Large Objects (`lo_*` / `pg_largeobject_metadata`) Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows Large Objects (`lo_from_bytea`/`lo_get`/`lo_put`/`lo_unlink`/`pg_largeobject_metadata`) safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: Requested `INSERT ... ON CONFLICT` / `MERGE` safety already exists in open draft PR `#1225` (`rehearsal/formal296-merge-upsert-safety-direct-input-v1`), and the fallback examples also exist (`#1204` COPY, `#1159` LISTEN/NOTIFY, `#1254` advisory locks, `#1223` RLS, `#1155` logical replication); switched to unimplemented **Windows Large Objects (`lo_from_bytea`, `lo_get`, `lo_put`, `lo_unlink`, `pg_largeobject_metadata`) safety**.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `c96005f76bfd5a54d0699333ab4e6919abd945e4bcbc798f0f71f67d6fafb475`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-large-objects-lo-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `lo_from_bytea`, `lo_get` full & sliced readback, `lo_put` offset overwrite, 4 KiB multi-page (`0x0a0d00ff`) round-trip, `pg_largeobject_metadata` visibility, `lo_unlink` cleanup verification, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-large-objects-lo-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_large_objects_lo_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `largeObjectsLoExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
