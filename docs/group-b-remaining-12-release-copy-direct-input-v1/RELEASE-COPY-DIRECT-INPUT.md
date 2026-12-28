# グループ B 未完 12 件 公開用文面 直接入力（ドラフト）

- **対象**: グループ B 26 件のうち、未完の **12 件**（B3 4 件・B4 5 件・B6 残り 3 件）
- **ステータス**: ドラフト／候補化未完（**未正式収録・未公開・未署名・未マージ・上流未送信**）
- **PR #1829 との役割分担**: 候補化完了済みの 14 件（B1 6 件・B2 5 件・B5 2 件・B6 `pgsodium` 1 件）は既存 `staging PR #1829`（`docs/group-b-14-release-copy-direct-input-v1/`）に収録済みであり、本パックは重複ゼロで残り 12 件のみを扱います（14 + 12 = 26 件）。
- **照合済み一次記録**: `pgextwin/catalog` PR `#32`（`site/data/catalog-summaries.json`）、`pgextwin/catalog` PR `#33`（`site/data/not-included.json`）

> **重要**: 本 12 件はいずれも現時点で候補化未完です（うち 6 件は `catalog PR #33` で `out-of-scope` / `ineligible-by-terms` / `in-progress` として非収録記録あり）。正式収録版・対応 PostgreSQL メジャー範囲・公開日・アセット URL・SHA-256 などの未確定値は推測せず、すべて **`要確認・真正値へ差し替え`** として明記しています。候補化および収録条件クリア後にのみ実値へ差し替えて使用してください。

## 1. Website / catalog 紹介文（EN / JA・12 件）

### B3（4 件・Arrow / Parquet / DuckDB 系）

#### `parquet_fdw`（category: `fdw` / 現行 PR #33 状態: `not-listed-in-pr33`）
- **EN**: A PostgreSQL foreign data wrapper (FDW) extension for querying Apache Parquet files as tables in PostgreSQL.
- **JA**: 外部データラッパー（FDW）として Apache Parquet 形式のファイルを PostgreSQL のテーブルのように参照できるようにする拡張機能です。
- **照合元**: catalog PR #32
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - Apache Arrow / Parquet 静的・動的依存の Windows ビルド構成、ライセンス通知および候補化完了確認（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

#### `parquet_s3_fdw`（category: `fdw` / 現行 PR #33 状態: `not-listed-in-pr33`）
- **EN**: A PostgreSQL foreign data wrapper (FDW) extension for querying and modifying Apache Parquet files stored on Amazon S3 or local disks as PostgreSQL tables.
- **JA**: 外部データラッパー（FDW）として、Amazon S3 やローカルに置かれた Apache Parquet ファイルを PostgreSQL のテーブルのように参照・操作できるようにする拡張機能です。
- **照合元**: catalog PR #32
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - Apache Arrow / Parquet および AWS SDK (S3) 依存の Windows ビルド構成、ライセンス通知および候補化完了確認（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

#### `pg_parquet`（category: `data-loading` / 現行 PR #33 状態: `not-listed-in-pr33`）
- **EN**: A PostgreSQL extension for copying data to and from Apache Parquet files in object storage or local filesystems.
- **JA**: PostgreSQL からオブジェクトストレージやローカルファイルとの間で Apache Parquet 形式のデータを読み込み・書き出しできるようにする拡張機能です。
- **照合元**: catalog PR #32
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - Rust / pgrx および Parquet / オブジェクトストレージ依存の Windows ビルド構成・候補化完了確認（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

#### `pg_mooncake`（category: `analytics` / 現行 PR #33 状態: `out-of-scope`）
- **EN**: A PostgreSQL extension for running real-time analytical queries on PostgreSQL tables.
- **JA**: PostgreSQL のテーブル上でリアルタイムの分析クエリを実行できるようにする拡張機能です。
- **照合元**: catalog PR #32, catalog PR #33
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 現行 catalog PR #33 では out-of-scope（公式 v0.3 は Linux コンテナ経路・Moonlink/pg_duckdb/DuckDB 拡張の標準 Windows 連携原本・ABI 未確認）。Windows ネイティブ対応と候補化完了が前提（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

### B4（5 件・Rust / pgrx 系）

#### `pg_graphql`（category: `networking` / 現行 PR #33 状態: `not-listed-in-pr33`）
- **EN**: A PostgreSQL extension that adds GraphQL support by reflecting your database schema into a GraphQL API queried through SQL.
- **JA**: PostgreSQL のスキーマから GraphQL API を自動生成し、SQL 経由でクエリを処理できるようにする拡張機能です。
- **照合元**: catalog PR #32
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - Rust / pgrx の Windows ビルド構成、対応 PG メジャー範囲および候補化完了確認（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

