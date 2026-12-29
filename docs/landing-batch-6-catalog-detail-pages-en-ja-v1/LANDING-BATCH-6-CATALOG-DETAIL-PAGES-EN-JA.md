# Landing Batch 6 — Catalog Detail Page Direct Input (EN / JA)

> **[DRAFT — Pre-Publication Direct Input] Catalog detail page copy for the first 6 extensions. Not formally included or published.**
> **【ドラフト — 公開前直接入力】先行6拡張のカタログ詳細ページ用文面です。正式収録・正式公開は未実施です。**

## Draft Guard & Companion References

- `status: PRE_PUBLICATION_DRAFT`
- `unpublished: true`
- `formalInclusion: false`
- `formalPublication: false`
- `signed: false`
- `mergeExecuted: false`
- `dispatchExecuted: false`
- `upstreamContactExecuted: false`
- **Extends without duplicating**: `#1935` (landing batch 6 intro/limitations/releaseNoteShort), `#1937` / `#1938` (remaining 10 extensions), `#1940` (Website top & 1-line catalog list).

## Unconfirmed Placeholders

- `{{CONFIRMED_PACKAGE_VERSION}}`
- `{{CONFIRMED_PG_MAJORS}}`
- `{{RELEASE_DATE_UTC}}`
- `{{RELEASE_TAG_URL}}`
- `{{CATALOG_DETAIL_URL_EN}}`
- `{{CATALOG_DETAIL_URL_JA}}`
- `{{ASSET_SHA256_TABLE}}`

## 1. `pg_stat_kcache` (`monitoring`, upstream `REL2_3_2`)

### Detailed Description (EN / JA)
- **EN**: `pg_stat_kcache` pairs with `pg_stat_statements` to attribute operating-system CPU time and I/O transfer activity directly to normalized SQL statements on PostgreSQL for Windows x64. This unofficial pgextwin package (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) brings Windows I/O transfer-byte counter support and `pgsk_counters_hook` linkage fixes to query-level diagnostics. Final release metadata, checksums (`{{ASSET_SHA256_TABLE}}`), and download links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `pg_stat_kcache` は `pg_stat_statements` と連携し、正規化された SQL クエリ単位で OS レベルの CPU 時間および I/O 転送量を可視化する Windows x64 向け PostgreSQL 監視拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）では、Windows のプロセス I/O 転送バイト数計測対応および `pgsk_counters_hook` リンケージ修正を組み込んでいます。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Separating CPU-bound SQL statements from I/O-heavy queries during Windows PostgreSQL tuning.
  - Tracking per-query user/system CPU time alongside `pg_stat_statements` execution counters.
  - Detecting sudden shifts in OS-level I/O transfer bytes after schema or query-plan changes.
- **JA**:
  - Windows 上の PostgreSQL チューニングにおける CPU 負荷型クエリと I/O 負荷型クエリの切り分け。
  - `pg_stat_statements` の実行統計と併せたクエリ単位のユーザー／システム CPU 時間の継続監視。
  - スキーマ変更や実行計画変化に伴う OS レベル I/O 転送量の急増検知。

### Constraints & Notes (EN / JA)
- **EN**: On Windows, `reads` and `writes` report process I/O transfer bytes (including OS file-cache hits) rather than Linux physical block I/O, and counters `minflts`, `majflts`, `nswaps`, `msgsnds`, `msgrcvs`, `nsignals`, `nvcsws`, and `nivcsws` return `NULL`. Under PostgreSQL 18+ default `io_method=worker`, asynchronous heap reads performed by AIO workers are not attributed to the query backend (`exec_reads` may appear as `0`, whereas `io_method=sync` attributes them).
- **JA**: Windows 環境では `reads`・`writes` は OS キャッシュ読み込みを含むプロセス I/O 転送バイト数となり、Linux の物理ブロック I/O とは基準が異なります。また `minflts`・`majflts`・`nswaps`・`msgsnds`・`msgrcvs`・`nsignals`・`nvcsws`・`nivcsws` は `NULL` を返します。PostgreSQL 18 以降の既定 `io_method=worker` では AIO ワーカーによるヒープ読み込みがクエリバックエンドに計上されません（`exec_reads` が 0 となる場合あり。`io_method=sync` では計上）。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION pg_stat_kcache CASCADE;`
- **EN**: `CREATE EXTENSION pg_stat_kcache CASCADE;` example is applicable only after setting `shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'` in `postgresql.conf` and restarting PostgreSQL.
- **JA**: `CREATE EXTENSION pg_stat_kcache CASCADE;` の実行例が適用可能です（実行前に `postgresql.conf` へ `shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache'` を設定し、PostgreSQL を再起動してください）。

