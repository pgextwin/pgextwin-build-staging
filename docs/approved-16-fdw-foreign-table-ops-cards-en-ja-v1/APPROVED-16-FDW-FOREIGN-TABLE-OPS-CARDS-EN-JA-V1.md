# Approved 16 FDW & Foreign Table Operations Check Cards (EN/JA, 32 Units)
# 正式収録16拡張 FDW・外部テーブル運用確認カード（EN/JA 32単位）

- **Status**: `PRE_PUBLICATION_DRAFT` (staging draft only)
- **Author**: GeminiアプリTask担当 (`Gemini App Task`)
- **Branch**: `rehearsal/approved-16-fdw-foreign-table-ops-cards-en-ja-v1`
- **Pivot Note**: Requested theme `論理レプリケーション運用確認カード` overlaps existing PR `#2021` (`1c235adc5144342dccf94950c36e5ab095f5093c`, `rehearsal/approved-16-ha-replication-failover-cards-en-ja-v1`), so this draft switches to the uncovered theme `FDW外部テーブル運用` (0 hits across `#1945`–`#2065`).
- **Counts**: `ready EN 16 / JA 16` (total 32 units), `placeholder 0`
- **Scope Note**: No unverified versions, dates, URLs, contacts, or fixed numeric thresholds are included.

## hll (`2.21`, PG18)

### EN
- **FDW role**: Not a foreign data access extension; stores HyperLogLog sketches in local tables.
- **Foreign table interaction**: If external rows are queried through a foreign table, build and persist hll sketches into local rollup tables rather than expecting remote pushdown of hll operators.
- **Constraints**: Foreign servers do not natively interpret hll types unless the remote endpoint also supports compatible hll structures.
- **Operational practice**: Schedule local aggregation jobs reading bounded batches from foreign sources and verify sketch union results locally.
- **Verification items**:
  - Confirm hll sketches are persisted in local tables rather than foreign columns.
  - Verify ETL queries fetching remote rows aggregate hll locally without errors.
  - Check failed remote reads leave local rollup tables unchanged.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、ローカルテーブルにHyperLogLogスケッチを保持します。
- **外部テーブルとの相互作用**: 外部テーブル経由の行を集計する場合、hll演算子のリモートプッシュダウンを前提とせず、ローカルのロールアップテーブルへスケッチを保存します。
- **制約**: リモート側が互換hll構造を持たない限り、外部サーバーはhll型を直接解釈できません。
- **運用方針**: 外部ソースから制限付きバッチを読み取ってローカル集計し、スケッチ結合結果をローカル側で検証します。
- **検証項目**:
  - hllスケッチが外部列ではなくローカルテーブルに保存されていることを確認する。
  - 外部行取得後のhll集計がエラーなくローカル実行されることを確認する。
  - 外部読込失敗時にローカル集計テーブルが破損しないことを確認する。

## icu_ext (`1.11.0`, PG18)

### EN
- **FDW role**: Not a foreign data access extension; supplies ICU collation and locale helpers locally.
- **Foreign table interaction**: Sorting or comparing foreign table text columns with icu_ext collations or helpers runs locally in PostgreSQL and may prevent remote ORDER BY/WHERE pushdown.
- **Constraints**: Collation mismatch between remote database ordering and local ICU ordering can produce unexpected row ordering unless evaluated locally.
- **Operational practice**: Inspect EXPLAIN plans for queries mixing icu_ext with foreign tables to confirm where filtering and sorting occur.
- **Verification items**:
  - Verify collation-sensitive queries over foreign tables return expected local sort order.
  - Check EXPLAIN plans for unintended full remote scans caused by non-pushable expressions.
  - Confirm locale helper calls handle remote character encodings cleanly.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、ローカルでICU照合順序・ロケール補助機能を提供します。
