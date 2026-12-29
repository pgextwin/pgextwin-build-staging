# 正式収録16拡張 並列クエリ・ワーカー制御確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-parallel-worker-control-cards-en-ja-v1`
- 切替理由: 当初依頼「バックアップ・PITR復旧確認カード」が `#1993`（HEAD `93fc854b2713166e65bcb2e8d6233f23626c5fc6` / `rehearsal/backup-restore-data-safety-41-en-ja-v1`）と重複のため、未カバーの「並列クエリ・ワーカー制御確認カード」へ切替（`#1945`〜`#2053` 該当キーワード 0件）。
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator combining HLL sketches across rows.
- **Parallel query & worker control checks**:
  - Parallel safety: verifying HLL aggregate combine functions (`hll_union_agg`, `hll_add_agg`) are marked parallel-safe as expected so leader/worker partial aggregation produces valid merged sketches.
  - Worker contention and memory: sizing shared memory/work memory when parallel workers serialize wide HLL sketches through Gather nodes.
  - Plan stability and rollback: confirming serial vs. parallel aggregate plans return consistent approximate counts without exhausting worker slots during concurrent dashboards.
- **Pre-change verification**: Compare `EXPLAIN ANALYZE` outputs for HLL rollups with parallel execution enabled vs. disabled in staging; confirm sketch parity, worker allocation, and memory usage.
- **Troubleshooting**: If parallel HLL plans fail to spawn workers or run slower than serial plans, check `max_worker_processes`/pool saturation, function parallel-safety flags, and Gather serialization overhead.

### JA (`hll-ja`)
- **役割**: 行間でHLLスケッチを統合する確率的カーディナリティ推定拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: `hll_union_agg` 等のHLL集約結合関数の並列安全性設定を確認し、ワーカー間での部分集約と最終統合が正しく動くこと。
  - ワーカー競合とメモリ: 並列ワーカーが幅広のHLLスケッチをGatherノードへシリアライズする際の共有メモリ/作業メモリ負荷を見積もること。
  - 計画安定性: 並行ダッシュボード実行時にワーカースロットを枯渇させず、直列/並列計画間で整合した近似件数を返すこと。
- **変更前の検証手順**: 検証環境で並列有効/無効の両方でHLL集計の `EXPLAIN ANALYZE` を比較し、スケッチ整合性・ワーカー割当・メモリ消費を確認します。
- **問題発生時の切り分け**: 並列HLL計画でワーカーが起動しない・直列より遅い場合は、`max_worker_processes`/プール飽和、関数の並列安全フラグ、Gatherシリアライズ負荷を切り分けます。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Parallel query & worker control checks**:
  - Parallel safety: verifying ICU helper functions and collations behave deterministically across spawned parallel workers inheriting locale settings.
  - Worker contention and memory: checking sort/merge memory amplification when parallel workers sort wide localized text keys simultaneously.
  - Plan stability: ensuring parallel-safe markings match actual runtime behavior so non-deterministic or session-dependent helpers are never dispatched to workers unexpectedly.
- **Pre-change verification**: Run `EXPLAIN ANALYZE` on parallel sorts/scans using ICU collations in staging and verify identical row order and results against serial execution.
- **Troubleshooting**: If parallel queries throw locale errors or return inconsistent sort order, check worker locale inheritance, function parallel-safety attributes, and active worker limits.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: 起動された並列ワーカーがロケール設定を継承し、ICU補助関数・照合順序がワーカー間で決定的に動作すること。
  - ワーカー競合とメモリ: 複数ワーカーが幅広のローカライズ文字列キーを同時ソートする際のメモリ増大を考慮すること。
  - 計画安定性: 並列安全フラグが実動作と一致し、セッション依存処理が誤ってワーカーへ送られないこと。