## 2. `pg_uuidv7` (`data-types`, upstream `v1.8.0`)

### Detailed Description (EN / JA)
- **EN**: `pg_uuidv7` provides SQL functions for generating and inspecting RFC-aligned, time-ordered UUIDv7 identifiers on PostgreSQL for Windows x64. This unofficial pgextwin package (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) compiles unmodified upstream `v1.8.0` source with a minimal Windows `timespec_get` clock shim under MPL-2.0. Final checksums (`{{ASSET_SHA256_TABLE}}`) and release links (`{{RELEASE_TAG_URL}}`) will be populated on `{{RELEASE_DATE_UTC}}`.
- **JA**: `pg_uuidv7` は、時系列ソート可能な UUIDv7 識別子を PostgreSQL 内で生成・変換する SQL 関数を提供する Windows x64 向け拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）は、MPL-2.0 の上流 `v1.8.0` ソースを未改変のまま最小の Windows 時刻シム（`timespec_get`）でビルドしています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Using time-ordered UUIDv7 primary keys to reduce B-tree index fragmentation compared with random UUIDv4.
  - Generating UUIDv7 values consistently across PostgreSQL 15–19, including majors prior to PostgreSQL 18.
  - Extracting embedded timestamps or converting between timestamps and UUIDv7 boundaries in SQL.
- **JA**:
  - ランダムな UUIDv4 と比較して B-tree インデックス断片化を抑えやすい時系列順主キーの生成。
  - PostgreSQL 18 未満を含む複数メジャー間での一貫した UUIDv7 生成関数の利用。
  - SQL 上での UUIDv7 からのタイムスタンプ抽出や時刻境界値との相互変換。

