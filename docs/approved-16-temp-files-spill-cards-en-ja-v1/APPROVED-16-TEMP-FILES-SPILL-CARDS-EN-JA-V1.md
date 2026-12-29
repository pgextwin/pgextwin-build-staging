# Approved 16 Temporary Files, work_mem & Disk Spill Check Cards (EN/JA, 32 Units)
# 正式収録16拡張 一時ファイル・work_mem・ディスクスピル確認カード（EN/JA 32単位）

- **Status**: `PRE_PUBLICATION_DRAFT` (staging draft only)
- **Author**: GeminiアプリTask担当 (`Gemini App Task`)
- **Branch**: `rehearsal/approved-16-temp-files-spill-cards-en-ja-v1`
- **Pivot Note**: Requested theme `タイムゾーン・日付時刻処理確認カード` overlaps existing PR `#2034` (`f27c0c1da199a9ed2c87b7c8a121002566bbc30f`, `rehearsal/approved-16-timezone-datetime-cards-en-ja-v1`), so this draft switches to the uncovered theme `一時ファイル・work_mem・ディスクスピル` (0 hits across `#1945`–`#2063`).
- **Counts**: `ready EN 16 / JA 16` (total 32 units), `placeholder 0`
- **Scope Note**: No unverified versions, dates, URLs, contacts, or fixed numeric thresholds are included.

## hll (`2.21`, PG18)

### EN
- **Spill triggers**: Large GROUP BY or DISTINCT aggregations combining many hll sketches can spill hash/sort state to temp files when group cardinality exceeds work_mem.
- **Memory control**: Size work_mem per active aggregation path and guard runaway queries with temp_file_limit; remember multiple parallel or concurrent sorts each draw memory independently.
- **Observability**: Inspect EXPLAIN (ANALYZE, BUFFERS) for external merge/hash batches and monitor temp_bytes/temp_files in pg_stat_database.
- **Mitigation**: Pre-aggregate sketches into coarser time or tenant buckets and verify grouping keys before raising session work_mem.
- **Verification items**:
  - Capture EXPLAIN (ANALYZE, BUFFERS) for a representative hll_union_agg query.
  - Verify temp_file_limit cancels oversized ad-hoc sketch merges cleanly.
  - Confirm concurrent batch jobs do not exhaust available temp disk space.

### JA
- **スピル発生要因**: 多数のhllスケッチを統合する大規模なGROUP BY／DISTINCT集計では、グループ数がwork_memを超えるとハッシュ／ソート領域が一時ファイルへスピルします。
- **メモリ制御**: 集計経路ごとにwork_memを見積もり、temp_file_limitで暴走クエリを抑止します。並列・同時実行されるソートごとにメモリを個別消費する点に留意します。
- **観測方法**: EXPLAIN (ANALYZE, BUFFERS) のexternal merge／hash batchesやpg_stat_databaseのtemp_bytes／temp_filesを確認します。
- **緩和策**: 時間単位やテナント単位で事前集計し、セッションのwork_memを上げる前にグループ化キーの妥当性を確認します。
- **検証項目**:
  - 代表的なhll_union_aggクエリでEXPLAIN (ANALYZE, BUFFERS)を取得する。
  - temp_file_limitで過大なアドホック結合が安全に停止することを確認する。
  - 同時バッチ実行時に一時ディスク領域が枯渇しないことを確認する。

## icu_ext (`1.11.0`, PG18)

### EN
- **Spill triggers**: Sorting or grouping large text columns under ICU collations generates larger sort keys than C collation, increasing the likelihood of external merge sorts on disk.
- **Memory control**: Tune session-scoped work_mem for batch sorts and maintenance_work_mem for index builds rather than raising global defaults unnecessarily.
- **Observability**: Compare EXPLAIN (ANALYZE, BUFFERS) Sort Method (quicksort vs external merge) and track log_temp_files output.
- **Mitigation**: Use covering or collation-matched indexes to avoid repeated sorts, and project only required columns before ORDER BY.
- **Verification items**:
  - Measure whether key ICU-collated ORDER BY queries stay in memory or spill.
  - Confirm index rebuilds fit within maintenance_work_mem expectations.
  - Check temp directory free space before scheduled collation-heavy batch jobs.

