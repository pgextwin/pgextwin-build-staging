# Approved 16 Extensions — Catalog FAQ & Troubleshooting Direct Input (EN / JA)

> **[DRAFT — Pre-Publication Direct Input] Catalog FAQ & troubleshooting copy for 16 approved extensions. Not published.**
> **【ドラフト — 公開前直接入力】承認済み16拡張のカタログ FAQ・トラブルシューティング文面です。未公開ドラフトです。**

## Draft Guard & Non-Duplication

- `status: PRE_PUBLICATION_DRAFT`
- `unpublished: true`
- `published: false`
- `formalInclusion: false`
- `formalPublication: false`
- `signed: false`
- `mergeExecuted: false`
- `dispatchExecuted: false`
- `upstreamContactExecuted: false`
- **Non-duplication**: References `#1935` / `#1937` / `#1938` (catalog intros & release notes), `#1942` / `#1943` / `#1944` (16/16 detail pages), and `#1946` (16/16 search & taxonomy metadata) without repeating catalog prose.

## Placeholders (Substitute After Formal Publication Only)

- `{{CONFIRMED_PG_MAJORS}}`
- `{{CONFIRMED_PACKAGE_VERSION}}`
- `{{RELEASE_DATE_UTC}}`
- `{{RELEASE_TAG_URL}}`
- `{{ASSET_SHA256_TABLE}}`
- `{{CATALOG_DETAIL_URL_EN}}`
- `{{CATALOG_DETAIL_URL_JA}}`
- `{{SUPPORT_DISCUSSIONS_URL}}`

## Shared Pre-Install Baseline (EN / JA)

- **EN**: Confirm Windows x64 PostgreSQL major matches {{CONFIRMED_PG_MAJORS}}, verify archive checksum against {{ASSET_SHA256_TABLE}} (package {{CONFIRMED_PACKAGE_VERSION}}, release {{RELEASE_DATE_UTC}} at {{RELEASE_TAG_URL}}), and report unresolved issues at {{SUPPORT_DISCUSSIONS_URL}}.
- **JA**: Windows x64 版 PostgreSQL メジャーが {{CONFIRMED_PG_MAJORS}} と一致することを確認し、{{ASSET_SHA256_TABLE}}（パッケージ {{CONFIRMED_PACKAGE_VERSION}}・公開日 {{RELEASE_DATE_UTC}}・{{RELEASE_TAG_URL}}）でチェックサムを検証してください。未解決の問題は {{SUPPORT_DISCUSSIONS_URL}} へ報告してください。

## Per-Extension FAQ & Troubleshooting Matrix (16/16 Extensions)

