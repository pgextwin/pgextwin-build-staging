# 正式収録16拡張 マテリアライズドビュー・リフレッシュ運用確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-materialized-view-refresh-cards-en-ja-v1`
- 切替理由: 当初依頼「ロック・デッドロック確認カード」が `#2049`（HEAD `945d6620b861acd7abb7ea1dabd8f1e0304497d1` / `rehearsal/approved-16-transaction-isolation-lock-cards-en-ja-v1`）と重複のため、未カバーの「マテリアライズドビュー・リフレッシュ運用確認カード」へ切替（`#1945`〜`#2055` 該当キーワード 0件）。
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator for distinct counts stored as HLL sketches.
- **Materialized view & refresh checks**:
  - Refresh strategy: designing HLL rollup materialized views so `REFRESH MATERIALIZED VIEW CONCURRENTLY` has a qualifying unique index on bucket keys without NULL collisions.
  - Freshness and dependencies: tracking last-refresh timestamps alongside dashboard charts so stale HLL estimates are clearly distinguished from live source tables.
  - Resource and maintenance impact: accounting for full-recompute cost vs. incremental staging merges and running ANALYZE after large refreshes.
- **Pre-change verification**: Rehearse both initial and concurrent refreshes on a staged HLL materialized view, confirming unique-index validity, sketch parity, and query latency during refresh.
- **Troubleshooting**: If HLL refresh fails or blocks readers, check for missing unique index required by CONCURRENTLY, duplicate bucket keys, or long-running sketch recomputations.

### JA (`hll-ja`)
- **役割**: HLLスケッチとしてユニーク件数を保持する確率的カーディナリティ推定拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: HLL集計マテリアライズドビューで `CONCURRENTLY` を利用できるよう、NULL衝突のない一意インデックスをバケットキーへ設計すること。
  - 鮮度と依存関係: ダッシュボード表示と併せて最終リフレッシュ時刻を管理し、最新ソース表と近似スナップショットの差を明示すること。
  - 負荷と保守影響: 全件再計算コストと差分ステージング統合の得失を比較し、大規模リフレッシュ後にANALYZEを実施すること。
- **変更前の検証手順**: 検証環境で初回・CONCURRENTLY双方のリフレッシュを実行し、一意索引有効性・スケッチ整合性・リフレッシュ中応答を確認します。
- **問題発生時の切り分け**: HLLリフレッシュが失敗・読取ブロックした場合は、CONCURRENTLY用一意索引の欠落、重複バケットキー、長時間再計算を切り分けます。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Materialized view & refresh checks**:
  - Refresh strategy: pinning explicit collations on text grouping/unique keys inside materialized views so `CONCURRENTLY` diffs behave deterministically across sessions.
  - Freshness and dependencies: noting collation updates may require rebuilding dependent materialized views and their unique/secondary indexes.
  - Resource and maintenance impact: monitoring sort memory and runtime when refreshing wide multilingual aggregations.
- **Pre-change verification**: Test materialized view creation, concurrent refresh, and localized search queries under every target locale in staging.
- **Troubleshooting**: If refresh reports duplicate-key errors or unexpected row order, inspect collation mismatches on the unique index and verify active locale settings.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: `CONCURRENTLY` の差分比較をセッション間で安定させるため、文字列グループ/一意キーに照合順序を明示固定すること。
  - 鮮度と依存関係: 照合順序更新時に依存マテリアライズドビューと一意/二次インデックスの再構築要否を確認すること。
  - 負荷と保守影響: 幅広の多言語集計ビューをリフレッシュする際のソートメモリと所要時間を観測すること。
- **変更前の検証手順**: 検証環境で対象ロケールごとにマテビュー作成・CONCURRENTLYリフレッシュ・多言語検索を確認します。
- **問題発生時の切り分け**: リフレッシュで重複キーエラーや順序異常が出た場合は、一意索引の照合順序不一致と有効ロケール設定を切り分けます。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Materialized view & refresh checks**:
  - Refresh strategy: caching slow external ODBC reads in materialized views with `CONCURRENTLY` enabled (requiring a unique index) so readers never stall during remote pulls.
  - Freshness and dependencies: tracking remote sync timestamps and handling transient ODBC outages gracefully without wiping previously served snapshot rows.
  - Resource and maintenance impact: isolating remote refresh schedules from peak local traffic and guarding against long open transactions.
