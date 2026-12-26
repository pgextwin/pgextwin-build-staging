# Frozen `095ebfc6` 296-Slot Windows `pg_basebackup`, `pg_verifybackup` & WAL/PITR Physical Backup Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `pg_basebackup`, `pg_verifybackup` & WAL/PITR physical backup direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `1d66e6678f263f662fedd2e8f96db6419e6543ec427c5418c05f6b8065d87bf7`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`

## Contents
1. `formal296-basebackup-wal-pitr.jsonl`: 296 canonical direct-input rows containing `wal_level`/`archive_mode`/`max_wal_senders` check SQL, `pg_basebackup.exe --format=plain --wal-method=stream` templates, `pg_verifybackup.exe --exit-on-error` templates, post-restore `pg_extension` verification SQL, provenance pins, and zeroed receipt templates.
2. `formal296-basebackup-wal-pitr-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_basebackup_wal_pitr.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `basebackupExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
