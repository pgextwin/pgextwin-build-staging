# 正式収録16拡張 Vacuum・膨張対策確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-vacuum-bloat-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2049`（テーマ重複 0件 / 直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator storing HLL sketch values in tables.
- **Vacuum & bloat mitigation checks**:
  - Monitoring dead-tuple accumulation on frequently merged HLL summary tables where autovacuum may lag behind high-churn rollup updates.
  - Distinguishing table/TOAST bloat (large updated sketch payloads) from index bloat on bucket-key indexes.
  - Checking long-running analytical reads, unused replication slots, and stale planner statistics after bulk HLL sketch rebuilds.
- **Impact summary**: Repeated in-place updates of wide HLL sketches leave dead TOAST/heap tuples that grow disk footprint and slow rollup scans if autovacuum falls behind or is blocked.
- **Pre-change verification**: Run simulated repeated HLL merges in staging, observe heap/TOAST/index size growth and dead-tuple counts, and confirm autovacuum and ANALYZE run as expected.
- **Troubleshooting**: If HLL table size keeps growing despite deletes or updates, check whether active snapshots or inactive replication slots pin xmin horizons, verify TOAST table vacuuming, and refresh planner stats.

### JA (`hll-ja`)
- **役割**: HLLスケッチ値をテーブルに保持する確率的カーディナリティ推定拡張。
- **Vacuum・膨張対策の確認観点**:
  - 高頻度でマージ更新されるHLLサマリーテーブルで不要行蓄積とautovacuum追従状況を監視すること。
  - 大きなスケッチ更新に伴うテーブル/TOAST膨張と、バケットキーのインデックス膨張を切り分けて見ること。
  - 長時間分析クエリ・未使用レプリケーションスロットによる回収阻害と、大量再構築後の統計情報更新を確認すること。
- **影響まとめ**: 幅広のHLLスケッチを繰り返し更新するとheap/TOASTに不要行が蓄積し、autovacuum遅延や阻害時に容量増大と集計遅延を招きます。
- **移行や設定変更前の検証手順**: 検証環境で連続HLLマージを実行し、heap/TOAST/インデックスサイズ推移・不要行数・autovacuumおよびANALYZEの稼働を確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: 更新・削除後もHLLテーブル容量が縮まらない場合は、古いスナップショットや未使用スロットによるxmin保持、TOASTテーブルの回収状況、統計情報鮮度を切り分けます。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Vacuum & bloat mitigation checks**:
  - Tracking dead-tuple churn and autovacuum cadence on multilingual tables that receive frequent localized text updates.
  - Separating table heap bloat from bloat in collation-dependent B-tree indexes after bulk locale or casing normalizations.
  - Ensuring long-running reports and unused replication slots do not block cleanup, and running ANALYZE after collation-sensitive data rewrites.
- **Impact summary**: Mass text rewrites inflate both heap pages and collation-based indexes, degrading sort performance and stale-statistic query plans until vacuumed and analyzed.
- **Pre-change verification**: Execute staged text normalization updates, measure table vs. index size deltas, and confirm post-update ANALYZE refreshes distribution statistics cleanly.
- **Troubleshooting**: If queries using ICU collations slow down after bulk edits, inspect index vs. heap bloat separately, check xmin-holding sessions/slots, and verify recent ANALYZE timestamps.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **Vacuum・膨張対策の確認観点**:
  - ローカライズ文字列の更新頻度が高い多言語テーブルで不要行蓄積とautovacuum頻度を把握すること。
  - ロケール・表記一括変換後に、テーブル本体膨張と照合順序依存B-treeインデックス膨張を区別すること。
  - 長時間レポートや未使用スロットによる回収阻害有無と、照合関連の一括書き換え後のANALYZE実施を確認すること。
- **影響まとめ**: 大量の文字列書き換えはheapと照合依存インデックス双方を膨張させ、統計陳腐化と相まってソート性能や実行計画を悪化させます。
- **移行や設定変更前の検証手順**: 検証環境で一括文字列更新を実施し、テーブル対インデックスの容量差分と更新後ANALYZEによる統計更新を確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: 一括編集後にICU照合クエリが遅い場合は、インデックス膨張とテーブル膨張の比率、xmin保持セッション/スロット、ANALYZE実行履歴を切り分けます。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Vacuum & bloat mitigation checks**:
  - Remembering PostgreSQL autovacuum does not clean remote ODBC sources, while local staging/cache tables populated via FDW still accumulate dead tuples.
  - Distinguishing remote storage bloat (managed by the external DB) from local heap/index bloat in mirror or materialized tables.
  - Watching for long-running FDW queries that pin local snapshots and block vacuum cleanup across unrelated local tables, plus refreshing ANALYZE stats on local mirrors.
