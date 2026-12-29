# Remaining 4 Approved Extensions — Catalog Intro, Limitation Notes, and Short Release Notes (EN / JA)

> **[DRAFT — Pre-Publication Direct Input] Not formally included or published.**
> **【ドラフト — 公開前直接入力】正式収録・正式公開は未実施です。**

## Draft Guard & Scope

- `status: PRE_PUBLICATION_DRAFT`
- `unpublished: true`
- `formalInclusion: false`
- `formalPublication: false`
- `signed: false`
- `mergeExecuted: false`
- `dispatchExecuted: false`
- `upstreamContactExecuted: false`
- **Target extensions (4 only)**: `pg_statsinfo`, `pg_tokenizer`, `pg_parquet`, `odbc_fdw`
- **Combined 16/16 approved coverage**: `#1935` (6 extensions) + `#1937` (6 extensions) + this PR (4 extensions) = **16/16 extensions**
- **Non-duplication**: Existing companion draft PRs are referenced directly rather than duplicated:
  - `pg_statsinfo` NOTICE/`packageInfo`: `#1934`
  - `pg_tokenizer` NOTICE/`packageInfo`: `#1933`
  - `pg_parquet` NOTICE/`packageInfo`: `#1932`
  - `odbc_fdw` detailed release note (`v0.5.2.3-windows.2`): `#1927`
  - Catalog/site copy check: `#1925`, count reconciliation: `#1922`

## Explicit Unconfirmed Placeholders

All unconfirmed release values remain explicit placeholders and must be replaced only at formal release time:

- `{{RELEASE_DATE_UTC}}`
- `{{RELEASE_TAG_URL}}`
- `{{CATALOG_PAGE_URL_EN}}`
- `{{CATALOG_PAGE_URL_JA}}`
- `{{CONFIRMED_PG_MAJORS}}`
- `{{CONFIRMED_PACKAGE_VERSION}}`
- `{{ASSET_SHA256_TABLE}}`

## 1. `pg_statsinfo` (`monitoring`, upstream `ossc-db/pg_statsinfo` `18.0`, `PG18 (single-slot lead)`)

### Catalog Intro (EN)
`pg_statsinfo` is a PostgreSQL monitoring and statistics-repository toolset (server agent, background daemon, reporter CLI, and SQL scripts) packaged by pgextwin as an unofficial Windows x64 monitoring set.

### Catalog Intro (JA)
`pg_statsinfo` は、サーバーエージェント・バックグラウンドデーモン・レポーター CLI・リポジトリ SQL スクリプト群で構成される PostgreSQL 監視ツールセットです（pgextwin による非公式 Windows x64 監視セット）。

### Limitation Notes (EN)
PostgreSQL 18 single-slot lead release (`PG18` only; PostgreSQL 19 is not included). Requires `shared_preload_libraries = 'pg_statsinfo'` and a PostgreSQL restart before applying the setup SQL scripts under `share/contrib/` (`pg_statsinfo.sql`, `pg_statsrepo.sql`, `pg_statsrepo_alert.sql`). Windows port limitations: `loadavg` is `NULL`, `diskstats` is unsupported, memory counters `buffers`/`cached`/`dirty` are `0`, partial `cpuinfo` fields are unavailable, lock/PID files are placed under `PGDATA`, and maintenance commands run via `cmd.exe`.

### Limitation Notes (JA)
PostgreSQL 18 単枠先行リリースです（`PG18` のみ。PostgreSQL 19 は対象外）。`share/contrib/` 配下のセットアップ SQL（`pg_statsinfo.sql`・`pg_statsrepo.sql`・`pg_statsrepo_alert.sql`）を適用する前に、`shared_preload_libraries = 'pg_statsinfo'` の設定と PostgreSQL の再起動が必要です。Windows 移植制約: `loadavg` は `NULL`、`diskstats` は非対応、メモリ項目 `buffers`/`cached`/`dirty` は `0`、`cpuinfo` の一部項目は未取得、ロック／PID ファイルは `PGDATA` 配置、メンテナンスコマンドは `cmd.exe` 経由で実行されます。