### JA
- **スピル発生要因**: ICU照合順序で大規模テキスト列をソート／グループ化するとC照合よりソートキーが大きくなり、ディスクへのexternal merge sortが発生しやすくなります。
- **メモリ制御**: グローバル既定値を不用意に上げず、バッチソートにはセッション単位のwork_mem、インデックス構築にはmaintenance_work_memを調整します。
- **観測方法**: EXPLAIN (ANALYZE, BUFFERS) のSort Method（quicksort／external merge）とlog_temp_files出力を比較確認します。
- **緩和策**: 照合順序を一致させたインデックスで反復ソートを回避し、ORDER BY前に必要列のみ射影します。
- **検証項目**:
  - 主要なICU照合ORDER BYクエリがメモリ内で完結するかスピルするか計測する。
  - インデックス再構築が想定maintenance_work_mem内で動作することを確認する。
  - 照合負荷の高いバッチ前に一時領域の空き容量を確認する。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15–19)

### EN
- **Spill triggers**: When remote predicates or joins cannot be pushed down, PostgreSQL materializes fetched ODBC rows locally and may spill sorts or hash joins to temp files.
- **Memory control**: Keep work_mem conservative for concurrent FDW queries and bound worst-case materialization with temp_file_limit.
- **Observability**: Check EXPLAIN (ANALYZE, BUFFERS) for Foreign Scan row counts feeding local Hash/Sort nodes and review pg_stat_database temp metrics.
- **Mitigation**: Push filtering and sorting to the remote source whenever supported, and restrict wide unindexed pulls from external tables.
- **Verification items**:
  - Verify key odbc_fdw queries avoid unexpected full-table local materialization.
  - Check temp_files growth during peak external sync jobs.
  - Confirm remote errors or cancels clean up local temp files promptly.

### JA
- **スピル発生要因**: 外部への述語や結合がプッシュダウンできない場合、PostgreSQLが取得行をローカルで実体化し、ソートやハッシュ結合が一時ファイルへスピルします。
- **メモリ制御**: 同時実行されるFDWクエリ向けにwork_memを控えめに設定し、temp_file_limitで最悪時の実体化量を抑えます。
- **観測方法**: EXPLAIN (ANALYZE, BUFFERS) でForeign Scanの出力行数がローカルHash／Sortへ流れていないか確認し、pg_stat_databaseの一時ファイル統計を監視します。
- **緩和策**: 対応している場合はフィルタやソートを外部DB側へプッシュダウンし、インデックスなしの大規模全件取得を制限します。
- **検証項目**:
  - 主要なodbc_fdwクエリで意図しない全件ローカル実体化が起きないことを確認する。
  - ピーク時の外部同期ジョブでtemp_files増加傾向を確認する。
  - 外部エラーやキャンセル時にローカル一時ファイルが速やかに解放されることを確認する。

## pg_graphql (`1.6.3`, PG15–18)

### EN
- **Spill triggers**: Broad GraphQL list queries, deep nested connections, or large JSON aggregations can spill intermediate sort/hash buffers into temp files.
- **Memory control**: Apply pagination limits at the API layer and keep per-request work_mem bounded so concurrent GraphQL calls cannot multiply temp usage.
- **Observability**: Track log_temp_files alongside slow GraphQL resolvers and inspect underlying SQL plans for large Sort or Aggregate nodes.
- **Mitigation**: Enforce cursor pagination, index sort/filter columns, and cap maximum nested result counts in the GraphQL schema/gateway.
- **Verification items**:
  - Verify unpaginated large list requests are rejected or bounded before spilling.
  - Confirm representative nested GraphQL queries do not generate unexpected temp files.
  - Validate temp_file_limit produces clean, non-corrupting query errors.