- **外部テーブルとの相互作用**: 外部テーブルのテキスト列へicu_extの照合や関数を適用すると評価がローカル側になり、リモートへのORDER BY／WHEREプッシュダウンが効かなくなることがあります。
- **制約**: 外部DBの並び順とローカルICU照合の不一致により、ローカル評価しない限り想定外の順序になる点に注意します。
- **運用方針**: icu_extと外部テーブルを併用するクエリではEXPLAINでフィルタ・ソートの実行場所を確認します。
- **検証項目**:
  - 外部テーブル上の照合依存クエリが期待どおりの並び順を返すことを確認する。
  - プッシュダウン不可式による意図しない全件取得がないかEXPLAINで確認する。
  - ロケール補助関数が外部データの文字コードを正常に処理することを確認する。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15–19)

### EN
- **FDW role**: Primary FDW extension providing foreign table access to external ODBC-compatible databases.
- **Foreign table interaction**: Manages foreign server definitions, user mappings, DSN/driver configuration, and remote SQL translation for SELECT/DML where supported.
- **Constraints**: Remote schema drift, unsupported data types, ODBC driver differences, and non-pushable expressions can break queries or force full local materialization.
- **Operational practice**: Pin DSN/driver configurations consistently across nodes, restrict user mapping visibility, validate remote timeouts, and run scheduled ANALYZE after large remote changes.
- **Verification items**:
  - Verify foreign server connectivity and user mapping resolution over TLS-enabled DSNs.
  - Confirm EXPLAIN plans push selective predicates to the remote source where supported.
  - Test remote schema mismatch and unreachable-host error handling cleanly.

### JA
- **FDW上の位置づけ**: ODBC互換の外部データベースへ外部テーブル経由でアクセスする主要FDW拡張です。
- **外部テーブルとの相互作用**: 外部サーバー定義・ユーザーマッピング・DSN／ドライバ設定・リモートSQL変換を管理します。
- **制約**: 外部スキーマ変更、非対応データ型、ODBCドライバ差異、プッシュダウン不可式によりエラーや全件ローカル実体化が生じえます。
- **運用方針**: DSN／ドライバ設定を環境間で統一し、ユーザーマッピング参照権限を絞り、タイムアウト設定と定期ANALYZEを運用に組み込みます。
- **検証項目**:
  - TLS有効DSNで外部サーバー接続とユーザーマッピング解決が成功することを確認する。
  - 対応条件の述語がリモートへプッシュダウンされることをEXPLAINで確認する。
  - 外部スキーマ変更および接続先到達不可時のエラー挙動を検証する。

## pg_graphql (`1.6.3`, PG15–18)

### EN
- **FDW role**: Not a foreign data access extension; exposes GraphQL APIs over PostgreSQL schema objects.
- **Foreign table interaction**: Exposing foreign tables directly through GraphQL can trigger slow remote round-trips or N+1 fetches if nested relations traverse remote servers.
- **Constraints**: Foreign tables lack local primary/foreign key enforcement and standard index metadata, limiting automatic GraphQL optimization.
- **Operational practice**: Expose materialized or locally replicated tables to GraphQL endpoints instead of raw remote foreign tables whenever low latency is required.
- **Verification items**:
  - Confirm GraphQL endpoints do not inadvertently expose unindexed foreign tables.
  - Verify nested GraphQL queries against any backed foreign data stay bounded by pagination.
  - Check API error handling when an underlying foreign source is unavailable.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、PostgreSQLスキーマに対してGraphQL APIを提供します。
- **外部テーブルとの相互作用**: 外部テーブルをGraphQLへ直接公開すると、ネスト参照でリモート往復やN+1取得が発生し遅延しやすくなります。
- **制約**: 外部テーブルはローカルの主キー／外部キー制約や標準インデックスを持たないため、自動最適化に制約があります。
- **運用方針**: 低遅延が必要なGraphQL公開層には、生の外部テーブルではなくローカル同期表やマテリアライズドビューを使用します。
- **検証項目**:
  - GraphQL公開対象に意図しない未インデックス外部テーブルが含まれていないことを確認する。
  - 外部データ参照を伴うネストクエリにページング上限があることを確認する。
  - 外部ソース障害時のAPIエラー応答が適切であることを確認する。

