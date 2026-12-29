# [PRE-PUBLICATION DRAFT] `#1959` B-18 Inventory & Dual-Verified `{{UPSTREAM_VERSION}}` Replacements

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Full inventory of `#1959`'s **18 remaining (B) placeholder types**, replacing **15/16 dual-verified `{{UPSTREAM_VERSION}}` values** across `#1949` and `#1951` (**30 pairs / 60 EN/JA units**).
> Existing PRs untouched. Zero guessing. `odbc_fdw` kept pending due to staging `0.5.2.3` vs `CartoDB/odbc_fdw` `0.5.1` (and no published release on `ShutenOishi/odbc_fdw`).

## Summary & Numerator

- **Resolved direct-input units**: **0 → 30 pairs** (**EN: 30** / **JA: 30** / **shared: 0** ＝ **60 localized units**)
- **`{{UPSTREAM_VERSION}}` entry count**: **32 → 2** (`odbc_fdw` only remains)
- **(B) remaining distinct types**: **18 → 18** (`1` partially resolved, `17` genuine-value-pending only)

## `#1959` B-18 Classification Matrix

| Placeholder | Before | After | Class | Note |
| --- | ---: | ---: | --- | --- |
| `{{ASSET_SHA256_TABLE}}` | 96 | 96 | `(ii)_GENUINE_VALUE_PENDING` | After formal signing and Release asset upload |
| `{{CATALOG_DETAIL_URL_EN}}` | 64 | 64 | `(ii)_GENUINE_VALUE_PENDING` | After catalog site build & deploy |
| `{{CATALOG_DETAIL_URL_JA}}` | 64 | 64 | `(ii)_GENUINE_VALUE_PENDING` | After catalog site build & deploy |
| `{{CATALOG_PAGE_URL_EN}}` | 16 | 16 | `(ii)_GENUINE_VALUE_PENDING` | After catalog site build & deploy |
| `{{CATALOG_PAGE_URL_JA}}` | 16 | 16 | `(ii)_GENUINE_VALUE_PENDING` | After catalog site build & deploy |
| `{{CLI_VERSION}}` | 16 | 16 | `(ii)_GENUINE_VALUE_PENDING` | Confirm exact published CLI release tag at cutover |
| `{{CONFIRMED_PACKAGE_TAG}}` | 32 | 32 | `(ii)_GENUINE_VALUE_PENDING` | After formal release tag creation (new=windows.1, odbc_fdw=windows.2) |
| `{{CONFIRMED_PACKAGE_VERSION}}` | 80 | 80 | `(ii)_GENUINE_VALUE_PENDING` | After formal build & signing |
| `{{CONFIRMED_PG_MAJORS}}` | 63 | 63 | `(ii)_GENUINE_VALUE_PENDING` | Confirm final PG major matrix for remaining 10 extensions post-build/verification |
| `{{LAST_CONFIRMED_DATE_UTC}}` | 25 | 25 | `(ii)_GENUINE_VALUE_PENDING` | At formal inclusion cutover |
| `{{MIGRATION_NOTES_URL}}` | 16 | 16 | `(ii)_GENUINE_VALUE_PENDING` | After catalog site deploy |
| `{{PG_MAJOR}}` | 16 | 16 | `(ii)_GENUINE_VALUE_PENDING` | Kept as placeholder by design |
| `{{PREVIOUS_PACKAGE_TAG}}` | 32 | 32 | `(ii)_GENUINE_VALUE_PENDING` | Confirm prior live tag at release cut |
| `{{RELEASE_DATE_UTC}}` | 96 | 96 | `(ii)_GENUINE_VALUE_PENDING` | At public Release publication |
| `{{RELEASE_TAG_URL}}` | 96 | 96 | `(ii)_GENUINE_VALUE_PENDING` | After GitHub Release publication |
| `{{SEARCH_INDEX_UPDATED_UTC}}` | 16 | 16 | `(ii)_GENUINE_VALUE_PENDING` | After catalog search index build |
| `{{STAGING_DIR}}` | 16 | 16 | `(ii)_GENUINE_VALUE_PENDING` | Kept as placeholder by design |
| `{{UPSTREAM_VERSION}}` | 32 | 2 | `(i)/(ii)_PARTIAL` | 15/16 extensions (30 entries -> 60 EN/JA units) dual-verified and replaced; odbc_fdw (2 entries) kept pending (staging 0.5.2.3 vs CartoDB latest release 0.5.1, ShutenOishi/odbc_fdw has no published release tag yet) |

> Full 30-pair JSON: `b18-inventory-dual-verified-replacements.json` (validated by `test_b18_inventory_dual_verified_replacements.py`).
