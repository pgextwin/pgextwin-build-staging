# 正式収録16拡張 ウィンドウ関数・集計確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-window-aggregation-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2046`（テーマ重複 0件 / 直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator for distinct counts across groups and windows.
- **Window function & aggregation checks**:
  - Confirming PARTITION BY and ORDER BY scopes match the intended rollup grain before unioning HLL sketches so overlapping windows do not double-count buckets.
  - Verifying frame boundaries (ROWS vs. RANGE vs. GROUPS) when computing cumulative or moving distinct-count approximations.
  - Documenting how empty sets and NULL keys affect ranking, tie-breaking, and sketch merges across grouped summaries.
- **Search / comparison / display impact**: Incorrect window frames or merging already-aggregated rows with incompatible grouping keys produce skewed approximate totals, misordered top-N rankings, and misleading trend charts.
- **Pre-change verification**: Compare HLL window rollups against exact DISTINCT counts on a controlled multi-partition sample containing ties, empty buckets, and NULL grouping keys.
- **Troubleshooting**: If cumulative distinct counts jump unexpectedly or execution slows, check frame mode (ROWS vs. RANGE), verify whether sketches were re-union'd across duplicate rows, and inspect partition sort spills.

### JA (`hll-ja`)
- **役割**: グループやウィンドウ間でユニーク件数を近似集計する確率的カーディナリティ推定拡張。
- **ウィンドウ関数・集計の確認観点**:
  - HLLスケッチを和集合する前に、PARTITION BY／ORDER BYの範囲が意図した集計粒度と一致し、重複カウントが起きないこと。
  - 累計・移動ユニーク近似集計を行う際のフレーム境界（ROWS／RANGE／GROUPS）の定義が明確であること。
  - 空集合やNULLキーが順位付け・同順位処理・スケッチ結合に与える影響を記録していること。
- **検索・比較・表示への影響**: フレーム境界の誤りや不整合な粒度での再結合は、近似合計の歪み・上位ランキング順位ずれ・推移グラフの誤表示を招きます。
- **移行や設定変更前の検証手順**: 同順位・空バケット・NULLグループキーを含む検証サンプルで、HLLウィンドウ集計と厳密なDISTINCT件数を比較します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 累計ユニーク数が不自然に増減する・処理が重い場合は、ROWS/RANGE指定、重複行での多重結合、パーティションごとのソートスピルを切り分けます。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Window function & aggregation checks**:
  - Verifying that locale-sensitive collations inside PARTITION BY and ORDER BY group and sort text keys identically across sessions.
  - Checking frame boundaries under RANGE when ORDER BY uses collated strings whose sort equivalence differs from binary equality.
  - Handling NULL placement (NULLS FIRST vs. NULLS LAST) and tie-breaking consistently across ranked multilingual summaries.
- **Search / comparison / display impact**: Mismatched collations split or merge string partitions differently across locales, changing running totals, rank positions, and displayed group order.
- **Pre-change verification**: Run grouped and windowed test queries with mixed-case, accented, and NULL text keys under every target locale; verify partition counts and deterministic tie-breaks.
- **Troubleshooting**: When group totals split unexpectedly or rankings shift across clients, inspect active collation settings, frame definitions on text ORDER BY columns, and NULL ordering clauses.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **ウィンドウ関数・集計の確認観点**:
  - PARTITION BY／ORDER BYで用いるロケール依存の照合順序がセッション間で一致し、同一のグルーピング・並び順になること。
  - 照合等価がバイナリ一致と異なる文字列列をORDER BYに使うRANGEフレームの境界挙動を確認すること。
  - 多言語ランキング集計でNULL配置（NULLS FIRST／NULLS LAST）と同順位タイブレークを一貫させること。
- **検索・比較・表示への影響**: 照合順序が不一致だと文字列パーティションの分割・結合がロケールごとに変わり、累計値・順位・表示順が食い違います。
- **移行や設定変更前の検証手順**: 大文字小文字混在・発音記号付き・NULLを含む文字列キーで対象ロケールごとに集計・ウィンドウクエリを実行し、件数と順位の決定性を確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 合計が予期せず分かれる・クライアント間で順位が変わる場合は、有効な照合順序、文字列ORDER BY上のフレーム定義、NULL配置指定を切り分けます。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Window function & aggregation checks**:
  - Confirming whether GROUP BY aggregations push down to the remote ODBC engine or execute locally in PostgreSQL with matching PARTITION BY/ORDER BY semantics.
  - Checking frame boundary, tie-breaking, and NULL ordering parity when remote SQL dialects differ from PostgreSQL window specifications.
  - Validating numeric precision and row-count stability across cumulative and moving aggregations fetched over ODBC.