### JA
- **スピル発生要因**: 広範なGraphQLリスト取得・深いネスト接続・大規模JSON集計は、中間ソート／ハッシュバッファが一時ファイルへスピルする原因になります。
- **メモリ制御**: API層でページネーション上限を設け、同時実行時に一時領域消費が増幅しないようリクエストあたりのwork_memを抑えます。
- **観測方法**: 遅いGraphQLリゾルバと併せてlog_temp_filesを追跡し、背後のSQL実行計画で大規模なSort／Aggregateノードを確認します。
- **緩和策**: カーソルページネーションを強制し、ソート／フィルタ列へインデックスを付与し、ゲートウェイでネスト件数上限を設定します。
- **検証項目**:
  - ページネーションなしの大量取得がスピル前に制限されることを確認する。
  - 代表的なネストGraphQLクエリで不要な一時ファイルが発生しないことを確認する。
  - temp_file_limit超過時に整合性を損なわずクリーンなエラーとなることを確認する。

## pg_hashids (`1.2.1`, PG18)

### EN
- **Spill triggers**: Encoding or decoding Hashids is lightweight per row, so spills occur only when queries sort, deduplicate, or join large sets of generated text IDs.
- **Memory control**: Standard work_mem guidance applies; avoid computing id_encode on unindexed full tables solely to ORDER BY the encoded string.
- **Observability**: Review EXPLAIN (ANALYZE, BUFFERS) for Sort/HashAggregate nodes following id_encode or id_decode projections.
- **Mitigation**: Sort and filter on the underlying numeric key before applying id_encode to the final paginated output.
- **Verification items**:
  - Confirm pagination sorts use numeric keys rather than encoded Hashids strings.
  - Verify bulk backfill queries do not trigger excessive temp file writes.
  - Check log_temp_files remains quiet under typical Hashids workloads.

### JA
- **スピル発生要因**: Hashidsのエンコード／デコード自体は軽量なため、生成された文字列IDの大量ソート・重複排除・結合時にのみスピルが発生します。
- **メモリ制御**: 通常のwork_mem指針を適用し、エンコード済み文字列でORDER BYするためだけの全表走査を避けます。
- **観測方法**: id_encode／id_decode射影の後ろにあるSort／HashAggregateノードをEXPLAIN (ANALYZE, BUFFERS)で確認します。
- **緩和策**: ページングやソートは元の数値キーで行い、最終結果にのみid_encodeを適用します。
- **検証項目**:
  - ページネーションのソートが文字列Hashidsではなく数値キーで行われていることを確認する。
  - 一括バックフィルクエリで過度な一時ファイル書込が起きないことを確認する。
  - 通常のHashidsワークロードでlog_temp_filesが増加しないことを確認する。

## pg_jieba (`2.0.1`, PG15–19)

### EN
- **Spill triggers**: Bulk tokenization, GIN index creation, and ranking/sorting large full-text result sets can spill sort buffers and pending index entries to disk.
- **Memory control**: Plan maintenance_work_mem for bulk GIN index builds and keep session work_mem calibrated for concurrent ranked text searches.
- **Observability**: Monitor temp_files/temp_bytes during batch reindexing and inspect EXPLAIN (ANALYZE, BUFFERS) on top-N ranked search queries.
- **Mitigation**: Limit candidate rows via selective filters before ranking (ts_rank), and schedule bulk dictionary-driven reindexing during low-traffic windows.
- **Verification items**:
  - Measure temp usage during a representative pg_jieba GIN index build.
  - Confirm ranked search queries with LIMIT avoid full-corpus disk sorts.
  - Verify available temp disk space accommodates peak concurrent searches.

