# 着地バッチ6拡張 カタログ紹介・制約注記・リリースノート短文（EN/JA 公開前ドラフト）

> **[DRAFT — Pre-Publication Direct Input / 公開前ドラフト]**
> 本ファイルは集中着地方針に基づく**着地バッチ6拡張（`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity`・`pg_jieba`・`zhparser`・`vectorscale`）のみ**を対象に、正式 `build`/`catalog` 適用へそのまま使える「カタログ紹介・制約注記・リリースノート短文」を EN/JA でまとめた**公開前ドラフト入力**です。
> **正式収録・正式公開・署名・マージ・上流送信・リポジトリ作成／改名／公開化／削除は未実施です（`unpublished: true`）。**
> - **`pg_uuidv7` 必須条件**: MPL-2.0 対応ソース ZIP（`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`）の配置・同梱が公開前に必須です。
> - **`vectorscale` 必須条件**: 恒久集約 NOTICE（`THIRD_PARTY_NOTICES.txt`）の完成が公開前必須条件です。未了の間は公開済みとして扱いません。

## 1. 既存PR照合・重複回避（Read-Only・`NOTICE`/`packageInfo` は再掲しない）

| 拡張 | 既存 `NOTICE`/`packageInfo` PR（HEAD） | 上流 / 参照版 | 確認済み PG 枠 | 公開前条件 |
| --- | --- | --- | --- | --- |
| `pg_stat_kcache` | `#1931` (`ab6547da8d2a008811548d3ece404af0307517cb`) | `powa-team/pg_stat_kcache` `REL2_3_2`（`2.3.2`） | PG15–19 | なし（正式ビルド・署名待ち） |
| `pg_uuidv7` | `#1931` (`ab6547da8d2a008811548d3ece404af0307517cb`) | `fboulnois/pg_uuidv7` `v1.8.0`（`1.8.0`） | PG15–19 | **MPL-2.0 対応ソース ZIP 配置必須** |
| `pg_similarity` | `#1928` (`07397738274ed41d3bb7dbc814c7ae110210cd65`) | `eulerto/pg_similarity` `master`（`1.0`） | PG15–19 | なし（正式ビルド・署名待ち） |
| `pg_jieba` | `#1933` (`b9e79df49139e8036ec0f6396bf81e0f62592564`) | `jaiminpan/pg_jieba` `v2.0.1`（control `1.1.0`） | PG15–19 | なし（正式ビルド・署名待ち） |
| `zhparser` | `#1933` (`b9e79df49139e8036ec0f6396bf81e0f62592564`) | `amutu/zhparser` `v2.3`（`2.3`） | PG15–19 | なし（正式ビルド・署名待ち） |
| `vectorscale` | `#1932` (`7655e74cc1d2eba6b4c7315a17e7997d90fffff8`) | `timescale/pgvectorscale` `0.9.1` | PG15–18（PG19 非対応） | **恒久集約 NOTICE 完成が公開前条件** |

- 関連参照: `#1925`（HEAD `88ffe17aecc05cc26be5c993c52dca16287455ea`）の承認16件サマリと整合。`NOTICE` / `packageInfo` 本文は上記既存 PR に正本があるため本 PR では重複収録しません。

## 2. 未確定値プレースホルダ一覧（公開時に真正値へ差し替え・捏造禁止）

- `{{RELEASE_DATE_UTC}}`: 正式公開日（UTC）
- `{{RELEASE_TAG_URL}}`: 各拡張の正式リリースページ URL
- `{{CATALOG_PAGE_URL_EN}}` / `{{CATALOG_PAGE_URL_JA}}`: 各拡張のカタログ詳細ページ URL（EN/JA）
- `{{CONFIRMED_PG_MAJORS}}`: 最終配布対象として確定した PostgreSQL メジャー一覧
- `{{CONFIRMED_PACKAGE_VERSION}}`: 最終採用パッケージ版・`packagingRevision`
- `{{ASSET_SHA256_TABLE}}`: 配布 ZIP 各フレームの確定 SHA-256

---

## 3. `pg_stat_kcache`（`monitoring`）