- **Search / comparison / display impact**: Partial pushdown or dialect differences alter running totals, shift tie-broken ranks, and degrade performance when entire remote datasets are pulled locally for window sorting.
- **Pre-change verification**: Run identical grouped and windowed queries directly on the remote source and via the foreign table; compare row counts, totals, tie handling, and EXPLAIN plans.
- **Troubleshooting**: If aggregated totals diverge or queries stall, inspect EXPLAIN pushdown plans, check ODBC type/NULL mapping, and verify local sort memory for wide window frames.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **ウィンドウ関数・集計の確認観点**:
  - GROUP BY集計がリモートODBC側へプッシュダウンされるかローカル実行されるかを確認し、PARTITION BY／ORDER BYの意味が一致すること。
  - リモートSQL方言がPostgreSQLのウィンドウ仕様と異なる場合のフレーム境界・同順位・NULL配置の整合性を確認すること。
  - ODBC経由で取得する累計・移動集計の数値精度と行数安定性を検証すること。
- **検索・比較・表示への影響**: 部分プッシュダウンや方言差は累計値の差異・同順位のずれを生み、ウィンドウソートのための全件取得は応答性能を大幅に低下させます。
- **移行や設定変更前の検証手順**: 同一の集計・ウィンドウクエリをリモート直接実行と外部テーブル経由の双方で実施し、件数・合計・同順位処理・実行計画を比較します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 合計が合わない・処理が重い場合は、EXPLAINでプッシュダウン範囲を確認し、ODBCの型/NULL変換とローカルソート負荷を切り分けます。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Window function & aggregation checks**:
  - Defining clear PARTITION BY/ORDER BY contracts in underlying SQL views or functions before exposing ranked or cumulative metrics via GraphQL.
  - Documenting frame boundaries (for example, trailing moving windows vs. full-partition totals) so API consumers interpret aggregated values accurately.
  - Keeping tie-breaker ordering and NULL aggregation semantics explicit across paginated GraphQL responses.
- **Search / comparison / display impact**: Non-deterministic tie-breakers or unstated frame scopes cause page-to-page duplicates, shifting ranks, and inconsistent summary totals in client dashboards.
- **Pre-change verification**: Query GraphQL endpoints across multiple pages with tied scores, NULL metric values, and boundary timestamps; confirm outputs match underlying SQL window queries.
- **Troubleshooting**: When API rankings fluctuate between pages or totals look off, check SQL tie-breaker keys, frame boundaries inside exposed views, and client-side re-aggregation logic.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **ウィンドウ関数・集計の確認観点**:
  - 順位・累計指標をGraphQLへ公開する前に、下層SQLビュー/関数でPARTITION BY／ORDER BY契約を明確化すること。
  - 移動ウィンドウか全パーティション合計かといったフレーム境界の意味を明記し、API利用側の誤解を防ぐこと。
  - ページングされるGraphQL応答全体で、同順位タイブレークとNULL集計セマンティクスを一貫させること。
- **検索・比較・表示への影響**: 非決定的な同順位や未明示のフレーム範囲は、ページ間の重複・順位変動・クライアント画面の合計不一致を招きます。
- **移行や設定変更前の検証手順**: 同順位・NULL値・境界時刻を含むデータで複数ページのGraphQL照会を行い、下層SQLのウィンドウ結果と一致することを確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: ページごとに順位が揺らぐ・合計がずれる場合は、SQL側のタイブレークキー、公開ビュー内のフレーム境界、クライアント側再集計の有無を切り分けます。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Window function & aggregation checks**:
  - Keeping PARTITION BY and ORDER BY clauses on decoded integer keys rather than hashid strings so numeric ordering and range frames remain accurate.
  - Ensuring moving and cumulative window definitions are unaffected by hashid salt, alphabet, or minimum-length formatting changes.
  - Handling NULL or undecodable keys explicitly so they do not merge into an unintended group during aggregation.
