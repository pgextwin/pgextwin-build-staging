# Approved 16 Extensions: Cost & Resource Sizing Cards (EN/JA)

- **Overlap check**: Checked open draft PRs (`#1945`–`#2017`, 100 open PRs queried); 0 matches for cost/resource/sizing/CPU/memory/budget/estimate/network cards.
- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (no fabricated benchmarks, fixed thresholds, URLs, or contacts; grounded strictly in `#1964` / `#1960` versions and PG majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: Before adopting hll 2.21 (PG18), size CPU for sketch hashing/unions, memory during parallel aggregation, and disk for stored sketch columns. Measure by running: sample representative HyperLogLog merge queries in staging and compare table size growth across batch sizes. Signs of under-provisioning include slow rollup jobs, temp-file spill during merges, or faster-than-planned sketch storage growth (avoid unverified fixed sizing numbers across workloads).
- **JA**: hll 2.21（対応: PG18）の導入前は、スケッチ計算・結合の CPU、並列集計メモリ、保存スケッチ列のディスク を中心に見積もってください。計測方法: 検証環境で代表マージクエリを実行し、バッチ件数別の表サイズ増分を計測する。過小見積もりの兆候は 集計ジョブ遅延・マージ時の一時ファイル退避・想定超のディスク増加 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: Before adopting icu_ext 1.11.0 (PG18), size CPU for ICU collation comparisons and disk/memory for locale-aware indexes. Measure by running: benchmark multilingual ORDER BY/index scans and compare index sizes against plain C collation. Signs of under-provisioning include elevated CPU on sort-heavy queries, memory pressure during reindex, or oversized text indexes (avoid unverified fixed sizing numbers across workloads).
- **JA**: icu_ext 1.11.0（対応: PG18）の導入前は、ICU 照合比較の CPU およびロケール対応索引のメモリ／ディスク を中心に見積もってください。計測方法: 多言語 ORDER BY／索引検索を検証し、標準照合順序との索引サイズ差を測る。過小見積もりの兆候は ソート多発時の CPU 上昇・索引再作成時のメモリ逼迫・テキスト索引肥大 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: Before adopting odbc_fdw 0.5.2.3 (rev 2) (PG15–19), size network bandwidth/latency to external ODBC targets, driver memory, and local staging disk if caching rows. Measure by running: time representative foreign-table scans under realistic network latency and concurrent session counts. Signs of under-provisioning include frequent timeouts, saturated upstream links, or queueing in driver-backed sessions (avoid unverified fixed sizing numbers across workloads).
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の導入前は、外部 ODBC 接続のネットワーク帯域・遅延、ドライバメモリ、ローカル複製時のディスク を中心に見積もってください。計測方法: 実環境に近い遅延と同時接続数で代表的な外部テーブル参照の応答を測る。過小見積もりの兆候は タイムアウト多発・外部回線帯域逼迫・接続セッションの待ち行列化 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: Before adopting pg_graphql 1.6.3 (PG15–18), size CPU for GraphQL parsing/planning, memory for nested payload assembly, and egress network traffic. Measure by running: load-test expected client query shapes and measure response payload sizes plus DB CPU usage. Signs of under-provisioning include high p95 API latency, memory spikes on deep queries, or elevated outbound transfer volume (avoid unverified fixed sizing numbers across workloads).
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の導入前は、GraphQL 解析・実行の CPU、ネスト応答構築メモリ、外部送信ネットワーク帯域 を中心に見積もってください。計測方法: 想定クライアントクエリで負荷試験し、応答サイズと DB CPU 使用率を測る。過小見積もりの兆候は 応答遅延の悪化・深いクエリでのメモリ急増・外向き転送量増大 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: Before adopting pg_hashids 1.2.1 (PG18), size lightweight CPU for encode/decode calls and modest disk if storing encoded strings alongside integer keys. Measure by running: measure CPU overhead across bulk encoding batches and compare table/index footprint with vs. without stored hashes. Signs of under-provisioning include unexpected CPU growth in hot insert paths or redundant lookup-index bloat (avoid unverified fixed sizing numbers across workloads).
- **JA**: pg_hashids 1.2.1（対応: PG18）の導入前は、エンコード／デコードの CPU および文字列併存保持時の追加ディスク を中心に見積もってください。計測方法: 一括エンコード時の CPU 負荷と、文字列列保持有無での表・索引サイズ差を測る。過小見積もりの兆候は 高頻度挿入時の CPU 増加・不要参照索引の肥大化 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: Before adopting pg_jieba 2.0.1 (PG15–19), size memory for loaded Chinese dictionaries, CPU for tokenization, and disk for tsvector/GIN search indexes. Measure by running: index a representative Chinese corpus in staging and record peak memory, build duration, and final index size. Signs of under-provisioning include slow bulk document ingestion, high memory per search backend, or rapid search-index growth (avoid unverified fixed sizing numbers across workloads).
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の導入前は、中国語辞書読込メモリ、トークン化 CPU、tsvector／GIN 索引のディスク を中心に見積もってください。計測方法: 代表中国語データで索引作成を実行し、ピークメモリ・所要時間・最終索引容量を測る。過小見積もりの兆候は 文書一括取込の遅延・バックエンド単位メモリ増大・索引容量の急増 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: Before adopting pg_jsonschema 0.3.4 (PG15–18), size CPU for per-row schema validation on writes, memory for large JSON documents, and disk for JSONB/audit logs. Measure by running: benchmark write throughput with validation enabled using realistic max-sized JSON payloads. Signs of under-provisioning include write-latency regressions during peak ingestion or CPU saturation on validation batches (avoid unverified fixed sizing numbers across workloads).
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の導入前は、書込時の行単位検証 CPU、大型 JSON 処理メモリ、JSONB／拒否ログのディスク を中心に見積もってください。計測方法: 実運用最大級 JSON ペイロードで制約有効時の書込スループットを測る。過小見積もりの兆候は ピーク取込時の書込遅延悪化・検証バッチでの CPU 飽和 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: Before adopting pg_parquet 0.6.2 (PG18), size disk I/O and capacity for Parquet files, CPU for compression/serialization, memory for buffers, and network if writing remotely. Measure by running: run sample export/import jobs in staging and track throughput, file sizes, CPU, and temp disk consumption. Signs of under-provisioning include stalled batch exports, temp-storage exhaustion, or prolonged I/O wait during reads/writes (avoid unverified fixed sizing numbers across workloads).
- **JA**: pg_parquet 0.6.2（対応: PG18）の導入前は、Parquet 入出力のディスク I/O・容量、圧縮 CPU、バッファメモリ、外部保存時のネットワーク を中心に見積もってください。計測方法: 代表データの入出力を検証環境で実行し、処理速度・ファイルサイズ・CPU・一時領域を測る。過小見積もりの兆候は 定期出力の遅延・一時領域枯渇・入出力時の I/O 待ち増大 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: Before adopting pg_similarity 1.0 (PG15–19), size CPU for pairwise similarity computation, memory for candidate sets, and disk if caching scored pairs. Measure by running: time similarity queries across realistic candidate table sizes and monitor backend CPU and temp usage. Signs of under-provisioning include runaway query duration on large joins, CPU contention, or oversized score-cache tables (avoid unverified fixed sizing numbers across workloads).
- **JA**: pg_similarity 1.0（対応: PG15–19）の導入前は、ペア類似度計算の CPU、候補集合メモリ、スコアキャッシュ時のディスク を中心に見積もってください。計測方法: 実規模に近い候補データで類似度検索を計測し、CPU と一時領域を確認する。過小見積もりの兆候は 大規模結合時のクエリ長時間化・CPU 競合・キャッシュ表の肥大 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: Before adopting pg_stat_kcache 2.3.2 (PG15–19), size modest CPU/memory overhead for collecting kernel stats and disk for any exported historical snapshot tables. Measure by running: compare workload latency before and after enabling collection and track snapshot storage growth per day. Signs of under-provisioning include rising monitoring-table footprint or noticeable overhead during high-QPS query bursts (avoid unverified fixed sizing numbers across workloads).
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の導入前は、カーネル統計収集の CPU／メモリ負荷および履歴スナップショット保存時のディスク を中心に見積もってください。計測方法: 収集有効前後の応答時間差と、1日あたりのスナップショット増加量を測る。過小見積もりの兆候は 監視用テーブル容量の増大・高頻度クエリ時の計測負荷顕在化 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: Before adopting pg_statsinfo 18.0 (PG18), size disk for snapshot repository tables and logs, plus steady CPU/I/O for scheduled collection intervals. Measure by running: measure repository size per snapshot cycle under staging load and project retention storage needs. Signs of under-provisioning include repository disk filling faster than expected or overlapping snapshot collection windows (avoid unverified fixed sizing numbers across workloads).
- **JA**: pg_statsinfo 18.0（対応: PG18）の導入前は、スナップショット格納表・ログのディスクおよび定期収集の CPU／I/O を中心に見積もってください。計測方法: 検証負荷下で1周期あたりの格納容量を計測し、保持期間分の必要容量を試算する。過小見積もりの兆候は 格納先容量の想定超増加・収集間隔の重複遅延 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: Before adopting pg_tokenizer 0.1.1 (PG15–18), size CPU for text preprocessing/tokenization, memory for pipeline buffers, and disk for stored token outputs. Measure by running: process a representative document sample in staging and measure output-to-input size ratio and throughput. Signs of under-provisioning include backlogged ingestion pipelines, memory spikes on long texts, or disproportionate token-table growth (avoid unverified fixed sizing numbers across workloads).
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の導入前は、前処理・トークン化の CPU、パイプラインメモリ、トークン結果保存ディスク を中心に見積もってください。計測方法: 代表文書群を検証処理し、元データに対する出力膨張率と処理速度を測る。過小見積もりの兆候は 取込パイプライン滞留・長文処理でのメモリ急増・トークン表の過大増加 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: Before adopting pg_uuidv7 1.8.0 (PG15–19), size minimal CPU for key generation, disk/memory for B-tree indexes, and storage across time-based partitions. Measure by running: simulate expected insert rates in staging and observe index size, page cache hit rate, and partition growth. Signs of under-provisioning include index bloat under unexpected update churn or memory pressure from oversized hot partitions (avoid unverified fixed sizing numbers across workloads).
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の導入前は、キー生成 CPU、B-tree 索引のメモリ／ディスク、時系列パーティション容量 を中心に見積もってください。計測方法: 想定挿入レートで検証し、索引サイズ・キャッシュヒット率・パーティション増加量を測る。過小見積もりの兆候は 更新多発時の索引肥大化・ホットパーティション肥大によるメモリ圧迫 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: Before adopting sqlite_fdw 2.5.0 (PG18), size local disk I/O and capacity for SQLite source files, memory for FDW scans, and CPU for query conversion. Measure by running: benchmark concurrent foreign-table reads against a staging copy of a representative SQLite file. Signs of under-provisioning include file-lock contention, slow sequential scans, or disk I/O bottlenecks on the host volume (avoid unverified fixed sizing numbers across workloads).
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の導入前は、SQLite 元ファイルのディスク I/O・容量、FDW 参照メモリ、クエリ変換 CPU を中心に見積もってください。計測方法: 代表サイズの SQLite 複製で同時外部テーブル参照の応答・I/O を測る。過小見積もりの兆候は ファイルロック競合・参照の遅延・ホストボリュームの I/O ボトルネック です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: Before adopting vectorscale 0.9.1 (PG15–18), size substantial RAM for index residency/search, CPU for distance computation and builds, and disk for embedding columns plus indexes. Measure by running: build a representative-scale vector index in staging and measure peak RAM, build time, disk ratio, and query p95 latency. Signs of under-provisioning include out-of-memory errors during builds, disk thrashing on queries, or rising search latency under load (avoid unverified fixed sizing numbers across workloads).
- **JA**: vectorscale 0.9.1（対応: PG15–18）の導入前は、索引常駐・検索メモリ、距離計算・構築 CPU、埋め込み列・索引のディスク を中心に見積もってください。計測方法: 代表規模のベクトル索引を構築し、ピークメモリ・構築時間・容量比・検索応答を測る。過小見積もりの兆候は 構築時メモリ不足・検索時のディスク読み込み多発・負荷時の応答悪化 です（ワークロード差があるため未検証の固定数値は断定しないこと）。

## zhparser (`2.3` / `PG15–19`)

- **EN**: Before adopting zhparser 2.3 (PG15–19), size memory for SCWS dictionaries, CPU for Chinese segmentation, and disk for tsvector/search indexes. Measure by running: benchmark indexing and query latency on a representative Chinese text set while tracking memory and disk usage. Signs of under-provisioning include slow reindex jobs, elevated per-connection memory, or unexpected search-index expansion (avoid unverified fixed sizing numbers across workloads).
- **JA**: zhparser 2.3（対応: PG15–19）の導入前は、SCWS 辞書メモリ、中国語分割 CPU、tsvector／検索索引ディスク を中心に見積もってください。計測方法: 代表中国語データで索引化・検索応答を計測し、メモリとディスク使用量を確認する。過小見積もりの兆候は 索引再作成の遅延・接続単位メモリ上昇・検索索引の想定超膨張 です（ワークロード差があるため未検証の固定数値は断定しないこと）。