- **Impact summary**: A single stalled ODBC read inside an open transaction holds back local xmin horizons and lets dead tuples accumulate across the entire PostgreSQL instance.
- **Pre-change verification**: Test FDW mirror refresh jobs in staging, confirm local staging tables trigger autovacuum and ANALYZE, and validate timeout handling prevents pinned snapshots.
- **Troubleshooting**: If local tables bloat during FDW sync windows, check for long-running ODBC queries or idle-in-transaction sessions holding snapshots, and inspect local mirror dead-tuple counts.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **Vacuum・膨張対策の確認観点**:
  - autovacuumはリモートODBC側を回収しない一方、FDW経由で取り込むローカル中間/キャッシュ表には不要行が蓄積する点を意識すること。
  - 外部DB側の容量膨張と、ローカル側のミラー/マテリアライズド表およびインデックス膨張を区別すること。
  - 長時間FDW照会がローカルスナップショットを保持して他表の回収を阻害しないか、およびローカルミラー表のANALYZE更新を確認すること。
- **影響まとめ**: オープン中のトランザクション内で遅延ODBC読込が続くとローカルxminが固定され、インスタンス全体の不要行回収が停滞します。
- **移行や設定変更前の検証手順**: 検証環境でFDWミラー更新ジョブを動かし、ローカル表でのautovacuum/ANALYZE稼働とタイムアウトによるスナップショット解放を確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: FDW同期時間帯にローカル表が膨張する場合は、スナップショットを握る長時間ODBCクエリやidle-in-transaction、ミラー表の不要行数を確認します。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Vacuum & bloat mitigation checks**:
  - Tracking autovacuum activity on API-facing tables experiencing heavy GraphQL mutation churn (updates/deletes).
  - Differentiating table heap bloat from secondary-index bloat on foreign-key and filter columns exposed through GraphQL.
  - Preventing oversized GraphQL reads from pinning snapshots and delaying vacuum, and confirming statistics stay fresh for API filter planners.
- **Impact summary**: High-churn GraphQL mutations combined with slow nested reads accelerate dead-tuple buildup, worsening pagination latency and index scan efficiency.
- **Pre-change verification**: Replay representative GraphQL mutation and read traffic in staging; monitor dead-tuple accumulation, autovacuum lag, index bloat, and ANALYZE freshness.
- **Troubleshooting**: If API read latency creeps upward, inspect dead-tuple counts on core tables, check index-to-table size ratios, and identify long-running GraphQL queries pinning snapshots.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **Vacuum・膨張対策の確認観点**:
  - GraphQLミューテーション（更新・削除）が集中するAPI公開テーブルのautovacuum稼働を追跡すること。
  - GraphQLで公開される外部キー・検索条件列のインデックス膨張とテーブル本体膨張を区別すること。
  - 過大なGraphQL読込がスナップショットを長期保持して回収を遅らせないこと、および統計情報の鮮度を維持すること。
- **影響まとめ**: 高頻度更新と遅いネスト読込が重なると不要行が急増し、ページング遅延やインデックス走査悪化を引き起こします。
- **移行や設定変更前の検証手順**: 検証環境で代表的なGraphQL読み書き負荷を再現し、不要行数・autovacuum遅延・インデックス膨張・ANALYZE鮮度を観測します。
- **膨張や処理遅延が進んだ場合の切り分け**: API読込が徐々に遅くなった場合は、主要テーブルの不要行数、インデックス/テーブル容量比、スナップショットを保持する長時間GraphQLクエリを切り分けます。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Vacuum & bloat mitigation checks**:
  - Monitoring dead-tuple churn on tables updated during batch ID backfills or hashid migration columns.
  - Distinguishing heap bloat from bloat in unique indexes built over encoded hashid strings.
  - Ensuring long-running backfill transactions do not block vacuum cleanup, and running ANALYZE once encoded columns are populated.