## pg_hashids (`1.2.1`, PG18)

### EN
- **FDW role**: Not a foreign data access extension; performs local integer-to-Hashid encoding/decoding.
- **Foreign table interaction**: Decode Hashid parameters locally before sending equality predicates to a foreign table so remote integer indexes remain usable.
- **Constraints**: Remote databases do not recognize id_encode/id_decode; wrapping foreign columns prevents remote filter pushdown.
- **Operational practice**: Document parameter-decoding query patterns for applications joining local Hashid mappings with foreign tables.
- **Verification items**:
  - Confirm queries against foreign tables filter on decoded integer keys.
  - Verify EXPLAIN plans avoid full remote scans caused by id_encode on foreign columns.
  - Check encoding/decoding consistency across staging and production salts.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、ローカルで整数とHashidの相互変換を行います。
- **外部テーブルとの相互作用**: 外部テーブル検索時はHashid入力値をローカルでデコードしてから等価条件を渡し、リモート側の整数インデックスを活用します。
- **制約**: 外部DBはid_encode／id_decodeを解釈できないため、外部列を関数で包むとプッシュダウンが阻害されます。
- **運用方針**: ローカルHashidマッピングと外部テーブルを結合するアプリ向けに、入力デコード徹底のクエリ規約を明記します。
- **検証項目**:
  - 外部テーブル参照クエリがデコード済み整数キーで絞り込んでいることを確認する。
  - 外部列へのid_encode適用による全件取得がないかEXPLAINで確認する。
  - 環境間でソルト設定の整合が取れていることを確認する。

## pg_jieba (`2.0.1`, PG15–19)

### EN
- **FDW role**: Not a foreign data access extension; provides local Chinese text segmentation and full-text search.
- **Foreign table interaction**: Tokenizing text fetched from foreign tables executes locally in PostgreSQL; store tsvector columns and GIN indexes in local tables for interactive search.
- **Constraints**: PostgreSQL cannot attach local GIN indexes directly to foreign tables.
- **Operational practice**: Ingest remote text rows into local search tables on schedule, build pg_jieba tsvector/GIN indexes locally, and track sync freshness.
- **Verification items**:
  - Confirm GIN search indexes reside on local tables rather than foreign tables.
  - Verify ETL ingestion from foreign sources tokenizes Chinese text cleanly.
  - Check sync lag between remote source updates and local search tables.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、ローカルで中国語形態素解析・全文検索を提供します。
- **外部テーブルとの相互作用**: 外部テーブルから取得したテキストのトークン化はローカルで実行されるため、対話検索にはローカルテーブルへtsvector列とGINインデックスを保持します。
- **制約**: PostgreSQLでは外部テーブルへローカルGINインデックスを直接作成できません。
- **運用方針**: 外部ソースのテキストを定期取込してローカル検索テーブル上でpg_jiebaのtsvector／GINを構築し、同期鮮度を監視します。
- **検証項目**:
  - GINインデックスが外部テーブルではなくローカルテーブルにあることを確認する。
  - 外部ソース取込時の中国語トークン化が正常動作することを確認する。
  - 外部更新からローカル検索反映までの遅延を把握していることを確認する。

## pg_jsonschema (`0.3.4`, PG15–18)

### EN
- **FDW role**: Not a foreign data access extension; validates JSON payloads locally using JSON Schema checks.
- **Foreign table interaction**: Foreign tables do not automatically enforce local PostgreSQL CHECK constraints against remote writes; validate incoming remote JSON during local staging or ETL loads.
- **Constraints**: Remote engines do not execute pg_jsonschema rules directly during external mutations.
- **Operational practice**: Land external JSON rows into local staging tables protected by pg_jsonschema checks before promoting to production tables.
- **Verification items**:
  - Verify external JSON rows are validated in local staging before promotion.
  - Confirm malformed remote JSON payloads are quarantined without blocking valid rows.
  - Check schema validation errors clearly identify offending foreign source records.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、ローカルでJSON SchemaによるJSON検証を行います。
