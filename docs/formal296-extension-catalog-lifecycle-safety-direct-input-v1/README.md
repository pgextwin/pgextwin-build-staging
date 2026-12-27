# Frozen `095ebfc6` 296-Slot Windows `CREATE EXTENSION` / `ALTER EXTENSION` / `pg_extension` & `pg_available_extensions` Catalog Lifecycle Safety Direct-Input Pack

- **Numerator increased**: Frozen-`095ebfc6` 296-slot Windows `CREATE EXTENSION` / `ALTER EXTENSION` / `pg_extension` & `pg_available_extensions` catalog lifecycle safety direct-input coverage **`0/296 -> 296/296` (`+296`)** across **63** extensions.
- **Theme switch note**: Requested `CREATE AGGREGATE / pg_aggregate` overlaps with existing open draft PR `#1168` (`Windows aggregate (GROUP BY/FILTER/HAVING, pg_aggregate) & window function safety`); switched to unimplemented **Windows `CREATE EXTENSION` / `ALTER EXTENSION` / `pg_extension` & `pg_available_extensions` catalog lifecycle safety**.
- **Frozen candidate HEAD**: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (unmodified)
- **`effective-recipes.json` SHA-256**: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`
- **JSONL SHA-256**: `7cf38fc640bcdf6a87f7828c07bfd7324f437b0e7563cd11877a4ae4801af9d0`
- **Scope breakdown**:
  - Total slots: `296` (`PG 15`: 59, `PG 16`: 61, `PG 17`: 61, `PG 18`: 62, `PG 19`: 53)
  - Bridge-dependent slots: `12`
  - `HOLD-OWN-01` Policy A gated slots: `4`
  - NOTICE/SPDX closure slots: `83`

## Contents
1. `formal296-extension-catalog-lifecycle-safety.jsonl`: 296 canonical direct-input rows covering unique per-slot `pg_available_extensions` visibility, `CREATE EXTENSION ... SCHEMA ... CASCADE` & `pg_extension` registration, `pg_depend` (`deptype = 'e'`) membership check, conditional `ALTER EXTENSION ... SET SCHEMA` relocation when `extrelocatable = true`, `DROP EXTENSION ... CASCADE` cleanup verification, Windows `psql.exe` command templates, provenance pins, and zeroed receipt templates.
2. `formal296-extension-catalog-lifecycle-safety-summary.json`: Machine-readable counts, provenance hashes, numerator delta, and zero-execution governance counters.
3. `test_formal296_extension_catalog_lifecycle_safety.py`: Offline verification suite (`3/3` checks).

## Governance (Zero Execution)
- `extensionCatalogLifecycleExecutedCount = 0/296`
- `formalPublishedCount = 0/296`
- `formalIntegrationCount = 0/296`
- `formalSignedCount = 0/296`
- `dispatchExecutedCount = 0/296`
- `upstreamSentCount = 0/79`
