# [PRE-PUBLICATION DRAFT] `#1953` Placeholder Triage (A/B) & Confirmed Direct-Input Pack

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Complete A/B triage of all **22 entry-level placeholders** from `#1953` (`public-apply-en-ja-manifest.json`), with verified **(A)** EN/JA direct-input replacements **excluding `#1954`'s 96 `{{CONFIRMED_PG_MAJORS}}` units**.
> No guessing, no duplication of existing PR prose, no formal inclusion, publication, signing, merging, upstream submission, catalog/build write, or public posting.

## Newly Confirmed (A) Replacement Numerator

- **New (A) replacement units (excluding `#1954`'s 96 units)**: **0 → 114 localized units** (**57 pairs**: `EN: 57` / `JA: 57` / `shared: 0`)
  - `{{CLI_GUIDE_URL}}`: 32 pairs (`#1948` 16 + `#1951` 16 → EN 32 / JA 32 = **64 units**)
  - `{{SUPPORT_DISCUSSIONS_URL}}`: 16 pairs (`#1947` 16 → EN 16 / JA 16 = **32 units**)
  - `{{UPSTREAM_REPO_URL}}`: 9 verified pairs (`#1951` → EN 9 / JA 9 = **18 units**; remaining 7 kept as B)

## 22 Entry-Level Placeholder Triage Matrix

| Placeholder | `#1953` Entries | Class | Reason / Status | Confirmation Condition |
| --- | ---: | --- | --- | --- |
| `{{ASSET_SHA256_TABLE}}` | 96 | `B` | Requires final signed release artifact SHA-256 table | After formal signing and Release asset upload |
| `{{CATALOG_DETAIL_URL_EN}}` | 64 | `B` | Requires live published EN detail page URL | After catalog site build & deploy |
| `{{CATALOG_DETAIL_URL_JA}}` | 64 | `B` | Requires live published JA detail page URL | After catalog site build & deploy |
| `{{CATALOG_PAGE_URL_EN}}` | 16 | `B` | Requires live published EN catalog page URL | After catalog site build & deploy |
| `{{CATALOG_PAGE_URL_JA}}` | 16 | `B` | Requires live published JA catalog page URL | After catalog site build & deploy |
| `{{CLI_GUIDE_URL}}` | 32 | `A` | Confirmed live EN/JA URLs in pgextwin/catalog | Already resolved in this pack |
| `{{CLI_VERSION}}` | 16 | `B` | Latest public pgextwin/cli release endpoint returned 404; avoid guessing target release tag | Confirm exact published CLI release tag at cutover |
| `{{CONFIRMED_IN_PROGRESS_COUNT}}` | 2 | `B` | Provisional count is 2 (wrappers, pgsodium), pending formal inclusion completion | After formal inclusion count reconciliation |
| `{{CONFIRMED_PACKAGE_TAG}}` | 32 | `B` | Requires confirmed upstream version + signed release tag | After formal release tag creation (new=windows.1, odbc_fdw=windows.2) |
| `{{CONFIRMED_PACKAGE_VERSION}}` | 80 | `B` | Requires post-build/signing confirmed package version string | After formal build & signing |
| `{{CONFIRMED_PG_MAJORS}}` | 112 | `B_PARTIAL_AFTER_1954` | 6 extensions (96 units) already resolved in #1954 (not duplicated here); 10 extensions await final PG major matrix confirmation | Confirm final PG major matrix for remaining 10 extensions post-build/verification |
| `{{LAST_CONFIRMED_DATE_UTC}}` | 25 | `B` | Requires actual formal inclusion confirmation date (UTC) | At formal inclusion cutover |
| `{{MIGRATION_NOTES_URL}}` | 16 | `B` | Requires published migration notes URL/anchor | After catalog site deploy |
| `{{PG_MAJOR}}` | 16 | `B` | User-supplied runtime PostgreSQL major placeholder in CLI examples | Kept as placeholder by design |
| `{{PREVIOUS_PACKAGE_TAG}}` | 32 | `B` | Requires verified prior included release tag for update diff | Confirm prior live tag at release cut |
| `{{RELEASE_DATE_UTC}}` | 96 | `B` | Requires actual public release timestamp (UTC) | At public Release publication |
| `{{RELEASE_TAG_URL}}` | 96 | `B` | Requires live GitHub Release tag URL | After GitHub Release publication |
| `{{SEARCH_INDEX_UPDATED_UTC}}` | 16 | `B` | Requires final search index rebuild timestamp (UTC) | After catalog search index build |
| `{{STAGING_DIR}}` | 16 | `B` | User-supplied local staging directory path in CLI examples | Kept as placeholder by design |
| `{{SUPPORT_DISCUSSIONS_URL}}` | 16 | `A` | Confirmed live URL in pgextwin/catalog README | Already resolved in this pack |
| `{{UPSTREAM_REPO_URL}}` | 16 | `A/B_PARTIAL` | 9 of 16 verified verbatim; 7 awaiting primary catalog metadata URL binding | Bind remaining 7 official upstream URLs at formal inclusion cut |
| `{{UPSTREAM_VERSION}}` | 32 | `B` | Requires final confirmed upstream version per extension | At formal inclusion cutover |

Pending `{{UPSTREAM_REPO_URL}}` (7): `pg_stat_kcache`, `pg_jieba`, `zhparser`, `vectorscale`, `pg_graphql`, `pg_tokenizer`, `pg_parquet`

> Full structured replacement entries are defined in `placeholder-triage-ab-confirmed-pack.json` and validated by `test_placeholder_triage_ab_confirmed_pack.py`.