- **外部テーブルとの相互作用**: 外部テーブルではローカルのCHECK制約が外部書込時に自動適用されないため、ローカルのステージング／ETL取込時に検証を実施します。
- **制約**: 外部エンジン上の更新ではpg_jsonschemaルールは直接実行されません。
- **運用方針**: 外部JSON行をpg_jsonschema制約付きローカルステージング表へ取り込み、検証通過後に本番表へ反映します。
- **検証項目**:
  - 外部JSON行が本番反映前にローカルステージングで検証されることを確認する。
  - 不正JSONが正常行を止めずに隔離されることを確認する。
  - 検証エラーから対象外部レコードを特定できることを確認する。

## pg_parquet (`0.6.2`, PG18)

### EN
- **FDW role**: Data interchange extension for Parquet files; complements FDW workflows for bulk file-based transfer.
- **Foreign table interaction**: Unlike live foreign tables, Parquet import/export copies snapshot files locally or to object storage, decoupling query latency from live remote DB availability.
- **Constraints**: Schema changes in external Parquet files require matching target table definitions or import mapping updates.
- **Operational practice**: Prefer staged Parquet snapshots over live cross-DB FDW joins for large analytical reads, and validate file integrity and cleanup after each job.
- **Verification items**:
  - Verify Parquet snapshot schemas match target tables after remote schema changes.
  - Confirm bulk loads decouple analytics from live external DB downtime.
  - Check temporary staging artifacts are purged after successful ingestion.

### JA
- **FDW上の位置づけ**: Parquetファイル入出力拡張であり、ファイルベースの一括転送としてFDW運用を補完します。
- **外部テーブルとの相互作用**: 常時接続の外部テーブルと異なり、Parquetスナップショットはローカルやオブジェクトストレージに複製されるため、分析クエリを外部DB可用性から切り離せます。
- **制約**: 外部Parquetファイルのスキーマ変更時には取込先テーブル定義やマッピングの更新が必要です。
- **運用方針**: 大規模分析読込ではライブFDW結合よりParquetスナップショットを優先し、各ジョブ後の整合性確認と一時ファイル削除を徹底します。
- **検証項目**:
  - 外部スキーマ変更後にParquetスナップショット構造と取込先表が一致することを確認する。
  - 外部DB停止中でも取込済みParquetデータ分析が継続できることを確認する。
  - 取込成功後に一時ステージングファイルが削除されることを確認する。

## pg_similarity (`1.0`, PG15–19)

### EN
- **FDW role**: Not a foreign data access extension; computes string similarity scores locally.
- **Foreign table interaction**: Running pg_similarity comparisons directly across foreign tables pulls remote candidate strings into PostgreSQL memory and blocks remote pushdown.
- **Constraints**: Wide cross-joins between local and foreign tables using similarity scoring can saturate network bandwidth and remote DB load.
- **Operational practice**: Fetch bounded candidate subsets using pushable remote filters first, or mirror candidate columns locally before scoring.
- **Verification items**:
  - Confirm similarity queries do not perform unbounded scans over foreign tables.
  - Check EXPLAIN plans push selective pre-filters to remote servers.
  - Verify local candidate staging improves repeatability for batch matching.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、ローカルで文字列類似度スコアを算出します。
- **外部テーブルとの相互作用**: 外部テーブルに対して直接pg_similarity比較を行うと候補文字列がローカルへ大量転送され、リモートプッシュダウンも効きません。
- **制約**: 類似度スコアを用いたローカル／外部テーブル間の広範な結合は、ネットワーク帯域と外部DB負荷を圧迫します。
- **運用方針**: プッシュダウン可能な条件で候補を先に絞り込むか、候補列をローカルへ複製してから類似度計算を行います。
- **検証項目**:
  - 類似度クエリが外部テーブルへの無制限走査にならないことを確認する。
  - 選択的事前フィルタがリモート側へプッシュダウンされることをEXPLAINで確認する。
  - ローカル候補ステージングでバッチ突合の再現性が保たれることを確認する。