### JA
- **スピル発生要因**: 一括形態素解析・GINインデックス構築・大規模全文検索結果のランキングソートでは、ソートバッファや未反映エントリがディスクへスピルします。
- **メモリ制御**: 一括GIN構築向けにmaintenance_work_memを計画し、同時実行されるランキング検索向けにセッションwork_memを適切に保ちます。
- **観測方法**: 一括再インデックス時のtemp_files／temp_bytesを監視し、上位N件ランキング検索のEXPLAIN (ANALYZE, BUFFERS)を確認します。
- **緩和策**: ts_rank算出前に選択性の高い条件で候補行を絞り、辞書更新に伴う大規模再構築は低負荷時間帯に実施します。
- **検証項目**:
  - 代表的なpg_jieba GINインデックス構築時の一時領域使用量を計測する。
  - LIMIT付きランキング検索が全件ディスクソートにならないことを確認する。
  - ピーク時の同時検索に十分な一時ディスク空き容量があることを確認する。

## pg_jsonschema (`0.3.4`, PG15–18)

### EN
- **Spill triggers**: pg_jsonschema validation operates per row; temp file spills arise mainly when large JSON documents are sorted, grouped, or joined alongside validation batches.
- **Memory control**: Guard batch ingestion queries carrying wide JSON payloads with conservative work_mem and explicit temp_file_limit policies.
- **Observability**: Check log_temp_files during bulk JSON imports and inspect EXPLAIN plans for wide-row Sort or Materialize nodes.
- **Mitigation**: Validate and ingest in bounded batches, and avoid sorting full JSON payloads when sorting by extracted scalar keys suffices.
- **Verification items**:
  - Confirm bulk JSON validation imports run in bounded batches without runaway temp growth.
  - Check wide-row queries avoid sorting full jsonb columns unnecessarily.
  - Verify aborted batch transactions clean up temp space.

### JA
- **スピル発生要因**: pg_jsonschema検証は行単位で動作するため、一時ファイルスピルは主に大きなJSON文書のソート・集計・結合を伴うバッチ処理で発生します。
- **メモリ制御**: 大きなJSONペイロードを含む一括投入では控えめなwork_memと明示的なtemp_file_limitで保護します。
- **観測方法**: JSON一括インポート中のlog_temp_filesを確認し、ワイド行のSort／Materializeノードを実行計画で点検します。
- **緩和策**: 検証・投入を適切なバッチサイズに分割し、抽出スカラーキーで足りる場合にJSON本体をソートしないようにします。
- **検証項目**:
  - JSON一括検証投入が分割バッチで暴走スピルなく完了することを確認する。
  - ワイド行クエリで不要なjsonb列ソートが発生しないことを確認する。
  - 中断されたバッチトランザクションの一時領域が解放されることを確認する。

## pg_parquet (`0.6.2`, PG18)

### EN
- **Spill triggers**: Large Parquet exports/imports and intermediate aggregations before writing Parquet files can consume substantial staging disk and temp sort space.
- **Memory control**: Coordinate work_mem, temp_file_limit, and OS temp directory capacity before running full-table Parquet exports or multi-file loads.
- **Observability**: Monitor OS disk utilization on both PostgreSQL temp directories and Parquet staging paths, alongside pg_stat_database temp_bytes.
- **Mitigation**: Partition exports by date or tenant chunk, avoid unnecessary ORDER BY during COPY-out, and clean completed staging files promptly.
- **Verification items**:
  - Measure peak temp and staging disk usage for a representative Parquet export.
  - Verify temp_file_limit and disk alerts trigger before volume exhaustion.
  - Confirm failed export/import runs leave no orphaned staging files.

