# [PRE-PUBLICATION DRAFT] Approved 16 Extensions — Version Notation & Migration Guide (EN/JA)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Direct EN/JA input for version notation and migration/upgrade guidance across all 16 approved extensions.
> No formal inclusion, release publication, signing, merging, upstream submission, or public posting has occurred.
> References `#1935`, `#1937`, `#1938`, `#1942`, `#1943`, `#1944`, `#1946`, `#1947`, and `#1948` without duplicating existing prose.

## Versioning Policy Summary (EN / JA)

- **EN**: Newly included extensions (15/16) use `windows.1` as the initial public revision (`v{{UPSTREAM_VERSION}}-windows.1`). `vectorscale` `windows.2` and `windows.3` are **NOT** initial public releases. `odbc_fdw` is an update to an already-included extension at `windows.2` (`{{PREVIOUS_PACKAGE_TAG}}` -> `{{CONFIRMED_PACKAGE_TAG}}`), switching source fork from `CartoDB/odbc_fdw` to `ShutenOishi/odbc_fdw`.
- **JA**: 新規収録15拡張（15/16）は `windows.1` を初回公開版（`v{{UPSTREAM_VERSION}}-windows.1`）とします。`vectorscale` の `windows.2` / `windows.3` は初回公開版に**しません**。`odbc_fdw` は既収録拡張の更新として `windows.2`（`{{PREVIOUS_PACKAGE_TAG}}` → `{{CONFIRMED_PACKAGE_TAG}}`・参照フォークを `CartoDB/odbc_fdw` から `ShutenOishi/odbc_fdw` へ切替）とします。

## 16-Extension Version & Migration Matrix

| Extension | Type | Initial Public Revision | Special Constraint |
| --- | --- | --- | --- |
| `pg_stat_kcache` | New | `windows.1` | Standard new adoption |
| `pg_uuidv7` | New | `windows.1` | Mandatory MPL-2.0 corresponding source ZIP (`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`) |
| `pg_similarity` | New | `windows.1` | Standard new adoption |
| `pg_jieba` | New | `windows.1` | Back up custom dictionaries on migration |
| `zhparser` | New | `windows.1` | Back up custom SCWS dictionaries on migration |
| `vectorscale` | New | `windows.1` | **`windows.2`/`windows.3` excluded as initial release**; permanent aggregate NOTICE (`THIRD_PARTY_NOTICES.txt`); PG15–18 |
| `icu_ext` | New | `windows.1` | Verify ICU major linkage |
| `hll` | New | `windows.1` | Standard new adoption |
| `pg_hashids` | New | `windows.1` | Standard new adoption |
| `sqlite_fdw` | New | `windows.1` | Keep DLLs aligned under one revision tag |
| `pg_graphql` | New | `windows.1` | Check for conflicting `graphql` schema |
| `pg_jsonschema` | New | `windows.1` | Standard new adoption |
| `pg_statsinfo` | New | `windows.1` | **PG18 single-slot lead** (PG19 excluded) |
| `pg_tokenizer` | New | `windows.1` | **PG15–18 only** (PG19 unsupported upstream) |
| `pg_parquet` | New | `windows.1` | Mandatory redistribution NOTICE (`THIRD-PARTY-NOTICES.md`) |
| `odbc_fdw` | **Update** | **`windows.2`** | Existing extension update; fork switch `CartoDB/odbc_fdw` → `ShutenOishi/odbc_fdw` |

## Placeholders (8)

- `{{UPSTREAM_VERSION}}`
- `{{CONFIRMED_PG_MAJORS}}`
- `{{CONFIRMED_PACKAGE_TAG}}`
- `{{PREVIOUS_PACKAGE_TAG}}`
- `{{RELEASE_DATE_UTC}}`
- `{{RELEASE_TAG_URL}}`
- `{{ASSET_SHA256_TABLE}}`
- `{{MIGRATION_NOTES_URL}}`

> Full EN/JA per-extension payloads live in `approved-16-version-notation-migration-guide-en-ja.json` and are validated by `test_approved_16_version_notation_migration_guide.py`.