## pg_stat_kcache (`2.3.2`, PG15–19)

### EN
- **FDW role**: Observability extension measuring local OS CPU and disk I/O per query; not an FDW.
- **Foreign table interaction**: Queries waiting on remote FDW network latency show high elapsed time with low local CPU/disk I/O in pg_stat_kcache—a useful triage signal.
- **Constraints**: pg_stat_kcache cannot observe CPU or disk consumption occurring inside remote external database servers.
- **Operational practice**: Combine pg_stat_kcache metrics with remote-side monitoring and EXPLAIN timings to separate local materialization bottlenecks from remote server wait.
- **Verification items**:
  - Verify slow FDW queries can be distinguished as network-wait vs local-CPU/I/O bound.
  - Confirm remote-side diagnostics are consulted when external latency spikes.
  - Check monitoring views remain accessible to observability roles.

### JA
- **FDW上の位置づけ**: クエリ単位のローカルOS CPU／ディスクI/Oを計測する観測拡張であり、FDWではありません。
- **外部テーブルとの相互作用**: リモートFDWのネットワーク待ちクエリは、pg_stat_kcache上で実行時間が長い一方ローカルCPU／I/Oが低く現れるため切り分けに役立ちます。
- **制約**: 外部データベースサーバー内部で消費されるCPU／ディスク負荷はpg_stat_kcacheからは観測できません。
- **運用方針**: pg_stat_kcacheとリモート側監視・EXPLAIN時間を併用し、ローカル実体化負荷とリモート待ちを切り分けます。
- **検証項目**:
  - 遅延したFDWクエリをネットワーク待ちとローカルI/O／CPU負荷に分類できることを確認する。
  - 外部遅延スパイク時にリモート側診断も確認する手順が整っていることを確認する。
  - 観測ロールから統計ビューが継続参照できることを確認する。

## pg_statsinfo (`18.0`, PG18)

### EN
- **FDW role**: Monitoring/snapshot extension; not a foreign data access extension.
- **Foreign table interaction**: Captures local activity and wait events—including waits on foreign table queries—within its periodic operational snapshots.
- **Constraints**: Does not automatically monitor remote database internals accessed via FDW servers; pair with remote monitoring where critical.
- **Operational practice**: Review snapshot wait-event trends and long-running query records to catch stalled or hanging FDW sessions early.
- **Verification items**:
  - Verify snapshots capture long-running queries hitting foreign tables.
  - Confirm alert rules flag sessions stalled on external waits.
  - Check remote repository connections remain healthy across network blips.

### JA
- **FDW上の位置づけ**: 監視・スナップショット拡張であり、外部テーブル接続FDWではありません。
- **外部テーブルとの相互作用**: 外部テーブル参照クエリの待機イベントを含むローカル稼働状況を定期スナップショットへ記録します。
- **制約**: FDW経由の外部DB内部メトリクスまでは自動監視しないため、重要系ではリモート側監視と併用します。
- **運用方針**: 待機イベント推移と長時間クエリ記録を確認し、停止・滞留したFDWセッションを早期検知します。
- **検証項目**:
  - 外部テーブル参照の長時間クエリがスナップショットに記録されることを確認する。
  - 外部待ちで滞留したセッションをアラート検知できることを確認する。
  - ネットワーク瞬断後もリポジトリ接続が健全に復帰することを確認する。

## pg_tokenizer (`0.1.1`, PG15–18)

### EN
- **FDW role**: Not a foreign data access extension; performs local text tokenization.
- **Foreign table interaction**: Tokenizing text fetched from foreign tables runs locally inside PostgreSQL; store resulting token arrays in local tables for repeated search or indexing.
- **Constraints**: Remote engines cannot push down pg_tokenizer function calls or host local token indexes.
- **Operational practice**: Run bounded ETL jobs pulling incremental changes from foreign tables and tokenizing into local indexed tables.
- **Verification items**:
  - Confirm tokenized output arrays are stored in local tables.
  - Verify incremental ETL jobs handle remote text updates cleanly.
  - Check failed foreign reads do not overwrite previously stored local tokens.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、ローカルでテキストのトークン化を行います。
