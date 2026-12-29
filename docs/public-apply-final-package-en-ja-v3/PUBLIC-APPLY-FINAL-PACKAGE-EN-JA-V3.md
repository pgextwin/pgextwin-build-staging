# [PRE-PUBLICATION DRAFT] Final Public-Apply Package v3 (EN/JA)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Integrates `#1959` final apply package v2 (**244 units**) and `#1960` dual-verified `{{UPSTREAM_VERSION}}` replacements (**60 units**).
> Existing PRs untouched. Zero guessing. No formal inclusion, publication, signing, merging, upstream submission, catalog/build write, or public posting.

## Applied Direct-Input Numerator (v2 → v3)

- **Total replaced direct-input units**: **244 → 304** (**EN: 138** / **JA: 138** / **shared: 28**)
  - `#1954` (`{{CONFIRMED_PG_MAJORS}}`, 6 ext): **96** (`EN: 36` / `JA: 36` / `shared: 24`)
  - `#1955` (A confirmed URLs): **114** (`EN: 57` / `JA: 57` / `shared: 0`)
  - `#1957` (`{{UPSTREAM_REPO_URL}}` 7 + `{{CONFIRMED_IN_PROGRESS_COUNT}}` 2): **18** (`EN: 9` / `JA: 9` / `shared: 0`)
  - `#1958` (`pg_uuidv7` `{{CONFIRMED_PG_MAJORS}}` = PG15–19): **16** (`EN: 6` / `JA: 6` / `shared: 4`)
  - `#1960` (`{{UPSTREAM_VERSION}}`, 15/16 ext): **60** (`EN: 30` / `JA: 30` / `shared: 0`)
- **`{{UPSTREAM_VERSION}}` remaining entries**: **32 → 2** (`odbc_fdw` only)
- **Remaining (B) placeholder types**: **18**

## Remaining (B) Placeholder Types (18)

| Placeholder | Remaining Entries | Confirmation Condition |
| --- | ---: | --- |
| `{{ASSET_SHA256_TABLE}}` | 96 | After formal signing and Release asset upload |
| `{{CATALOG_DETAIL_URL_EN}}` | 64 | After catalog site build & deploy |
| `{{CATALOG_DETAIL_URL_JA}}` | 64 | After catalog site build & deploy |
| `{{CATALOG_PAGE_URL_EN}}` | 16 | After catalog site build & deploy |
| `{{CATALOG_PAGE_URL_JA}}` | 16 | After catalog site build & deploy |
| `{{CLI_VERSION}}` | 16 | Confirm exact published CLI release tag at cutover |
| `{{CONFIRMED_PACKAGE_TAG}}` | 32 | After formal release tag creation (new=windows.1, odbc_fdw=windows.2) |
| `{{CONFIRMED_PACKAGE_VERSION}}` | 80 | After formal build & signing |
| `{{CONFIRMED_PG_MAJORS}}` | 63 | Confirm final PG major matrix for remaining 10 extensions post-build/verification |
| `{{LAST_CONFIRMED_DATE_UTC}}` | 25 | At formal inclusion cutover |
| `{{MIGRATION_NOTES_URL}}` | 16 | After catalog site deploy |
| `{{PG_MAJOR}}` | 16 | Kept as placeholder by design |
| `{{PREVIOUS_PACKAGE_TAG}}` | 32 | Confirm prior live tag at release cut |
| `{{RELEASE_DATE_UTC}}` | 96 | At public Release publication |
| `{{RELEASE_TAG_URL}}` | 96 | After GitHub Release publication |
| `{{SEARCH_INDEX_UPDATED_UTC}}` | 16 | After catalog search index build |
| `{{STAGING_DIR}}` | 16 | Kept as placeholder by design |
| `{{UPSTREAM_VERSION}}` | 2 | At formal inclusion cutover |

> Full 137-entry v3 apply package: `public-apply-final-package-en-ja-v3.json` (validated by `test_public_apply_final_package_en_ja_v3.py`).