- **Pre-change verification**: Rehearse full and concurrent refreshes against a staged ODBC foreign table, including a simulated remote failure ensuring prior data remains readable.
- **Troubleshooting**: If ODBC-backed refreshes fail or stall, verify remote connectivity/driver health, confirm unique-index keys stay unique on the external source, and inspect timeout logs.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: 遅延する外部ODBC読込をマテビューへキャッシュし、読取停止を防ぐため一意索引付きで `CONCURRENTLY` を検討すること。
  - 鮮度と依存関係: リモート同期時刻を追跡し、一時的なODBC障害時でも既存スナップショットが消えない運用にすること。
  - 負荷と保守影響: リモートリフレッシュをピーク時間帯から分離し、長時間トランザクション化を防ぐこと。
- **変更前の検証手順**: 検証用ODBC外部テーブルで通常/CONCURRENTLYリフレッシュを実行し、障害模擬時に既存データが参照可能なことを確認します。
- **問題発生時の切り分け**: ODBC由来のリフレッシュが失敗・停滞した場合は、外部接続/ドライバ状態、外部側キーの一意性、タイムアウトログを切り分けます。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Materialized view & refresh checks**:
  - Refresh strategy: documenting which GraphQL-exposed views are backed by materialized snapshots and ensuring unique indexes allow non-blocking concurrent refreshes.
  - Freshness and dependencies: exposing last-updated metadata where API clients need to know snapshot staleness after writes.
  - Resource and maintenance impact: coordinating chained materialized view refreshes so GraphQL clients never observe half-updated dependent summaries.
- **Pre-change verification**: Verify GraphQL queries read consistently before, during, and after a concurrent refresh of the backing materialized view in staging.
- **Troubleshooting**: If API dashboards show stale or inconsistent metrics, check refresh job completion order, unique-index eligibility for CONCURRENTLY, and view definition drift.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: GraphQL公開ビューのうちマテビュー裏付けのものを明示し、非ブロッキング更新のため一意索引を整備すること。
  - 鮮度と依存関係: 書込後に鮮度判定が必要なAPIクライアント向けに最終更新メタデータを提供すること。
  - 負荷と保守影響: 依存マテビューの連鎖リフレッシュ順を管理し、更新途中の不整合な集計を返さないこと。
- **変更前の検証手順**: 検証環境で裏付けマテビューのCONCURRENTLYリフレッシュ前・中・後にGraphQL照会を実行し、読取整合性を確認します。
- **問題発生時の切り分け**: API画面で古い値や不整合が出た場合は、リフレッシュ完了順、CONCURRENTLY用一意索引、ビュー定義差異を切り分けます。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Materialized view & refresh checks**:
  - Refresh strategy: indexing the raw integer primary key (not only encoded strings) on materialized views so `CONCURRENTLY` comparisons remain fast and exact.
  - Freshness and dependencies: noting that changing salt/alphabet/min-length requires a full materialized view refresh to regenerate encoded columns.
  - Resource and maintenance impact: checking index rebuild cost after hashid parameter changes.
- **Pre-change verification**: Confirm concurrent refresh succeeds with an integer unique index and test regenerating encoded values after a staged config change.
- **Troubleshooting**: If hashid values inside a materialized view look stale or refresh fails, inspect whether salt/alphabet changed without refreshing and check unique-index integrity.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: `CONCURRENTLY` 比較を高速・厳密に保つため、符号化文字列だけでなく元の整数主キーにも一意索引を張ること。
  - 鮮度と依存関係: salt/alphabet/最小長を変更した場合、符号化列を再生成するためフルリフレッシュが必要な点を明記すること。
  - 負荷と保守影響: hashid設定変更後のインデックス再構築コストを見積もること。