- **Impact summary**: Backfilling encoded hashid values across an entire table rewrites rows and bloats both the heap and any hashid lookup indexes until vacuumed and analyzed.
- **Pre-change verification**: Test batched hashid backfills in staging, verify dead-tuple cleanup between batches, and confirm index/heap sizes and planner statistics after completion.
- **Troubleshooting**: If lookup tables grow disproportionately after a hashid backfill, compare heap vs. hashid-index sizes, check for un-vacuumed dead tuples, and verify recent ANALYZE.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **Vacuum・膨張対策の確認観点**:
  - IDバックフィルやhashid列移行に伴う更新が多いテーブルの不要行蓄積を監視すること。
  - テーブル本体膨張と、符号化hashid文字列上に張られた一意インデックスの膨張を切り分けること。
  - 長時間バックフィルが回収を阻害しないようにし、列設定完了後にANALYZEを実施すること。
- **影響まとめ**: 全行へのhashidバックフィルは行書き換えを伴い、回収・統計更新までheapとhashid検索インデックスを膨張させます。
- **移行や設定変更前の検証手順**: 検証環境で分割hashidバックフィルを実行し、バッチ間の不要行回収、完了後の容量比・統計情報を確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: hashidバックフィル後にテーブルが不自然に肥大化した場合は、heap対hashidインデックス容量比、未回収不要行、ANALYZE履歴を切り分けます。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Vacuum & bloat mitigation checks**:
  - Monitoring dead-tuple accumulation and autovacuum lag on Chinese text tables with frequent document edits or re-tokenization updates.
  - Separating table/TOAST bloat from GIN/GiST full-text index bloat (including pending-list buildup).
  - Checking cleanup blockers (long transactions, unused slots) and running ANALYZE after dictionary updates or bulk re-tokenization.
- **Impact summary**: Re-tokenizing Chinese documents creates heavy dead-tuple and GIN index churn; stale full-text stats distort query planner selectivity estimates.
- **Pre-change verification**: Run staged document updates and re-tokenization batches; verify GIN pending-list cleanup, autovacuum throughput, and refreshed statistics.
- **Troubleshooting**: If Chinese full-text searches slow down, inspect GIN index size vs. heap size, pending-list flush activity, dead-tuple backlogs, and stale ANALYZE timestamps.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **Vacuum・膨張対策の確認観点**:
  - 文書編集や再トークン化が頻繁な中国語テキスト表で不要行蓄積とautovacuum追従状況を監視すること。
  - テーブル/TOAST膨張とGIN/GiST全文インデックス膨張（ペンディングリスト蓄積含む）を切り分けること。
  - 長時間トランザクション・未使用スロットの回収阻害を確認し、辞書更新や大量再トークン化後にANALYZEを実行すること。
- **影響まとめ**: 中国語文書の再トークン化は不要行とGIN索引の更新負荷が大きく、統計陳腐化はプランナの選択率見積りを歪ませます。
- **移行や設定変更前の検証手順**: 検証環境で文書更新・再トークン化バッチを実行し、GINペンディングリスト清掃・autovacuum処理量・統計更新を確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: 中国語全文検索が遅い場合は、GIN索引対heapサイズ比、ペンディングリスト反映状況、不要行滞留、ANALYZE鮮度を切り分けます。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Vacuum & bloat mitigation checks**:
  - Observing dead-tuple and TOAST bloat on tables storing large validated JSON/JSONB documents with frequent updates.
  - Distinguishing JSONB/TOAST heap bloat from GIN/expression index bloat built on extracted JSON keys.
  - Ensuring long-running migration or validation transactions do not stall vacuum, and updating ANALYZE stats after payload shape changes.
- **Impact summary**: Repeated updates to large JSONB payloads generate significant TOAST dead tuples and inflate derived indexes if autovacuum lags.
- **Pre-change verification**: Simulate repeated JSONB updates in staging, monitor heap/TOAST/index sizes and autovacuum cycles, and confirm ANALYZE updates post-change.
- **Troubleshooting**: If JSON-heavy tables expand unexpectedly, check TOAST table dead tuples, GIN index bloat, and whether open transactions or inactive slots are blocking cleanup.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **Vacuum・膨張対策の確認観点**:
  - 検証済みの大きなJSON/JSONB文書を頻繁に更新するテーブルで不要行・TOAST膨張を観測すること。
  - JSONB/TOAST本体膨張と、抽出キー上のGIN/式インデックス膨張を区別すること。
  - 長時間移行・検証トランザクションが回収を止めないようにし、ペイロード構造変更後にANALYZEを更新すること。