### JA
- **スピル発生要因**: 大規模なParquetエクスポート／インポートや出力前の中間集計では、ステージング領域と一時ソート領域の双方を大きく消費します。
- **メモリ制御**: 全表Parquet出力や複数ファイル読込の前に、work_mem・temp_file_limit・OS一時ディレクトリ容量を協調させて見積もります。
- **観測方法**: pg_stat_databaseのtemp_bytesに加え、PostgreSQL一時ディレクトリとParquetステージング領域のディスク使用率を監視します。
- **緩和策**: 日付やテナント単位で出力を分割し、エクスポート時の不要なORDER BYを避け、完了済みステージングファイルを速やかに削除します。
- **検証項目**:
  - 代表的なParquet出力での一時領域・ステージング領域ピーク使用量を計測する。
  - ディスク枯渇前にtemp_file_limitおよび容量アラートが機能することを確認する。
  - 失敗した入出力ジョブが孤立ステージングファイルを残さないことを確認する。

## pg_similarity (`1.0`, PG15–19)

### EN
- **Spill triggers**: Cross-joins or broad candidate comparisons computing pairwise similarity scores can generate large intermediate sets that spill to disk.
- **Memory control**: Apply strict candidate pre-filtering before invoking similarity sorting and keep work_mem bounded against ad-hoc Cartesian queries.
- **Observability**: Inspect EXPLAIN (ANALYZE, BUFFERS) for Nested Loop/Hash/Sort nodes with inflated row counts and review log_temp_files.
- **Mitigation**: Pre-filter candidates with selective predicates or trigram/token indexes before ranking with pg_similarity functions.
- **Verification items**:
  - Confirm similarity queries include selective candidate filters before sorting.
  - Verify ad-hoc wide comparisons are bounded by statement timeout and temp_file_limit.
  - Measure temp usage on representative deduplication batch jobs.

### JA
- **スピル発生要因**: ペアワイズ類似度スコアを算出するクロス結合や広範な候補比較では、巨大な中間結果集合がディスクへスピルしやすくなります。
- **メモリ制御**: 類似度ソート前に選択性の高い事前フィルタを必ず適用し、アドホックな直積クエリに対してwork_memとtemp_file_limitで保護します。
- **観測方法**: EXPLAIN (ANALYZE, BUFFERS) で行数の膨らんだNested Loop／Hash／Sortノードとlog_temp_filesを確認します。
- **緩和策**: pg_similarity関数でのランキング前に、選択的条件やトークン／トライグラム系インデックスで候補行を絞り込みます。
- **検証項目**:
  - 類似度クエリのソート前に選択的な候補絞り込みがあることを確認する。
  - 広範なアドホック比較がタイムアウトとtemp_file_limitで制限されることを確認する。
  - 代表的な重複検出バッチの一時領域使用量を計測する。

## pg_stat_kcache (`2.3.2`, PG15–19)

### EN
- **Spill triggers**: pg_stat_kcache itself is lightweight, though it directly helps detect CPU and physical read/write spikes caused by temp file spills from other workloads.
- **Memory control**: No special work_mem setting is required for pg_stat_kcache views; keep scraping queries simple and indexed by queryid.
- **Observability**: Correlate pg_stat_kcache user/system time and physical writes with pg_stat_statements temp_blks_written and log_temp_files to pinpoint spill-heavy queries.
- **Mitigation**: Use telemetry snapshots to prioritize tuning the highest temp-writing queries rather than raising global work_mem blindly.
- **Verification items**:
  - Verify monitoring queries against pg_stat_kcache views execute without spilling.
  - Confirm spill-heavy test queries show expected I/O deltas in telemetry.
  - Ensure stats reset procedures preserve baseline spill comparisons.

### JA
- **スピル発生要因**: pg_stat_kcache自体は軽量ですが、他ワークロードの一時ファイルスピルに伴うCPU負荷や物理読み書きスパイクを検出するのに役立ちます。
- **メモリ制御**: pg_stat_kcacheビュー参照に特別なwork_mem設定は不要です。スクレイプクエリはシンプルかつqueryidベースに保ちます。
- **観測方法**: pg_stat_kcacheのCPU時間・物理書込量とpg_stat_statementsのtemp_blks_writtenやlog_temp_filesを突き合わせ、スピル多発クエリを特定します。
- **緩和策**: グローバルなwork_memを一律に上げるのではなく、観測データから一時書込量の大きいクエリを優先的に改善します。
- **検証項目**:
  - pg_stat_kcacheビューへの監視クエリ自体がスピルしないことを確認する。
  - スピル誘発テストクエリで想定どおりI/O差分が観測されることを確認する。
  - 統計リセット手順でスピル比較用の基準値が失われないことを確認する。

