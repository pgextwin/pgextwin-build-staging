# Landing Batch Last 4 — Catalog Detail Page Direct Input (EN / JA, 16/16 Complete)

> **[DRAFT — Pre-Publication Direct Input] Catalog detail page copy for the remaining 4 extensions (completing 16/16). Not formally included or published.**
> **【ドラフト — 公開前直接入力】残り4拡張のカタログ詳細ページ用文面です（累計16/16完了）。正式収録・正式公開は未実施です。**

## Draft Guard & Companion References

- `status: PRE_PUBLICATION_DRAFT`
- `unpublished: true`
- `formalInclusion: false`
- `formalPublication: false`
- `signed: false`
- `mergeExecuted: false`
- `dispatchExecuted: false`
- `upstreamContactExecuted: false`
- **Combined 16/16 catalog detail page coverage**: `#1942` (first 6) + `#1943` (next 6) + this PR (last 4) = **16/16 extensions**.
- **Extends without duplicating**: `#1938` (last 4 intro/limitations/releaseNoteShort), `#1934` (`pg_statsinfo`), `#1933` (`pg_tokenizer`), `#1932` (`pg_parquet`), `#1927` (`odbc_fdw`), `#1940` (Website top & 1-line catalog list).

## Unconfirmed Placeholders

- `{{CONFIRMED_PACKAGE_VERSION}}`
- `{{CONFIRMED_PG_MAJORS}}`
- `{{RELEASE_DATE_UTC}}`
- `{{RELEASE_TAG_URL}}`
- `{{CATALOG_DETAIL_URL_EN}}`
- `{{CATALOG_DETAIL_URL_JA}}`
- `{{ASSET_SHA256_TABLE}}`

## 1. `pg_statsinfo` (`monitoring`, upstream `18.0`)

