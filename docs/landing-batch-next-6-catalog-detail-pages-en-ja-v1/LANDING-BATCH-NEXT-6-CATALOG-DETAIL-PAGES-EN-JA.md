# Landing Batch Next 6 — Catalog Detail Page Direct Input (EN / JA)

> **[DRAFT — Pre-Publication Direct Input] Catalog detail page copy for the next 6 extensions. Not formally included or published.**
> **【ドラフト — 公開前直接入力】次6拡張のカタログ詳細ページ用文面です。正式収録・正式公開は未実施です。**

## Draft Guard & Companion References

- `status: PRE_PUBLICATION_DRAFT`
- `unpublished: true`
- `formalInclusion: false`
- `formalPublication: false`
- `signed: false`
- `mergeExecuted: false`
- `dispatchExecuted: false`
- `upstreamContactExecuted: false`
- **Extends without duplicating**: `#1937` (next 6 intro/limitations/releaseNoteShort), `#1942` (first 6 detail pages), `#1929` / `#1932` (NOTICE/`packageInfo`), `#1940` (Website top & 1-line catalog list).

## Unconfirmed Placeholders

- `{{CONFIRMED_PACKAGE_VERSION}}`
- `{{CONFIRMED_PG_MAJORS}}`
- `{{RELEASE_DATE_UTC}}`
- `{{RELEASE_TAG_URL}}`
- `{{CATALOG_DETAIL_URL_EN}}`
- `{{CATALOG_DETAIL_URL_JA}}`
- `{{ASSET_SHA256_TABLE}}`

## 1. `icu_ext` (`text-search`, upstream `v1.11.0`)

### Detailed Description (EN / JA)
- **EN**: `icu_ext` exposes ICU library capabilities—such as Unicode normalization, transliteration, collation inspection, and character-property lookups—directly as SQL functions in PostgreSQL on Windows x64. This unofficial pgextwin build (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) compiles unmodified upstream `v1.11.0` source and dynamically links the ICU runtime shipped with PostgreSQL on Windows. Final checksums (`{{ASSET_SHA256_TABLE}}`) and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `icu_ext` は、Unicode 正規化・音訳（トランスリテレーション）・照合順序の確認・Unicode 文字プロパティ取得といった ICU ライブラリの機能を SQL 関数として直接利用できる Windows x64 向け PostgreSQL 拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）は上流 `v1.11.0` 未改変ソースをビルドし、Windows 版 PostgreSQL 同梱の ICU ランタイムへ動的リンクします。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Normalizing multilingual text (NFC/NFD/NFKC/NFKD) or applying ICU transliteration rules directly in SQL.
  - Inspecting ICU collation versions, locales, and sort keys across PostgreSQL databases on Windows.
  - Querying Unicode character categories and properties without external application-side libraries.
- **JA**:
  - 多言語テキストの Unicode 正規化（NFC/NFD/NFKC/NFKD）や ICU 音訳ルールの SQL 内実行。
  - Windows 版 PostgreSQL における ICU 照合順序のバージョン・ロケール・ソートキーの確認。
  - アプリケーション側ライブラリを介さない Unicode 文字カテゴリ・プロパティの参照。

