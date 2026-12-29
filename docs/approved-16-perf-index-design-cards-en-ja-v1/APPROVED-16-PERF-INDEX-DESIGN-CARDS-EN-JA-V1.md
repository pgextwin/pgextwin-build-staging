# Approved 16 Extensions: Performance Tuning & Index Design Cards (EN/JA)

- **Overlap check**: Checked open draft PRs (`#1945`–`#2018`, 100 open PRs queried); 0 matches for perf/tuning/index/latency/benchmark/query cards.
- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (no fabricated benchmarks, fixed parameter values, URLs, or contacts; grounded strictly in `#1964` / `#1960` versions and PG majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: For hll 2.21 (PG18), focus performance tuning on pre-aggregating sketch rollups and batching union operations. When designing indexes, verify indexing rollup grouping keys and partition columns rather than raw sketch values. Measure by running: compare EXPLAIN plans and rollup execution time across realistic date windows. Regression signs include longer rollup durations, temp-file spills, or repeated full-table scans.
- **JA**: hll 2.21（対応: PG18）の性能チューニングでは、スケッチ事前集計と union 結合処理のバッチ化 に注目してください。インデックス設計時は、スケッチ値そのものではなく集計キーやパーティション列への索引設計 を確認してください。計測方法: 実運用に近い期間幅で EXPLAIN 計画と集計時間を比較する。悪化の兆候は 集計遅延・一時ファイル退避・全件走査の増加 です。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: For icu_ext 1.11.0 (PG18), focus performance tuning on limiting locale-sensitive sorting to required columns and minimizing unnecessary conversions. When designing indexes, verify matching index collation definitions to exact query ORDER BY and filter clauses. Measure by running: review sort-node execution plans and index-scan usage on multilingual queries. Regression signs include queries falling back to sequential scans or rising CPU during sorts.
- **JA**: icu_ext 1.11.0（対応: PG18）の性能チューニングでは、照合順序依存の並び替え対象列の絞り込みと不要な変換の削減 に注目してください。インデックス設計時は、クエリの ORDER BY・検索条件と索引照合順序定義の一致確認 を確認してください。計測方法: 多言語クエリの EXPLAIN でソート負荷と索引利用有無を確認する。悪化の兆候は 索引不使用の逐次走査化・ソート時の CPU 上昇 です。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: For odbc_fdw 0.5.2.3 (rev 2) (PG15–19), focus performance tuning on narrowing selected columns, pushing filters down where supported, and avoiding chatty row-by-row lookups. When designing indexes, verify maintaining indexes on the remote ODBC source matching common join and filter keys. Measure by running: measure end-to-end query latency and remote execution plans against representative filters. Regression signs include growing remote-scan time, large unindexed transfers, or repeated connection timeouts.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の性能チューニングでは、取得列の限定・条件プッシュダウン活用・逐次参照の回避 に注目してください。インデックス設計時は、接続先 ODBC ソース側で結合・絞り込みキーに索引を用意すること を確認してください。計測方法: 代表フィルタ条件で全体応答時間とリモート側実行計画を計測する。悪化の兆候は リモート走査遅延・大量データ転送・接続タイムアウト増加 です。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: For pg_graphql 1.6.3 (PG15–18), focus performance tuning on constraining selection depth, pagination bounds, and unnecessary nested joins. When designing indexes, verify indexing foreign keys, sort fields, and frequently filtered columns exposed in the schema. Measure by running: profile representative GraphQL operations with EXPLAIN on the generated SQL paths. Regression signs include rising p95 latency on nested reads or high buffer reads per request.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の性能チューニングでは、取得深さ・ページング件数の制限と不要なネスト結合の抑制 に注目してください。インデックス設計時は、公開スキーマで多用される外部キー・並び替え列・絞り込み列への索引設計 を確認してください。計測方法: 代表 GraphQL クエリで内部 SQL 経路の EXPLAIN 実行計画を分析する。悪化の兆候は ネスト参照の遅延悪化・1リクエストあたり読込量増加 です。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: For pg_hashids 1.2.1 (PG18), focus performance tuning on decoding external IDs to integer keys once at query entry instead of wrapping indexed columns. When designing indexes, verify keeping primary B-tree indexes on the underlying integer key rather than redundant hash strings. Measure by running: verify lookup plans hit integer primary-key index scans under realistic concurrency. Regression signs include sequential scans caused by functional filters or bloated secondary hash indexes.
- **JA**: pg_hashids 1.2.1（対応: PG18）の性能チューニングでは、索引列を関数で包まずクエリ入口で整数キーへデコードして検索すること に注目してください。インデックス設計時は、冗長な文字列ハッシュではなく元の整数キー側へ主索引を配置すること を確認してください。計測方法: 実運用に近い同時接続下で整数主キーの索引参照が使われるか確認する。悪化の兆候は 関数条件による全件走査・補助ハッシュ索引の肥大化 です。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: For pg_jieba 2.0.1 (PG15–19), focus performance tuning on storing precomputed tsvector columns where appropriate and batching document indexing. When designing indexes, verify choosing GIN vs. GiST indexing based on read-heavy vs. update-heavy Chinese search workloads. Measure by running: measure search query latency, index build duration, and update overhead on a sample corpus. Regression signs include slow full-text inserts, rising reindex windows, or degraded search response times.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の性能チューニングでは、必要に応じた事前計算 tsvector 列の保持と文書索引更新のバッチ化 に注目してください。インデックス設計時は、参照重視／更新重視に応じた GIN・GiST 索引方式の選定 を確認してください。計測方法: 代表中国語データで検索応答・索引構築時間・更新負荷を計測する。悪化の兆候は 全文検索更新の遅延・索引再構築長期化・検索応答悪化 です。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: For pg_jsonschema 0.3.4 (PG15–18), focus performance tuning on keeping validation schemas focused and avoiding redundant validation of unchanged payloads. When designing indexes, verify indexing extracted query-critical JSON fields rather than relying on unindexed document scans. Measure by running: compare write throughput and CPU per insert with realistic valid and invalid JSON payloads. Regression signs include slower bulk inserts or CPU spikes during peak JSON write traffic.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の性能チューニングでは、検証スキーマの簡潔化と未変更ペイロードへの重複検証回避 に注目してください。インデックス設計時は、検索頻度の高い JSON 抽出項目への的を絞った索引設計 を確認してください。計測方法: 実運用に近い正常・異常 JSON で書込スループットと CPU 消費を比較する。悪化の兆候は 一括挿入の遅延・JSON 書込ピーク時の CPU 高騰 です。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: For pg_parquet 0.6.2 (PG18), focus performance tuning on batching export/import operations and aligning file partitioning with common query filters. When designing indexes, verify indexing PostgreSQL-side metadata/staging tables used to select which Parquet files to process. Measure by running: track end-to-end throughput, I/O wait, and file-count efficiency on representative datasets. Regression signs include excessive small-file scans, prolonged batch windows, or high disk I/O wait.
- **JA**: pg_parquet 0.6.2（対応: PG18）の性能チューニングでは、入出力処理のバッチ化と頻出フィルタに合わせたファイル分割 に注目してください。インデックス設計時は、処理対象 Parquet ファイルを選定する DB 側メタデータ・作業表への索引設計 を確認してください。計測方法: 代表データで処理速度・I/O 待ち・ファイル分割効率を計測する。悪化の兆候は 小ファイル大量走査・バッチ遅延・ディスク I/O 待ち増大 です。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: For pg_similarity 1.0 (PG15–19), focus performance tuning on pre-filtering candidate sets before computing expensive pairwise similarity functions. When designing indexes, verify adding supporting blocking/prefix or exact-match indexes to shrink candidate joins. Measure by running: benchmark similarity queries on realistic candidate counts and inspect join plans. Regression signs include quadratic slowdown on growing tables or CPU saturation during matching jobs.
- **JA**: pg_similarity 1.0（対応: PG15–19）の性能チューニングでは、高負荷なペア類似度計算前の候補集合絞り込み に注目してください。インデックス設計時は、候補結合を絞るためのブロッキング／前方一致／完全一致索引の活用 を確認してください。計測方法: 実規模候補件数で類似度クエリの応答と結合計画を計測する。悪化の兆候は データ増に伴う急激な遅延・照合バッチでの CPU 飽和 です。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: For pg_stat_kcache 2.3.2 (PG15–19), focus performance tuning on choosing balanced snapshot intervals and reading views with targeted filters instead of frequent full dumps. When designing indexes, verify indexing timestamp and query-identifier columns on any custom historical snapshot tables. Measure by running: compare baseline query throughput before and after enabling periodic stats sampling. Regression signs include measurable collection overhead during bursts or slow dashboard queries on history tables.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の性能チューニングでは、適切なスナップショット間隔の選定と全件ダンプ回避 に注目してください。インデックス設計時は、独自履歴スナップショット表における時刻列・クエリ識別列への索引設計 を確認してください。計測方法: 定期統計収集の有効前後で基準クエリのスループット差を計測する。悪化の兆候は ピーク負荷時の収集負荷増・履歴表参照ダッシュボードの遅延 です。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: For pg_statsinfo 18.0 (PG18), focus performance tuning on aligning snapshot frequency with operational visibility needs to limit steady I/O overhead. When designing indexes, verify checking that snapshot-repository lookup queries use timestamp/instance indexes efficiently. Measure by running: measure snapshot runtime duration and repository query latency under staging load. Regression signs include overlapping snapshot runs or sluggish historical report generation.
- **JA**: pg_statsinfo 18.0（対応: PG18）の性能チューニングでは、運用可視化要件に合わせた収集頻度調整と定常 I/O 抑制 に注目してください。インデックス設計時は、格納表の参照クエリが時刻・インスタンス索引を効率利用しているかの確認 を確認してください。計測方法: 検証負荷下でスナップショット実行時間と格納表参照応答を計測する。悪化の兆候は スナップショット実行重複・過去レポート生成の遅延 です。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: For pg_tokenizer 0.1.1 (PG15–18), focus performance tuning on tokenizing documents in batches and avoiding unnecessary re-tokenization of unchanged rows. When designing indexes, verify indexing resulting token columns or document keys to align with downstream search access patterns. Measure by running: measure documents processed per second and index-maintenance cost on sample batches. Regression signs include growing ingestion backlog or memory/CPU spikes on long text records.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の性能チューニングでは、文書トークン化のバッチ処理化と未変更行の再処理回避 に注目してください。インデックス設計時は、後続検索アクセスパターンに合わせたトークン列・文書キー索引の設計 を確認してください。計測方法: 代表バッチで処理件数/秒と索引維持コストを計測する。悪化の兆候は 取込待ちの蓄積・長文レコード処理時のメモリ／CPU 急増 です。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: For pg_uuidv7 1.8.0 (PG15–19), focus performance tuning on benefiting from time-ordered insert locality while keeping hot working sets compact. When designing indexes, verify verifying primary-key B-tree and time-range partition indexes align with query predicates. Measure by running: monitor insert throughput, index cache hit rate, and partition-pruning plans. Regression signs include unexpected page splits from out-of-order writes or disabled partition pruning.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の性能チューニングでは、時系列順挿入の局所性活用とホット領域のコンパクト維持 に注目してください。インデックス設計時は、主キー B-tree・期間パーティション索引と検索条件の整合確認 を確認してください。計測方法: 挿入スループット・索引キャッシュ効率・パーティション絞り込み計画を監視する。悪化の兆候は 順不同書込によるページ分割増・パーティション絞り込み無効化 です。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: For sqlite_fdw 2.5.0 (PG18), focus performance tuning on minimizing concurrent write contention on the source SQLite file and keeping scans selective. When designing indexes, verify defining appropriate indexes inside the SQLite database for frequently filtered foreign-table columns. Measure by running: benchmark read/write latency against a staging copy of the SQLite file under expected concurrency. Regression signs include lock waits, prolonged sequential scans, or I/O bottlenecks on the backing file.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の性能チューニングでは、元 SQLite ファイルへの同時書込競合抑制と選択的参照 に注目してください。インデックス設計時は、頻出フィルタ列について SQLite 元 DB 側にも適切な索引を用意すること を確認してください。計測方法: 想定同時実行数で SQLite 複製に対する参照／更新応答を計測する。悪化の兆候は ロック待ち増大・逐次走査の長期化・元ファイル I/O ボトルネック です。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: For vectorscale 0.9.1 (PG15–18), focus performance tuning on balancing index build time, memory residency, and query-time search effort against target recall. When designing indexes, verify pairing vector indexes with selective metadata/filter indexes or partitioning where queries filter by tenant/date. Measure by running: benchmark recall vs. p95 query latency and build duration on representative embedding scale. Regression signs include steep latency jumps under load, excessive disk reads during vector search, or failing rebuild windows.
- **JA**: vectorscale 0.9.1（対応: PG15–18）の性能チューニングでは、索引構築時間・メモリ常駐・検索時探索量と目標精度の均衡調整 に注目してください。インデックス設計時は、テナントや期間で絞る検索におけるメタデータ索引／パーティションとの併用 を確認してください。計測方法: 代表規模の埋め込みデータで精度対応答遅延と構築時間を計測する。悪化の兆候は 負荷時の応答急悪化・検索時ディスク読込増・索引再構築時間超過 です。

## zhparser (`2.3` / `PG15–19`)

- **EN**: For zhparser 2.3 (PG15–19), focus performance tuning on batching Chinese text-search updates and reviewing dictionary complexity for hot paths. When designing indexes, verify selecting GIN/GiST indexes and precomputed tsvector columns aligned with query/update ratios. Measure by running: measure segmentation speed, search latency, and index maintenance time on sample Chinese text. Regression signs include slow document ingestion, degraded full-text ranking latency, or rapid index bloat.
- **JA**: zhparser 2.3（対応: PG15–19）の性能チューニングでは、中国語全文検索更新のバッチ化と高頻度経路での辞書構成点検 に注目してください。インデックス設計時は、検索・更新比率に応じた GIN/GiST 索引および事前計算 tsvector 列の選定 を確認してください。計測方法: 代表中国語テキストで分割速度・検索応答・索引維持時間を計測する。悪化の兆候は 文書取込遅延・検索応答悪化・索引の急激な肥大 です。