### カタログ紹介（EN / JA）
- **EN**: `pg_stat_kcache` extends `pg_stat_statements` query metrics with operating-system CPU and I/O counters for PostgreSQL on Windows x64, packaged by pgextwin as an unofficial build.
- **JA**: `pg_stat_kcache` は、`pg_stat_statements` のクエリ統計へ OS レベルの CPU・I/O 統計を補完する PostgreSQL 拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### 制約注記（EN / JA）
- **EN**: Requires `shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'` and a PostgreSQL restart before running `CREATE EXTENSION pg_stat_kcache CASCADE;`. On Windows, `reads`/`writes` reflect process I/O transfer bytes (including OS-cache reads) rather than Linux physical block I/O; with PostgreSQL 18+ default `io_method=worker`, heap reads by AIO workers are not attributed to the query backend (`exec_reads` may be 0; attributed under `io_method=sync`). The counters `minflts`, `majflts`, `nswaps`, `msgsnds`, `msgrcvs`, `nsignals`, `nvcsws`, and `nivcsws` are `NULL` on Windows.
- **JA**: `CREATE EXTENSION pg_stat_kcache CASCADE;` の前に `shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'` の設定と PostgreSQL の再起動が必要です。Windows では `reads`/`writes` は OS キャッシュ読み込みを含むプロセス I/O 転送バイト数であり、Linux の物理ブロック I/O とは直接比較できません。また PostgreSQL 18 以降の既定 `io_method=worker` では AIO ワーカー実行のヒープ読み込みがクエリバックエンドに計上されません（`exec_reads` が 0 の場合あり。`io_method=sync` では計上）。`minflts`・`majflts`・`nswaps`・`msgsnds`・`msgrcvs`・`nsignals`・`nvcsws`・`nivcsws` は Windows では `NULL` です。

### リリースノート短文（EN / JA — 公開前ドラフト）
- **EN**: Draft release note (`{{RELEASE_DATE_UTC}}`): `pg_stat_kcache` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `REL2_3_2`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned for inclusion with pgextwin's Windows I/O transfer-byte counter support and `pgsk_counters_hook` linkage fix. Checksums (`{{ASSET_SHA256_TABLE}}`) and full details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.
- **JA**: 公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `pg_stat_kcache`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `REL2_3_2`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、Windows I/O 転送バイト数計測対応および `pgsk_counters_hook` リンケージ修正付きで収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

---

## 4. `pg_uuidv7`（`data-types` — MPL-2.0 対応ソース ZIP 必須）

### カタログ紹介（EN / JA）
- **EN**: `pg_uuidv7` adds functions for generating time-ordered UUIDv7 values in PostgreSQL on Windows x64 under MPL-2.0, packaged by pgextwin as an unofficial build.
- **JA**: `pg_uuidv7` は、PostgreSQL で時系列順の UUIDv7 値を生成する関数を提供する MPL-2.0 ライセンスの拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### 制約注記（EN / JA）
- **EN**: No `shared_preload_libraries` entry is required; enable with `CREATE EXTENSION pg_uuidv7;`. Mandatory MPL-2.0 pre-publication condition: the corresponding source archive (`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`) must be placed in and distributed with the release package before public release. Uses a minimal Windows clock compatibility shim (`timespec_get`) without modifying upstream source files.
- **JA**: `shared_preload_libraries` の設定は不要で、`CREATE EXTENSION pg_uuidv7;` で有効化できます。**MPL-2.0 必須条件**: 公開前に、対応ソース ZIP（`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`）のパッケージへの配置・同梱が必須です。上流ソース自体は未改変で、Windows 向け最小互換シム（`timespec_get`）のみを使用しています。