- **変更前の検証手順**: 検証環境で整数一意索引を用いたCONCURRENTLYリフレッシュと、設定変更後の再生成手順を確認します。
- **問題発生時の切り分け**: マテビュー内のhashidが古い・リフレッシュが失敗する場合は、設定変更後の未リフレッシュ有無と一意索引整合性を切り分けます。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Materialized view & refresh checks**:
  - Refresh strategy: materializing expensive Chinese `tsvector` outputs with a unique document-ID index so searches remain fast and concurrent refreshes stay non-blocking.
  - Freshness and dependencies: refreshing dependent materialized views and GIN indexes whenever custom jieba dictionaries change.
  - Resource and maintenance impact: scheduling full rebuilds during low-traffic windows because re-tokenizing large Chinese corpora is CPU- and I/O-intensive.
- **Pre-change verification**: Test refreshing a staged Chinese full-text materialized view after a dictionary tweak, checking tokenization parity and GIN index health.
- **Troubleshooting**: If Chinese search hits miss new terms after dictionary updates, verify the materialized view was refreshed and inspect GIN index size/state.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: 高負荷な中国語 `tsvector` をマテビュー化し、一意文書ID索引を付けて非ブロッキング更新と高速検索を両立させること。
  - 鮮度と依存関係: カスタムjieba辞書変更時は依存マテビューとGINインデックスの更新を必ず実施すること。
  - 負荷と保守影響: 大規模中国語コーパスの再トークン化はCPU/I/O負荷が高いため低負荷時間帯に計画すること。
- **変更前の検証手順**: 検証環境で辞書変更後の中国語全文マテビューをリフレッシュし、分割結果一致とGIN索引健全性を確認します。
- **問題発生時の切り分け**: 辞書更新後に新語が検索ヒットしない場合は、マテビューの未リフレッシュ有無とGIN索引状態を切り分けます。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Materialized view & refresh checks**:
  - Refresh strategy: flattening validated JSON/JSONB fields into typed materialized view columns with a unique key index supporting `CONCURRENTLY`.
  - Freshness and dependencies: tracking schema-rule updates that alter extracted/validated view columns or filter eligibility.
  - Resource and maintenance impact: handling validation errors cleanly so a single malformed source row does not break scheduled refreshes silently.
- **Pre-change verification**: Run staged refreshes with valid and edge-case JSON payloads; verify concurrent refresh succeeds and errors surface clearly in logs.
- **Troubleshooting**: If scheduled refreshes abort, inspect source rows failing schema validation or type casts and verify unique-index uniqueness on flattened keys.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: 検証済みJSON/JSONB項目を型付きマテビュー列へ展開し、`CONCURRENTLY` 対応の一意キー索引を設けること。
  - 鮮度と依存関係: 抽出列やフィルタ条件に影響するスキーマ規則変更をリフレッシュ手順と連動させること。
  - 負荷と保守影響: 1件の不正ソース行で定期リフレッシュが静かに失敗しないよう検証エラー監視を備えること。
- **変更前の検証手順**: 検証環境で正常・境界JSONデータを用いてリフレッシュを実行し、CONCURRENTLY成功とエラーログ出力を確認します。
- **問題発生時の切り分け**: 定期リフレッシュが中断した場合は、スキーマ検証や型変換に失敗したソース行と展開キーの一意性を切り分けます。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Materialized view & refresh checks**:
  - Refresh strategy: staging analytical rollups in materialized views before exporting Parquet snapshots so exported files represent a consistent state.
  - Freshness and dependencies: refreshing upstream materialized views strictly before launching dependent Parquet export jobs.
  - Resource and maintenance impact: running ANALYZE after refreshes and coordinating disk headroom for concurrent view rebuilds plus Parquet staging files.
- **Pre-change verification**: Rehearse the sequence (refresh materialized view → verify row count/timestamp → export Parquet) in staging before scheduling.
- **Troubleshooting**: If exported Parquet files contain stale data, verify job ordering ensured refresh finished successfully prior to export and check refresh failure logs.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: Parquet出力前に分析集計をマテビューへ固定し、出力ファイルが一貫状態を表すようにすること。
  - 鮮度と依存関係: 依存するParquetエクスポートジョブの開始前に上流マテビューのリフレッシュ完了を確認すること。
  - 負荷と保守影響: リフレッシュ後にANALYZEを実行し、ビュー再構築とParquet一時ファイル双方のディスク余力を確保すること。