### Short Release Note (EN)
Draft release note (`{{RELEASE_DATE_UTC}}`): `pg_statsinfo` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `18.0`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` — PG18 single-slot lead, Windows x64) is planned for inclusion as a monitoring set (`lib/pg_statsinfo.dll`, `bin/pg_statsinfod.exe`, `bin/pg_statsinfo.exe`, and `share/contrib/` SQL scripts) with documented Windows OS-metric limitations. Checksums (`{{ASSET_SHA256_TABLE}}`) and full details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.

### Short Release Note (JA)
公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `pg_statsinfo`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `18.0`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` — PG18 単枠先行、Windows x64）を、`lib/pg_statsinfo.dll`・`bin/pg_statsinfod.exe`・`bin/pg_statsinfo.exe`・`share/contrib/` SQL 群の監視セットおよび Windows 制約注記付きで収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

## 2. `pg_tokenizer` (`text-search`, upstream `supervc-stack/pg_tokenizer.rs` `0.1.1`, `PG15-18`)

### Catalog Intro (EN)
`pg_tokenizer` provides configurable text tokenization pipelines and built-in tokenizers (including multilingual support via external dictionaries) inside PostgreSQL on Windows x64, packaged by pgextwin as an unofficial build.

### Catalog Intro (JA)
`pg_tokenizer` は、PostgreSQL 内で設定可能なテキストトークン化パイプラインとトークナイザ機能（外部辞書指定による多言語対応を含む）を提供する拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### Limitation Notes (EN)
PostgreSQL 15–18 only (PostgreSQL 19 is unsupported upstream while `pgrx =0.16.1` is pinned). Requires `shared_preload_libraries = 'pg_tokenizer'` and a PostgreSQL restart before running `CREATE EXTENSION pg_tokenizer;`. Applies `patches/win32-exec-backend-pg-init.patch` for Windows `EXEC_BACKEND` compatibility. Excludes the `gemma2b` and `wiki_tocken` built-in models (`bert_base_uncased` and `llmlingua2` remain available) and excludes embedded `lindera-*` dictionaries (external Lindera dictionary paths remain supported).

### Limitation Notes (JA)
PostgreSQL 15–18 限定です（上流が `pgrx =0.16.1` 固定のため PostgreSQL 19 は非対応）。`CREATE EXTENSION pg_tokenizer;` の前に `shared_preload_libraries = 'pg_tokenizer'` の設定と PostgreSQL の再起動が必要です。Windows `EXEC_BACKEND` 互換性のため `patches/win32-exec-backend-pg-init.patch` を適用しています。内蔵モデル `gemma2b`・`wiki_tocken`（`bert_base_uncased`・`llmlingua2` は利用可能）および内蔵 `lindera-*` 辞書（外部 Lindera 辞書パスの指定に対応）は除外しています。

### Short Release Note (EN)
Draft release note (`{{RELEASE_DATE_UTC}}`): `pg_tokenizer` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `0.1.1`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` — PG15–18 only, Windows x64) is planned for inclusion under Apache-2.0 with Windows `EXEC_BACKEND` compatibility and excluded `gemma2b`/`wiki_tocken` models and embedded `lindera-*` dictionaries. Checksums (`{{ASSET_SHA256_TABLE}}`) and full details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.

### Short Release Note (JA)
公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `pg_tokenizer`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `0.1.1`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` — PG15–18 限定、Windows x64）を、Apache-2.0・Windows `EXEC_BACKEND` 互換・`gemma2b`/`wiki_tocken` モデルおよび内蔵 `lindera-*` 辞書除外構成で収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

## 3. `pg_parquet` (`data-loading`, upstream `CrunchyData/pg_parquet` `v0.6.2`, `PG18 (verified scope; unconfirmed majors marked pending)`)

### Catalog Intro (EN)
`pg_parquet` enables reading and writing Apache Parquet files directly from PostgreSQL SQL queries (`COPY` and inspection functions) on Windows x64, packaged by pgextwin as an unofficial build.

### Catalog Intro (JA)
`pg_parquet` は、PostgreSQL の SQL（`COPY` や参照関数）から Apache Parquet ファイルを直接読み書きできる拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### Limitation Notes (EN)
Verified on PostgreSQL 18; other PostgreSQL major versions remain pending formal build verification. **Mandatory pre-publication condition**: completion and verification of the redistribution third-party NOTICE closure (`THIRD-PARTY-NOTICES.md`) is required before public release. Do not treat this package as publicly available until that redistribution NOTICE gate is satisfied.