- **Search / comparison / display impact**: Ordering by encoded hashids yields pseudorandom ranks and broken cumulative sequences instead of true integer order.
- **Pre-change verification**: Compare grouped totals and ranked window outputs using raw integer keys versus decoded hashids on a sample with ties and NULL identifiers.
- **Troubleshooting**: If ranked rows appear shuffled or groups split unexpectedly, confirm ORDER BY/PARTITION BY references integer keys rather than encoded strings and check salt consistency.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **ウィンドウ関数・集計の確認観点**:
  - 数値順序とレンジフレームの正確性を保つため、PARTITION BY／ORDER BYはhashid文字列ではなく復号済み整数キーで行うこと。
  - 累計・移動ウィンドウ定義がsalt・alphabet・最小長などのhashid書式変更に影響されないこと。
  - NULLや復号不能キーを明示的に扱い、集計時に意図しないグループへ合流させないこと。
- **検索・比較・表示への影響**: 符号化済みhashid文字列で並べ替えると疑似ランダムな順位となり、累計の順序が破綻します。
- **移行や設定変更前の検証手順**: 同順位・NULL識別子を含むサンプルで、元整数キーと復号済みhashidの集計合計・ウィンドウ順位が一致することを確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 順位がばらける・グループが想定外に分かれる場合は、ORDER BY／PARTITION BYが文字列ではなく整数キーを参照しているかとsalt整合性を切り分けます。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Window function & aggregation checks**:
  - Computing relevance ranks and PARTITION BY/ORDER BY scopes on canonical document keys after jieba matching, rather than on raw token arrays.
  - Verifying frame boundaries and top-N cutoffs when multiple Chinese documents share identical relevance scores (ties).
  - Ensuring NULL or empty document text produces predictable placement inside ranked search summaries.
- **Search / comparison / display impact**: Unstable tie-breaking on equal text-rank scores causes fluctuating top-N search pages, while grouping on raw token sets inflates distinct summary buckets.
- **Pre-change verification**: Test windowed top-N and category rollup queries with tied Chinese relevance scores and blank texts; confirm deterministic ranks and exact category totals.
- **Troubleshooting**: If top-N results reorder across runs or category counts look off, inspect secondary tie-breaker columns in ORDER BY, NULL placement, and whether filtering ran before window calculation.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **ウィンドウ関数・集計の確認観点**:
  - jieba一致後の関連度順位やPARTITION BY／ORDER BY範囲は、生トークン配列ではなく正規の文書キーと組み合わせて評価すること。
  - 複数の中国語文書が同点スコア（同順位）になる場合のフレーム境界と上位N件カットオフ定義を確認すること。
  - NULLや空テキストの文書が順位付き検索サマリー内で予測可能な位置に並ぶこと。
- **検索・比較・表示への影響**: 同点スコアでの非決定的なタイブレークは上位検索ページの揺らぎを招き、生トークン集合でのグルーピングは集計バケットを過剰に細分化させます。
- **移行や設定変更前の検証手順**: 同点の中国語関連度スコアと空文書を含むテストデータで上位N件・カテゴリ集計を検証し、順位の決定性と合計一致を確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 実行ごとに上位N件の順が変わる・カテゴリ件数がずれる場合は、ORDER BYの副次タイブレーク列、NULL配置、ウィンドウ計算前の絞り込み位置を切り分けます。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Window function & aggregation checks**:
  - Validating numeric types and required grouping fields inside JSON payloads before extracting them into PARTITION BY, ORDER BY, or aggregate inputs.
  - Ensuring missing keys versus explicit JSON null values follow consistent semantics in cumulative sums, averages, and NULLS ordering.
  - Confirming window frame definitions remain safe when JSON arrays or nested objects are unnested prior to aggregation.
- **Search / comparison / display impact**: Mixed numeric/string types or missing keys corrupt aggregations, skew averages, or cause runtime cast errors inside window queries.
- **Pre-change verification**: Validate positive and negative JSON fixtures (valid numbers, explicit nulls, missing keys, malformed strings) and verify downstream window/aggregate totals match expected counts.
- **Troubleshooting**: When JSON-backed aggregates fail or drop rows, inspect schema enforcement for numeric/required keys and check whether unnesting duplicated rows before summing.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **ウィンドウ関数・集計の確認観点**:
  - PARTITION BY／ORDER BY／集計入力へ抽出する前に、JSONペイロード内の数値型と必須グループ項目をスキーマ検証すること。
  - 累計合計・平均・NULL配置において、キー欠落と明示的JSON nullの扱いが一貫していること。
  - 集計前にJSON配列やネストオブジェクトを展開（unnest）する場合でもフレーム境界と重複防止が保たれること。