### Constraints & Notes (EN / JA)
- **EN**: Mandatory MPL-2.0 distribution requirement: the corresponding source archive (`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`) must be bundled and distributed alongside the binary package before publication. Upstream source files are unmodified; only a minimal Windows clock compatibility shim (`timespec_get`) is used at build time.
- **JA**: **MPL-2.0 必須条件**: 公開前に、対応ソース ZIP（`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`）をバイナリパッケージへ同梱・配布する必要があります。上流ソース自体は未改変で、ビルド時のみ最小の Windows 時刻互換シム（`timespec_get`）を使用しています。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION pg_uuidv7;`
- **EN**: `CREATE EXTENSION pg_uuidv7;` example is directly applicable with no `shared_preload_libraries` configuration or server restart required.
- **JA**: `shared_preload_libraries` の設定やサーバ再起動は不要で、`CREATE EXTENSION pg_uuidv7;` の実行例をそのまま適用できます。

## 3. `pg_similarity` (`text-search`, upstream `master`)

### Detailed Description (EN / JA)
- **EN**: `pg_similarity` adds a broad collection of string similarity functions, operators, and GIN operator classes (including qgram and block metrics) for fuzzy matching inside PostgreSQL on Windows x64. This unofficial pgextwin build (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) tracks pinned upstream `master` with a qgram empty/single-character and GIN scan consistency patch. Final checksums (`{{ASSET_SHA256_TABLE}}`) and release links (`{{RELEASE_TAG_URL}}`) will be finalized on `{{RELEASE_DATE_UTC}}`.
- **JA**: `pg_similarity` は、qgram や block を含む多彩な文字列類似度関数・演算子および GIN 演算子クラスを提供する Windows x64 向け PostgreSQL 拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）は上流 `master` 固定コミットを基に、空文字・1文字入力時の qgram 処理および GIN スキャン整合性パッチを適用しています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Fuzzy text lookup, typo tolerance, and record deduplication using multiple similarity algorithms in SQL.
  - Accelerating threshold-based similarity predicates via `gin_similarity_ops` indexes.
  - Comparing algorithmic scores (such as qgram, Jaccard, cosine, or Levenshtein-based metrics) within one extension.
- **JA**:
  - 表記揺れ・誤入力を許容するあいまい検索や名寄せ・重複候補抽出の SQL 実装。
  - `gin_similarity_ops` を用いた閾値付き類似度検索のインデックス高速化。
  - qgram・Jaccard・コサインなど複数アルゴリズムの類似度スコア比較。

### Constraints & Notes (EN / JA)
- **EN**: Existing `gin_similarity_ops` indexes created with unpatched builds must be rebuilt using `REINDEX` after upgrading to this build. Tokenization is case-sensitive (`block('EULER', 'euler') = 0` because `PGS_IGNORE_CASE` does not reach `tokenizer.c`), and non-ASCII strings are tokenized byte-by-byte in UTF-8 (identical strings return `1`, while single differing Japanese characters score `0.4` under qgram).
- **JA**: 未パッチ版で作成した既存の `gin_similarity_ops` インデックスは、本ビルド導入後に `REINDEX` が必要です。既知の仕様・制約として、トークン化は大文字・小文字を区別します（`PGS_IGNORE_CASE` が `tokenizer.c` へ到達しないため `block('EULER', 'euler') = 0`）。また非 ASCII 文字列は UTF-8 バイト単位で分割されます（同一文字列は `1`、異なる日本語1文字同士の qgram は `0.4`）。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION pg_similarity;`
- **EN**: `CREATE EXTENSION pg_similarity;` example is directly applicable with no `shared_preload_libraries` entry required.
- **JA**: `shared_preload_libraries` の設定は不要で、`CREATE EXTENSION pg_similarity;` の実行例をそのまま適用できます。

## 4. `pg_jieba` (`text-search`, upstream `v2.0.1`)

### Detailed Description (EN / JA)
- **EN**: `pg_jieba` integrates the `cppjieba` Chinese word segmentation engine into PostgreSQL full-text search on Windows x64, enabling `tsvector` tokenization for Chinese text without whitespace word boundaries. This unofficial pgextwin package (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) bundles the standard UTF-8 dictionary files under `share/tsearch_data/` and includes a Windows `jieba_lextype()` heap allocation fix. Final checksums (`{{ASSET_SHA256_TABLE}}`) and release links (`{{RELEASE_TAG_URL}}`) will be finalized on `{{RELEASE_DATE_UTC}}`.
- **JA**: `pg_jieba` は `cppjieba` による中国語形態素分かち書きを PostgreSQL 全文検索（`tsvector`）へ組み込む Windows x64 向け拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）には標準 UTF-8 辞書ファイルを `share/tsearch_data/` へ同梱し、Windows での `jieba_lextype()` ヒープ確保サイズ修正パッチを適用しています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Building Chinese full-text search indexes (`GIN` / `GiST` on `tsvector`) inside PostgreSQL on Windows.
  - Tokenizing continuous Chinese text with `jiebacfg` or custom text search configurations.
  - Combining PostgreSQL full-text ranking with standard `jieba` UTF-8 dictionaries.
- **JA**:
  - Windows 上の PostgreSQL における中国語全文検索インデックス（`tsvector`＋`GIN`/`GiST`）の構築。
  - `jiebacfg` やカスタム全文検索設定を用いたスペース区切りのない中国語テキストの分かち書き。
  - 同梱の標準 `jieba` UTF-8 辞書を用いた PostgreSQL 全文検索ランキング処理。