### Limitation Notes (JA)
PostgreSQL 18 で検証済みであり、その他の PostgreSQL メジャー版は正式ビルド検証待ちです。**公開前必須条件**: 公開前に、再配布 NOTICE（再配布閉包 `THIRD-PARTY-NOTICES.md`）の完成と検証が必須です。この再配布 NOTICE 条件が満たされるまで、公開済みとして扱わないでください。

### Short Release Note (EN)
Draft release note (`{{RELEASE_DATE_UTC}}`, pending mandatory redistribution NOTICE closure): `pg_parquet` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `v0.6.2`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is prepared for inclusion under the PostgreSQL License with completion of `THIRD-PARTY-NOTICES.md` required before public release. Checksums (`{{ASSET_SHA256_TABLE}}`) and release links will be finalized at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.

### Short Release Note (JA)
公開前リリースノート（`{{RELEASE_DATE_UTC}}`、再配布 NOTICE 完成必須）: `pg_parquet`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `v0.6.2`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、PostgreSQL License の下、`THIRD-PARTY-NOTICES.md` の再配布 NOTICE 完成を公開前必須条件として収録準備しています。チェックサム（`{{ASSET_SHA256_TABLE}}`）および公開 URL は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` で確定します。

## 4. `odbc_fdw` (`fdw`, maintained fork `ShutenOishi/odbc_fdw` `v0.5.2.3-windows.2`, `PG15-19`)

### Catalog Intro (EN)
`odbc_fdw` is a Foreign Data Wrapper that connects PostgreSQL on Windows x64 to external ODBC-compliant databases via the Windows ODBC Driver Manager, packaged by pgextwin as an unofficial build.

### Catalog Intro (JA)
`odbc_fdw` は、Windows ODBC Driver Manager 経由で外部の ODBC 対応データベースへ接続できる PostgreSQL Foreign Data Wrapper 拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### Limitation Notes (EN)
No `shared_preload_libraries` entry is required; an appropriate Windows ODBC driver configured in the Windows ODBC Driver Manager is required for your target database. Build source switches from the archived `CartoDB/odbc_fdw` (`dfb157dbf75c41381687608caf8fd35e2f973493`) to the maintained `ShutenOishi/odbc_fdw` fork (`626e73e9fa01b502ab18effa345309e89fd1217f`), integrating PostgreSQL 17/18 compatibility and security fixes and removing the separate `pg18-compat.patch`. Extension version remains `0.5.2.3` (SQL `default_version`: `0.5.2`), packaging revision `v0.5.2.3-windows.2`.

### Limitation Notes (JA)
`shared_preload_libraries` の設定は不要です。接続先データベースに対応する Windows ODBC ドライバーを Windows ODBC Driver Manager に構成して利用します。ビルド取得元はアーカイブ済みの `CartoDB/odbc_fdw`（`dfb157dbf75c41381687608caf8fd35e2f973493`）から保守継続中の自前フォーク `ShutenOishi/odbc_fdw`（`626e73e9fa01b502ab18effa345309e89fd1217f`）へ切り替え、PostgreSQL 17/18 互換・セキュリティ修正を本体取り込み済みのため個別パッチ `pg18-compat.patch` を削除しています。拡張バージョンは `0.5.2.3`（SQL `default_version`: `0.5.2`）、パッケージ改訂は `v0.5.2.3-windows.2` です。

### Short Release Note (EN)
Draft release note (`{{RELEASE_DATE_UTC}}`): `odbc_fdw` (`{{CONFIRMED_PACKAGE_VERSION}}`, fork `ShutenOishi/odbc_fdw`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned as the `v0.5.2.3-windows.2` source-switch update superseding `v0.5.2.3-windows.1`, integrating PostgreSQL 17/18 compatibility fixes and dropping `pg18-compat.patch` while keeping upstream `LICENSE` unchanged. Checksums (`{{ASSET_SHA256_TABLE}}`) and full details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.

### Short Release Note (JA)
公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `odbc_fdw`（`{{CONFIRMED_PACKAGE_VERSION}}`、自前フォーク `ShutenOishi/odbc_fdw`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、`v0.5.2.3-windows.1` からの取得元切替更新（`v0.5.2.3-windows.2`、PostgreSQL 17/18 互換修正統合・`pg18-compat.patch` 削除・`LICENSE` 不変）として収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。
