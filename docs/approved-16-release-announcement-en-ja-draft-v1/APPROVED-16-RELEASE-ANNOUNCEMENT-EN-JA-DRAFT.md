# Approved 16 Extensions — Pre-Publication Announcement Drafts (Discussion + X, EN / JA)

> **[DRAFT — Pre-Publication Announcement Input] Do not post to GitHub Discussions or X until formal publication completes.**
> **【ドラフト — 公開前告知文入力】正式公開完了まで GitHub Discussions および X への実投稿は行いません。**

## Draft Guard & Non-Duplication

- `status: PRE_PUBLICATION_DRAFT`
- `unpublished: true`
- `formalInclusion: false`
- `formalPublication: false`
- `signed: false`
- `mergeExecuted: false`
- `dispatchExecuted: false`
- `upstreamContactExecuted: false`
- `discussionPosted: false`
- `xPosted: false`
- **Referenced companion inputs (not duplicated here)**: `#1935` / `#1937` / `#1938` (16/16 catalog intros, limitation notes, release notes), `#1939` (non-included 4-category & in-progress 2-item copy), `#1940` (Website top & catalog list 1-line copy).

## Unconfirmed Placeholders (Substitute After Formal Publication Only)

- `{{RELEASE_DATE_UTC}}`
- `{{TOTAL_INCLUDED_COUNT}}`
- `{{NEWLY_INCLUDED_COUNT}}`
- `{{IN_PROGRESS_COUNT}}`
- `{{NOT_INCLUDED_COUNT}}`
- `{{CONFIRMED_VERSIONS_SUMMARY}}`
- `{{CATALOG_URL_EN}}` / `{{CATALOG_URL_JA}}`
- `{{RELEASE_NOTES_URL}}`
- `{{DOCS_HUB_URL}}`
- `{{DISCUSSIONS_URL}}`
- `{{IN_PROGRESS_URL_EN}}` / `{{IN_PROGRESS_URL_JA}}`
- `{{NOT_INCLUDED_URL_EN}}` / `{{NOT_INCLUDED_URL_JA}}`

## 1. GitHub Discussion Long-Form Draft (EN)

### Title
`[Draft Announcement] pgextwin Windows x64 Catalog Expansion ({{NEWLY_INCLUDED_COUNT}} Planned Additions & Updates — {{RELEASE_DATE_UTC}})`

### Opening Summary
This pre-publication draft outlines the upcoming pgextwin Windows x64 catalog update planned for {{RELEASE_DATE_UTC}}, covering {{NEWLY_INCLUDED_COUNT}} additions and updates (bringing total included extensions to {{TOTAL_INCLUDED_COUNT}} once finalized; confirmed versions: {{CONFIRMED_VERSIONS_SUMMARY}}).

### Planned Additions & Updates (16 Extensions)
- **Monitoring & Diagnostics**
  - `pg_statsinfo` (PostgreSQL 18 single-slot lead monitoring toolset)
  - `pg_stat_kcache` (OS-level CPU and I/O transfer-byte metrics for `pg_stat_statements`)
- **Text Search & Tokenization**
  - `pg_jieba` (Chinese full-text segmentation)
  - `pg_tokenizer` (configurable SQL tokenization pipelines, PostgreSQL 15–18)
  - `zhparser` (SCWS-based Chinese full-text parser)
  - `icu_ext` (additional ICU Unicode & collation SQL functions)
  - `pg_similarity` (text similarity metrics and fuzzy matching)
- **Vector, Data Types, Analytics & Utilities**
  - `vectorscale` (DiskANN vector indexing complementing `pgvector`)
  - `pg_jsonschema` (JSON Schema validation for `json`/`jsonb`, PostgreSQL 15–18)
  - `pg_uuidv7` (time-ordered UUIDv7 generation under MPL-2.0)
  - `hll` (HyperLogLog approximate distinct-count estimation)
  - `pg_hashids` (Hashids integer ID encoding/decoding)
- **Data Loading, Networking & Foreign Data Wrappers**
  - `pg_parquet` (direct Apache Parquet read/write from SQL)
  - `pg_graphql` (in-database GraphQL schema reflection and queries)
  - `sqlite_fdw` (SQLite Foreign Data Wrapper with statically linked SQLite)
  - `odbc_fdw` (maintained fork update to `ShutenOishi/odbc_fdw`)

