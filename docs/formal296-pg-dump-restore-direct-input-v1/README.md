# Frozen `095ebfc6` 296-Slot `pg_dump` / `pg_restore` Backup & Restore Round-Trip Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot `pg_dump`/`pg_restore` backup & restore round-trip direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `b4422e252686528baabaf47c47ff40796ad2452045a7a1a639850a2ed728a276`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots (providers restored first): `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`

## Contents
1. `formal296-pg-dump-restore.jsonl`: 296 canonical direct-input rows containing per-slot custom-format (`--format=custom`) `pg_dump.exe`, `pg_restore.exe --list`, and `pg_restore.exe --clean --if-exists --exit-on-error` command templates, pre-dump and post-restore `pg_extension` SQL checks, bridge-provider restore ordering, provenance pins, and zeroed round-trip receipt templates.
2. `formal296-pg-dump-restore-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_pg_dump_restore.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `backupRestoreExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