## pg_statsinfo (`18.0`, PG18)

### EN
- **Spill triggers**: Reporting queries aggregating long-retention snapshots or sorting large alert/log histories can spill to temp files in the statsinfo repository.
- **Memory control**: Scope work_mem for analytical repository reports separately from OLTP traffic and enforce temp_file_limit on ad-hoc history queries.
- **Observability**: Monitor snapshot repository temp_bytes/temp_files alongside disk free space and snapshot retention growth.
- **Mitigation**: Filter historical reports by narrow time ranges and prune expired snapshot partitions on schedule.
- **Verification items**:
  - Verify routine snapshot capture runs without generating temp spills.
  - Confirm historical trend reports use time-bounded predicates.
  - Check repository temp disk headroom covers peak reporting periods.

### JA
- **スピル発生要因**: 長期保持スナップショットを集計するレポートクエリや大規模ログ履歴ソートは、statsinfoリポジトリ側で一時ファイルへスピルしえます。
- **メモリ制御**: 分析レポート用のwork_memはOLTP処理と分けて設定し、アドホック履歴クエリにはtemp_file_limitを適用します。
- **観測方法**: スナップショットリポジトリのtemp_bytes／temp_files、ディスク空き容量、保持期間による増加傾向を監視します。
- **緩和策**: 履歴レポートに狭い期間条件を指定し、期限切れスナップショットを計画的に削除します。
- **検証項目**:
  - 定常スナップショット収集が一時ファイルスピルなしで動作することを確認する。
  - 履歴トレンドレポートが期間限定述語を使用していることを確認する。
  - ピーク時のレポート実行に十分なリポジトリ一時領域があることを確認する。

## pg_tokenizer (`0.1.1`, PG15–18)

### EN
- **Spill triggers**: Bulk document tokenization followed by sorting, grouping, or building inverted indexes over token arrays can spill sort/hash state to temp files.
- **Memory control**: Size maintenance_work_mem for bulk index builds and keep batch tokenization chunked so concurrent work_mem stays predictable.
- **Observability**: Track EXPLAIN (ANALYZE, BUFFERS) temp read/written blocks during batch tokenization and monitor log_temp_files.
- **Mitigation**: Process corpus ingestion in bounded batches and defer non-essential sorting until after token filtering.
- **Verification items**:
  - Measure temp file usage for a representative batch tokenization job.
  - Confirm index build memory usage aligns with maintenance_work_mem limits.
  - Verify concurrent tokenization jobs do not crowd temp disk space.

### JA
- **スピル発生要因**: 一括文書トークン化に続くソート・集計・トークン配列への転置インデックス構築は、ソート／ハッシュ状態を一時ファイルへスピルさせます。
- **メモリ制御**: 一括インデックス構築向けにmaintenance_work_memを見積もり、同時実行時のwork_mem消費を安定させるためバッチ処理を分割します。
- **観測方法**: 一括トークン化時のEXPLAIN (ANALYZE, BUFFERS) のtemp read／writtenブロックとlog_temp_filesを追跡します。
- **緩和策**: コーパス投入を適切なバッチサイズに分割し、不要なソートはトークン絞り込み後に回します。
- **検証項目**:
  - 代表的な一括トークン化ジョブの一時ファイル使用量を計測する。
  - インデックス構築時のメモリ消費がmaintenance_work_mem上限内に収まることを確認する。
  - 同時トークン化ジョブで一時ディスク領域が逼迫しないことを確認する。

## pg_uuidv7 (`1.8.0`, PG15–19)

