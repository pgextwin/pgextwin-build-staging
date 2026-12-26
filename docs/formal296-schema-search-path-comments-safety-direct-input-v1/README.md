# Frozen `095ebfc6` 296-Slot Windows Schema / `search_path` & Object Comments Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows schema/namespace, `search_path` & object comments safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: Requested sequence and identity-column safety already exists in open draft PR `#1170` (`rehearsal/formal296-sequences-identity-safety-direct-input-v1`); switched to unimplemented **Windows schema/namespace, `search_path` resolution & object comments (`COMMENT ON` / `pg_description`) safety**.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `05cf762707f9160aa63b40d6edb695d882cf20ab15938ba0afe273d040b21698`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-schema-search-path-comments-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `CREATE SCHEMA`, `COMMENT ON SCHEMA`/`TABLE`/`COLUMN` + `obj_description`/`col_description`, `SET LOCAL search_path` + `current_schema()`/`current_schemas(false)` + post-commit revert, `ALTER SCHEMA ... RENAME TO`, `DROP SCHEMA ... CASCADE` + `pg_namespace` check, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-schema-search-path-comments-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_schema_search_path_comments_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `schemaSearchPathCommentsExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