- **検索・比較・表示への影響**: 数値/文字列型の混在やキー欠落は集計値を破損し、平均の歪みやウィンドウクエリ実行時の型変換エラーを引き起こします。
- **移行や設定変更前の検証手順**: 正常数値・明示的null・キー欠落・不正文字列を含む正負JSONデータで検証し、後段ウィンドウ/集計結果が期待値と一致することを確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: JSON由来の集計が失敗・欠落する場合は、数値/必須キーのスキーマ制約と、集計前の展開による行重複有無を切り分けます。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Window function & aggregation checks**:
  - Preserving numeric precision, timestamp ordering, and NULL semantics during Parquet round-trips so PARTITION BY/ORDER BY and aggregates stay unchanged.
  - Checking whether exported Parquet files retain precomputed window columns cleanly or require recalculation from full partitions upon import.
  - Verifying boundary consistency for moving/cumulative aggregates when datasets are split across multiple Parquet shards.
- **Search / comparison / display impact**: Computing moving windows on isolated Parquet shards breaks boundary continuity, yielding wrong cumulative values at shard edges.
- **Pre-change verification**: Export a partitioned fixture dataset to Parquet, re-import it, and compare cumulative totals, rank order, and NULL counts against the source table.
- **Troubleshooting**: If shard-edge running totals diverge after import, confirm all shards are loaded before running window functions and check float/decimal precision and NULL encoding.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **ウィンドウ関数・集計の確認観点**:
  - Parquet往復変換で数値精度・時刻順・NULLセマンティクスが保持され、PARTITION BY／ORDER BYと集計結果が変わらないこと。
  - 事前計算済みウィンドウ列を保持したまま書き出すか、読込後に全パーティションから再計算するかを明確にすること。
  - 複数Parquetシャードに分割されたデータで移動・累計集計の境界連続性を検証すること。
- **検索・比較・表示への影響**: 個別シャード単位で移動ウィンドウを計算するとシャード境界の連続性が失われ、端点の累計値が誤ります。
- **移行や設定変更前の検証手順**: パーティション済み検証データをParquet入出力し、累計合計・順位・NULL件数が元テーブルと一致することを確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 取込後にシャード境界の累計がずれる場合は、ウィンドウ計算前に全シャードが揃っているか、および浮動小数/数値精度とNULL符号化を切り分けます。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Window function & aggregation checks**:
  - Distinguishing ROW_NUMBER, RANK, and DENSE_RANK behavior when multiple candidates produce tied similarity scores.
  - Confirming similarity-score ORDER BY frames operate on normalized numeric outputs with explicit NULL handling.
  - Avoiding expensive pairwise similarity recomputation inside repeated window expressions across large partitions.
- **Search / comparison / display impact**: Unclear tie-ranking rules produce inconsistent top-K recommendation lists, while uncached similarity calls in multiple windows multiply query latency.
- **Pre-change verification**: Benchmark similarity ranking queries with tied scores and NULL strings, verifying consistent rank assignment and acceptable sort/compute cost.
- **Troubleshooting**: If ranked recommendations shift or run slowly, materialize similarity scores once in a CTE before applying window rankings and add a deterministic tie-breaker key.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **ウィンドウ関数・集計の確認観点**:
  - 複数候補が同点の類似度スコアを返す際に、ROW_NUMBER／RANK／DENSE_RANKのどれを使うか明確に区別すること。
  - 類似度スコアをORDER BYに使うフレームが正規化済み数値上で動作し、NULL扱いが明示されていること。
  - 大規模パーティション内の複数ウィンドウ式で高負荷な類似度計算を重複実行しないこと。
