# [PRE-PUBLICATION DRAFT] Final Public-Apply Package (EN/JA)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Integrates `#1953` apply-manifest (**137 EN/JA pairs / 274 localized units**) with `#1954` (`{{CONFIRMED_PG_MAJORS}}`: **96 units**) and `#1955` (A: **114 units**) with zero duplication and zero modification to existing PRs.
> Remaining placeholders are strictly **(B) genuine-value-pending** items with explicit confirmation conditions.
> No formal inclusion, publication, signing, merging, upstream submission, catalog/build write, or public posting has occurred.

## Applied Direct-Input Numerator

- **Replaced direct-input units**: **0 → 210** (**EN: 93** / **JA: 93** / **shared structured fields: 24**)
  - `#1954` (`{{CONFIRMED_PG_MAJORS}}`, 6 extensions): **96** (`EN: 36` / `JA: 36` / `shared: 24`)
  - `#1955` (A: `{{CLI_GUIDE_URL}}`, `{{SUPPORT_DISCUSSIONS_URL}}`, 9 verified `{{UPSTREAM_REPO_URL}}`): **114** (`EN: 57` / `JA: 57` / `shared: 0`)
- Entries with replacements applied: **72 / 137**
- Entries with (B) placeholders remaining: **137 / 137** (`20` distinct B types)

## Remaining (B) Placeholders & Confirmation Conditions

| Placeholder | Remaining Entries | Confirmation Condition |
| --- | ---: | --- |
| `{{ASSET_SHA256_TABLE}}` | 96 | After formal signing and Release asset upload |
| `{{CATALOG_DETAIL_URL_EN}}` | 64 | After catalog site build & deploy |
| `{{CATALOG_DETAIL_URL_JA}}` | 64 | After catalog site build & deploy |
| `{{CATALOG_PAGE_URL_EN}}` | 16 | After catalog site build & deploy |
| `{{CATALOG_PAGE_URL_JA}}` | 16 | After catalog site build & deploy |
| `{{CLI_VERSION}}` | 16 | Confirm exact published CLI release tag at cutover |
| `{{CONFIRMED_IN_PROGRESS_COUNT}}` | 2 | After formal inclusion count reconciliation |
| `{{CONFIRMED_PACKAGE_TAG}}` | 32 | After formal release tag creation (new=windows.1, odbc_fdw=windows.2) |
| `{{CONFIRMED_PACKAGE_VERSION}}` | 80 | After formal build & signing |
| `{{CONFIRMED_PG_MAJORS}}` | 70 | Confirm final PG major matrix for remaining 10 extensions post-build/verification |
| `{{LAST_CONFIRMED_DATE_UTC}}` | 25 | At formal inclusion cutover |
| `{{MIGRATION_NOTES_URL}}` | 16 | After catalog site deploy |
| `{{PG_MAJOR}}` | 16 | Kept as placeholder by design |
| `{{PREVIOUS_PACKAGE_TAG}}` | 32 | Confirm prior live tag at release cut |
| `{{RELEASE_DATE_UTC}}` | 96 | At public Release publication |
| `{{RELEASE_TAG_URL}}` | 96 | After GitHub Release publication |
| `{{SEARCH_INDEX_UPDATED_UTC}}` | 16 | After catalog search index build |
| `{{STAGING_DIR}}` | 16 | Kept as placeholder by design |
| `{{UPSTREAM_REPO_URL}}` | 7 | Bind remaining 7 official upstream URLs at formal inclusion cut |
| `{{UPSTREAM_VERSION}}` | 32 | At formal inclusion cutover |

- Partial remainder `{{UPSTREAM_REPO_URL}}` (7): `pg_graphql`, `pg_jieba`, `pg_parquet`, `pg_stat_kcache`, `pg_tokenizer`, `vectorscale`, `zhparser`
- Partial remainder `{{CONFIRMED_PG_MAJORS}}` (10): `pg_stat_kcache`, `pg_uuidv7`, `pg_similarity`, `pg_jieba`, `zhparser`, `vectorscale`, `pg_graphql`, `pg_jsonschema`, `pg_parquet`, `odbc_fdw`

> Full 137-entry apply package with `before` -> `after` replacements: `public-apply-final-package-en-ja.json` (validated by `test_public_apply_final_package_en_ja.py`).