- **影響まとめ**: 大きなJSONBの反復更新は大量のTOAST不要行を生み、autovacuum遅延時に派生インデックスも膨張します。
- **移行や設定変更前の検証手順**: 検証環境で反復JSONB更新を再現し、heap/TOAST/インデックスサイズとautovacuum周期、変更後ANALYZEを確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: JSON多用テーブルが想定外に膨らむ場合は、TOAST不要行、GINインデックス膨張、回収を塞ぐ長時間トランザクションや未使用スロットを切り分けます。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Vacuum & bloat mitigation checks**:
  - Monitoring dead tuples left behind when staging/landing tables are truncated, deleted, or overwritten after Parquet imports.
  - Differentiating heap bloat from secondary-index bloat created on bulk-loaded Parquet analytical tables.
  - Preventing long Parquet export snapshots from pinning xmin horizons and blocking vacuum across other tables; running ANALYZE right after bulk imports.
- **Impact summary**: Uncleaned staging tables bloat rapidly after repeated Parquet loads, and un-analyzed imported tables cause severe planner misestimates.
- **Pre-change verification**: Run a full staged Parquet import/export cycle, verify post-load ANALYZE execution, inspect dead-tuple cleanup, and confirm export duration does not stall vacuum.
- **Troubleshooting**: If storage climbs around Parquet batch jobs, check whether staging deletes used DELETE instead of TRUNCATE, verify export transaction duration, and check ANALYZE timestamps.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **Vacuum・膨張対策の確認観点**:
  - Parquet取込後のステージング表で削除・上書き後に残る不要行蓄積を監視すること。
  - 大量読込されたParquet分析表のheap膨張と二次インデックス膨張を区別すること。
  - 長時間のParquetエクスポートスナップショットがxminを固定して他表の回収を妨げないようにし、取込直後にANALYZEを実行すること。
- **影響まとめ**: 反復Parquet取込後の未清掃ステージング表は急速に膨張し、未ANALYZEの新規取込表は深刻な実行計画誤りを引き起こします。
- **移行や設定変更前の検証手順**: 検証環境でParquet入出力サイクル全体を実行し、取込後ANALYZE・不要行回収・エクスポート時間が回収を妨げないことを確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: Parquetジョブ周辺で容量が増え続ける場合は、ステージング清掃がDELETE多用になっていないか、エクスポート時間、ANALYZE鮮度を切り分けます。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Vacuum & bloat mitigation checks**:
  - Tracking dead-tuple churn on tables updated by periodic deduplication or cached similarity-score refresh jobs.
  - Distinguishing table heap bloat from trigram/text/index bloat maintained alongside similarity workflows.
  - Confirming long similarity scans do not block vacuum cleanup, and running ANALYZE after bulk deduplication deletes/merges.
- **Impact summary**: Bulk deduplication deletes leave sparse heap pages and stale statistics, slowing subsequent similarity scans until vacuumed and analyzed.
- **Pre-change verification**: Execute a staged deduplication batch, monitor dead-tuple cleanup and index bloat, and confirm post-batch ANALYZE restores accurate row estimates.
- **Troubleshooting**: If similarity workflows slow after cleanups, check dead-tuple counts, index size vs. live rows, xmin blockers, and ANALYZE freshness.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **Vacuum・膨張対策の確認観点**:
  - 定期的な重複排除や類似度スコア再計算で更新されるテーブルの不要行蓄積を追跡すること。
  - テーブル本体膨張と、類似度ワークフローに付随するテキスト/トライグラム系インデックス膨張を区別すること。
  - 長時間の類似度走査が回収を妨げないことを確認し、大量重複削除・統合後にANALYZEを実行すること。
- **影響まとめ**: 大量の重複削除はまばらなheapページと陳腐化した統計を残し、回収・統計更新まで後続走査を遅くします。
- **移行や設定変更前の検証手順**: 検証環境で重複排除バッチを実行し、不要行回収・インデックス膨張・バッチ後ANALYZEによる行数見積り回復を確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: 清掃後に類似度処理が遅い場合は、不要行数、有効行数に対するインデックス容量比、xmin阻害要因、ANALYZE鮮度を切り分けます。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Vacuum & bloat mitigation checks**:
  - Recognizing kcache tracks OS CPU/I/O telemetry rather than user table dead tuples, while using its I/O metrics to detect bloat-driven read amplification.
  - Distinguishing rising I/O from bloated heap/index scans versus genuine query-volume growth.
  - Monitoring OS CPU/I/O load during manual/autovacuum runs and ANALYZE cycles to avoid starving foreground traffic.