- **変更前の検証手順**: 検証環境で「マテビュー更新 → 件数/時刻確認 → Parquet書出」の順序をリハーサルします。
- **問題発生時の切り分け**: 出力Parquetに古いデータが入っていた場合は、書出前にリフレッシュが正常完了していたかとエラーログを切り分けます。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Materialized view & refresh checks**:
  - Refresh strategy: precomputing heavy pairwise/candidate similarity scores inside materialized views with a unique key index enabling concurrent refreshes.
  - Freshness and dependencies: refreshing materialized views whenever active similarity algorithms or threshold GUCs change.
  - Resource and maintenance impact: scheduling CPU-heavy similarity refreshes off-peak to avoid starving interactive queries.
- **Pre-change verification**: Benchmark staged full vs. concurrent refreshes on a representative candidate set and verify score parity with live calculations.
- **Troubleshooting**: If precomputed similarity recommendations look outdated or refresh stalls, check GUC algorithm drift, missing unique indexes, and CPU saturation.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: 重い類似度スコアをマテビューへ事前計算し、一意キー索引によりCONCURRENTLY更新を可能にすること。
  - 鮮度と依存関係: 使用アルゴリズムやしきい値GUC設定を変更した際はマテビューを必ず再リフレッシュすること。
  - 負荷と保守影響: CPU負荷の高い類似度リフレッシュをオフピークへ配置し、対話クエリ圧迫を避けること。
- **変更前の検証手順**: 検証環境で代表候補集合に対する通常/CONCURRENTLYリフレッシュを比較し、ライブ計算とのスコア一致を確認します。
- **問題発生時の切り分け**: 事前計算の推奨結果が古い・リフレッシュが停滞する場合は、GUC設定ずれ、一意索引欠落、CPU飽和を切り分けます。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Materialized view & refresh checks**:
  - Refresh strategy: snapshotting kcache deltas periodically rather than assuming raw cumulative views remain historical.
  - Freshness and dependencies: using kcache CPU/I/O deltas to measure the real OS cost of materialized view refreshes over time.
  - Resource and maintenance impact: watching I/O spikes during `CONCURRENTLY` diffing and full view rebuilds.
- **Pre-change verification**: Capture baseline kcache CPU/I/O deltas during a staged materialized view refresh to quantify maintenance overhead.
- **Troubleshooting**: If refresh duration lengthens unexpectedly, compare kcache read/write I/O and CPU deltas against historical baselines to spot plan or data-growth regressions.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: 累計ビューを履歴とみなさず、kcache差分を定期スナップショットとして保存すること。
  - 鮮度と依存関係: マテビューリフレッシュの実OS負荷を経時把握するためにkcacheのCPU/I/O差分を活用すること。
  - 負荷と保守影響: `CONCURRENTLY` 差分比較やフル再構築中のI/Oスパイクを監視すること。
- **変更前の検証手順**: 検証環境でマテビューリフレッシュ中のkcache CPU/I/O差分ベースラインを取得し、保守負荷を把握します。
- **問題発生時の切り分け**: リフレッシュ所要時間が伸びた場合は、過去ベースラインとの読込/書込I/O・CPU差分比較からデータ増大や計画劣化を切り分けます。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Materialized view & refresh checks**:
  - Refresh strategy: building reporting dashboards on materialized views over snapshot history with unique indexes for non-blocking refreshes.
  - Freshness and dependencies: alerting when scheduled materialized view refresh jobs fail, skip, or exceed expected duration.
  - Resource and maintenance impact: tracking refresh lock waits, temp-file usage, and bloat generated by repeated full/concurrent refreshes.
- **Pre-change verification**: Confirm pg_statsinfo monitors staged materialized view refresh jobs cleanly and surfaces deliberate failure/delay alerts.
- **Troubleshooting**: If operational reports freeze at an old timestamp, inspect scheduler logs, pg_statsinfo lock-wait snapshots, and last successful refresh status.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: スナップショット履歴上のレポートをマテビュー化し、非ブロッキング更新用の一意索引を設けること。
  - 鮮度と依存関係: 定期リフレッシュの失敗・スキップ・長時間化を検知するアラートを設けること。
  - 負荷と保守影響: 反復リフレッシュに伴うロック待ち・一時ファイル使用・膨張を監視すること。
