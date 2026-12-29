# Approved 16 Extensions — Catalog Search Keywords, Tags & Category Taxonomy (EN / JA)

> **[DRAFT — Pre-Publication Direct Input] Search keywords, tags, and category display names for 16 approved extensions. Not published.**
> **【ドラフト — 公開前直接入力】承認済み16拡張の検索キーワード・タグ・カテゴリ表示名です。未公開ドラフトです。**

## Draft Guard & Companion References

- `status: PRE_PUBLICATION_DRAFT`
- `unpublished: true`
- `published: false`
- `formalInclusion: false`
- `formalPublication: false`
- `signed: false`
- `mergeExecuted: false`
- `dispatchExecuted: false`
- `upstreamContactExecuted: false`
- **Non-duplication**: References `#1935` / `#1937` / `#1938` (catalog intros & release notes), `#1942` / `#1943` / `#1944` (16/16 detail pages), and `#1940` (Website top & 1-line catalog list) without repeating prose descriptions.

## Placeholders (Substitute After Formal Inclusion Only)

- `{{CONFIRMED_PG_MAJORS}}`
- `{{CONFIRMED_PACKAGE_VERSION}}`
- `{{CATALOG_DETAIL_URL_EN}}`
- `{{CATALOG_DETAIL_URL_JA}}`
- `{{SEARCH_INDEX_UPDATED_UTC}}`

## Category Display Name Taxonomy (9 Categories)

| Category ID | Display Name (EN) | Display Name (JA) |
| --- | --- | --- |
| `monitoring` | Monitoring & Diagnostics | 監視・診断 |
| `data-types` | Data Types & Validation | データ型・検証 |
| `text-search` | Text Search & Tokenization | 全文検索・文字列処理 |
| `vector` | Vector Search | ベクトル検索 |
| `analytics` | Analytics & Aggregation | 分析・集計 |
| `utilities` | Utilities & Encoding | ユーティリティ・変換 |
| `fdw` | Foreign Data Wrappers | 外部データラッパー（FDW） |
| `networking` | API & Networking | API・ネットワーク |
| `data-loading` | Data Loading & Formats | データ連携・ファイル形式 |

## 16 Extensions Search & Classification Matrix (EN / JA)