- **外部テーブルとの相互作用**: 外部テーブルから取得したテキストのトークン化はローカルで実行されるため、反復検索やインデックス化にはローカルテーブルへ結果を保存します。
- **制約**: 外部エンジンはpg_tokenizer関数呼び出しをプッシュダウンできず、ローカルのトークンインデックスも保持できません。
- **運用方針**: 外部テーブルから差分を制限付きETLで取得し、ローカルのインデックス付きテーブルへトークン化反映します。
- **検証項目**:
  - トークン配列がローカルテーブルに保存されていることを確認する。
  - 差分ETLジョブが外部テキスト更新を正常反映することを確認する。
  - 外部読込失敗時に既存のローカルトークンが上書きされないことを確認する。

## pg_uuidv7 (`1.8.0`, PG15–19)

### EN
- **FDW role**: Not a foreign data access extension; generates time-ordered UUIDv7 keys locally.
- **Foreign table interaction**: Using UUIDv7 defaults on local tables keeps primary keys monotonic even when rows originate from foreign tables via ETL.
- **Constraints**: Remote engines typically do not provide PostgreSQL's pg_uuidv7 generator natively; generate keys locally upon ingestion unless the remote system supplies compatible IDs.
- **Operational practice**: Keep explicit source-record keys alongside locally generated UUIDv7 keys for idempotent re-imports from foreign tables.
- **Verification items**:
  - Confirm local ingestion tables generate UUIDv7 keys cleanly from foreign reads.
  - Verify source-key uniqueness prevents duplicate rows during re-imports.
  - Check range queries filter foreign tables on remote-indexed columns where applicable.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、ローカルで時系列順UUIDv7キーを生成します。
- **外部テーブルとの相互作用**: 外部テーブル経由ETLの取込先ローカル表でUUIDv7既定値を使うと、主キーの単調増加性を維持できます。
- **制約**: 外部エンジンは通常pg_uuidv7生成器を持たないため、互換IDがなければ取込時にローカル生成します。
- **運用方針**: 外部テーブルからの冪等な再取込に備え、ローカルUUIDv7主キーと併せて元レコード識別キーを保持します。
- **検証項目**:
  - 外部読込データのローカル取込時にUUIDv7キーが正常生成されることを確認する。
  - 元キーの一意制約で再取込時の重複が防止されることを確認する。
  - 外部テーブル検索ではリモート側インデックス列を条件にしていることを確認する。

## sqlite_fdw (`2.5.0`, PG18)

### EN
- **FDW role**: Primary FDW extension exposing local SQLite database files as PostgreSQL foreign tables.
- **Foreign table interaction**: Translates PostgreSQL queries to SQLite operations against a configured file path, with OS file locking and service-account permission boundaries.
- **Constraints**: Concurrent writers contend on SQLite file locks; missing or moved SQLite/WAL files, schema drift, and unsupported types cause query failures.
- **Operational practice**: Restrict SQLite file and WAL/SHM directory permissions to the PostgreSQL service account, avoid heavy multi-session writes, monitor disk headroom, and refresh local foreign table ANALYZE after file updates.
- **Verification items**:
  - Verify PostgreSQL service account has least-privilege access to the SQLite file and sidecar files.
  - Confirm schema alignment between foreign table definitions and the SQLite schema.
  - Test read/write locking behavior and recovery after a replaced SQLite file.

