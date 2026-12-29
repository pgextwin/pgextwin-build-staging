# Next 6 Approved Extensions — Catalog Intro, Limitation Notes, and Short Release Notes (EN / JA)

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
- **Target extensions (6 only)**: `icu_ext`, `hll`, `pg_hashids`, `sqlite_fdw`, `pg_graphql`, `pg_jsonschema`
- **Non-duplication**: `NOTICE` / `packageInfo` wording is maintained separately in companion draft PRs `#1929` (`icu_ext`, `hll`, `pg_hashids`, `sqlite_fdw`) and `#1932` (`pg_graphql`, `pg_jsonschema`).

## Explicit Unconfirmed Placeholders

All unconfirmed release values remain explicit placeholders and must be replaced only at formal release time:

- `{{RELEASE_DATE_UTC}}`
- `{{RELEASE_TAG_URL}}`
- `{{CATALOG_PAGE_URL_EN}}`
- `{{CATALOG_PAGE_URL_JA}}`
- `{{CONFIRMED_PG_MAJORS}}`
- `{{CONFIRMED_PACKAGE_VERSION}}`
- `{{ASSET_SHA256_TABLE}}`

## 1. `icu_ext` (`text-search`, upstream `dverite/icu_ext` `v1.11.0`, `PG15-19`)

### Catalog Intro (EN)
`icu_ext` exposes additional ICU functions (normalization, transliteration, collation inspection, and Unicode properties) to SQL for PostgreSQL on Windows x64, packaged by pgextwin as an unofficial build.

### Catalog Intro (JA)
`icu_ext` は、Unicode 正規化・音訳・照合順序の確認・Unicode プロパティ取得などの ICU 機能を SQL から利用できる PostgreSQL 拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### Limitation Notes (EN)
No `shared_preload_libraries` entry is required; enable with `CREATE EXTENSION icu_ext;`. Built from unmodified upstream `v1.11.0` source. Links against the ICU 77.1 runtime libraries bundled with PostgreSQL on Windows (`icuuc77.dll`, `icuin77.dll`) and does not redistribute ICU DLLs (ICU 77.1 headers and import libraries are used at build time only under Unicode License v3).

### Limitation Notes (JA)
`shared_preload_libraries` の設定は不要で、`CREATE EXTENSION icu_ext;` で有効化できます。上流 `v1.11.0` ソースを未改変のままビルドしています。実行時は Windows 版 PostgreSQL に同梱される ICU 77.1 ランタイム（`icuuc77.dll`・`icuin77.dll`）をリンクし、ICU DLL 本体の再配布は行いません（ビルド時のみ Unicode License v3 の ICU 77.1 ヘッダ・インポートライブラリを使用）。

### Short Release Note (EN)
Draft release note (`{{RELEASE_DATE_UTC}}`): `icu_ext` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `v1.11.0`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned for inclusion as an unmodified upstream build linking PostgreSQL-bundled ICU runtime libraries without redistributing ICU DLLs. Checksums (`{{ASSET_SHA256_TABLE}}`) and full details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.

### Short Release Note (JA)
公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `icu_ext`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `v1.11.0`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、上流未改変・PostgreSQL 同梱 ICU ランタイム動的リンク構成（ICU DLL 非再配布）で収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

## 2. `hll` (`analytics`, upstream `citusdata/postgresql-hll` `v2.21`, `PG15-19`)

### Catalog Intro (EN)
`hll` adds the HyperLogLog probabilistic data type and functions for fast, compact approximate distinct-count estimation in PostgreSQL on Windows x64, packaged by pgextwin as an unofficial build.

### Catalog Intro (JA)
`hll` は、高速かつ省メモリに近似ユニーク件数（distinct count）を推定する HyperLogLog データ型と関数群を追加する PostgreSQL 拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### Limitation Notes (EN)
No `shared_preload_libraries` entry is required; enable with `CREATE EXTENSION hll;`. Built from unmodified upstream `v2.21` C/C++ source under Apache-2.0 (bundled `MurmurHash3` by Austin Appleby is public domain), using Windows build compatibility shims (`byteswap.h`, `MurmurHash3.h`, `windows-compat.h`) and `hll--2.14--2.15.sql` `IFPARALLEL` expansion only.

### Limitation Notes (JA)
`shared_preload_libraries` の設定は不要で、`CREATE EXTENSION hll;` で有効化できます。Apache-2.0 の上流 `v2.21` ソース本体は未改変（同梱 `MurmurHash3` はパブリックドメイン）で、Windows ビルド互換シム（`byteswap.h`・`MurmurHash3.h`・`windows-compat.h`）および `hll--2.14--2.15.sql` の `IFPARALLEL` 展開のみを使用しています。

