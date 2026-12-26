# Frozen `095ebfc6` 296-Slot `pg_upgrade` Major-Version Migration & Cross-PG Compatibility Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot `pg_upgrade` major-version migration & cross-PG compatibility direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `8fb14f91e863cee4cbbf1f7d9e4e3d5af85f4e0e22e89d1a6faca660d68512df`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Upgrade-source slots with a next supported PG major in the 296-slot plan: `233`
  - Terminal highest-PG slots (target-only / single-PG): `63`
  - Bridge-ordered slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`

## Contents
1. `formal296-pg-upgrade-migration.jsonl`: 296 canonical direct-input rows specifying per-slot supported PG majors, next/previous supported target slots & ZIP filenames, `pgextwin.exe install` target pre-install templates, `pg_upgrade.exe --check` command templates, pre-/post-upgrade SQL verification queries, bridge provider target ordering, provenance pins, and zeroed migration receipt templates.
2. `formal296-pg-upgrade-migration-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_pg_upgrade_migration.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `pgUpgradeExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