- **変更前の検証手順**: 検証環境でICU照合順序を使う並列ソート/走査の `EXPLAIN ANALYZE` を直列実行と比較し、順序と結果の一致を確認します。
- **問題発生時の切り分け**: 並列クエリでロケールエラーや順序不一致が出る場合は、ワーカーのロケール継承、関数の並列安全属性、ワーカー上限を切り分けます。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Parallel query & worker control checks**:
  - Parallel safety: confirming foreign-table scans over ODBC remain non-parallel (or restricted per FDW capability) so multiple workers do not accidentally open redundant remote connections.
  - Worker contention and memory: preventing parallel plans on joined local tables from fanning out concurrent remote ODBC requests that overwhelm the external source.
  - Plan stability: documenting how parallel append or join plans interact with remote latency and connection-pool limits.
- **Pre-change verification**: Inspect `EXPLAIN` plans for joins combining large local tables with ODBC foreign tables in staging, confirming safe worker counts and remote connection behavior.
- **Troubleshooting**: If external ODBC load spikes during analytical queries, check whether parallel workers invoked repeated remote scans and inspect remote connection counts.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: ODBC外部テーブル走査が不用意に並列化されず、複数ワーカーから冗長なリモート接続が乱立しないこと。
  - ワーカー競合とメモリ: ローカル大表との並列結合でリモートODBCリクエストが増幅し、外部データソースを圧迫しないこと。
  - 計画安定性: 並列Append/結合計画がリモート遅延や接続プール上限とどのように相互作用するかを明記すること。
- **変更前の検証手順**: 検証環境でローカル大表とODBC外部表の結合計画を `EXPLAIN` 確認し、ワーカー数とリモート接続挙動の妥当性を検証します。
- **問題発生時の切り分け**: 分析クエリ中にODBC負荷が急増した場合は、並列ワーカーによる反復リモート走査有無と外部接続数を切り分けます。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Parallel query & worker control checks**:
  - Parallel safety: recognizing GraphQL endpoint calls should generally remain short OLTP reads rather than monopolizing shared parallel workers across concurrent API requests.
  - Worker contention and memory: ensuring large analytical GraphQL queries cannot starve worker pools needed by background maintenance or other tenants.
  - Plan stability: checking `EXPLAIN` plans on generated SQL behind heavy GraphQL resolvers for unexpected parallel-worker contention.
- **Pre-change verification**: Load-test concurrent GraphQL read requests in staging while inspecting worker pool allocation and latency stability under typical parallel settings.
- **Troubleshooting**: If API latency spikes unpredictably under concurrency, inspect worker exhaustion (`max_parallel_workers`), slow generated SQL plans, and unnecessary parallel gathers.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: GraphQL API呼び出しは原則短時間OLTP読取として扱い、並行リクエストで共有並列ワーカーを占有しないこと。
  - ワーカー競合とメモリ: 重い分析系GraphQLクエリが保守ワーカーや他テナント用のワーカープールを枯渇させないこと。
  - 計画安定性: 重いGraphQLリゾルバが生成するSQLの `EXPLAIN` を確認し、想定外の並列ワーカー競合を避けること。
- **変更前の検証手順**: 検証環境で並行GraphQL読込負荷をかけ、標準並列設定下でのワーカー割当と応答安定性を確認します。
- **問題発生時の切り分け**: 並行時にAPI遅延が跳ね上がる場合は、ワーカー枯渇（`max_parallel_workers`）、生成SQLの実行計画、不要なGather発生を切り分けます。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Parallel query & worker control checks**:
  - Parallel safety: verifying pure encode/decode helper calls are properly classified for parallel scans without side effects or mutable shared state.
  - Worker contention and memory: avoiding parallelizing tiny point lookups where worker startup overhead exceeds encoding cost.
  - Plan stability: confirming consistent encoded/decoded results whether executed serially or across multiple parallel workers.
- **Pre-change verification**: Compare batch encode/decode query results and `EXPLAIN ANALYZE` timing with parallel execution enabled vs. disabled on a representative dataset in staging.
- **Troubleshooting**: If batch queries run slower when parallelized, check worker launch overhead relative to scan size and verify parallel-safety flags on custom helper functions.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: 純粋な符号化/復号関数が副作用や共有状態変更なしに並列走査で安全に実行できること。
  - ワーカー競合とメモリ: 起動オーバーヘッドが計算負荷を上回る小さな点検索では並列化しないこと。
  - 計画安定性: 直列実行と複数ワーカー並列実行で同一の符号化/復号結果が返ること。