#### `pg_jsonschema`（category: `data-types` / 現行 PR #33 状態: `in-progress`）
- **EN**: A PostgreSQL extension that enables validation of JSON and JSONB values against JSON Schema definitions.
- **JA**: JSON および JSONB の値を JSON Schema に基づいて検証できるようにする PostgreSQL 拡張機能です。
- **照合元**: catalog PR #32, catalog PR #33
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 現行 catalog PR #33 では in-progress（審査版の pgrx 構成に PG19 機能なし・公式成果物の Windows 対象範囲未確認）。Windows 候補化完了と PG 範囲確定が前提（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

#### `vectorscale`（category: `vector` / 現行 PR #33 状態: `not-listed-in-pr33`）
- **EN**: A PostgreSQL extension that complements pgvector with indexing and search capabilities designed for large-scale vector workloads.
- **JA**: PostgreSQL 上のベクトル検索（pgvector と連携）において、大規模データ向けのインデックスや検索機能を提供する拡張機能です。
- **照合元**: catalog PR #32
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - Rust / pgrx および pgvector 連携前提・ライセンス通知・候補化完了確認（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

#### `wrappers`（category: `fdw` / 現行 PR #33 状態: `not-listed-in-pr33`）
- **EN**: A PostgreSQL extension providing a foreign data wrapper (FDW) framework and a collection of FDWs for connecting to external services.
- **JA**: 外部データラッパー（FDW）の開発・利用フレームワークと、各種外部サービス向けの FDW 群を提供する PostgreSQL 拡張機能です。
- **照合元**: catalog PR #32
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - Rust / pgrx マルチ FDW フレームワークの有効化対象 FDW 範囲・依存ライセンス通知および候補化完了確認（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

#### `zombodb`（category: `text-search` / 現行 PR #33 状態: `out-of-scope`）
- **EN**: A PostgreSQL extension that integrates PostgreSQL with external search engines such as Elasticsearch and OpenSearch for full-text search and analytics.
- **JA**: PostgreSQL と外部検索エンジン（Elasticsearch や OpenSearch）を連携させ、全文検索・分析インデックスを扱うための拡張機能です。
- **照合元**: catalog PR #32, catalog PR #33
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 現行 catalog PR #33 では out-of-scope（公式リポジトリはアーカイブ済み v3000.2.8 / 2025-03-01、上流 PG 12–15 のみ）。開発再開・PG16 以降対応・候補化完了が前提（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

### B6 残り（3 件・大規模・特殊構成系）

#### `citus`（category: `distributed` / 現行 PR #33 状態: `ineligible-by-terms`）
- **EN**: A PostgreSQL extension that transforms PostgreSQL into a horizontally scalable distributed database with table sharding and distributed query execution.
- **JA**: テーブルのシャーディングや分散クエリ実行によって、PostgreSQL を水平スケール可能な分散データベースへ拡張する拡張機能です。
- **照合元**: catalog PR #32, catalog PR #33
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 現行 catalog PR #33 では ineligible-by-terms（最新 v15.0.0 は AGPL-3.0 で現行収録方針と異なる）。ライセンス条件変更または方針適合確認と候補化完了が前提（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

#### `documentdb`（category: `compatibility` / 現行 PR #33 状態: `out-of-scope`）
- **EN**: A suite of extensions that brings MongoDB-compatible document database capabilities and query processing to PostgreSQL.
- **JA**: PostgreSQL 上で MongoDB 互換のドキュメント指向データベース機能とクエリ処理を提供するための拡張機能群です。
- **照合元**: catalog PR #32, catalog PR #33
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 現行 catalog PR #33 では out-of-scope（最新 v1.3-0 は pg_documentdb_core / pg_documentdb / pg_documentdb_gw の 3 コンポーネント構成で単一拡張収録不可）。単一拡張化または収録方針適合と候補化完了が前提（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