### リリースノート短文（EN / JA — 公開前ドラフト）
- **EN**: Draft release note (`{{RELEASE_DATE_UTC}}`, pending mandatory MPL-2.0 source archive placement): `pg_uuidv7` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `v1.8.0`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is prepared for inclusion under MPL-2.0 with `SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip` required alongside the binary package. Checksums (`{{ASSET_SHA256_TABLE}}`) and release links will be finalized at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.
- **JA**: 公開前リリースノート（`{{RELEASE_DATE_UTC}}`、MPL-2.0 対応ソース ZIP 配置必須）: `pg_uuidv7`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `v1.8.0`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、MPL-2.0 要件の `SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip` 同梱を必須条件として収録準備しています。チェックサム（`{{ASSET_SHA256_TABLE}}`）および公開 URL は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` で確定します。

---

## 5. `pg_similarity`（`text-search`）

### カタログ紹介（EN / JA）
- **EN**: `pg_similarity` provides SQL functions and operators for computing string similarity metrics (including qgram, block, and GIN-indexed similarity search) on Windows x64, packaged by pgextwin as an unofficial build.
- **JA**: `pg_similarity` は、qgram・block や GIN インデックス連携を含む各種文字列類似度関数・演算子を提供する PostgreSQL 拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### 制約注記（EN / JA）
- **EN**: No `shared_preload_libraries` entry is required; enable with `CREATE EXTENSION pg_similarity;`. Built from pinned upstream `master` (not the older `pg_similarity_1_0` tag) with the qgram empty/one-character and GIN scan consistency fix; existing `gin_similarity_ops` indexes built without this patch must be `REINDEX`ed. Known limitations: tokenization is case-sensitive (`block('EULER', 'euler') = 0` because `PGS_IGNORE_CASE` does not reach `tokenizer.c`), and non-ASCII text is tokenized byte-by-byte in UTF-8 (identical strings score `1`, single differing Japanese characters score `0.4` under qgram).
- **JA**: `shared_preload_libraries` は不要で、`CREATE EXTENSION pg_similarity;` で有効化できます。旧 `pg_similarity_1_0` タグではなく上流 `master` を基に、空文字・1文字入力時の qgram 処理および GIN スキャン結果一致パッチを適用しているため、未パッチ版で作成した既存の `gin_similarity_ops` インデックスは `REINDEX` が必要です。既知の制約として、トークン化は大文字・小文字を区別します（`PGS_IGNORE_CASE` が `tokenizer.c` に到達しないため `block('EULER', 'euler') = 0`）。また非 ASCII 文字列は UTF-8 バイト単位で処理されます（同一文字列は `1`、異なる日本語1文字同士の qgram は `0.4`）。

### リリースノート短文（EN / JA — 公開前ドラフト）
- **EN**: Draft release note (`{{RELEASE_DATE_UTC}}`): `pg_similarity` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `master`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned for inclusion with the qgram/GIN consistency patch and documented case-sensitivity/UTF-8 limitations. Checksums (`{{ASSET_SHA256_TABLE}}`) and details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.
- **JA**: 公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `pg_similarity`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `master`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、qgram/GIN 整合性修正パッチおよび大文字小文字区別・UTF-8 仕様の注記付きで収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

---

## 6. `pg_jieba`（`text-search`）

### カタログ紹介（EN / JA）
- **EN**: `pg_jieba` brings Chinese full-text segmentation to PostgreSQL via `cppjieba`, bundling standard UTF-8 dictionary files under `share/tsearch_data/` for Windows x64 as an unofficial pgextwin build.
- **JA**: `pg_jieba` は `cppjieba` をベースに中国語テキストの分かち書き・全文検索を提供する PostgreSQL 拡張機能です。標準の UTF-8 辞書ファイルを `share/tsearch_data/` へ同梱した pgextwin 非公式 Windows x64 パッケージです。

### 制約注記（EN / JA）
- **EN**: No `shared_preload_libraries` entry is required; copy `lib/`, `share/extension/`, and `share/tsearch_data/` files into the PostgreSQL installation before running `CREATE EXTENSION pg_jieba;`. Includes a Windows heap allocation fix in `jieba_lextype()` (`palloc(sizeof(LexDescr) * (size + 1))`) and bundles BSD-3-Clause (`pg_jieba`) plus MIT notices (`cppjieba`, `limonp`, and `jieba` dictionaries).
- **JA**: `shared_preload_libraries` は不要ですが、`CREATE EXTENSION pg_jieba;` の前に `lib/`・`share/extension/`・`share/tsearch_data/` の各ファイルを PostgreSQL ディレクトリへ配置してください。Windows ヒープ破損を防ぐ `jieba_lextype()` 確保サイズ修正パッチを適用しており、BSD-3-Clause（`pg_jieba`）および MIT（`cppjieba`・`limonp`・`jieba` 辞書）の各ライセンス通知を同梱します。

### リリースノート短文（EN / JA — 公開前ドラフト）
- **EN**: Draft release note (`{{RELEASE_DATE_UTC}}`): `pg_jieba` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `v2.0.1` / control `1.1.0`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned for inclusion with bundled UTF-8 dictionaries and the `jieba_lextype` Windows heap fix. Checksums (`{{ASSET_SHA256_TABLE}}`) and details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.
- **JA**: 公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `pg_jieba`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `v2.0.1` / control `1.1.0`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、標準 UTF-8 辞書同梱および `jieba_lextype` ヒープ修正パッチ付きで収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

---

## 7. `zhparser`（`text-search`）

### カタログ紹介（EN / JA）
- **EN**: `zhparser` provides a Chinese full-text search parser for PostgreSQL powered by statically linked SCWS 1.2.3, bundling `dict.utf8.xdb` and `rules.utf8.ini` under `share/tsearch_data/` for Windows x64 as an unofficial pgextwin build.
- **JA**: `zhparser` は静的リンクされた SCWS 1.2.3 を用いて中国語テキストの全文検索パースを行う PostgreSQL 拡張機能です。`dict.utf8.xdb` および `rules.utf8.ini` を `share/tsearch_data/` へ同梱した pgextwin 非公式 Windows x64 パッケージです。

### 制約注記（EN / JA）
- **EN**: No `shared_preload_libraries` entry is required; copy `lib/zhparser.dll`, `share/extension/*`, and `share/tsearch_data/*` into the PostgreSQL installation before running `CREATE EXTENSION zhparser;`. Bundles notices for PostgreSQL License (`zhparser`), BSD-3-Clause (SCWS 1.2.3), and the PHP License v3.01 / University of Washington notices present in `libscws/lock.c`.
- **JA**: `shared_preload_libraries` は不要ですが、`CREATE EXTENSION zhparser;` の前に `lib/zhparser.dll`・`share/extension/*`・`share/tsearch_data/*` を PostgreSQL ディレクトリへ配置してください。PostgreSQL License（`zhparser`）、BSD-3-Clause（SCWS 1.2.3）、および `libscws/lock.c` に含まれる PHP License v3.01 / University of Washington の各通知を同梱します。

### リリースノート短文（EN / JA — 公開前ドラフト）
- **EN**: Draft release note (`{{RELEASE_DATE_UTC}}`): `zhparser` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `v2.3` with statically linked SCWS `1.2.3`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64) is planned for inclusion with bundled `dict.utf8.xdb` and `rules.utf8.ini`. Checksums (`{{ASSET_SHA256_TABLE}}`) and details will be posted at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.
- **JA**: 公開前リリースノート（`{{RELEASE_DATE_UTC}}`）: `zhparser`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `v2.3`・SCWS `1.2.3` 静的リンク、PostgreSQL `{{CONFIRMED_PG_MAJORS}}` Windows x64）を、`dict.utf8.xdb`・`rules.utf8.ini` 同梱で収録予定です。チェックサム（`{{ASSET_SHA256_TABLE}}`）および詳細は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` に掲載予定です。

---

## 8. `vectorscale`（`vector` — 恒久集約 NOTICE 完成が公開前条件）

### カタログ紹介（EN / JA）
- **EN**: `vectorscale` complements `pgvector` with high-performance indexing and search designed for large-scale vector workloads on Windows x64, prepared by pgextwin as an unofficial build.
- **JA**: `vectorscale` は `pgvector` と連携し、大規模ベクトルデータ向けのインデックスおよび検索機能を提供する PostgreSQL 拡張機能です（pgextwin による非公式 Windows x64 パッケージ）。

### 制約注記（EN / JA）
- **EN**: Requires `pgvector` (extension `vector`) installed on the target PostgreSQL instance; no `shared_preload_libraries` entry is required, and it is enabled with `CREATE EXTENSION vectorscale CASCADE;`. Supported on PostgreSQL 15–18 only (PostgreSQL 19 is unsupported upstream while `pgrx =0.16.1` is pinned). Mandatory pre-publication condition: completion of the permanent aggregate third-party NOTICE (`THIRD_PARTY_NOTICES.txt`) is required before public release; do not treat or announce this package as published until that NOTICE is complete.
- **JA**: 対象 PostgreSQL インスタンスへの `pgvector`（`vector` 拡張）の導入が必須です。`shared_preload_libraries` は不要で、`CREATE EXTENSION vectorscale CASCADE;` で有効化できます。対応範囲は PostgreSQL 15〜18 のみです（上流が `pgrx =0.16.1` 固定のため PostgreSQL 19 は非対応）。**公開前必須条件**: 恒久集約 NOTICE（`THIRD_PARTY_NOTICES.txt`）の完成が公開前に必須であり、未了の間は公開済みとして扱わないでください。

### リリースノート短文（EN / JA — 公開前ドラフト）
- **EN**: Draft release note (`{{RELEASE_DATE_UTC}}`, pending permanent aggregate NOTICE completion): `vectorscale` (`{{CONFIRMED_PACKAGE_VERSION}}`, upstream `0.9.1`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` within PG15–18 Windows x64) is prepared for inclusion subject to completing `THIRD_PARTY_NOTICES.txt` before public release. Checksums (`{{ASSET_SHA256_TABLE}}`) and release links will be finalized at `{{CATALOG_PAGE_URL_EN}}` and `{{RELEASE_TAG_URL}}`.
- **JA**: 公開前リリースノート（`{{RELEASE_DATE_UTC}}`、恒久集約 NOTICE 完成待ち）: `vectorscale`（`{{CONFIRMED_PACKAGE_VERSION}}`、上流 `0.9.1`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`［PG15–18 枠］Windows x64）を、公開前の `THIRD_PARTY_NOTICES.txt` 完成を条件として収録準備しています。チェックサム（`{{ASSET_SHA256_TABLE}}`）および公開 URL は `{{CATALOG_PAGE_URL_JA}}`・`{{RELEASE_TAG_URL}}` で確定します。