- **検索・比較・表示への影響**: 同順位規則が曖昧だと上位K件の推奨リストが一貫せず、類似度関数の重複呼び出しはクエリ遅延を増大させます。
- **移行や設定変更前の検証手順**: 同点スコアとNULL文字列を含むデータで順位付けクエリを検証し、決定的な順位付与と処理負荷の妥当性を確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 推奨順位が揺らぐ・処理が重い場合は、CTEで類似度スコアを一度算出してからウィンドウ順位を適用し、決定的なタイブレークキーを追加して切り分けます。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Window function & aggregation checks**:
  - Using cumulative kcache counters with lag/lead deltas across matching reset intervals rather than summing raw running counters.
  - Checking PARTITION BY/ORDER BY keys (query/database/user identifiers) so counter resets or backend restarts do not produce negative deltas.
  - Observing read/write I/O deltas to detect temp-file spills caused by heavy window sorts and wide frame aggregations.
- **Search / comparison / display impact**: Summing cumulative counters without computing interval deltas dramatically overstates resource usage and distorts performance-trend dashboards.
- **Pre-change verification**: Test delta window queries over fixture snapshots containing a stats reset and a missing interval; confirm non-negative, accurate interval values.
- **Troubleshooting**: If reported CPU/I/O deltas turn negative or spike abnormally, inspect snapshot ordering, stats-reset boundaries, and whether window sorts are spilling to temporary storage.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **ウィンドウ関数・集計の確認観点**:
  - 累計kcacheカウンタをそのまま合算せず、一致した取得間隔でlag/lead差分を用いて集計すること。
  - 統計リセットや再起動で負の差分が出ないよう、PARTITION BY／ORDER BYキー（クエリ/DB/ユーザー識別子）とリセット境界を管理すること。
  - 重いウィンドウソートや広いフレーム集計による一時ファイル溢れを、読込/書込I/O差分で検知すること。
- **検索・比較・表示への影響**: 差分計算なしに累計カウンタを合算するとリソース使用量が過大計上され、性能推移ダッシュボードが歪みます。
- **移行や設定変更前の検証手順**: 統計リセットと欠測区間を含む検証スナップショットで差分ウィンドウクエリを実行し、負値が出ない正確な区間値を確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: CPU/I/O差分が負になる・異常に跳ね上がる場合は、スナップショット順序、統計リセット境界、ウィンドウソートの一時領域スピルを切り分けます。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Window function & aggregation checks**:
  - Calculating snapshot-to-snapshot rates using ordered window frames partitioned by instance and metric scope so cumulative stats are never double-counted.
  - Handling missing snapshots and counter resets cleanly inside moving-average or trend-aggregation queries.
  - Monitoring temporary-file creation and sort pressure triggered by production window/aggregation reports.
- **Search / comparison / display impact**: Ignoring snapshot gaps or reset boundaries creates false throughput spikes or flatlines in operational trend reports and capacity reviews.
- **Pre-change verification**: Run moving-average and delta-rate queries across sample snapshots containing a restart reset and a skipped collection interval.
- **Troubleshooting**: If operational trend lines spike or drop to zero, check snapshot timestamp spacing, restart reset handling, and temp-file usage for heavy aggregation jobs.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **ウィンドウ関数・集計の確認観点**:
  - 累計統計の二重計上を防ぐため、インスタンス・指標スコープでPARTITIONした順序付きフレームでスナップショット間レートを計算すること。
  - 移動平均や推移集計でスナップショット欠損とカウンタリセットを安全に扱うこと。
  - 本番のウィンドウ/集計レポートが引き起こす一時ファイル生成とソート負荷を監視すること。
- **検索・比較・表示への影響**: スナップショット欠損やリセット境界を無視すると、運用推移レポートで偽のスパイクやゼロ落ちが発生します。
- **移行や設定変更前の検証手順**: 再起動リセットと収集スキップ区間を含む検証スナップショットで移動平均・差分レートクエリを確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 運用トレンドが急変・ゼロ化する場合は、スナップショット間隔、再起動リセット処理、重い集計ジョブの一時ファイル使用量を切り分けます。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Window function & aggregation checks**:
  - Aggregating token frequencies and applying window rankings on normalized document/token identifiers rather than unnormalized text fragments.
  - Defining tie-breaking and NULL/empty-token exclusions explicitly when computing top-N token summaries.
  - Checking whether pre-aggregation filtering happens before expensive window sorting over large token corpora.
