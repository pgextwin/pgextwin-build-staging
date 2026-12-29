# [PRE-PUBLICATION DRAFT] Verifiable (B)-Remaining Replacements Pack

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Resolves the 2 targeted placeholder types from `#1956` (`remainingBInventory`) using dual verification (existing staging PR input + live GitHub repository API check) and the confirmed in-progress count baseline (`2`: `wrappers`, `pgsodium`).
> Existing PRs untouched. No formal inclusion, publication, signing, merging, upstream submission, catalog/build write, or public posting.

## Replacement Numerator

- **Resolved direct-input pairs**: **0 → 9 pairs** (**EN: 9** / **JA: 9** / **shared: 0** ＝ **18 localized units**)
  - `{{UPSTREAM_REPO_URL}}`: **7 / 7 pairs** (`EN: 7` / `JA: 7` = **14 units**) — dual-verified
  - `{{CONFIRMED_IN_PROGRESS_COUNT}}`: **2 / 2 pairs** (`EN: 2` / `JA: 2` = **4 units**) — value `2` (`wrappers`, `pgsodium`)
- **Unreplaced from targeted scope**: **0**
- **Updated remaining (B) placeholder types**: **20 → 18** (`{{UPSTREAM_REPO_URL}}` and `{{CONFIRMED_IN_PROGRESS_COUNT}}` fully eliminated)

## Verified `{{UPSTREAM_REPO_URL}}` (7/7)

| Extension | Verified Canonical URL | Staging Source | Note |
| --- | --- | --- | --- |
| `pg_graphql` | `https://github.com/supabase/pg_graphql` | `#1932` (`supabase/pg_graphql`) | exact match, archived=False |
| `pg_jieba` | `https://github.com/jaiminpan/pg_jieba` | `#1933` (`jaiminpan/pg_jieba`) | exact match, archived=False |
| `pg_parquet` | `https://github.com/CrunchyData/pg_parquet` | `#1932` (`CrunchyData/pg_parquet`) | exact match, archived=False |
| `pg_stat_kcache` | `https://github.com/powa-team/pg_stat_kcache` | `#1931` (`powa-team/pg_stat_kcache`) | exact match, archived=False |
| `pg_tokenizer` | `https://github.com/supervc-stack/pg_tokenizer.rs` | `#1933` (`tensorchord/pg_tokenizer.rs & supervc-stack/pg_tokenizer.rs`) | GitHub canonical redirect tensorchord/pg_tokenizer.rs -> supervc-stack/pg_tokenizer.rs, archived=False |
| `vectorscale` | `https://github.com/timescale/pgvectorscale` | `#1932` (`timescale/pgvectorscale`) | exact match, archived=False |
| `zhparser` | `https://github.com/amutu/zhparser` | `#1933` (`amutu/zhparser`) | exact match, archived=False |

## Confirmed `{{CONFIRMED_IN_PROGRESS_COUNT}}` (2/2)

- `wrappers` (`#1952`/`#1956`): EN `2` / JA `2` (maintained in-progress)
- `pgsodium` (`#1952`/`#1956`): EN `2` / JA `2`

## Remaining (B) Placeholder Types (18)

`{{ASSET_SHA256_TABLE}}`, `{{CATALOG_DETAIL_URL_EN}}`, `{{CATALOG_DETAIL_URL_JA}}`, `{{CATALOG_PAGE_URL_EN}}`, `{{CATALOG_PAGE_URL_JA}}`, `{{CLI_VERSION}}`, `{{CONFIRMED_PACKAGE_TAG}}`, `{{CONFIRMED_PACKAGE_VERSION}}`, `{{CONFIRMED_PG_MAJORS}}`, `{{LAST_CONFIRMED_DATE_UTC}}`, `{{MIGRATION_NOTES_URL}}`, `{{PG_MAJOR}}`, `{{PREVIOUS_PACKAGE_TAG}}`, `{{RELEASE_DATE_UTC}}`, `{{RELEASE_TAG_URL}}`, `{{SEARCH_INDEX_UPDATED_UTC}}`, `{{STAGING_DIR}}`, `{{UPSTREAM_VERSION}}`

> Full structured JSON: `b-remaining-verifiable-replacements.json` (validated by `test_b_remaining_verifiable_replacements.py`).