- **変更前の検証手順**: 検証環境で代表データに対する一括符号化/復号の並列有効・無効 `EXPLAIN ANALYZE` を比較し、結果一致と時間差を確認します。
- **問題発生時の切り分け**: 並列化でかえって遅くなった場合は、走査サイズに対するワーカー起動オーバーヘッドと独自関数の並列安全フラグを切り分けます。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Parallel query & worker control checks**:
  - Parallel safety: verifying worker initialization of jieba dictionaries succeeds cleanly and does not cause excessive per-worker memory duplication.
  - Worker contention and memory: accounting for dictionary memory multiplied by concurrent parallel workers during large Chinese re-indexing or full-text scans.
  - Plan stability: testing parallel index builds/scans against serial baselines to ensure memory stays within OS limits.
- **Pre-change verification**: Run staged full-text scans and index builds with parallel workers enabled; monitor per-worker memory growth and verify tokenization parity against serial execution.
- **Troubleshooting**: If workers crash or hit OOM during Chinese text processing, inspect per-worker dictionary memory footprint and lower parallel worker counts for those jobs.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: 各並列ワーカーでのjieba辞書初期化が正常に動作し、ワーカーごとのメモリ重複膨張が許容内であること。
  - ワーカー競合とメモリ: 大規模再索引・全文走査時に「辞書メモリ×同時ワーカー数」の消費を事前に見積もること。
  - 計画安定性: 並列インデックス構築・走査を直列ベースラインと比較し、OSメモリ上限内に収まることを確認すること。
- **変更前の検証手順**: 検証環境で並列ワーカー有効時の全文走査・索引構築を実行し、ワーカー別メモリ増加と直列実行との分割一致を確認します。
- **問題発生時の切り分け**: 中国語処理中にワーカー異常終了やメモリ不足が出た場合は、ワーカーごとの辞書メモリ使用量を確認し、並列ワーカー数を絞って切り分けます。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Parallel query & worker control checks**:
  - Parallel safety: verifying schema validation calls behave deterministically and parallel-safely when scanning large tables for compliance audits.
  - Worker contention and memory: monitoring CPU and memory pressure when multiple workers validate large JSONB payloads concurrently.
  - Plan stability: ensuring parallel audit queries do not starve background workers or OLTP write connections.
- **Pre-change verification**: Run a staged bulk JSON Schema validation scan with parallel execution enabled vs. disabled, comparing throughput, CPU usage, and validation results.
- **Troubleshooting**: If parallel validation audits slow foreground traffic, check CPU saturation across workers, worker pool contention, and payload size overhead.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: 大規模テーブルの監査走査時に、スキーマ検証呼び出しが並列安全かつ決定的に動作すること。
  - ワーカー競合とメモリ: 複数ワーカーが大きなJSONBペイロードを同時検証する際のCPU・メモリ圧迫を観測すること。
  - 計画安定性: 並列監査クエリがバックグラウンドワーカーやOLTP書込接続を圧迫しないこと。
- **変更前の検証手順**: 検証環境で大量JSON Schema検証走査の並列有効・無効を比較し、スループット・CPU使用率・検証結果一致を確認します。
- **問題発生時の切り分け**: 並列監査中に本番応答が遅くなった場合は、ワーカー間のCPU飽和・ワーカープール競合・ペイロードサイズ負荷を切り分けます。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Parallel query & worker control checks**:
  - Parallel safety: verifying whether Arrow/Parquet export/import paths run single-threaded or spawn internal threads alongside PostgreSQL parallel workers.
  - Worker contention and memory: avoiding CPU/memory oversubscription caused by combining PostgreSQL parallel workers with multi-threaded Parquet compression or I/O.
  - Plan stability: testing concurrent Parquet batch jobs so they leave sufficient worker slots and I/O headroom for operational queries.