### Short Release Note (EN)
Draft release note (`{{RELEASE_DATE_UTC}}`): `hll` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `v2.21`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned for inclusion under Apache-2.0 using unmodified upstream source with Windows build compatibility shims. Checksums (`{{ASSET_SHA256_TABLE}}`) and full details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.

### Short Release Note (JA)
公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `hll`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `v2.21`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、Apache-2.0 の上流未改変ソースと Windows ビルド互換シム構成で収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

## 3. `pg_hashids` (`utilities`, upstream `iCyberon/pg_hashids` `v1.2.1`, `PG15-19`)

### Catalog Intro (EN)
`pg_hashids` provides SQL functions to encode integer IDs into short, URL-friendly Hashids strings and decode them back in PostgreSQL on Windows x64, packaged by pgextwin as an unofficial build.

### Catalog Intro (JA)
`pg_hashids` は、整数 ID を短縮・URL 向け文字列（Hashids）へ双方向エンコード／デコードする SQL 関数を提供する PostgreSQL 拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### Limitation Notes (EN)
No `shared_preload_libraries` entry is required; enable with `CREATE EXTENSION pg_hashids;`. Applies a Windows memory-allocation fix in `pg_hashids.c` (`palloc(bytes_encoded + VARHDRSZ)` at both encode sites) to prevent heap corruption on Windows. Licensed under MIT (including bundled `hashids.c` 1.1.3 under MIT).

### Limitation Notes (JA)
`shared_preload_libraries` の設定は不要で、`CREATE EXTENSION pg_hashids;` で有効化できます。Windows 環境でのヒープ破壊を防ぐため、`pg_hashids.c` の 2 箇所のエンコード処理へ `palloc(bytes_encoded + VARHDRSZ)` のメモリ確保修正を適用しています。MIT ライセンス（同梱 `hashids.c` 1.1.3 も MIT）です。

### Short Release Note (EN)
Draft release note (`{{RELEASE_DATE_UTC}}`): `pg_hashids` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `v1.2.1`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned for inclusion under MIT with pgextwin's Windows `VARHDRSZ` allocation fix in `pg_hashids.c`. Checksums (`{{ASSET_SHA256_TABLE}}`) and full details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.

### Short Release Note (JA)
公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `pg_hashids`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `v1.2.1`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、MIT ライセンスおよび `pg_hashids.c` の Windows `VARHDRSZ` 確保修正付きで収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

## 4. `sqlite_fdw` (`fdw`, upstream `pgspider/sqlite_fdw` `v2.5.0`, `PG15-19`)

### Catalog Intro (EN)
`sqlite_fdw` is a Foreign Data Wrapper that allows PostgreSQL on Windows x64 to query and manipulate external SQLite database files directly via SQL, packaged by pgextwin as an unofficial build.

### Catalog Intro (JA)
`sqlite_fdw` は、外部の SQLite データベースファイルを PostgreSQL から SQL で直接参照・操作できる Foreign Data Wrapper 拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### Limitation Notes (EN)
No `shared_preload_libraries` entry is required; enable with `CREATE EXTENSION sqlite_fdw;`. Upstream `v2.5.0` lists PostgreSQL 13–17, so pgextwin applies `patches/pg18-api.patch` for PostgreSQL 18 API compatibility. Statically links SQLite 3.46.0 amalgamation (public domain), so no external `sqlite3.dll` is required at runtime; source archives (`sqlite_fdw-2.5.0-source.zip` and SQLite 3.46.0 amalgamation) are bundled under `source/`.

### Limitation Notes (JA)
`shared_preload_libraries` の設定は不要で、`CREATE EXTENSION sqlite_fdw;` で有効化できます。上流 `v2.5.0` の記載対象は PostgreSQL 13–17 のため、PostgreSQL 18 API 互換パッチ（`patches/pg18-api.patch`）を適用しています。SQLite 3.46.0 アマルガメーション（パブリックドメイン）を静的リンクしているため実行時の外部 `sqlite3.dll` は不要で、ソースアーカイブは `source/` 配下に同梱します。

### Short Release Note (EN)
Draft release note (`{{RELEASE_DATE_UTC}}`): `sqlite_fdw` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `v2.5.0`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned for inclusion with `patches/pg18-api.patch` and statically linked SQLite 3.46.0 amalgamation (no runtime `sqlite3.dll` dependency). Checksums (`{{ASSET_SHA256_TABLE}}`) and full details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.