- **Search / comparison / display impact**: Including empty tokens or inconsistent casing splits frequency aggregates and distorts ranked term clouds or search-facet counts.
- **Pre-change verification**: Run token-count and ranked top-N queries on sample documents containing empty strings, duplicates, and tied frequencies; confirm exact sums and deterministic ordering.
- **Troubleshooting**: If facet counts mismatch or token aggregations run slowly, inspect empty/NULL token filtering, normalization rules, and sort memory/spill behavior.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **ウィンドウ関数・集計の確認観点**:
  - トークン頻度集計とウィンドウ順位付けは、未正規化の断片ではなく正規化された文書/トークン識別子で行うこと。
  - 上位N件トークン集計で同順位タイブレークとNULL/空トークン除外を明示すること。
  - 大規模トークンコーパスの重いウィンドウソート前に適切な絞り込みが行われること。
- **検索・比較・表示への影響**: 空トークンの混入や表記揺れは頻度集計を分裂させ、ランキング表示やファセット件数を歪めます。
- **移行や設定変更前の検証手順**: 空文字・重複・同点頻度を含むサンプル文書で件数集計と上位N件クエリを実行し、合計一致と決定的な順序を確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: ファセット件数が合わない・トークン集計が重い場合は、空/NULLトークン除外、正規化規則、ソートメモリ/スピル状況を切り分けます。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Window function & aggregation checks**:
  - Using explicit event-timestamp columns (with UUIDv7 as a deterministic tie-breaker) inside ORDER BY rather than relying solely on UUIDv7 for frame boundaries.
  - Checking RANGE vs. ROWS frame behavior when multiple UUIDv7 rows share the same timestamp or arrive across distributed nodes.
  - Ensuring NULL business timestamps are ordered consistently without accidentally sorting out-of-order UUIDv7 keys.
- **Search / comparison / display impact**: Treating UUIDv7 generation order as exact business-event order skews moving averages and cumulative totals during backfills or clock drift.
- **Pre-change verification**: Test window queries with tied timestamps, backfilled older events carrying newer UUIDv7 keys, and NULL timestamps; verify deterministic tie-breaking and accurate running totals.
- **Troubleshooting**: If cumulative totals look out of sequence across distributed writers, check whether ORDER BY used UUIDv7 instead of the canonical event timestamp and verify frame mode.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **ウィンドウ関数・集計の確認観点**:
  - フレーム境界のORDER BYはUUIDv7単体に依存せず、明示的なイベント時刻列を主軸としUUIDv7をタイブレークとして用いること。
  - 分散ノード間で同一時刻や到着順の差がある場合のRANGE対ROWSフレーム挙動を確認すること。
  - 業務時刻がNULLの行が一貫した順序で扱われ、順序逆転UUIDv7で誤並びしないこと。
- **検索・比較・表示への影響**: UUIDv7生成順を厳密な業務イベント順とみなすと、バックフィルや時刻ずれ時に移動平均・累計値が歪みます。
- **移行や設定変更前の検証手順**: 同一時刻・新しいUUIDv7を持つ過去イベントのバックフィル・NULL時刻を含むデータで検証し、決定的なタイブレークと正確な累計を確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 分散書き込み間で累計順が不自然な場合は、ORDER BYが業務時刻列ではなくUUIDv7を使っていないかとフレームモードを切り分けます。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Window function & aggregation checks**:
  - Confirming dynamic SQLite column types do not mix TEXT and numeric values inside aggregate inputs or ORDER BY window clauses.
  - Checking whether window/aggregate operations run locally in PostgreSQL and confirming full-partition reads complete with consistent NULL handling.
  - Validating tie-breaking, cumulative sums, and moving-window counts across the FDW boundary.
- **Search / comparison / display impact**: Mixed storage classes in SQLite produce unexpected sort orders or inaccurate sums, while pulling large SQLite tables locally for windowing increases memory/I/O cost.
- **Pre-change verification**: Verify SQLite storage classes directly, then compare local PostgreSQL window/aggregate results against direct SQLite queries on a sample with ties and NULL values.
- **Troubleshooting**: If sums diverge or queries run slowly, inspect SQLite column affinity/NULL values, verify local vs. remote execution plans, and check sort spill behavior.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **ウィンドウ関数・集計の確認観点**:
  - 集計入力やORDER BYウィンドウ句でSQLiteの動的型付けによるTEXT/数値混在が起きないこと。
  - ウィンドウ・集計処理がPostgreSQL側ローカルで実行されるか確認し、全パーティション読込時のNULL扱いが一貫していること。
  - FDW境界をまたぐ同順位処理・累計合計・移動ウィンドウ件数を検証すること。