- **Pre-change verification**: Benchmark a representative Parquet export/import in staging while observing OS thread count, memory peak, and worker pool availability.
- **Troubleshooting**: If Parquet jobs saturate CPU or starve queries, check for thread oversubscription between PostgreSQL workers and Parquet I/O buffers.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: Arrow/Parquet入出力経路が単一スレッドで動くか、PostgreSQL並列ワーカーと別に内部スレッドを起動するかを確認すること。
  - ワーカー競合とメモリ: PostgreSQL並列ワーカーとParquet側の圧縮/I/Oスレッドが重なるCPU・メモリ過剰割当を避けること。
  - 計画安定性: 並行Parquetバッチが運用クエリ用のワーカースロットとI/O余力を残すこと。
- **変更前の検証手順**: 検証環境で代表規模のParquet入出力を実行し、OSスレッド数・メモリピーク・ワーカープール空き状況を観測します。
- **問題発生時の切り分け**: ParquetジョブがCPUを飽和・他クエリを圧迫する場合は、PostgreSQLワーカーとParquet I/Oバッファ間のスレッド競合を切り分けます。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Parallel query & worker control checks**:
  - Parallel safety: verifying similarity functions respect current session GUC algorithm settings consistently across spawned parallel workers.
  - Worker contention and memory: recognizing CPU-bound pairwise similarity scans benefit from controlled worker limits without saturating all cores.
  - Plan stability: confirming serial and parallel similarity queries yield identical scores and candidate sets.
- **Pre-change verification**: Compare similarity scoring queries with parallel execution on vs. off in staging, verifying score parity and CPU utilization.
- **Troubleshooting**: If scores differ under parallel execution or CPU pins out, check GUC parameter propagation to workers and tune per-query parallel worker limits.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: 起動された並列ワーカーへセッションのアルゴリズムGUC設定が一貫伝播し、同一スコアを返すこと。
  - ワーカー競合とメモリ: CPU律速の類似度比較走査では全コア飽和を避ける適切なワーカー数上限を設けること。
  - 計画安定性: 直列実行と並列実行でスコア値と候補集合が完全一致すること。
- **変更前の検証手順**: 検証環境で類似度スコア計算の並列有効/無効を比較し、スコア一致とCPU使用率を確認します。
- **問題発生時の切り分け**: 並列実行でスコア差やCPU張り付きが出た場合は、ワーカーへのGUC設定伝播とクエリ単位の並列ワーカー上限を切り分けます。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Parallel query & worker control checks**:
  - Parallel safety: verifying kcache accurately aggregates or attributes OS CPU/I/O counters reported from parallel worker backends back to the leader query entry.
  - Worker contention and memory: ensuring telemetry hooks add minimal overhead when many short parallel queries spawn workers rapidly.
  - Plan stability: checking monitoring views distinguish parallel worker activity bursts from normal serial load.
- **Pre-change verification**: Run a controlled parallel query in staging and inspect kcache CPU/I/O deltas to confirm worker resource consumption is reflected as expected.
- **Troubleshooting**: If kcache metrics undercount heavy analytical queries, check parallel worker accounting behavior and shared-memory sizing alongside `pg_stat_statements`.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: 並列ワーカーバックエンドで消費されたOS CPU/I/Oカウンタがリーダー側統計へ意図通り集約・記録されること。
  - ワーカー競合とメモリ: 短時間並列クエリが高頻度でワーカーを起動する環境で統計フックのオーバーヘッドが小さいこと。
  - 計画安定性: 監視ビュー上で並列ワーカーによる一時的バーストと通常の直列負荷を判別できること。
- **変更前の検証手順**: 検証環境で制御された並列クエリを実行し、kcacheのCPU/I/O差分にワーカー消費分が反映されることを確認します。
- **問題発生時の切り分け**: 重い分析クエリのkcache値が小さく見える場合は、並列ワーカー計上仕様と `pg_stat_statements` 側の共有メモリ状態を切り分けます。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Parallel query & worker control checks**:
  - Parallel safety: confirming pg_statsinfo background collector workers coexist cleanly with parallel query workers inside `max_worker_processes`.
  - Worker contention and memory: reserving enough worker slots so bursts of parallel analytical queries never starve monitoring/maintenance background workers.
  - Plan stability: tracking parallel worker wait events and active worker counts inside operational snapshots.
