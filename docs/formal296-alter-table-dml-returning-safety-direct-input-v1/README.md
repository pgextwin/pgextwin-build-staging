# Frozen `095ebfc6` 296-Slot Windows `ALTER TABLE` Schema Evolution & DML `RETURNING` Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `ALTER TABLE` schema evolution & DML `RETURNING` safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: All 4 listed candidates already exist in open draft PRs (`#1159` LISTEN/NOTIFY, `#1156` 2PC/prepared transactions, `#1149` tablespace/disk layout, `#1145` pg_basebackup/WAL/PITR); switched to unimplemented **Windows `ALTER TABLE` schema evolution & DML `RETURNING` safety**.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `030632d2609a77709a3ddeab45876a8b28cd056d45803f4d06898a3b8a1f8134`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-alter-table-dml-returning-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `ALTER TABLE ... ADD COLUMN ... DEFAULT`, `ALTER COLUMN ... TYPE ... USING`, `RENAME COLUMN`, `DROP COLUMN` (`pg_attribute.attisdropped` catalog check), and CTE-wrapped `INSERT`/`UPDATE`/`DELETE ... RETURNING`, teardown SQL, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-alter-table-dml-returning-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_alter_table_dml_returning_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `alterTableDmlReturningExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