- **Impact summary**: Severe table/index bloat steadily raises physical disk reads per query; without correlating kcache I/O deltas against dead-tuple stats, root causes stay hidden.
- **Pre-change verification**: Record baseline kcache CPU/I/O deltas during normal traffic and during a staged vacuum/ANALYZE run to characterize expected maintenance overhead.
- **Troubleshooting**: If query I/O deltas climb with unchanged request counts, inspect table/index bloat, autovacuum lag, and stale statistics.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **Vacuum・膨張対策の確認観点**:
  - kcache自体は不要行統計ではないが、膨張による読込増幅をOS CPU/I/O指標から検知する補助として活用すること。
  - I/O増加が膨張したheap/インデックス走査によるものか、純粋なクエリ件数増かを見分けること。
  - autovacuum/手動VACUUMやANALYZE実行時のOS CPU/I/O負荷を観測し、本番負荷を圧迫しないようにすること。
- **影響まとめ**: テーブル/インデックス膨張が進むと1クエリあたりの物理読込が増え、不要行統計と突き合わせないと原因が見落とされます。
- **移行や設定変更前の検証手順**: 通常時と検証環境でのVACUUM/ANALYZE実行時のkcache差分ベースラインを記録し、保守負荷の水準を把握します。
- **膨張や処理遅延が進んだ場合の切り分け**: リクエスト数が変わらないのにI/O差分が増えた場合は、テーブル/インデックス膨張、autovacuum遅延、統計陳腐化を切り分けます。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Vacuum & bloat mitigation checks**:
  - Verifying pg_statsinfo snapshot/repository tables themselves receive regular autovacuum and retention pruning so monitoring storage does not bloat.
  - Surfacing autovacuum lag, dead-tuple accumulation, and table/index bloat trends in periodic monitoring reports.
  - Tracking long-running transactions and unused replication slots that block vacuum cleanup and raise wraparound risk.
- **Impact summary**: Neglected monitoring history tables bloat silently over time, while missed bloat/slot alerts delay action until severe latency or wraparound risk appears.
- **Pre-change verification**: Confirm monitoring repository retention and autovacuum settings in staging, and validate that simulated bloat/slot blockers appear in snapshot reports.
- **Troubleshooting**: If monitoring queries slow or disk usage climbs, inspect pg_statsinfo repository table sizes, retention pruning jobs, and active xmin blockers.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **Vacuum・膨張対策の確認観点**:
  - pg_statsinfo自身のスナップショット/リポジトリ表も定期的なautovacuumと保持期間パージを受け、監視領域自体が膨張しないこと。
  - 定期レポート上でautovacuum遅延・不要行蓄積・テーブル/インデックス膨張の傾向を可視化すること。
  - 回収を阻害しwraparoundリスクを高める長時間トランザクションや未使用レプリケーションスロットを追跡すること。
- **影響まとめ**: 監視履歴表を放置すると静かに膨張し続け、膨張/スロットアラート漏れは深刻な遅延やwraparoundリスク発見の遅れを招きます。
- **移行や設定変更前の検証手順**: 検証環境で監視リポジトリの保持期間・autovacuum設定を確認し、意図的な膨張/スロット阻害がレポートに現れることを検証します。
- **膨張や処理遅延が進んだ場合の切り分け**: 監視クエリ遅延や容量増が見られる場合は、pg_statsinfoリポジトリ表サイズ、パージジョブ稼働、xmin阻害要因を切り分けます。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Vacuum & bloat mitigation checks**:
  - Monitoring dead-tuple churn on tokenized document/dictionary tables during frequent corpus updates or re-tokenization jobs.
  - Distinguishing heap/TOAST bloat (large token arrays/vectors) from search-index bloat.
  - Ensuring long-running tokenization batches do not block cleanup, and refreshing ANALYZE after corpus rebuilds.