- **検索・比較・表示への影響**: SQLiteのストレージクラス混在は想定外の並び順や合計誤差を生み、ウィンドウ処理のための大量ローカル読込はメモリ/I/O負荷を増やします。
- **移行や設定変更前の検証手順**: SQLite側のストレージクラスを確認の上、同順位・NULLを含むサンプルでPostgreSQL経由とSQLite直接実行の結果を比較します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 合計がずれる・処理が重い場合は、SQLite列アフィニティ/NULL値、ローカル対リモート実行計画、ソートスピル状況を切り分けます。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Window function & aggregation checks**:
  - Applying window ranking functions (ROW_NUMBER/RANK/DENSE_RANK) on top of bounded ANN candidate sets with explicit documentation that results reflect retrieved candidates rather than full-table exact ranks.
  - Keeping PARTITION BY/ORDER BY metrics consistent with the index distance metric (cosine, L2, inner product) and NULL handling rules.
  - Avoiding unguarded aggregations over massive vector sets before applying similarity cutoffs or limits.
- **Search / comparison / display impact**: Computing window percentages or global ranks over a truncated ANN result set misleads users if labeled as exact corpus-wide statistics.
- **Pre-change verification**: Compare windowed top-K rankings over ANN results against exact-scan rankings on a test subset, confirming tie handling and clear labeling of approximate scopes.
- **Troubleshooting**: If ranked vector percentages look inaccurate or queries run heavily, check whether windows ran on a truncated ANN slice versus full table and review distance-metric consistency.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **ウィンドウ関数・集計の確認観点**:
  - 上限付きANN候補集合に対してウィンドウ順位関数（ROW_NUMBER/RANK/DENSE_RANK）を適用する場合、全体厳密順位ではなく取得候補内順位である点を明記すること。
  - PARTITION BY／ORDER BYの指標をインデックス距離指標（cosine/L2/内積）およびNULL規則と一貫させること。
  - 類似度カットオフや件数制限の前に大規模ベクトル集合へ無制限な集計をかけないこと。
- **検索・比較・表示への影響**: 切り詰められたANN結果に対する割合計算や全体順位表示は、コーパス全体の厳密統計と誤認されるリスクがあります。
- **移行や設定変更前の検証手順**: 検証サブセットでANN結果上のウィンドウ上位K順位と厳密走査を比較し、同順位処理と近似スコープ表示の妥当性を確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: 順位割合が不自然・処理が重い場合は、ウィンドウがANN部分集合と全表のどちらに適用されているかと距離指標整合性を切り分けます。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Window function & aggregation checks**:
  - Computing windowed rankings and group rollups on canonical document/category IDs rather than raw SCWS token lists.
  - Defining tie-breaking and NULL/empty-text placement explicitly for Chinese search result rankings.
  - Confirming text filtering scope so non-matching rows are handled intentionally before cumulative totals or percentages are calculated.
- **Search / comparison / display impact**: Mixing pre-filter and post-filter window placements changes rank positions and share-of-total percentages across Chinese search categories.
- **Pre-change verification**: Run category rollup and tied-rank test queries on sample Chinese texts (including empty/NULL rows) and verify exact totals and deterministic ordering.
- **Troubleshooting**: If Chinese category shares sum incorrectly or ranks shift, inspect WHERE-before-window vs. QUALIFY/subquery filtering order and secondary tie-breaker columns.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **ウィンドウ関数・集計の確認観点**:
  - ウィンドウ順位付けとグループ集計をSCWS生トークン列ではなく正規の文書/カテゴリIDで行うこと。
  - 中国語検索結果ランキングで同順位タイブレークとNULL/空テキスト配置を明示すること。
  - 累計合計や構成比を算出する前に、非一致行のフィルタ適用タイミングを意図通りに統一すること。
- **検索・比較・表示への影響**: 事前フィルタと事後フィルタの混在は、中国語カテゴリ間の順位や構成比パーセンテージを変動させます。
- **移行や設定変更前の検証手順**: 空/NULL行を含む中国語サンプル文書でカテゴリ集計・同点ランキングクエリを実行し、合計一致と決定的な順序を確認します。
- **集計結果が想定と違う／処理が重い場合の切り分け**: カテゴリ構成比の合計が合わない・順位が変わる場合は、WHEREとウィンドウの適用順（事前/事後）と副次タイブレーク列を切り分けます。