### Getting Started
Once finalized, packages and installation guides will be accessible from the catalog ({{CATALOG_URL_EN}}), release notes ({{RELEASE_NOTES_URL}}), and Documentation Hub ({{DOCS_HUB_URL}}).

### Known Limitations & Pre-Publication Conditions
- `pg_statsinfo`: PostgreSQL 18 single-slot lead only (PostgreSQL 19 excluded); requires `shared_preload_libraries = 'pg_statsinfo'` and carries documented Windows OS-metric differences.
- `pg_tokenizer`: PostgreSQL 15–18 only (PostgreSQL 19 unsupported upstream under pinned `pgrx =0.16.1`); requires `shared_preload_libraries = 'pg_tokenizer'`.
- `pg_parquet`: Subject to mandatory completion of redistribution NOTICE closure (`THIRD-PARTY-NOTICES.md`) prior to public release.
- `vectorscale`: Subject to mandatory completion of permanent aggregate NOTICE (`THIRD_PARTY_NOTICES.txt`) prior to public release.
- `pg_uuidv7`: Under MPL-2.0, requires distribution of the corresponding source ZIP (`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`) alongside the binary package.

### Feedback
Questions, Windows compatibility reports, and packaging feedback are welcome in GitHub Discussions ({{DISCUSSIONS_URL}}).

### Closing & Navigation
Ongoing packaging work continues on the {{IN_PROGRESS_COUNT}} in-progress extensions (`wrappers` and `pgsodium`): {{IN_PROGRESS_URL_EN}}. For the full list of {{NOT_INCLUDED_COUNT}} reviewed non-included items and their reasons, see {{NOT_INCLUDED_URL_EN}}.

## 2. GitHub Discussion Long-Form Draft (JA)

### タイトル
`【公開前告知ドラフト】pgextwin Windows x64 カタログ拡充（{{NEWLY_INCLUDED_COUNT}}件の収録・更新予定 — {{RELEASE_DATE_UTC}}）`

### 冒頭要約
本ドラフトは、{{RELEASE_DATE_UTC}} に予定している pgextwin Windows x64 カタログ更新（新規収録・更新 {{NEWLY_INCLUDED_COUNT}}件、確定後の収録総数 {{TOTAL_INCLUDED_COUNT}}件、確定版情報: {{CONFIRMED_VERSIONS_SUMMARY}}）の公開前告知案です。

### 収録・更新予定（16拡張）
- **監視・診断**
  - `pg_statsinfo`（PostgreSQL 18 単枠先行の監視ツールセット）
  - `pg_stat_kcache`（`pg_stat_statements` へ OS レベル CPU・I/O 統計を補完）
- **全文検索・トークナイズ**
  - `pg_jieba`（中国語全文検索セグメンテーション）
  - `pg_tokenizer`（構成可能な SQL トークナイザ、PostgreSQL 15–18 限定）
  - `zhparser`（SCWS ベースの中国語全文検索パーサ）
  - `icu_ext`（ICU Unicode 正規化・照合順序などの追加 SQL 関数）
  - `pg_similarity`（文字列類似度関数・あいまい検索）
- **ベクトル・データ型・分析・ユーティリティ**
  - `vectorscale`（`pgvector` を補完する DiskANN ベクトル検索インデックス）
  - `pg_jsonschema`（`json`/`jsonb` の JSON Schema 検証、PostgreSQL 15–18 限定）
  - `pg_uuidv7`（MPL-2.0 の時系列順 UUIDv7 生成関数）
  - `hll`（HyperLogLog による近似ユニーク件数推定）
  - `pg_hashids`（整数 ID の Hashids エンコード／デコード）
- **データ連携・ネットワーク・外部データラッパー**
  - `pg_parquet`（SQL からの Apache Parquet 直接読み書き）
  - `pg_graphql`（PostgreSQL 内での GraphQL スキーマ反映・クエリ実行）
  - `sqlite_fdw`（SQLite 静的リンク構成の SQLite FDW）
  - `odbc_fdw`（保守フォーク `ShutenOishi/odbc_fdw` への更新）