### EN
- **Spill triggers**: Generating UUIDv7 values creates negligible memory overhead; spills happen only during large sorts, joins, or DISTINCT scans over wide UUID-keyed tables.
- **Memory control**: Standard work_mem sizing applies; leveraging UUIDv7 time-ordering indexes reduces external sort frequency for recent-window queries.
- **Observability**: Verify EXPLAIN (ANALYZE, BUFFERS) uses B-tree index scans rather than external merge sorts for ORDER BY id DESC LIMIT queries.
- **Mitigation**: Keep indexes compact with routine maintenance and avoid unnecessary full-table sorts when time-ordered UUIDv7 scans suffice.
- **Verification items**:
  - Confirm recent-row UUIDv7 ORDER BY queries use index scans without spilling.
  - Verify bulk backfills sorting UUIDv7 rows stay within temp_file_limit.
  - Check temp_files remains steady during normal insert-heavy workloads.

### JA
- **スピル発生要因**: UUIDv7生成自体のメモリ負荷はごく小さく、大規模テーブルに対するソート・結合・DISTINCT走査時にのみスピルが発生します。
- **メモリ制御**: 通常のwork_mem指針を適用します。UUIDv7の時系列順序インデックスを活用すると直近データ取得の外部ソートを減らせます。
- **観測方法**: ORDER BY id DESC LIMITクエリが外部マージソートではなくB-treeインデックススキャンを使っているかEXPLAIN (ANALYZE, BUFFERS)で確認します。
- **緩和策**: 定期保守でインデックスを健全に保ち、時系列順スキャンで足りる場合に不要な全表ソートを避けます。
- **検証項目**:
  - 直近行のUUIDv7 ORDER BYクエリがスピルなしインデックススキャンとなることを確認する。
  - UUIDv7行ソートを伴う一括バックフィルがtemp_file_limit内に収まることを確認する。
  - 通常のINSERT中心負荷でtemp_filesが増加しないことを確認する。

## sqlite_fdw (`2.5.0`, PG18)

### EN
- **Spill triggers**: Joins or sorts combining large foreign SQLite tables with local tables may materialize remote rows locally and spill hash/sort state to temp files.
- **Memory control**: Bound concurrent FDW sessions with conservative work_mem and enforce temp_file_limit to protect the host volume shared with SQLite files.
- **Observability**: Check EXPLAIN (ANALYZE, BUFFERS) for large materialized Foreign Scan inputs and monitor OS disk free space on shared temp/SQLite volumes.
- **Mitigation**: Keep SQLite foreign tables scoped to appropriate sizes, filter early, and separate PostgreSQL temp directories from SQLite files when feasible.
- **Verification items**:
  - Verify representative sqlite_fdw joins do not trigger unexpected temp spikes.
  - Confirm PostgreSQL temp growth cannot exhaust disk space needed by SQLite WAL files.
  - Check failed or canceled FDW scans release temp files cleanly.

### JA
- **スピル発生要因**: 大きなSQLite外部テーブルとローカルテーブルの結合・ソートでは、取得行のローカル実体化によりハッシュ／ソート状態が一時ファイルへスピルします。
- **メモリ制御**: 同時実行FDWセッション向けにwork_memを控えめにし、SQLiteファイルと共有するホストボリューム保護のためtemp_file_limitを設定します。
- **観測方法**: EXPLAIN (ANALYZE, BUFFERS) で大きなForeign Scan入力が実体化されていないか確認し、共有ボリュームの空き容量を監視します。
- **緩和策**: SQLite外部テーブルは適切な規模に保ち、早期フィルタを適用し、可能であればPostgreSQL一時領域とSQLite配置領域を分離します。
- **検証項目**:
  - 代表的なsqlite_fdw結合で想定外の一時ファイル急増がないことを確認する。
  - PostgreSQL一時領域の膨張がSQLite WALファイルの空き容量を圧迫しないことを確認する。
  - 失敗／キャンセルされたFDW走査の一時ファイルが確実に解放されることを確認する。