### Constraints & Notes (EN / JA)
- **EN**: Links against the ICU 77.1 runtime DLLs bundled with PostgreSQL on Windows (`icuuc77.dll`, `icuin77.dll`) and does not redistribute ICU DLLs (ICU 77.1 headers and import libraries are used at build time only under Unicode License v3). Target PostgreSQL binaries must include compatible ICU runtime support.
- **JA**: 実行時は Windows 版 PostgreSQL に同梱される ICU 77.1 ランタイム（`icuuc77.dll`・`icuin77.dll`）を動的リンクし、ICU DLL 本体の再配布は行いません（ビルド時のみ Unicode License v3 の ICU 77.1 ヘッダ・インポートライブラリを使用）。対象 PostgreSQL 環境に互換 ICU ランタイムが含まれていることが前提です。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION icu_ext;`
- **EN**: `CREATE EXTENSION icu_ext;` example is directly applicable with no `shared_preload_libraries` configuration or server restart required.
- **JA**: `shared_preload_libraries` の設定やサーバ再起動は不要で、`CREATE EXTENSION icu_ext;` の実行例をそのまま適用できます。

## 2. `hll` (`analytics`, upstream `v2.21`)

### Detailed Description (EN / JA)
- **EN**: `hll` adds the HyperLogLog probabilistic data type, hash helpers, and union/cardinality aggregates for fast, low-memory distinct-count estimation in PostgreSQL on Windows x64. This unofficial pgextwin package (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) builds unmodified upstream `v2.21` source under Apache-2.0 using Windows build compatibility shims only. Final checksums (`{{ASSET_SHA256_TABLE}}`) and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `hll` は、高速かつ省メモリに近似ユニーク件数（distinct count）を推定・合算できる HyperLogLog データ型および集約関数群を提供する Windows x64 向け PostgreSQL 拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）は Apache-2.0 の上流 `v2.21` ソース本体を未改変のまま Windows ビルド互換シムのみで構築しています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Pre-aggregating daily/hourly unique user or event counts into compact `hll` rollup tables.
  - Merging distinct-count sketches across arbitrary date ranges with `hll_union_agg` without rescanning raw rows.
  - Replacing expensive exact `COUNT(DISTINCT ...)` queries in high-volume analytics workloads.
- **JA**:
  - 日次・時間別のユニークユーザー数やイベント件数を省容量の `hll` ロールアップ表へ事前集約。
  - 生データを再走査せずに `hll_union_agg` で任意期間のユニーク件数スケッチを高速合算。
  - 大規模分析ワークロードにおける高コストな厳密 `COUNT(DISTINCT ...)` の代替。

### Constraints & Notes (EN / JA)
- **EN**: HyperLogLog yields probabilistic approximations rather than exact distinct counts, with accuracy governed by configured `log2m` and `regwidth` parameters. Built from unmodified upstream `v2.21` C/C++ source (bundled `MurmurHash3` is public domain) using Windows build shims (`byteswap.h`, `MurmurHash3.h`, `windows-compat.h`) and `hll--2.14--2.15.sql` `IFPARALLEL` expansion only.
- **JA**: HyperLogLog は厳密値ではなく確率的近似値を返すため、精度は `log2m`・`regwidth` 等の設定パラメータに依存します。上流 `v2.21` ソース本体は未改変（同梱 `MurmurHash3` はパブリックドメイン）で、Windows ビルド互換シム（`byteswap.h`・`MurmurHash3.h`・`windows-compat.h`）および `hll--2.14--2.15.sql` の `IFPARALLEL` 展開のみを使用しています。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION hll;`
- **EN**: `CREATE EXTENSION hll;` example is directly applicable with no `shared_preload_libraries` configuration or server restart required.
- **JA**: `shared_preload_libraries` の設定やサーバ再起動は不要で、`CREATE EXTENSION hll;` の実行例をそのまま適用できます。

## 3. `pg_hashids` (`utilities`, upstream `v1.2.1`)

### Detailed Description (EN / JA)
- **EN**: `pg_hashids` provides SQL functions to encode integer identifiers into short, URL-friendly Hashids strings and decode them back inside PostgreSQL on Windows x64. This unofficial pgextwin package (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) builds upstream `v1.2.1` under MIT and includes a Windows `VARHDRSZ` allocation fix in `pg_hashids.c`. Final checksums (`{{ASSET_SHA256_TABLE}}`) and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `pg_hashids` は、整数 ID を短縮・URL 向けの Hashids 文字列へエンコード／デコードする SQL 関数を提供する Windows x64 向け PostgreSQL 拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）は MIT ライセンスの上流 `v1.2.1` を基に、`pg_hashids.c` の Windows `VARHDRSZ` 確保修正を適用しています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Exposing short, non-sequential public URL slugs derived from internal integer primary keys.
  - Encoding and decoding Hashids directly in SQL views, triggers, or stored procedures.
  - Maintaining deterministic ID obfuscation compatible with `hashids.c` 1.1.3 across services.
- **JA**:
  - 内部の連番整数主キーから短縮・非連番の公開 URL スラッグを生成。
  - SQL ビュー・トリガー・ストアドプロシージャ内での Hashids エンコード／デコード処理。
  - `hashids.c` 1.1.3 と互換性のある決定的な ID 難読化のサービス間共有。