- **Impact summary**: Rebuilding token columns across large corpora creates substantial dead tuples and bloated search indexes if autovacuum lags behind updates.
- **Pre-change verification**: Run batched corpus re-tokenization in staging, observing heap/TOAST/index bloat, autovacuum triggers, and post-batch ANALYZE stats.
- **Troubleshooting**: If tokenized tables bloat or search slows, inspect dead-tuple counts, TOAST/index size ratios, xmin-holding sessions, and recent ANALYZE.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **Vacuum・膨張対策の確認観点**:
  - コーパス更新や再トークン化ジョブが多いトークン化文書/辞書テーブルの不要行蓄積を監視すること。
  - 大きなトークン配列によるheap/TOAST膨張と、検索インデックス膨張を切り分けること。
  - 長時間トークン化バッチが回収を妨げないようにし、コーパス再構築後にANALYZEを更新すること。
- **影響まとめ**: 大規模コーパスのトークン列再構築は大量の不要行を生み、autovacuum遅延時に検索インデックス膨張を招きます。
- **移行や設定変更前の検証手順**: 検証環境で分割再トークン化を実行し、heap/TOAST/インデックス膨張・autovacuum発動・バッチ後ANALYZE統計を確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: トークン化表が膨張・検索遅延する場合は、不要行数、TOAST/インデックス容量比、xmin保持セッション、ANALYZE履歴を切り分けます。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Vacuum & bloat mitigation checks**:
  - Monitoring dead-tuple churn and autovacuum cadence on append-heavy or rolling-retention UUIDv7 tables.
  - Watching B-tree primary-key index bloat when older UUIDv7 time ranges are deleted in bulk (partial page emptying).
  - Ensuring long transactions or inactive replication slots do not stall cleanup of deleted historical ranges, and updating ANALYZE stats regularly.
- **Impact summary**: Deleting historical time slices from UUIDv7 tables leaves sparse B-tree pages and dead tuples until vacuumed; heavy churn with blocked cleanup accelerates bloat.
- **Pre-change verification**: Simulate rolling inserts and historical deletes in staging; verify dead-tuple cleanup, B-tree size stability, and planner statistics.
- **Troubleshooting**: If disk usage stays high after purging old UUIDv7 rows, inspect B-tree index bloat vs. heap size, active xmin blockers, and autovacuum frequency.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **Vacuum・膨張対策の確認観点**:
  - 追記主体・保持期間ローテーション型のUUIDv7テーブルで不要行蓄積とautovacuum周期を監視すること。
  - 古いUUIDv7時刻範囲を一括削除した際に生じるB-tree主キーインデックス膨張（空きページ残留）に注意すること。
  - 長時間トランザクションや未使用スロットが削除範囲の回収を妨げないこと、および定期ANALYZEを確認すること。
- **影響まとめ**: UUIDv7テーブルの過去期間削除は回収までB-treeにまばらなページと不要行を残し、阻害が続くと膨張が加速します。
- **移行や設定変更前の検証手順**: 検証環境でローリング挿入と過去データ削除を再現し、不要行回収・B-treeサイズ安定性・統計更新を確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: 過去UUIDv7行の削除後も容量が減らない場合は、B-treeインデックス対heap容量比、xmin阻害要因、autovacuum頻度を切り分けます。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Vacuum & bloat mitigation checks**:
  - Distinguishing PostgreSQL autovacuum (which never runs on remote SQLite files) from SQLite's own maintenance/compaction needs.
  - Tracking dead tuples and bloat on local PostgreSQL staging or mirror tables fed via sqlite_fdw.
  - Ensuring slow SQLite FDW queries do not keep local PostgreSQL snapshots open and block vacuum across unrelated local tables.
- **Impact summary**: Remote SQLite files grow until compacted externally, while long-running FDW transactions pin local PostgreSQL snapshots and worsen instance-wide bloat.
- **Pre-change verification**: Test FDW sync routines in staging; verify local staging tables vacuum and analyze normally and remote maintenance procedures are documented separately.
- **Troubleshooting**: If local tables bloat during sqlite_fdw jobs, check for open transactions waiting on SQLite locks/I/O, and inspect local staging dead-tuple counts.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **Vacuum・膨張対策の確認観点**:
  - PostgreSQLのautovacuumはリモートSQLiteファイルには働かないため、SQLite側の保守/圧縮とは明確に分けて管理すること。
  - sqlite_fdw経由で取り込むローカル中間/ミラー表の不要行蓄積と膨張を追跡すること。
  - 遅延するSQLite FDWクエリがローカルスナップショットを開き続けて他表の回収を妨げないようにすること。