- **変更前の検証手順**: 検証環境でpg_statsinfoがマテビューリフレッシュを捕捉し、意図的な失敗/遅延を検知できることを確認します。
- **問題発生時の切り分け**: 運用レポートが古い時刻で止まった場合は、スケジューラログ・ロック待ちスナップショット・最終成功状態を切り分けます。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Materialized view & refresh checks**:
  - Refresh strategy: caching tokenized document representations in materialized views with a unique document-ID index for `CONCURRENTLY` updates.
  - Freshness and dependencies: refreshing dependent materialized views whenever tokenizer configurations or dictionaries change.
  - Resource and maintenance impact: budgeting CPU and disk space for full token rebuilds during low-traffic windows.
- **Pre-change verification**: Run staged concurrent refresh after updating sample documents and tokenizer config; verify token parity and non-blocking reads.
- **Troubleshooting**: If search tokens appear stale or refresh fails, confirm tokenizer config sync, unique-index validity, and refresh job logs.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: トークン化結果をマテビューへキャッシュし、`CONCURRENTLY` 更新用の一意文書ID索引を設けること。
  - 鮮度と依存関係: トークナイザ設定・辞書変更時は依存マテビューを必ずリフレッシュすること。
  - 負荷と保守影響: フル再構築のCPU・ディスク余力を確保し低負荷時間帯に実行すること。
- **変更前の検証手順**: 検証環境で文書/設定更新後にCONCURRENTLYリフレッシュを実行し、トークン一致と非ブロッキング読込を確認します。
- **問題発生時の切り分け**: 検索トークンが古い・リフレッシュが失敗する場合は、設定反映有無・一意索引有効性・ジョブログを切り分けます。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Materialized view & refresh checks**:
  - Refresh strategy: using stable UUIDv7 primary keys for the unique index required by `REFRESH MATERIALIZED VIEW CONCURRENTLY`.
  - Freshness and dependencies: confirming materialized view queries never call `uuid_generate_v7()` inside the view definition if deterministic diffs are expected.
  - Resource and maintenance impact: monitoring B-tree unique index bloat on frequently refreshed UUIDv7-keyed materialized views.
- **Pre-change verification**: Verify `CONCURRENTLY` refreshes succeed cleanly without regenerating keys, and confirm deterministic row counts before/after refresh.
- **Troubleshooting**: If concurrent refreshes rewrite every row unnecessarily, inspect the view definition for volatile UUIDv7 generator calls.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: `CONCURRENTLY` に必須の一意索引へ安定したUUIDv7主キーを採用すること。
  - 鮮度と依存関係: 決定的な差分比較のため、マテビュー定義内で `uuid_generate_v7()` のようなvolatile生成関数を呼ばないこと。
  - 負荷と保守影響: 高頻度リフレッシュされるUUIDv7キー付きマテビューのB-tree一意索引膨張を監視すること。
- **変更前の検証手順**: 検証環境でキー再生成なしのCONCURRENTLYリフレッシュ成功と、リフレッシュ前後の件数決定性を確認します。
- **問題発生時の切り分け**: CONCURRENTLYで毎回全行が書き換わる場合は、ビュー定義内にvolatileなUUIDv7生成呼び出しが混入していないかを切り分けます。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Materialized view & refresh checks**:
  - Refresh strategy: offloading repeated SQLite reads into local PostgreSQL materialized views refreshed on a controlled cadence with a unique index for `CONCURRENTLY`.
  - Freshness and dependencies: documenting staleness tolerance and protecting cached snapshots when the SQLite file is locked or temporarily unavailable.
  - Resource and maintenance impact: serializing refreshes so multiple jobs never contend on the same SQLite file.