### Short Release Note (JA)
公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `sqlite_fdw`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `v2.5.0`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、`patches/pg18-api.patch` 適用および SQLite 3.46.0 静的リンク構成（実行時 `sqlite3.dll` 不要）で収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

## 5. `pg_graphql` (`networking`, upstream `supabase/pg_graphql` `v1.6.3`, `PG15-18`)

### Catalog Intro (EN)
`pg_graphql` adds GraphQL support inside PostgreSQL by reflecting database schemas into a GraphQL schema and resolving queries via SQL on Windows x64, packaged by pgextwin as an unofficial build.

### Catalog Intro (JA)
`pg_graphql` は、PostgreSQL のデータベーススキーマを GraphQL スキーマへ反映し、SQL 経由で GraphQL クエリを実行できる拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### Limitation Notes (EN)
No `shared_preload_libraries` entry is required; enable with `CREATE EXTENSION pg_graphql;`. Built with `pgrx 0.19.2` / Rust `1.96.0` under Apache-2.0 (with `THIRD_PARTY_NOTICES.txt` covering Rust crate dependencies). Currently scoped to PostgreSQL 15–18; PostgreSQL 19 support is pending formal release confirmation.

### Limitation Notes (JA)
`shared_preload_libraries` の設定は不要で、`CREATE EXTENSION pg_graphql;` で有効化できます。Apache-2.0 ライセンスの下、`pgrx 0.19.2` / Rust `1.96.0` でビルドし、Rust クレート依存関係は `THIRD_PARTY_NOTICES.txt` に収録します。現時点の対象は PostgreSQL 15–18 で、PostgreSQL 19 対応は正式リリース確定待ちです。

### Short Release Note (EN)
Draft release note (`{{RELEASE_DATE_UTC}}`): `pg_graphql` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `v1.6.3`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned for inclusion under Apache-2.0, built with `pgrx 0.19.2` / Rust `1.96.0` (scoped to PostgreSQL 15–18 pending PG19 confirmation). Checksums (`{{ASSET_SHA256_TABLE}}`) and full details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.

### Short Release Note (JA)
公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `pg_graphql`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `v1.6.3`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、Apache-2.0・`pgrx 0.19.2` / Rust `1.96.0` ビルド構成（PostgreSQL 15–18 対象、PG19 は確定待ち）で収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

## 6. `pg_jsonschema` (`data-types`, upstream `supabase/pg_jsonschema` `v0.3.4`, `PG15-18`)

### Catalog Intro (EN)
`pg_jsonschema` provides SQL functions for validating `json` and `jsonb` documents against JSON Schema specifications in PostgreSQL on Windows x64, packaged by pgextwin as an unofficial build.

### Catalog Intro (JA)
`pg_jsonschema` は、PostgreSQL の `json`・`jsonb` データを JSON Schema 仕様に基づいて検証する SQL 関数を提供する拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### Limitation Notes (EN)
No `shared_preload_libraries` entry is required; enable with `CREATE EXTENSION pg_jsonschema;`. Built from unmodified upstream `v0.3.4` source with `pgrx 0.16.1` / Rust `1.96.0` under Apache-2.0. **PostgreSQL 15–18 only**: PostgreSQL 19 is unsupported upstream while `pgrx =0.16.1` remains pinned.

### Limitation Notes (JA)
`shared_preload_libraries` の設定は不要で、`CREATE EXTENSION pg_jsonschema;` で有効化できます。Apache-2.0 の上流 `v0.3.4` 未改変ソースを `pgrx 0.16.1` / Rust `1.96.0` でビルドしています。**PostgreSQL 15–18 限定**: 上流が `pgrx =0.16.1` 固定のため PostgreSQL 19 は非対応です。

### Short Release Note (EN)
Draft release note (`{{RELEASE_DATE_UTC}}`): `pg_jsonschema` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `v0.3.4`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned for inclusion under Apache-2.0 for PostgreSQL 15–18 only (PostgreSQL 19 unsupported upstream under pinned `pgrx =0.16.1`). Checksums (`{{ASSET_SHA256_TABLE}}`) and full details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.

### Short Release Note (JA)
公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `pg_jsonschema`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `v0.3.4`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、Apache-2.0・PostgreSQL 15–18 限定構成（上流 `pgrx =0.16.1` 固定のため PG19 非対応）で収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。