## vectorscale (`0.9.1`, PG15–18)

### EN
- **Spill triggers**: DiskANN index builds, large vector re-ranking sorts, and wide hybrid joins combining embeddings with metadata can consume significant memory and spill to disk.
- **Memory control**: Size maintenance_work_mem carefully for DiskANN builds and keep concurrent query work_mem balanced against OS cache and vector index needs.
- **Observability**: Monitor temp_bytes/temp_files during index creation and capture EXPLAIN (ANALYZE, BUFFERS) on hybrid vector+metadata queries.
- **Mitigation**: Use DiskANN index scans with appropriate LIMIT clauses, batch large vector ingestions, and separate heavy index rebuilds from peak query traffic.
- **Verification items**:
  - Measure peak temp and memory usage during a staging DiskANN index build.
  - Confirm hybrid vector+metadata queries avoid unexpected disk sorts.
  - Verify temp_file_limit prevents runaway ad-hoc vector sorts from filling disk.

### JA
- **スピル発生要因**: DiskANNインデックス構築・大規模ベクトル再ランキングソート・埋め込みとメタデータのハイブリッド結合は、大量メモリ消費とディスクスピルを起こしえます。
- **メモリ制御**: DiskANN構築向けにmaintenance_work_memを慎重に設定し、同時クエリwork_memとOSキャッシュ／ベクトルインデックス領域の均衡を保ちます。
- **観測方法**: インデックス作成中のtemp_bytes／temp_filesを監視し、ハイブリッド検索クエリのEXPLAIN (ANALYZE, BUFFERS)を取得します。
- **緩和策**: 適切なLIMIT付きでDiskANNインデックス検索を活用し、大規模ベクトル投入をバッチ分割し、再構築はピーク時間帯を避けます。
- **検証項目**:
  - ステージングでのDiskANN構築時のピーク一時領域・メモリ使用量を計測する。
  - ハイブリッド検索クエリで不要なディスクソートが起きないことを確認する。
  - temp_file_limitが過大なアドホックベクトルソートのディスク枯渇を防ぐことを確認する。

## zhparser (`2.3`, PG15–19)

### EN
- **Spill triggers**: Large Chinese corpus indexing, batch tsvector updates, and unindexed full-text ranking sorts can spill sort buffers and index build data to temp files.
- **Memory control**: Allocate maintenance_work_mem for planned GIN builds and keep session work_mem bounded for concurrent full-text search traffic.
- **Observability**: Review temp_files/temp_bytes during batch reindexing and inspect EXPLAIN (ANALYZE, BUFFERS) for Sort nodes on top-N ranked queries.
- **Mitigation**: Filter candidate documents before ranking, batch large dictionary-driven backfills, and run full reindexing off-peak.
- **Verification items**:
  - Measure temp usage during a representative zhparser GIN index build.
  - Confirm top-N full-text queries avoid unnecessary external merge sorts.
  - Verify temp disk headroom covers concurrent search and batch indexing.

### JA
- **スピル発生要因**: 大規模中国語コーパスのインデックス構築・tsvector一括更新・インデックスなしのランキングソートは、ソートバッファや構築データを一時ファイルへスピルさせます。
- **メモリ制御**: 計画的なGIN構築向けにmaintenance_work_memを割り当て、同時全文検索向けにセッションwork_memを抑えます。
- **観測方法**: 一括再インデックス時のtemp_files／temp_bytesを確認し、上位N件ランキング検索のEXPLAIN (ANALYZE, BUFFERS)でSortノードを点検します。
- **緩和策**: ランキング前に候補文書を絞り込み、辞書更新に伴う大規模バックフィルを分割し、全再構築はオフピークに実施します。
- **検証項目**:
  - 代表的なzhparser GINインデックス構築時の一時領域使用量を計測する。
  - 上位N件全文検索で不要な外部マージソートが起きないことを確認する。
  - 同時検索とバッチ構築が重なっても一時ディスク余力が確保されることを確認する。