### Detailed Description (EN / JA)
- **EN**: `pg_statsinfo` is a comprehensive PostgreSQL monitoring and statistics-repository toolset that captures periodic database snapshots, server log summaries, and threshold alerts into a dedicated repository schema on Windows x64. This unofficial pgextwin monitoring set (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` — PG18 single-slot lead) bundles `lib/pg_statsinfo.dll`, `bin/pg_statsinfod.exe`, `bin/pg_statsinfo.exe`, and `share/contrib/` SQL scripts with pgextwin's Windows port patches. Final checksums (`{{ASSET_SHA256_TABLE}}`) and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `pg_statsinfo` は、PostgreSQL の定期稼働統計スナップショット・ログ集計・閾値アラートを専用リポジトリへ蓄積・可視化する Windows x64 向け監視ツールセットです。本非公式 pgextwin 監視セット（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` — PG18 単枠先行）には `lib/pg_statsinfo.dll`・`bin/pg_statsinfod.exe`・`bin/pg_statsinfo.exe`・`share/contrib/` SQL スクリプト群および Windows 移植パッチを同梱しています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Collecting periodic PostgreSQL operational statistics and long-term performance snapshots in a statistics repository.
  - Generating structured activity and bottleneck reports via `pg_statsinfo.exe` for Windows PostgreSQL 18 instances.
  - Monitoring database health thresholds and server log events with `pg_statsrepo_alert.sql`.
- **JA**:
  - 統計リポジトリへの定期スナップショット蓄積による PostgreSQL 稼働状況の長期記録。
  - Windows 版 PostgreSQL 18 における `pg_statsinfo.exe` を用いた稼働レポート作成とボトルネック分析。
  - `pg_statsrepo_alert.sql` を活用した閾値アラートおよびサーバログイベントの監視。

### Constraints & Notes (EN / JA)
- **EN**: PostgreSQL 18 single-slot lead release (`PG18` only; PostgreSQL 19 is not included). Because this is a Windows port, some Linux-specific OS metrics differ: `loadavg` is reported as `NULL`, `diskstats` is unsupported, memory counters `buffers`/`cached`/`dirty` are reported as `0`, partial `cpuinfo` fields are unavailable, lock/PID files are placed under `PGDATA`, and maintenance commands run via `cmd.exe`.
- **JA**: PostgreSQL 18 単枠先行リリースです（`PG18` のみ。PostgreSQL 19 は対象外）。Windows 移植版のため一部 Linux 固有の OS 統計に制約があり、`loadavg` は `NULL`、`diskstats` は非対応、メモリ項目 `buffers`/`cached`/`dirty` は `0`、`cpuinfo` 一部項目は未取得、ロック／PID ファイルは `PGDATA` 配置、メンテナンスコマンドは `cmd.exe` 経由で実行されます。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: Not applicable (`CREATE EXTENSION` is not used)
- **EN**: `CREATE EXTENSION` is not used for `pg_statsinfo`. Instead, configure `shared_preload_libraries = 'pg_statsinfo'` in `postgresql.conf`, restart PostgreSQL, and run the bundled setup SQL scripts under `share/contrib/` (`pg_statsinfo.sql`, `pg_statsrepo.sql`, `pg_statsrepo_alert.sql`).
- **JA**: `pg_statsinfo` では `CREATE EXTENSION` は使用しません。`postgresql.conf` に `shared_preload_libraries = 'pg_statsinfo'` を設定して PostgreSQL を再起動した後、同梱の `share/contrib/` 配下 SQL スクリプト（`pg_statsinfo.sql`・`pg_statsrepo.sql`・`pg_statsrepo_alert.sql`）を適用してください。

## 2. `pg_tokenizer` (`text-search`, upstream `0.1.1`)

### Detailed Description (EN / JA)
- **EN**: `pg_tokenizer` provides configurable text tokenization pipelines inside PostgreSQL, combining character filters, tokenizers, stemmers, and stopword filters for full-text and BM25-oriented search workflows on Windows x64. This unofficial pgextwin build (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` within PG15–18) applies `patches/win32-exec-backend-pg-init.patch` for Windows `EXEC_BACKEND` compatibility under Apache-2.0. Final checksums (`{{ASSET_SHA256_TABLE}}`) and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `pg_tokenizer` は、文字フィルタ・トークナイザ・ステマー・ストップワードフィルタを組み合わせたテキストトークン化パイプラインを PostgreSQL 内で構成できる Windows x64 向け拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`［PG15–18 枠］）は Apache-2.0 の下、Windows `EXEC_BACKEND` 互換パッチ（`patches/win32-exec-backend-pg-init.patch`）を適用してビルドしています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Tokenizing multilingual documents into integer token IDs for BM25 or hybrid search pipelines in PostgreSQL.
  - Applying `bert_base_uncased`, `llmlingua2`, `jieba-rs`, or external Lindera dictionaries directly inside SQL.
  - Building reproducible custom tokenization pipelines with configurable stopwords and stemming rules.
- **JA**:
  - PostgreSQL 内での BM25 検索やハイブリッド検索に向けた多言語テキストのトークン ID 化。
  - `bert_base_uncased`・`llmlingua2`・`jieba-rs` や外部 Lindera 辞書を用いた SQL 内トークン処理。
  - ストップワードやステミングを組み合わせた再現性の高いカスタムトークナイザパイプライン構築。

### Constraints & Notes (EN / JA)
- **EN**: **PostgreSQL 15–18 only** (PostgreSQL 19 is unsupported upstream while `pgrx =0.16.1` is pinned). Built with `--no-default-features` and `patches/drop-gemma2b-wiki-tocken-models.patch`: built-in models `gemma2b` and `wiki_tocken` are excluded (`bert_base_uncased` and `llmlingua2` remain available), and embedded `lindera-*` dictionaries are excluded (external Lindera dictionary paths remain supported).
- **JA**: **PostgreSQL 15–18 限定**です（上流が `pgrx =0.16.1` 固定のため PostgreSQL 19 は非対応）。`--no-default-features` および `patches/drop-gemma2b-wiki-tocken-models.patch` により、内蔵モデル `gemma2b`・`wiki_tocken`（`bert_base_uncased`・`llmlingua2` は利用可能）および内蔵 `lindera-*` 辞書（外部 Lindera 辞書パスの指定に対応）は除外しています。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION pg_tokenizer;`
- **EN**: `CREATE EXTENSION pg_tokenizer;` example is applicable only after adding `shared_preload_libraries = 'pg_tokenizer'` in `postgresql.conf` and restarting PostgreSQL.
- **JA**: `CREATE EXTENSION pg_tokenizer;` の実行例が適用可能です（実行前に `postgresql.conf` へ `shared_preload_libraries = 'pg_tokenizer'` を設定し、PostgreSQL を再起動してください）。

## 3. `pg_parquet` (`data-loading`, upstream `v0.6.2`)

### Detailed Description (EN / JA)
- **EN**: `pg_parquet` enables PostgreSQL on Windows x64 to import from and export to Apache Parquet files directly via `COPY ... WITH (format 'parquet')` as well as inspect Parquet schemas and metadata from SQL. This unofficial pgextwin build (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) compiles CrunchyData's `v0.6.2` under the PostgreSQL License, subject to completing the redistribution NOTICE closure prior to public release. Final checksums (`{{ASSET_SHA256_TABLE}}`) and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `pg_parquet` は、PostgreSQL の `COPY ... WITH (format 'parquet')` やメタデータ参照関数を通じて Apache Parquet ファイルを直接読み書きできる Windows x64 向け拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）は PostgreSQL License の上流 `v0.6.2` を基に構築しており、公開前の再配布 NOTICE 完成を必須条件としています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Exporting analytical query results from PostgreSQL directly into compressed Apache Parquet files via `COPY TO`.
  - Bulk-loading external Parquet datasets into PostgreSQL tables via `COPY FROM` without intermediate CSV conversion.
  - Inspecting Parquet file schemas, row-group statistics, and metadata directly from SQL.
- **JA**:
  - PostgreSQL の集計結果やテーブルデータを `COPY TO` で圧縮済み Apache Parquet ファイルへ直接出力。
  - CSV 変換を挟まずに外部 Parquet データセットを `COPY FROM` で PostgreSQL へ一括ロード。
  - Parquet ファイルのスキーマ定義・行グループ統計・メタデータの SQL からの直接確認。

### Constraints & Notes (EN / JA)
- **EN**: Verified on PostgreSQL 18; other PostgreSQL major versions remain pending formal build verification. **Mandatory pre-publication condition**: completion and verification of the redistribution third-party NOTICE closure (`THIRD-PARTY-NOTICES.md`) is required before public release; do not treat this package as publicly released until that gate is satisfied.
- **JA**: PostgreSQL 18 で検証済みであり、その他の PostgreSQL メジャー版は正式ビルド検証待ちです。**公開前必須条件**: 公開前に、再配布 NOTICE（再配布閉包 `THIRD-PARTY-NOTICES.md`）の完成と検証が必須であり、未了の間は公開済みとして扱わないでください。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION pg_parquet;`
- **EN**: `CREATE EXTENSION pg_parquet;` example is directly applicable with no `shared_preload_libraries` configuration required (subject to confirmed PostgreSQL major availability).
- **JA**: `shared_preload_libraries` の設定は不要で、対応確定済みの PostgreSQL メジャー上で `CREATE EXTENSION pg_parquet;` の実行例を適用できます。

## 4. `odbc_fdw` (`fdw`, maintained fork `v0.5.2.3-windows.2`)

### Detailed Description (EN / JA)
- **EN**: `odbc_fdw` is a Foreign Data Wrapper that connects PostgreSQL on Windows x64 to external ODBC-compliant databases (such as SQL Server, Oracle, MySQL, or legacy data sources) through the Windows ODBC Driver Manager. This unofficial pgextwin update (`{{CONFIRMED_PACKAGE_VERSION}}`, packaging revision `v0.5.2.3-windows.2`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) switches the build source from archived `CartoDB/odbc_fdw` to the maintained `ShutenOishi/odbc_fdw` fork with integrated PostgreSQL 17/18 compatibility and security fixes. Final checksums (`{{ASSET_SHA256_TABLE}}`) and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `odbc_fdw` は、Windows ODBC Driver Manager を介して SQL Server・Oracle・MySQL・各種レガシー DB などの外部 ODBC 対応データベースへ PostgreSQL から SQL 接続できる Windows x64 向け Foreign Data Wrapper 拡張機能です。本非公式 pgextwin 更新版（`{{CONFIRMED_PACKAGE_VERSION}}`、パッケージ改訂 `v0.5.2.3-windows.2`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）では取得元をアーカイブ済みの `CartoDB/odbc_fdw` から保守フォーク `ShutenOishi/odbc_fdw` へ切り替え、PostgreSQL 17/18 互換・セキュリティ修正を取り込んでいます。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Querying external Windows ODBC data sources directly from PostgreSQL via foreign tables without custom ETL jobs.
  - Joining legacy enterprise databases with PostgreSQL tables in real-time reporting queries.
  - Upgrading existing `v0.5.2.3-windows.1` installations onto the maintained `ShutenOishi/odbc_fdw` fork across PostgreSQL 15–19.
- **JA**:
  - 個別 ETL を組まずに外部の Windows ODBC データソースを PostgreSQL の外部テーブルとして直接参照。
  - 既存業務データベースと PostgreSQL テーブルをリアルタイム集計クエリで結合。
  - 既存の `v0.5.2.3-windows.1` 環境から保守フォーク `ShutenOishi/odbc_fdw` ベース（PG15–19）への更新。

### Constraints & Notes (EN / JA)
- **EN**: Requires an appropriate 64-bit Windows ODBC driver installed and configured in the Windows ODBC Driver Manager for your target external database. Extension version remains `0.5.2.3` (SQL `default_version`: `0.5.2`), superseding `v0.5.2.3-windows.1` while removing the separate `pg18-compat.patch` and keeping upstream `LICENSE` unchanged.
- **JA**: 接続先データベースに対応する 64-bit 版 Windows ODBC ドライバーを Windows ODBC Driver Manager に導入・構成しておく必要があります。拡張バージョンは `0.5.2.3`（SQL `default_version`: `0.5.2`）で、`v0.5.2.3-windows.1` からの更新にあたり個別パッチ `pg18-compat.patch` を削除しつつ元の `LICENSE` は不変です。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION odbc_fdw;`
- **EN**: `CREATE EXTENSION odbc_fdw;` example is directly applicable with no `shared_preload_libraries` entry required (follow with `CREATE SERVER`, `CREATE USER MAPPING`, and `CREATE FOREIGN TABLE`).
- **JA**: `shared_preload_libraries` は不要で、`CREATE EXTENSION odbc_fdw;` の実行例をそのまま適用できます（続けて `CREATE SERVER`・`CREATE USER MAPPING`・`CREATE FOREIGN TABLE` を構成します）。