| # | Extension | Pre-Install & Activation Key Check | Mandatory Constraint / Dependency | Rollback Path |
| --- | --- | --- | --- | --- |
| 1 | `pg_stat_kcache` | `shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'` + restart → `CREATE EXTENSION pg_stat_kcache CASCADE;` | Windows transfer bytes; PG18+ `io_method=worker`; `NULL` OS counters | `DROP EXTENSION`, remove preload entry, restart, remove files |
| 2 | `pg_uuidv7` | Check `SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip` → `CREATE EXTENSION pg_uuidv7;` | Mandatory MPL-2.0 corresponding source ZIP | Remove dependent defaults → `DROP EXTENSION` → remove files |
| 3 | `pg_similarity` | `CREATE EXTENSION pg_similarity;` + `REINDEX` pre-patch `gin_similarity_ops` | Case-sensitive; UTF-8 byte-level non-ASCII | Drop dependent indexes → `DROP EXTENSION` → remove files |
| 4 | `pg_jieba` | Deploy `share/tsearch_data/` UTF-8 dictionaries → `CREATE EXTENSION pg_jieba;` | UTF-8 DB + bundled `jieba` dictionaries | Drop dependent TS configs/indexes → `DROP EXTENSION` → remove files |
| 5 | `zhparser` | Deploy `dict.utf8.xdb` & `rules.utf8.ini` → `CREATE EXTENSION zhparser;` + `PARSER = zhparser` | Static SCWS 1.2.3; UTF-8 dictionary/rules | Drop custom TS configs → `DROP EXTENSION` → remove files |
| 6 | `vectorscale` | PG15–18 + `pgvector` + NOTICE gate → `CREATE EXTENSION vectorscale CASCADE;` | PG15–18 only; `pgvector`; permanent aggregate NOTICE (`THIRD_PARTY_NOTICES.txt`) | Drop `diskann` indexes → `DROP EXTENSION vectorscale` → remove files |
| 7 | `icu_ext` | Confirm PostgreSQL `bin/` has `icuuc77.dll`/`icuin77.dll` → `CREATE EXTENSION icu_ext;` | Links PostgreSQL-bundled ICU 77.1 (no ICU DLL redistribution) | `DROP EXTENSION icu_ext` → remove files |
| 8 | `hll` | `CREATE EXTENSION hll;` + test `hll_cardinality` | Probabilistic approximation (`log2m`/`regwidth`) | Export/drop `hll` columns → `DROP EXTENSION hll` → remove files |
| 9 | `pg_hashids` | `CREATE EXTENSION pg_hashids;` + round-trip `id_encode`/`id_decode` | Windows `VARHDRSZ` fix; non-cryptographic obfuscation | Drop dependent views/triggers → `DROP EXTENSION pg_hashids` → remove files |
| 10 | `sqlite_fdw` | Grant PG service account NTFS access → `CREATE EXTENSION sqlite_fdw;` | Static SQLite 3.46.0; `patches/pg18-api.patch` | Drop foreign tables/servers → `DROP EXTENSION sqlite_fdw` → remove files |
| 11 | `pg_graphql` | PG15–18 scope → `CREATE EXTENSION pg_graphql;` + `graphql.resolve` | `pgrx 0.19.2` / Rust `1.96.0`; PG15–18 scope (PG19 pending) | Remove `graphql` grants/views → `DROP EXTENSION pg_graphql` → remove files |
| 12 | `pg_jsonschema` | PG15–18 only → `CREATE EXTENSION pg_jsonschema;` + `jsonb_matches_schema` | PG15–18 only (`pgrx =0.16.1` pinned upstream) | Drop `CHECK` constraints → `DROP EXTENSION pg_jsonschema` → remove files |
| 13 | `pg_statsinfo` | PG18 single-slot lead; `shared_preload_libraries = 'pg_statsinfo'` + restart + `share/contrib/` SQL (**not** `CREATE EXTENSION`) | PG18 only; Windows OS-metric limits (`loadavg` NULL, `diskstats` unsupported, `cmd.exe`) | Remove preload entry + restart → drop `statsinfo`/`statsrepo` schemas → remove files |
| 14 | `pg_tokenizer` | PG15–18; `shared_preload_libraries = 'pg_tokenizer'` + restart → `CREATE EXTENSION pg_tokenizer;` | PG15–18 only; excludes `gemma2b`/`wiki_tocken` & embedded `lindera-*` | Drop tokenizers → `DROP EXTENSION` → remove preload entry + restart → remove files |
| 15 | `pg_parquet` | Confirmed PG major + NOTICE gate → `CREATE EXTENSION pg_parquet;` + `COPY` test | PG18 verified; redistribution NOTICE (`THIRD-PARTY-NOTICES.md`) gate | `DROP EXTENSION pg_parquet` → remove files |
| 16 | `odbc_fdw` | 64-bit Windows ODBC driver configured → `CREATE EXTENSION odbc_fdw;` + DSN test | Maintained fork `ShutenOishi/odbc_fdw` (`v0.5.2.3-windows.2`); 64-bit ODBC driver | Stop PG & restore `v0.5.2.3-windows.1` (or drop servers/tables + `DROP EXTENSION`) |

> Full EN/JA per-extension text for all 4 sections (`preInstallChecks`, `createExtensionChecks`, `dependenciesAndConstraints`, `troubleshootingAndRollback` × 16 extensions = 128 localized entries) is maintained in `approved-16-catalog-faq-troubleshooting-en-ja.json`.