- **Pre-change verification**: Rehearse normal and concurrent refreshes from a staged SQLite foreign table, verifying prior snapshot stays accessible if SQLite returns locked/busy.
- **Troubleshooting**: If refresh fails with locked/type errors, check SQLite writer contention, storage-class consistency, and unique-key duplicates.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: 反復SQLite読込をローカルマテビューへ退避し、一意索引付きで `CONCURRENTLY` を制御された周期で実行すること。
  - 鮮度と依存関係: 許容遅延を明記し、SQLiteファイルがロック中・一時不通でも既存キャッシュを保護すること。
  - 負荷と保守影響: 同一SQLiteファイルへ複数リフレッシュが競合しないよう直列実行すること。
- **変更前の検証手順**: 検証用SQLite外部表で通常/CONCURRENTLYリフレッシュを実行し、busy/locked模擬時も既存データが読めることを確認します。
- **問題発生時の切り分け**: locked/型エラーで失敗した場合は、SQLite書込競合、ストレージクラス整合性、一意キー重複を切り分けます。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Materialized view & refresh checks**:
  - Refresh strategy: confirming unique row IDs enable `CONCURRENTLY` refreshes when materializing joined embedding tables, and checking whether ANN indexes rebuild cleanly after refresh.
  - Freshness and dependencies: tracking embedding-model version tags inside refresh pipelines so stale vectors never mix with newly generated embeddings.
  - Resource and maintenance impact: accounting for significant memory/I/O overhead when refreshing large vector materialized views and maintaining vector indexes.
- **Pre-change verification**: Run a staged refresh on a representative vector materialized view, verify ANN index health and search sanity, and monitor memory/I/O peaks.
- **Troubleshooting**: If ANN recall drops or refresh takes far longer than expected, inspect embedding size/count growth, vector-index bloat, and concurrent refresh diff cost.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: 結合済み埋め込みテーブルをマテビュー化する際は一意ID索引で `CONCURRENTLY` を可能にし、更新後のANN索引健全性を確認すること。
  - 鮮度と依存関係: 古いベクトルと新規埋め込みの混在を防ぐため、モデル版数タグをリフレッシュ手順で管理すること。
  - 負荷と保守影響: 大規模ベクトルマテビューのリフレッシュと索引維持に伴うメモリ/I/O負荷を見積もること。
- **変更前の検証手順**: 検証環境の代表ベクトルマテビューでリフレッシュを実行し、ANN索引健全性・検索妥当性・メモリ/I/Oピークを確認します。
- **問題発生時の切り分け**: ANN品質低下やリフレッシュ長時間化が起きた場合は、埋め込み件数/サイズ増大、ベクトル索引膨張、CONCURRENTLY差分コストを切り分けます。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Materialized view & refresh checks**:
  - Refresh strategy: materializing Chinese `tsvector` outputs with a unique document-ID index to enable fast GIN search and `CONCURRENTLY` refreshes.
  - Freshness and dependencies: coordinating materialized view refreshes after any SCWS custom dictionary updates.
  - Resource and maintenance impact: scheduling full Chinese re-tokenization refreshes during off-peak hours and running ANALYZE afterward.
- **Pre-change verification**: Update a sample SCWS dictionary in staging, refresh the Chinese full-text materialized view, and confirm new terms appear in searches.
- **Troubleshooting**: If new Chinese terms fail to match or refresh slows, check whether the materialized view was refreshed post-dictionary update and inspect GIN index health.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **マテリアライズドビュー・リフレッシュ運用の確認観点**:
  - リフレッシュ戦略: 中国語 `tsvector` 出力をマテビュー化し、一意文書ID索引で高速GIN検索と `CONCURRENTLY` 更新を両立させること。
  - 鮮度と依存関係: SCWSカスタム辞書更新後は必ず依存マテビューをリフレッシュすること。
  - 負荷と保守影響: 大規模中国語再トークン化リフレッシュはオフピークに実行し、完了後ANALYZEを行うこと。
- **変更前の検証手順**: 検証環境でSCWS辞書更新後に中国語全文マテビューをリフレッシュし、新語が検索ヒットすることを確認します。
- **問題発生時の切り分け**: 新語がヒットしない・リフレッシュが遅い場合は、辞書更新後の未リフレッシュ有無とGIN索引健全性を切り分けます。