- **Pre-change verification**: Verify `max_worker_processes` headroom in staging with pg_statsinfo active while running concurrent parallel test queries.
- **Troubleshooting**: If monitoring snapshots drop or parallel queries fall back to serial, check worker-slot exhaustion across `max_worker_processes` and background worker logs.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: pg_statsinfoのバックグラウンド収集ワーカーと並列クエリワーカーが `max_worker_processes` 内で競合せず共存すること。
  - ワーカー競合とメモリ: 並列分析クエリの急増時でも監視・保守用バックグラウンドワーカーを枯渇させない余力を確保すること。
  - 計画安定性: 運用スナップショット内で並列ワーカー待機イベントと稼働ワーカー数を追跡できること。
- **変更前の検証手順**: 検証環境でpg_statsinfo稼働下に並行並列クエリを実行し、`max_worker_processes` の余力を確認します。
- **問題発生時の切り分け**: スナップショット欠落や並列計画の直列フォールバックが起きた場合は、`max_worker_processes` 枯渇とバックグラウンドワーカーログを切り分けます。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Parallel query & worker control checks**:
  - Parallel safety: verifying tokenizer worker initialization loads models/dictionaries cleanly without duplicating excessive memory across parallel backends.
  - Worker contention and memory: sizing concurrent parallel worker counts during large corpus batch tokenization to prevent memory exhaustion.
  - Plan stability: confirming deterministic token outputs between serial and parallel execution.
- **Pre-change verification**: Run staged corpus tokenization both serially and with parallel workers enabled; compare output parity, memory peak, and wall-clock time.
- **Troubleshooting**: If parallel tokenization crashes or slows down, inspect per-worker memory footprint, dictionary load time, and worker slot contention.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: 並列ワーカーでのトークナイザ初期化が正常に動作し、モデル/辞書メモリが過剰複製されないこと。
  - ワーカー競合とメモリ: 大規模コーパスの一括トークン化時にメモリ枯渇を防ぐ並列ワーカー数を設定すること。
  - 計画安定性: 直列実行と並列実行でトークン出力が完全に一致すること。
- **変更前の検証手順**: 検証環境でコーパス分割を直列・並列で実行し、出力一致・メモリピーク・所要時間を比較します。
- **問題発生時の切り分け**: 並列トークン化が異常終了・遅延する場合は、ワーカー別メモリ消費、辞書読込時間、ワーカースロット競合を切り分けます。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Parallel query & worker control checks**:
  - Parallel safety: confirming UUIDv7 generation is safe under concurrent worker execution (no duplicate keys emitted across parallel processes).
  - Worker contention and memory: avoiding unnecessary parallel inserts/scans on tiny write batches where worker coordination outweighs benefits.
  - Plan stability: validating uniqueness constraints hold cleanly across multi-worker parallel bulk loads.
- **Pre-change verification**: Run parallel bulk insert/generation tests in staging and verify zero duplicate UUIDv7 values and expected B-tree insert behavior.
- **Troubleshooting**: If duplicate keys or contention appear during parallel loads, inspect generator state handling across workers and B-tree right-edge latch pressure.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: 複数並列ワーカーから同時にUUIDv7を生成しても重複キーが発生しないこと。
  - ワーカー競合とメモリ: 小規模バッチでワーカー調整コストが上回る不要な並列化を避けること。
  - 計画安定性: マルチワーカーによる並列一括投入でも一意制約が健全に保たれること。
- **変更前の検証手順**: 検証環境で並列一括生成・挿入テストを行い、重複UUIDv7ゼロとB-tree挿入挙動を確認します。
- **問題発生時の切り分け**: 並列投入で重複キーや競合が出た場合は、ワーカー間の生成器状態扱いとB-tree右端ラッチ競合を切り分けます。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Parallel query & worker control checks**:
  - Parallel safety: keeping SQLite FDW scans non-parallel to avoid file-lock contention and `database is locked` errors across worker processes.
  - Worker contention and memory: ensuring joins with large local parallel tables do not spawn repeated parallel reads against the same SQLite file.
  - Plan stability: documenting worker isolation limits when combining SQLite foreign tables with analytical PostgreSQL queries.