### Constraints & Notes (EN / JA)
- **EN**: Dictionary and segmentation notes: all bundled UTF-8 dictionary files under `share/tsearch_data/` must be deployed alongside `lib/` and `share/extension/` before creating or querying the extension, and databases should use UTF-8 encoding to match the bundled dictionaries. Segmentation quality and domain vocabulary depend on the bundled `jieba` dictionaries unless custom user dictionaries are configured.
- **JA**: 辞書・分かち書きに関する注意: 拡張機能の有効化・利用前に、`lib/`・`share/extension/` とあわせて同梱の `share/tsearch_data/` 配下 UTF-8 辞書ファイルを PostgreSQL 配下へ漏れなく配置してください。同梱辞書は UTF-8 前提であり、専門用語などの分かち書き精度は同梱辞書（または別途設定するユーザー辞書）に依存します。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION pg_jieba;`
- **EN**: `CREATE EXTENSION pg_jieba;` example is applicable after copying `lib/`, `share/extension/`, and `share/tsearch_data/` into the PostgreSQL installation; no `shared_preload_libraries` entry is required.
- **JA**: `shared_preload_libraries` は不要です。`lib/`・`share/extension/`・`share/tsearch_data/` の配置後に `CREATE EXTENSION pg_jieba;` の実行例を適用できます。

## 5. `zhparser` (`text-search`, upstream `v2.3`)

### Detailed Description (EN / JA)
- **EN**: `zhparser` provides a PostgreSQL full-text search parser for Chinese text built on statically linked SCWS 1.2.3 for Windows x64, requiring no separate SCWS runtime DLL. This unofficial pgextwin package (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}`) bundles `dict.utf8.xdb` and `rules.utf8.ini` under `share/tsearch_data/` along with complete third-party license notices. Final checksums (`{{ASSET_SHA256_TABLE}}`) and release links (`{{RELEASE_TAG_URL}}`) will be finalized on `{{RELEASE_DATE_UTC}}`.
- **JA**: `zhparser` は、静的リンクした SCWS 1.2.3 を用いて中国語テキストを分かち書きする Windows x64 向け PostgreSQL 全文検索パーサ拡張機能です（外部 SCWS ランタイム DLL 不要）。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`）には `dict.utf8.xdb`・`rules.utf8.ini` を `share/tsearch_data/` へ同梱し、必要な第三者ライセンス通知も収録します。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Creating SCWS-backed Chinese full-text search configurations (`CREATE TEXT SEARCH CONFIGURATION`) on Windows PostgreSQL.
  - Controlling token granularity and punctuation/part-of-speech filtering via `zhparser` GUC settings.
  - Deploying Chinese segmentation without managing external SCWS shared libraries.
- **JA**:
  - Windows 版 PostgreSQL での SCWS ベース中国語全文検索設定（`CREATE TEXT SEARCH CONFIGURATION`）の構築。
  - `zhparser` の GUC 設定を用いたトークン粒度や品詞・記号フィルタリングの調整。
  - 外部 SCWS 共有ライブラリ管理不要での中国語分かち書き導入。

### Constraints & Notes (EN / JA)
- **EN**: Dictionary and segmentation notes: `dict.utf8.xdb` and `rules.utf8.ini` must be placed under `share/tsearch_data/` alongside `lib/zhparser.dll` and `share/extension/*` before use, and UTF-8 database encoding is expected for the bundled dictionary and rules. Because `zhparser` supplies a parser rather than a pre-wired configuration for all workloads, users typically define a text search configuration referencing `PARSER = zhparser` and tune segmentation options as needed.
- **JA**: 辞書・分かち書きに関する注意: 利用前に `lib/zhparser.dll`・`share/extension/*` とともに `share/tsearch_data/` 配下へ `dict.utf8.xdb` および `rules.utf8.ini` を配置してください（同梱辞書・ルールは UTF-8 前提）。`zhparser` はパーサを提供する拡張機能のため、実運用では `PARSER = zhparser` を指定した全文検索設定を作成し、必要に応じて分かち書きオプションを調整してください。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION zhparser;`
- **EN**: `CREATE EXTENSION zhparser;` example is applicable after deploying `lib/zhparser.dll`, `share/extension/*`, and `share/tsearch_data/*`; no `shared_preload_libraries` entry is required.
- **JA**: `shared_preload_libraries` は不要です。`lib/zhparser.dll`・`share/extension/*`・`share/tsearch_data/*` の配置後に `CREATE EXTENSION zhparser;` の実行例を適用できます。

## 6. `vectorscale` (`vector`, upstream `0.9.1`)

### Detailed Description (EN / JA)
- **EN**: `vectorscale` extends `pgvector` with DiskANN-inspired vector indexing (`diskann`) aimed at high-throughput, low-latency similarity search over large embedding datasets on PostgreSQL for Windows x64. This unofficial pgextwin package (`{{CONFIRMED_PACKAGE_VERSION}}`, PostgreSQL `{{CONFIRMED_PG_MAJORS}}` within PG15–18) requires `pgvector` and is subject to completing the permanent aggregate NOTICE prior to publication. Final checksums (`{{ASSET_SHA256_TABLE}}`) and release links (`{{RELEASE_TAG_URL}}`) will be finalized on `{{RELEASE_DATE_UTC}}`.
- **JA**: `vectorscale` は `pgvector` と連携し、大規模埋め込みベクトルに対する高スループット・低遅延な近似近傍探索を実現する DiskANN ベース索引（`diskann`）を提供する Windows x64 向け PostgreSQL 拡張機能です。本非公式 pgextwin パッケージ（`{{CONFIRMED_PACKAGE_VERSION}}`、PostgreSQL `{{CONFIRMED_PG_MAJORS}}`［PG15–18 枠］）は `pgvector` を前提とし、公開前に恒久集約 NOTICE の完成を条件としています。確定チェックサム（`{{ASSET_SHA256_TABLE}}`）および配布リンク（`{{RELEASE_TAG_URL}}`）は `{{RELEASE_DATE_UTC}}` の確定時に反映します。

### Primary Use Cases (EN / JA)
- **EN**:
  - Scaling semantic search and RAG retrieval over millions of embeddings stored in `pgvector` columns.
  - Reducing memory pressure compared with in-memory graph indexes via `diskann` index storage.
  - Combining relational SQL filters with high-speed vector similarity queries in PostgreSQL 15–18.
- **JA**:
  - `pgvector` 列に格納した数百万件規模の埋め込みベクトルに対するセマンティック検索・RAG 検索の高速化。
  - `diskann` 索引構造によるメモリ使用量の抑制と大規模データ対応。
  - PostgreSQL 15–18 上でのリレーショナル条件フィルタと高速ベクトル類似度検索の併用。

### Constraints & Notes (EN / JA)
- **EN**: Supported on PostgreSQL 15–18 only (PostgreSQL 19 is unsupported upstream while `pgrx =0.16.1` is pinned), and requires `pgvector` (`vector` extension) installed in the target database. Mandatory pre-publication condition: completion and inclusion of the permanent aggregate third-party NOTICE (`THIRD_PARTY_NOTICES.txt`) is required before public release; do not treat this package as publicly released until that NOTICE is complete.
- **JA**: 対応範囲は PostgreSQL 15〜18 のみです（上流が `pgrx =0.16.1` 固定のため PostgreSQL 19 は非対応）。また対象データベースに `pgvector`（`vector` 拡張）が必要です。**公開前必須条件**: 恒久集約 NOTICE（`THIRD_PARTY_NOTICES.txt`）の完成・同梱が公開前に必須であり、未了の間は公開済みとして扱わないでください。

### `CREATE EXTENSION` Note (EN / JA)
- **SQL**: `CREATE EXTENSION vectorscale CASCADE;`
- **EN**: `CREATE EXTENSION vectorscale CASCADE;` example is applicable once `pgvector` binaries are installed in the PostgreSQL instance (`CASCADE` automatically enables `vector`); no `shared_preload_libraries` entry is required.
- **JA**: `shared_preload_libraries` は不要です。PostgreSQL に `pgvector` を導入した状態で `CREATE EXTENSION vectorscale CASCADE;` の実行例を適用できます（`CASCADE` により `vector` 拡張も併せて有効化されます）。
