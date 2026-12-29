# [PRE-PUBLICATION DRAFT] Approved 16 Extensions — CLI Usage & `CREATE EXTENSION` Pre/Post Checks (EN/JA)

> **PRE-PUBLICATION STAGING DRAFT (`unpublished: true`, `published: false`)**
> Direct EN/JA input for `pgextwin` CLI usage steps and `CREATE EXTENSION` pre/post verification checks across all 16 approved extensions.
> No formal inclusion, publication, signing, merging, upstream submission, or public posting has occurred.
> References `#1935`, `#1937`, `#1938`, `#1942`, `#1943`, `#1944`, `#1946`, and `#1947` without duplicating catalog intro, detail page, search metadata, or FAQ/troubleshooting prose.

## Shared `pgextwin` CLI Flow (EN / JA)

- **EN**: `pgextwin list --origin central --pg {{PG_MAJOR}} --arch x64` -> `pgextwin download <extension> --origin central --pg {{PG_MAJOR}} --arch x64 --output {{STAGING_DIR}}` -> `pgextwin verify {{STAGING_DIR}}` (offline: `--proof-dir`, verify against `{{ASSET_SHA256_TABLE}}`) -> `pgextwin install` (dry-run) -> stop PostgreSQL service -> `pgextwin install --apply` (journaled with `OWNERS` ledger & rollback support). CLI version: `{{CLI_VERSION}}`, guide: `{{CLI_GUIDE_URL}}`.
- **JA**: `pgextwin list --origin central --pg {{PG_MAJOR}} --arch x64` -> `pgextwin download <extension> --origin central --pg {{PG_MAJOR}} --arch x64 --output {{STAGING_DIR}}` -> `pgextwin verify {{STAGING_DIR}}`（オフラインは `--proof-dir`、`{{ASSET_SHA256_TABLE}}` 照合）-> `pgextwin install`（既定 dry-run）-> PostgreSQL サービス停止 -> `pgextwin install --apply`（ジャーナル・`OWNERS` 台帳・ロールバック対応）。CLI 版: `{{CLI_VERSION}}`、ガイド: `{{CLI_GUIDE_URL}}`。

## 16-Extension CLI & `CREATE EXTENSION` Check Matrix

| Extension | `CREATE EXTENSION` | `shared_preload_libraries` | Mandatory Constraints Reflected |
| --- | --- | --- | --- |
| `pg_stat_kcache` | Yes | Yes (`pg_stat_statements,pg_stat_kcache`) | Requires `pg_stat_statements` + restart |
| `pg_uuidv7` | Yes | No | Mandatory MPL-2.0 corresponding source ZIP (`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`) |
| `pg_similarity` | Yes | No | Target schema / `search_path` check |
| `pg_jieba` | Yes | No | UTF-8 encoding + dictionary files in dry-run |
| `zhparser` | Yes | No | UTF-8 encoding + dictionary/runtime files in dry-run |
| `vectorscale` | Yes (`CASCADE` with `vector`) | No | PG15–18 only, `pgvector` prerequisite, permanent aggregate NOTICE (`THIRD_PARTY_NOTICES.txt`) |
| `icu_ext` | Yes | No | ICU-enabled PostgreSQL build |
| `hll` | Yes | No | Standard extension check |
| `pg_hashids` | Yes | No | Standard extension check |
| `sqlite_fdw` | Yes | No | Dependent DLLs + service account file permissions |
| `pg_graphql` | Yes | No | No conflicting `graphql` schema |
| `pg_jsonschema` | Yes | No | Standard extension check |
| `pg_statsinfo` | **No** (`share/contrib/` SQL scripts) | Yes (`pg_statsinfo`) | **PG18 single-slot lead** (PG19 excluded), `CREATE EXTENSION` unused, Windows metric limits |
| `pg_tokenizer` | Yes | Yes (`pg_tokenizer`) | **PG15–18 only** (PG19 unsupported upstream), `gemma2b`/`wiki_tocken`/embedded `lindera-*` excluded |
| `pg_parquet` | Yes | No | Mandatory redistribution NOTICE (`THIRD-PARTY-NOTICES.md`), PG18 verified / other majors pending |
| `odbc_fdw` | Yes | No | Maintained fork (`ShutenOishi/odbc_fdw`), 64-bit Windows ODBC driver required |

## Placeholders (9)

- `{{CLI_VERSION}}`
- `{{PG_MAJOR}}`
- `{{STAGING_DIR}}`
- `{{CONFIRMED_PG_MAJORS}}`
- `{{CONFIRMED_PACKAGE_VERSION}}`
- `{{RELEASE_DATE_UTC}}`
- `{{RELEASE_TAG_URL}}`
- `{{ASSET_SHA256_TABLE}}`
- `{{CLI_GUIDE_URL}}`

> Full EN/JA per-extension payloads are defined in `approved-16-cli-usage-create-extension-checks-en-ja.json` and validated by `test_approved_16_cli_usage_create_extension_checks.py`.