### Constraints & Notes (EN / JA)
- **EN**: Applies pgextwin's Windows memory-allocation fix (`palloc(bytes_encoded + VARHDRSZ)` at both encode sites in `pg_hashids.c`) to prevent heap corruption on Windows. Hashids provides reversible obfuscation rather than cryptographic security and should not be used to protect confidential data. Licensed under MIT (including bundled `hashids.c` 1.1.3 under MIT).
- **JA**: Windows 環境でのヒープ破壊を防ぐため、`pg_hashids.c` の 2 箇所のエンコード処理へ `palloc(bytes_encoded + VARHDRSZ)` のメモリ確保修正を適用しています。Hashids は可逆的な難読化であり暗号学的保護ではないため、機密データの保護用途には使用しないでください。MIT ライセンス（同梱 `hashids.c` 1.1.3 も MIT）です。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION pg_hashids;`
- **EN**: `CREATE EXTENSION pg_hashids;` example is directly applicable with no `shared_preload_libraries` configuration or server restart required.
- **JA**: `shared_preload_libraries` の設定やサーバ再起動は不要で、`CREATE EXTENSION pg_hashids;` の実行例をそのまま適用できます。

## 4. `sqlite_fdw` (`fdw`, upstream `v2.5.0`)

### Detailed Description (EN / JA)
- **EN**: `sqlite_fdw` is a Foreign Data Wrapper that lets PostgreSQL on Windows x64 query, join, and modify external SQLite database files directly through SQL foreign tables. This unofficial pgextwin package (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) statically links the SQLite 3.46.0 amalgamation (eliminating external `sqlite3.dll` dependencies) and applies `patches/pg18-api.patch` for PostgreSQL 18 API compatibility. Final checksums (`{{ASSET_SHA256_TABLE}}`) and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `sqlite_fdw` は、外部の SQLite データベースファイルを PostgreSQL の外部テーブルとして SQL から直接参照・結合・更新できる Windows x64 向け Foreign Data Wrapper 拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）は SQLite 3.46.0 アマルガメーションを静的リンク（外部 `sqlite3.dll` 不要）し、PostgreSQL 18 API 互換パッチ（`patches/pg18-api.patch`）を適用しています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Importing or joining data from local SQLite files directly inside PostgreSQL without intermediate ETL scripts.
  - Exposing lightweight SQLite datasets as PostgreSQL foreign tables via `IMPORT FOREIGN SCHEMA`.
  - Migrating legacy desktop or edge SQLite databases into PostgreSQL using standard SQL queries.
- **JA**:
  - 中間 ETL スクリプトを介さずにローカル SQLite ファイルのデータを PostgreSQL 内で直接参照・結合。
  - `IMPORT FOREIGN SCHEMA` を用いた SQLite データセットの外部テーブル公開。
  - デスクトップやエッジ環境で蓄積された SQLite データベースの標準 SQL による PostgreSQL 移行。

### Constraints & Notes (EN / JA)
- **EN**: Upstream `v2.5.0` lists PostgreSQL 13–17, so pgextwin applies `patches/pg18-api.patch` for PostgreSQL 18 API compatibility. SQLite 3.46.0 amalgamation (public domain) is statically linked, so no external `sqlite3.dll` is required at runtime; source archives (`sqlite_fdw-2.5.0-source.zip` and SQLite 3.46.0 amalgamation) are bundled under `source/`. The PostgreSQL service account must have filesystem permissions to access the target SQLite file path.
- **JA**: 上流 `v2.5.0` の記載対象は PostgreSQL 13–17 のため、PostgreSQL 18 API 互換パッチ（`patches/pg18-api.patch`）を適用しています。SQLite 3.46.0 アマルガメーション（パブリックドメイン）を静的リンクしているため実行時の外部 `sqlite3.dll` は不要で、ソースアーカイブは `source/` 配下に同梱します。なお、対象 SQLite ファイルパスに対する PostgreSQL サービスアカウントのファイルアクセス権限が必要です。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION sqlite_fdw;`
- **EN**: `CREATE EXTENSION sqlite_fdw;` example is directly applicable with no `shared_preload_libraries` entry required (follow with `CREATE SERVER` and `CREATE FOREIGN TABLE` / `IMPORT FOREIGN SCHEMA`).
- **JA**: `shared_preload_libraries` は不要で、`CREATE EXTENSION sqlite_fdw;` の実行例をそのまま適用できます（続けて `CREATE SERVER` および `CREATE FOREIGN TABLE`／`IMPORT FOREIGN SCHEMA` を設定します）。

## 5. `pg_graphql` (`networking`, upstream `v1.6.3`)

### Detailed Description (EN / JA)
- **EN**: `pg_graphql` reflects PostgreSQL tables, views, relationships, and functions into a GraphQL schema and resolves GraphQL queries directly inside the database via `graphql.resolve(...)` on Windows x64. This unofficial pgextwin package (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) builds upstream `v1.6.3` with `pgrx 0.19.2` / Rust `1.96.0` under Apache-2.0. Final checksums (`{{ASSET_SHA256_TABLE}}`) and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `pg_graphql` は、PostgreSQL のテーブル・ビュー・リレーション・関数を GraphQL スキーマへ自動反映し、`graphql.resolve(...)` を通じてデータベース内で GraphQL クエリを実行できる Windows x64 向け拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）は Apache-2.0 の上流 `v1.6.3` を `pgrx 0.19.2` / Rust `1.96.0` でビルドしています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Serving a schema-driven GraphQL API backed directly by PostgreSQL tables and Row-Level Security (RLS).
  - Evaluating GraphQL queries and mutations via SQL (`graphql.resolve`) behind thin HTTP gateways such as PostgREST.
  - Avoiding duplicate ORM/GraphQL schema definitions by reflecting PostgreSQL metadata directly.