| # | Extension | Category (EN / JA) | Tags (EN / JA) | Related Candidates | Key Constraint Tag / Note |
| --- | --- | --- | --- | --- | --- |
| 1 | `pg_stat_kcache` | Monitoring & Diagnostics / 監視・診断 | `monitoring`, `cpu-io`, `query-stats`, `shared-preload`, `diagnostics` / 監視・CPU・IO統計・クエリ分析・事前ロード必須・診断 | `pg_stat_statements`, `pg_statsinfo` | `shared_preload_libraries` required; Windows I/O transfer bytes |
| 2 | `pg_uuidv7` | Data Types & Validation / データ型・検証 | `uuid`, `data-types`, `primary-key`, `mpl-2.0-source-zip-required` / UUID・データ型・主キー・MPL-2.0対応ソースZIP必須 | `uuid-ossp`, `pg_hashids` | Mandatory MPL-2.0 corresponding source ZIP (`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`) |
| 3 | `pg_similarity` | Text Search & Tokenization / 全文検索・文字列処理 | `text-search`, `fuzzy-matching`, `similarity`, `gin-index` / 全文検索・あいまい検索・類似度・GIN索引 | `pg_trgm`, `fuzzystrmatch`, `icu_ext` | Case-sensitive; UTF-8 byte-level; REINDEX pre-patch GIN indexes |
| 4 | `pg_jieba` | Text Search & Tokenization / 全文検索・文字列処理 | `text-search`, `chinese`, `segmentation`, `bundled-dictionary` / 全文検索・中国語・分かち書き・辞書同梱 | `zhparser`, `pg_tokenizer` | Requires bundled `share/tsearch_data/` UTF-8 dictionaries |
| 5 | `zhparser` | Text Search & Tokenization / 全文検索・文字列処理 | `text-search`, `chinese`, `scws`, `bundled-dictionary` / 全文検索・中国語・SCWS・辞書同梱 | `pg_jieba`, `pg_tokenizer` | Static SCWS 1.2.3; requires `dict.utf8.xdb` & `rules.utf8.ini` |
| 6 | `vectorscale` | Vector Search / ベクトル検索 | `vector`, `diskann`, `pg15-18-only`, `aggregate-notice-gate`, `pgvector-addon` / ベクトル検索・DiskANN・PG15-18限定・恒久集約NOTICE条件・pgvector連携 | `pgvector`, `pg_tokenizer` | PG15–18 only; requires `pgvector`; permanent aggregate NOTICE (`THIRD_PARTY_NOTICES.txt`) gate |
| 7 | `icu_ext` | Text Search & Tokenization / 全文検索・文字列処理 | `text-search`, `unicode`, `icu`, `i18n` / 全文検索・Unicode・ICU・多言語処理 | `pg_similarity`, `pg_tokenizer` | Links PostgreSQL-bundled ICU 77.1 (no ICU DLL redistribution) |
| 8 | `hll` | Analytics & Aggregation / 分析・集計 | `analytics`, `hyperloglog`, `distinct-count`, `aggregation` / 分析・HyperLogLog・近似集計・ユニーク数 | `pg_parquet`, `pg_stat_kcache` | Probabilistic approximation (`log2m`/`regwidth`) |
| 9 | `pg_hashids` | Utilities & Encoding / ユーティリティ・変換 | `utilities`, `encoding`, `hashids`, `short-id` / ユーティリティ・エンコード・Hashids・短縮ID | `pg_uuidv7`, `pgcrypto` | Windows `VARHDRSZ` fix; reversible obfuscation (not cryptographic) |
| 10 | `sqlite_fdw` | Foreign Data Wrappers / 外部データラッパー（FDW） | `fdw`, `sqlite`, `static-linked`, `data-integration` / FDW・SQLite・静的リンク・データ連携 | `odbc_fdw`, `file_fdw`, `pg_parquet` | Static SQLite 3.46.0; `patches/pg18-api.patch` |
| 11 | `pg_graphql` | API & Networking / API・ネットワーク | `api`, `graphql`, `pgrx`, `pg15-18-scope` / API・GraphQL・pgrx・PG15-18対象 | `pg_jsonschema`, `pg_uuidv7` | PG15–18 scope (PG19 pending); `pgrx 0.19.2` / Rust `1.96.0` |
| 12 | `pg_jsonschema` | Data Types & Validation / データ型・検証 | `json`, `validation`, `pg15-18-only`, `data-types` / JSON・バリデーション・PG15-18限定・データ型 | `pg_graphql`, `pg_uuidv7` | PG15–18 only (`pgrx =0.16.1` pinned upstream) |
| 13 | `pg_statsinfo` | Monitoring & Diagnostics / 監視・診断 | `monitoring`, `pg18-single-slot`, `shared-preload`, `sql-script-setup`, `windows-port` / 監視・PG18単枠先行・事前ロード必須・SQLスクリプト導入・Windows移植 | `pg_stat_kcache`, `pg_stat_statements` | PG18 single-slot lead (PG19 excluded); `share/contrib/` SQL setup; Windows OS-metric limits |
| 14 | `pg_tokenizer` | Text Search & Tokenization / 全文検索・文字列処理 | `text-search`, `tokenization`, `pg15-18-only`, `shared-preload`, `external-lindera` / 全文検索・トークナイザ・PG15-18限定・事前ロード必須・外部Lindera対応 | `pg_jieba`, `zhparser`, `vectorscale` | PG15–18 only; `shared_preload_libraries`; excludes `gemma2b`/`wiki_tocken` & embedded `lindera-*` |
| 15 | `pg_parquet` | Data Loading & Formats / データ連携・ファイル形式 | `data-loading`, `parquet`, `copy-format`, `redistribution-notice-gate` / データ連携・Parquet・COPY形式・再配布NOTICE条件 | `sqlite_fdw`, `odbc_fdw`, `hll` | PG18 verified; redistribution NOTICE (`THIRD-PARTY-NOTICES.md`) gate |
| 16 | `odbc_fdw` | Foreign Data Wrappers / 外部データラッパー（FDW） | `fdw`, `odbc`, `windows-driver-manager`, `fork-update` / FDW・ODBC・Windows ODBC・保守フォーク更新 | `sqlite_fdw`, `postgres_fdw`, `pg_parquet` | Maintained fork `ShutenOishi/odbc_fdw` (`v0.5.2.3-windows.2`); 64-bit Windows ODBC driver required |

> Full EN/JA search keyword arrays (9 keywords per language per extension, 16 extensions = 288 keywords total) and machine-readable taxonomy fields are defined in `approved-16-catalog-search-taxonomy-en-ja.json`.
