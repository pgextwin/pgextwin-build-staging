# Frozen `095ebfc6` 296-Slot Windows Temporary Tables, `temp_buffers`, `temp_file_limit` & `pg_temp` Schema Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows temporary tables, `temp_buffers`, `temp_file_limit` & `pg_temp` schema safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme-selection note**: Switched from WAL-archive (`archive_mode`/`archive_command`) to temporary tables / `temp_buffers` / `pg_temp` safety to avoid any material adjacency/overlap with `#1145` (`pg_basebackup`/`pg_verifybackup`/WAL/PITR) and `#1153` (`CHECKPOINT`/`pg_stat_bgwriter`/`pg_stat_checkpointer`/`pg_stat_io`).
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `86176f5731dec318ee0728a75a1c8f316130af67b2356e32949374dbf08110ab`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-temp-tables-pg-temp-safety.jsonl`: 296 canonical direct-input rows with `temp_buffers`/`temp_file_limit` checks, unique `CREATE TEMP TABLE ... ON COMMIT PRESERVE ROWS` / `pg_temp` schema probes / `pg_stat_database` (`temp_files`, `temp_bytes`) queries / teardown checks, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-temp-tables-pg-temp-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_temp_tables_pg_temp_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `tempTableSafetyExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