- **Pre-change verification**: Inspect `EXPLAIN` plans combining local tables and `sqlite_fdw` foreign tables in staging; verify no unsafe parallel workers hit the SQLite file.
- **Troubleshooting**: If SQLite busy/locked errors spike during reports, check execution plans for parallel worker fanout onto the foreign table and verify access serialization.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: ワーカー間のファイルロック競合・`database is locked` エラーを防ぐため、SQLite FDW走査を非並列に保つこと。
  - ワーカー競合とメモリ: ローカル大表の並列結合が同一SQLiteファイルへの多重並列読込を誘発しないこと。
  - 計画安定性: SQLite外部表を含む分析クエリでの並列制限を設計書に明記すること。
- **変更前の検証手順**: 検証環境でローカル表＋`sqlite_fdw` 外部表結合の `EXPLAIN` を確認し、SQLiteファイルへの不安全な並列アクセスがないことを検証します。
- **問題発生時の切り分け**: レポート実行時にSQLite busy/lockedが増えた場合は、実行計画上の並列ワーカー展開有無とアクセス直列化を切り分けます。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Parallel query & worker control checks**:
  - Parallel safety: checking worker allocation and thread safety during parallel vector index builds and batch ANN queries.
  - Worker contention and memory: budgeting maintenance/work memory per worker carefully so parallel vector index creation does not exhaust RAM or starve foreground queries.
  - Plan stability: ensuring background/parallel maintenance leaves enough worker slots for latency-sensitive production ANN searches.
- **Pre-change verification**: Run staged vector index builds and concurrent ANN queries under target worker settings; monitor memory peaks, CPU saturation, and latency.
- **Troubleshooting**: If vector index builds stall or starve ANN traffic, inspect `max_parallel_maintenance_workers`, memory per worker, and OS CPU saturation.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: 並列ベクトル索引構築やバッチANN検索時のワーカー割当とスレッド安全性を確認すること。
  - ワーカー競合とメモリ: 並列ベクトル索引構築でメモリ枯渇や本番圧迫が起きないよう、ワーカーごとのメモリ予算を設計すること。
  - 計画安定性: 保守用並列処理が低遅延の本番ANN検索向けワーカースロットを奪わないこと。
- **変更前の検証手順**: 検証環境で目標ワーカー設定下のベクトル索引構築と並行ANN検索を実行し、メモリピーク・CPU飽和・応答時間を観測します。
- **問題発生時の切り分け**: ベクトル索引構築が停滞・本番ANNを圧迫する場合は、`max_parallel_maintenance_workers`、ワーカー別メモリ、OS CPU飽和を切り分けます。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Parallel query & worker control checks**:
  - Parallel safety: verifying SCWS dictionary loading executes safely per parallel worker without shared-state corruption.
  - Worker contention and memory: sizing worker counts to account for SCWS dictionary memory multiplied across parallel workers during re-indexing or large scans.
  - Plan stability: confirming consistent Chinese segmentation results between serial and parallel execution.
- **Pre-change verification**: Compare Chinese full-text scans and index builds in staging with parallel execution on vs. off, checking memory footprint and result parity.
- **Troubleshooting**: If parallel Chinese scans fail or consume excessive RAM, check per-worker SCWS dictionary footprint and lower worker counts for text-heavy jobs.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **並列クエリ・ワーカー制御の確認観点**:
  - 並列安全性: SCWS辞書読込が各並列ワーカーで共有状態破損なしに安全に実行されること。
  - ワーカー競合とメモリ: 再索引や大規模走査時に「SCWS辞書メモリ×並列ワーカー数」を見積もってワーカー数を制御すること。
  - 計画安定性: 直列実行と並列実行で中国語形態素解析結果が一致すること。
- **変更前の検証手順**: 検証環境で中国語全文走査・索引構築の並列有効/無効を比較し、メモリ消費と結果一致を確認します。
- **問題発生時の切り分け**: 並列中国語走査が失敗・メモリ過大消費する場合は、ワーカー別SCWS辞書メモリを確認し、該当ジョブの並列ワーカー数を下げて切り分けます。