- **影響まとめ**: リモートSQLiteファイルは外部保守まで縮まず、長時間FDWトランザクションはローカルxminを固定してインスタンス全体の膨張を悪化させます。
- **移行や設定変更前の検証手順**: 検証環境でFDW同期を実行し、ローカル中間表のVACUUM/ANALYZE稼働とリモート側保守手順の分離を確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: sqlite_fdwジョブ中にローカル表が膨張する場合は、SQLiteロック/I/O待ちで開いたままのトランザクションとローカル中間表の不要行数を確認します。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Vacuum & bloat mitigation checks**:
  - Tracking dead-tuple churn on tables receiving frequent embedding updates or deletes alongside ANN vector indexes.
  - Separating heap/TOAST bloat (wide embedding vectors) from ANN vector-index bloat and recall/latency drift.
  - Ensuring long-running embedding backfills or inactive slots do not block vacuum cleanup, and running ANALYZE after large vector loads.
- **Impact summary**: Frequent vector updates create heavy TOAST dead tuples and degrade ANN index size and search latency until vacuumed and maintained.
- **Pre-change verification**: Simulate streaming embedding updates/deletes in staging; measure heap/TOAST/index growth, autovacuum lag, and post-vacuum ANN latency.
- **Troubleshooting**: If vector disk usage or search latency climbs, check TOAST dead tuples, vector-index bloat, active xmin blockers, and recent ANALYZE timestamps.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **Vacuum・膨張対策の確認観点**:
  - 埋め込みの更新・削除が多いANNベクトル索引付きテーブルで不要行蓄積を追跡すること。
  - 幅広ベクトルによるheap/TOAST膨張と、ANNベクトルインデックス膨張・検索遅延を切り分けること。
  - 長時間の埋め込みバックフィルや未使用スロットが回収を阻害しないようにし、大量投入後にANALYZEを実行すること。
- **影響まとめ**: 頻繁なベクトル更新は大量のTOAST不要行を生み、回収・保守が遅れるとANN索引肥大化と検索遅延を引き起こします。
- **移行や設定変更前の検証手順**: 検証環境でストリーミング埋め込み更新/削除を再現し、heap/TOAST/インデックス増大・autovacuum遅延・回収後ANN応答を測定します。
- **膨張や処理遅延が進んだ場合の切り分け**: ベクトル領域の容量増や検索遅延が進んだ場合は、TOAST不要行、ベクトル索引膨張、xmin阻害要因、ANALYZE履歴を切り分けます。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Vacuum & bloat mitigation checks**:
  - Monitoring dead-tuple accumulation and autovacuum triggers on Chinese document tables after edits or SCWS dictionary re-indexing.
  - Separating heap/TOAST bloat from GIN/GiST full-text index bloat (including pending-list growth).
  - Checking long transactions/unused slots blocking cleanup, and refreshing ANALYZE after bulk re-indexing.
- **Impact summary**: Bulk Chinese re-indexing leaves heavy dead-tuple and GIN index bloat; stale text statistics mislead the query planner and slow searches.
- **Pre-change verification**: Execute staged re-indexing batches, observe GIN pending-list cleanup, autovacuum throughput, and refreshed planner statistics.
- **Troubleshooting**: If Chinese search tables bloat or slow down, inspect GIN index vs. heap size, dead-tuple backlog, pending-list maintenance, and ANALYZE freshness.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **Vacuum・膨張対策の確認観点**:
  - 文書編集やSCWS辞書再索引後の中国語文書テーブルで不要行蓄積とautovacuum発動状況を監視すること。
  - heap/TOAST膨張とGIN/GiST全文インデックス膨張（ペンディングリスト増大含む）を切り分けること。
  - 回収を阻害する長時間トランザクション・未使用スロットを確認し、大量再索引後にANALYZEを更新すること。
- **影響まとめ**: 大規模な中国語再索引は不要行とGIN索引の膨張を残し、陳腐化したテキスト統計が実行計画と検索速度を悪化させます。
- **移行や設定変更前の検証手順**: 検証環境で分割再索引を実行し、GINペンディングリスト処理・autovacuum処理量・統計情報更新を確認します。
- **膨張や処理遅延が進んだ場合の切り分け**: 中国語検索テーブルが膨張・遅延する場合は、GIN索引対heapサイズ比、不要行滞留、ペンディングリスト処理、ANALYZE鮮度を切り分けます。

