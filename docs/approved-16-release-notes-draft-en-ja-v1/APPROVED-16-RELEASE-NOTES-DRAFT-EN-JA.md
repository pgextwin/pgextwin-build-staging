# [PRE-PUBLICATION DRAFT] Approved 16 Extensions — Release Notes Drafts (EN/JA, 32 Items)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Contains **32 release note drafts** (16 approved extensions × EN/JA) ready for publication-time replacement of placeholders.
> No formal inclusion, release publication, signing, merging, upstream submission, workflow dispatch, catalog/build write, public posting, deletion, renaming, or visibility toggle has occurred.
> References `#1935`, `#1937`, `#1938`, `#1942`, `#1943`, `#1944`, `#1946`, `#1947`, `#1948`, and `#1949` without duplicating prior prose.

## Coverage Matrix (16/16 Extensions, 32 EN/JA Drafts)

| Extension | Type | Initial Public Revision | Target PG / Key Constraint |
| --- | --- | --- | --- |
| `pg_stat_kcache` | New | `windows.1` | `shared_preload_libraries` + restart (`pg_stat_statements`) |
| `pg_uuidv7` | New | `windows.1` | Mandatory MPL-2.0 source ZIP (`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`) |
| `pg_similarity` | New | `windows.1` | `schema` / `search_path` collision check |
| `pg_jieba` | New | `windows.1` | UTF8 + custom dictionary backup |
| `zhparser` | New | `windows.1` | UTF8 + SCWS dictionary backup |
| `vectorscale` | New | `windows.1` | **`windows.2`/`windows.3` excluded**; PG15–18; `THIRD_PARTY_NOTICES.txt` |
| `icu_ext` | New | `windows.1` | ICU-enabled PostgreSQL build |
| `hll` | New | `windows.1` | Standard extension permissions |
| `pg_hashids` | New | `windows.1` | Standard extension permissions |
| `sqlite_fdw` | New | `windows.1` | Matched SQLite DLLs + service account permissions |
| `pg_graphql` | New | `windows.1` | No conflicting `graphql` schema |
| `pg_jsonschema` | New | `windows.1` | Validate CHECK constraints |
| `pg_statsinfo` | New | `windows.1` | **PG18 single-slot lead**; **NO `CREATE EXTENSION`** (`shared_preload_libraries` + `share/contrib/` SQL) |
| `pg_tokenizer` | New | `windows.1` | **PG15–18 only** (PG19 unsupported upstream) |
| `pg_parquet` | New | `windows.1` | Mandatory redistribution NOTICE (`THIRD-PARTY-NOTICES.md`) |
| `odbc_fdw` | **Update** | **`windows.2`** | Fork switch `CartoDB/odbc_fdw` → `ShutenOishi/odbc_fdw` |

## Required Fields per Language (7 per Draft × 32 Drafts)

1. `heading`
2. `overview`
3. `targetPostgreSql`
4. `installMethodRef`
5. `constraintsAndNotices`
6. `knownLimitations`
7. `relatedLinks` (`releaseTag`, `sha256Table`, `catalogDetail`, `upstream`)

## Placeholders (11)

- `{{UPSTREAM_VERSION}}`
- `{{CONFIRMED_PG_MAJORS}}`
- `{{CONFIRMED_PACKAGE_TAG}}`
- `{{PREVIOUS_PACKAGE_TAG}}`
- `{{RELEASE_DATE_UTC}}`
- `{{RELEASE_TAG_URL}}`
- `{{ASSET_SHA256_TABLE}}`
- `{{CATALOG_DETAIL_URL_EN}}`
- `{{CATALOG_DETAIL_URL_JA}}`
- `{{CLI_GUIDE_URL}}`
- `{{UPSTREAM_REPO_URL}}`

> Full structured EN/JA release note drafts are defined in `approved-16-release-notes-draft-en-ja.json` and verified by `test_approved_16_release_notes_draft.py`.