#### `pg_net`（category: `networking` / 現行 PR #33 状態: `out-of-scope`）
- **EN**: A PostgreSQL extension for sending asynchronous HTTP and HTTPS requests directly from SQL.
- **JA**: PostgreSQL から非同期で HTTP/HTTPS リクエストを送信できるようにする拡張機能です。
- **照合元**: catalog PR #32, catalog PR #33
- **未確認事項**:
  - Windows 向け候補化（ビルド・検証・パッケージ設計）の完了確認（現在未完・要確認）
  - 正式収録版バージョン／タグ・コミット・packagingRevision（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 現行 catalog PR #33 では out-of-scope（最新 v0.20.5 は Linux epoll / BSD kqueue 依存でネイティブ Windows 非対応）。上流 Windows 対応または移植と候補化完了が前提（要確認）
  - 正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant（要確認・真正値へ差し替え）

## 2. GitHub Discussions 告知用短文テンプレート（EN / JA・各 4 文）

> **用途**: 候補化完了・収録方針適合確認・正式収録・署名・カタログ反映のすべてが完了した後に、`pgextwin/catalog` の GitHub Discussions へ投稿するためのテンプレートです。実際に収録確定した拡張のみを残し、`[要確認・真正値へ差し替え: ...]` を真正値へ置換して使用してください。

### EN（4 sentences）
1. We have updated the pgextwin Windows x64 catalog with newly included extensions from our remaining dependency-packaging batches (`[要確認・真正値へ差し替え: actually included subset of parquet_fdw, parquet_s3_fdw, pg_parquet, pg_mooncake, pg_graphql, pg_jsonschema, vectorscale, wrappers, zombodb, citus, documentdb, pg_net]`) (`[要確認・真正値へ差し替え: release date]`).
2. Supported PostgreSQL major versions, exact release versions, and any runtime prerequisites vary by extension (`[要確認・真正値へ差し替え: confirmed PG major versions and exact versions per extension]`).
3. Each package is distributed through the signed catalog feed with provenance metadata and third-party license notices, and can be verified and installed with `pgextwin` (`install` runs in dry-run mode by default; add `--apply` to write).
4. Per-extension versions, SHA-256 checksums, and any Windows-specific limitation notes are published on the catalog page (`https://pgextwin.github.io/catalog/en/`).

### JA（4 文）
1. Windows x64 向け pgextwin カタログを更新し、残りの依存構成バッチから新たに収録条件を満たした拡張機能（`[要確認・真正値へ差し替え: 実際に収録確定した拡張名一覧（parquet_fdw・parquet_s3_fdw・pg_parquet・pg_mooncake・pg_graphql・pg_jsonschema・vectorscale・wrappers・zombodb・citus・documentdb・pg_net のうち確定分）]`）を追加しました（`[要確認・真正値へ差し替え: 公開日]`）。
2. 確定収録バージョン、対応 PostgreSQL メジャーバージョン範囲および実行時前提条件は拡張ごとに異なります（`[要確認・真正値へ差し替え: 各拡張の確定バージョンおよび対応 PG メジャー範囲]`）。
3. 各パッケージは来歴情報および第三者ライセンス表記を添えて署名付きカタログフィードから配布しており、`pgextwin` CLI（`install` は既定ドライラン、`--apply` 指定時に配置）で確認・導入できます。
4. 拡張ごとの収録バージョン、SHA-256 チェックサム、および Windows 環境での注意点はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。

## 3. 公開直前チェックリスト（真正値差し替え・前提条件確認）

- [ ] 対象 12 件のうち、実際に Windows 候補化が完了し収録方針・ライセンス条件（AGPL・単一拡張構成・アーカイブ状況・OS 依存等）を満たした拡張のみを正式公開対象へ選定する
- [ ] 選定された各拡張の正式採用バージョン・packagingRevision・上流タグ／コミット SHA を真正値へ差し替える
- [ ] 選定された各拡張の確定対応 PostgreSQL メジャーバージョン範囲を真正値へ差し替える
- [ ] 各スロットのダウンロード URL・アセット名・SHA-256 ハッシュおよび署名付き install grant の一致を確認する
- [ ] 同梱依存物（Apache Arrow / Parquet / AWS SDK / Rust・pgrx クレート群等）の LICENSE・THIRD-PARTY-NOTICES.md 整合を確認する
- [ ] site/data/package-meta.json（hasPatches・officialUrl・upstreamUpdatedOn・packagePublishedOn）および site/data/package-limitations.json の更新を確認する
- [ ] site/data/not-included.json に掲載中の項目（pg_mooncake・pg_jsonschema・zombodb・citus・documentdb・pg_net）が正式収録へ移行した場合、除外および非収録 4 分類件数・tools/site/build_site.py --check の整合を確認する
- [ ] 告知文内の [要確認・真正値へ差し替え: ...] をすべて実測値へ置換し、オーナーの最終承認を得てから公開・投稿する