### JA
- **FDW上の位置づけ**: ローカルSQLiteファイルをPostgreSQL外部テーブルとして公開する主要FDW拡張です。
- **外部テーブルとの相互作用**: 指定ファイルパスに対してPostgreSQLクエリをSQLite操作へ変換し、OSファイルロックおよびサービスアカウント権限境界上で動作します。
- **制約**: 同時書込ではSQLiteファイルロック競合が発生しやすく、本体・WALファイルの欠損／移動、スキーマ乖離、非対応型によりエラーになります。
- **運用方針**: SQLite本体とWAL／SHMファイルの権限をPostgreSQLサービスアカウントに限定し、高並列書込を避け、容量監視とファイル更新後のANALYZEを運用します。
- **検証項目**:
  - PostgreSQLサービスアカウントがSQLite本体と付随ファイルに最小権限でアクセスできることを確認する。
  - 外部テーブル定義とSQLiteスキーマが一致していることを確認する。
  - 書込ロック競合およびSQLiteファイル差替後の復帰手順を検証する。

## vectorscale (`0.9.1`, PG15–18)

### EN
- **FDW role**: Not a foreign data access extension; provides DiskANN vector indexing on local tables.
- **Foreign table interaction**: DiskANN indexes cannot be attached directly to foreign tables; sync source documents/embeddings into local tables before indexing and serving similarity search.
- **Constraints**: Hybrid queries joining local DiskANN search results with remote foreign tables can suffer severe latency if remote rows are fetched per candidate.
- **Operational practice**: Mirror required metadata columns locally alongside vector columns and run batch updates from foreign sources off-peak.
- **Verification items**:
  - Confirm DiskANN indexes reside exclusively on local tables.
  - Verify hybrid search avoids N+1 remote fetches against foreign tables.
  - Check embedding sync lag between external sources and local vector tables.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、ローカルテーブル向けDiskANNベクトルインデックスを提供します。
- **外部テーブルとの相互作用**: 外部テーブルへDiskANNインデックスを直接付与できないため、類似検索前に元文書・埋め込みをローカルテーブルへ同期します。
- **制約**: ローカルDiskANN結果と外部テーブルを結合するハイブリッド検索では、候補ごとのリモート取得で大幅に遅延しえます。
- **運用方針**: 必要なメタデータ列をベクトル列とともにローカルへ複製し、外部ソースからのバッチ更新はオフピークに実行します。
- **検証項目**:
  - DiskANNインデックスがローカルテーブル上のみに配置されていることを確認する。
  - ハイブリッド検索が外部テーブルへのN+1取得を起こさないことを確認する。
  - 外部ソースとローカルベクトル表の同期遅延を把握していることを確認する。

## zhparser (`2.3`, PG15–19)

### EN
- **FDW role**: Not a foreign data access extension; provides local Chinese full-text segmentation.
- **Foreign table interaction**: Full-text indexing with zhparser must operate on local tables; fetch remote text rows into local staging/search tables before building tsvector and GIN indexes.
- **Constraints**: PostgreSQL cannot push zhparser segmentation logic to external databases or index foreign tables directly.
- **Operational practice**: Synchronize updated remote rows incrementally, re-tokenize locally, and verify search freshness against the external source.
- **Verification items**:
  - Confirm zhparser GIN indexes exist only on local tables.
  - Verify incremental ETL from foreign sources updates local tsvector values.
  - Check failed foreign reads do not corrupt existing local search indexes.

### JA
- **FDW上の位置づけ**: 外部データ参照拡張ではなく、ローカルで中国語全文検索分割を提供します。
- **外部テーブルとの相互作用**: zhparserによる全文検索インデックスはローカルテーブル上で構築する必要があるため、外部テキストをローカルへ取り込んでtsvector／GINを作成します。
- **制約**: zhparser分割処理を外部DBへプッシュダウンできず、外部テーブルを直接インデックス化できません。
- **運用方針**: 外部更新行を差分同期し、ローカルで再トークン化して外部ソースとの検索鮮度を確認します。
- **検証項目**:
  - zhparser GINインデックスがローカルテーブル上のみにあることを確認する。
  - 外部ソース差分ETLでローカルtsvector値が更新されることを確認する。
  - 外部読込失敗時に既存のローカル検索インデックスが損なわれないことを確認する。