- **JA**:
  - PostgreSQL のテーブルおよび行レベルセキュリティ（RLS）を直接活かしたスキーマ駆動 GraphQL API の構築。
  - PostgREST などの軽量 HTTP ゲートウェイ背後での `graphql.resolve` による SQL 経由クエリ・ミューテーション実行。
  - PostgreSQL メタデータの直接反映による ORM／GraphQL スキーマ二重管理の削減。

### Constraints & Notes (EN / JA)
- **EN**: Currently scoped to PostgreSQL 15–18; PostgreSQL 19 support is pending formal release confirmation. Built with `pgrx 0.19.2` / Rust `1.96.0` under Apache-2.0, with `THIRD_PARTY_NOTICES.txt` covering transitive Rust crate dependencies.
- **JA**: 現時点の対象は PostgreSQL 15–18 であり、PostgreSQL 19 対応は正式リリース確定待ちです。Apache-2.0 ライセンスの下、`pgrx 0.19.2` / Rust `1.96.0` でビルドしており、依存 Rust クレート群の通知は `THIRD_PARTY_NOTICES.txt` に収録します。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION pg_graphql;`
- **EN**: `CREATE EXTENSION pg_graphql;` example is directly applicable with no `shared_preload_libraries` configuration or server restart required.
- **JA**: `shared_preload_libraries` の設定やサーバ再起動は不要で、`CREATE EXTENSION pg_graphql;` の実行例をそのまま適用できます。

## 6. `pg_jsonschema` (`data-types`, upstream `v0.3.4`)

### Detailed Description (EN / JA)
- **EN**: `pg_jsonschema` adds SQL functions (`json_matches_schema`, `jsonb_matches_schema`, and `jsonschema_is_valid`) to validate `json` and `jsonb` documents against JSON Schema drafts directly inside PostgreSQL on Windows x64. This unofficial pgextwin package (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` within PG15–18) builds unmodified upstream `v0.3.4` source with `pgrx 0.16.1` / Rust `1.96.0` under Apache-2.0. Final checksums (`{{ASSET_SHA256_TABLE}}`) and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `pg_jsonschema` は、PostgreSQL 内で `json`・`jsonb` データを JSON Schema 仕様に対して検証する SQL 関数（`json_matches_schema`・`jsonb_matches_schema`・`jsonschema_is_valid`）を提供する Windows x64 向け拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`［PG15–18 枠］）は Apache-2.0 の上流 `v0.3.4` 未改変ソースを `pgrx 0.16.1` / Rust `1.96.0` でビルドしています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Enforcing structural validation on `jsonb` columns via PostgreSQL `CHECK` constraints.
  - Validating incoming webhook payloads or configuration documents directly in SQL before persistence.
  - Checking JSON Schema syntax validity (`jsonschema_is_valid`) when storing user-defined schemas in database tables.
- **JA**:
  - PostgreSQL の `CHECK` 制約を用いた `jsonb` カラムの構造バリデーション強制。
  - Webhook ペイロードや設定 JSON ドキュメントの永続化前 SQL 検証。
  - テーブルに保存するユーザー定義 JSON Schema 自体の妥当性確認（`jsonschema_is_valid`）。

### Constraints & Notes (EN / JA)
- **EN**: **PostgreSQL 15–18 only**: PostgreSQL 19 is unsupported upstream while `pgrx =0.16.1` remains pinned. Built from unmodified upstream `v0.3.4` source with `pgrx 0.16.1` / Rust `1.96.0` under Apache-2.0 (`THIRD-PARTY-NOTICES.md` bundled).
- **JA**: **PostgreSQL 15–18 限定**: 上流が `pgrx =0.16.1` 固定のため PostgreSQL 19 は非対応です。Apache-2.0 の上流 `v0.3.4` 未改変ソースを `pgrx 0.16.1` / Rust `1.96.0` でビルドし、`THIRD-PARTY-NOTICES.md` を同梱します。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION pg_jsonschema;`
- **EN**: `CREATE EXTENSION pg_jsonschema;` example is directly applicable on PostgreSQL 15–18 with no `shared_preload_libraries` configuration required.
- **JA**: `shared_preload_libraries` は不要で、PostgreSQL 15–18 上で `CREATE EXTENSION pg_jsonschema;` の実行例をそのまま適用できます。