### 利用開始への導線
公開確定後は、カタログページ（{{CATALOG_URL_JA}}）、リリースノート（{{RELEASE_NOTES_URL}}）、ドキュメントハブ（{{DOCS_HUB_URL}}）から導入手順およびパッケージ情報を確認できます。

### 既知の制約・公開前条件
- `pg_statsinfo`: PostgreSQL 18 単枠先行（PG19 対象外）。`shared_preload_libraries = 'pg_statsinfo'` の設定が必要で、一部 OS 統計項目に Windows 固有の制約があります。
- `pg_tokenizer`: PostgreSQL 15–18 限定（上流 `pgrx =0.16.1` 固定のため PG19 非対応）。`shared_preload_libraries = 'pg_tokenizer'` が必要です。
- `pg_parquet`: 公開前に再配布 NOTICE（`THIRD-PARTY-NOTICES.md`）の完成が必須条件です。
- `vectorscale`: 公開前に恒久集約 NOTICE（`THIRD_PARTY_NOTICES.txt`）の完成が必須条件です。
- `pg_uuidv7`: MPL-2.0 要件により、対応ソース ZIP（`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`）の同梱が必須です。

### フィードバック依頼
動作報告・ご質問・フィードバックは GitHub Discussions（{{DISCUSSIONS_URL}}）までお寄せください。

### 締め文・関連一覧への導線
現在対応中の {{IN_PROGRESS_COUNT}}件（`wrappers`・`pgsodium`）の状況は {{IN_PROGRESS_URL_JA}} で、審査済み非収録項目 {{NOT_INCLUDED_COUNT}}件の理由一覧は {{NOT_INCLUDED_URL_JA}} で確認できます。

## 3. X Short-Form Drafts (Draft Only — Do Not Post)

### EN Option 1 (Overview)
`[Draft] pgextwin Windows x64 catalog update planned for {{RELEASE_DATE_UTC}}: {{NEWLY_INCLUDED_COUNT}} additions & updates (including pg_statsinfo PG18 lead, pg_tokenizer PG15-18, vectorscale, pg_parquet, pg_uuidv7, odbc_fdw fork update). Total: {{TOTAL_INCLUDED_COUNT}}. Details: {{CATALOG_URL_EN}} | In progress (wrappers, pgsodium): {{IN_PROGRESS_URL_EN}}`

### EN Option 2 (Highlights & Key Constraints)
`[Draft] Upcoming pgextwin Windows x64 release ({{RELEASE_DATE_UTC}}): {{NEWLY_INCLUDED_COUNT}} extensions prepared (monitoring, CJK search, vector/Parquet, FDWs). Key notes: pg_statsinfo PG18 lead, pg_tokenizer PG15-18, pg_uuidv7 MPL-2.0 source ZIP, vectorscale/pg_parquet NOTICE gates. Catalog: {{CATALOG_URL_EN}} | Non-included ({{NOT_INCLUDED_COUNT}}): {{NOT_INCLUDED_URL_EN}}`

### JA 案1（全体概要）
`【公開前ドラフト】pgextwin Windows x64 カタログ更新予定（{{RELEASE_DATE_UTC}}）: {{NEWLY_INCLUDED_COUNT}}件を収録・更新予定（pg_statsinfo PG18先行、pg_tokenizer PG15-18、vectorscale、pg_parquet、pg_uuidv7、odbc_fdw更新 ほか／総数{{TOTAL_INCLUDED_COUNT}}件）。詳細: {{CATALOG_URL_JA}} / 対応中(wrappers・pgsodium): {{IN_PROGRESS_URL_JA}}`

### JA 案2（ハイライト・制約注記）
`【公開前ドラフト】pgextwin Windows x64 拡張カタログ拡充予定（{{RELEASE_DATE_UTC}}・{{NEWLY_INCLUDED_COUNT}}件）。注記: pg_statsinfoはPG18先行、pg_tokenizerはPG15-18限定、pg_uuidv7はMPL-2.0対応ソースZIP必須、vectorscale/pg_parquetは公開前NOTICE条件あり。カタログ: {{CATALOG_URL_JA}} / 非収録({{NOT_INCLUDED_COUNT}}件): {{NOT_INCLUDED_URL_JA}}`
