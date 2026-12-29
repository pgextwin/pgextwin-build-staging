# Approved 16 Statistics, ANALYZE & Planner Estimation Check Cards (EN/JA, 32 Units)
# 正式収録16拡張 統計情報・ANALYZE・実行計画見積り確認カード（EN/JA 32単位）

- **Status**: `PRE_PUBLICATION_DRAFT` (staging draft only)
- **Author**: GeminiアプリTask担当 (`Gemini App Task`)
- **Branch**: `rehearsal/approved-16-statistics-analyze-cards-en-ja-v1`
- **Pivot Note**: Requested theme `照合順序（collation）・ロケール確認カード` overlaps existing PR `#2033` (`333fadbcda3d7ccf4e4f3a99ff3e1309c951e184`, `rehearsal/approved-16-encoding-collation-cards-en-ja-v1`), so this draft switches to the uncovered theme `統計情報・ANALYZE・実行計画見積り` (0 hits across `#1945`–`#2064`).
- **Counts**: `ready EN 16 / JA 16` (total 32 units), `placeholder 0`
- **Scope Note**: No unverified versions, dates, URLs, contacts, or fixed numeric thresholds are included.

## hll (`2.21`, PG18)

### EN
- **Statistics behavior**: hll sketch columns store compact binary structures; standard ANALYZE tracks null_frac, avg_width, and basic correlation rather than inner sketch cardinality.
- **Estimation risks**: Queries filtering or grouping by non-sketch key columns alongside hll values can suffer bad join/aggregate estimates if those key columns have stale statistics.
- **ANALYZE practice**: Run ANALYZE on sketch-bearing tables after bulk loads or rollups, and apply extended statistics on correlated grouping keys (for example tenant and date).
- **Diagnostics**: Compare EXPLAIN (ANALYZE, BUFFERS) estimated vs actual group counts and check pg_stat_user_tables last_analyze/last_autoanalyze timestamps.
- **Verification items**:
  - Confirm ANALYZE updates pg_stats cleanly on tables containing hll columns.
  - Check row-count estimates on primary rollup GROUP BY queries.
  - Verify extended statistics are refreshed after schema or data-shape changes.

### JA
- **統計情報の挙動**: hllスケッチ列はコンパクトなバイナリ構造を保持し、通常のANALYZEは内部カーディナリティではなくnull_fracやavg_width等の基本統計を収集します。
- **見積りリスク**: hll値と併せて使うグループ化キー列の統計が古いままだと、結合や集計の行数見積りが大きく外れる恐れがあります。
- **ANALYZE運用**: 大量投入やロールアップ後にANALYZEを実行し、相関のあるグループ化キー（テナントと日付等）には拡張統計の適用を検討します。
- **診断方法**: EXPLAIN (ANALYZE, BUFFERS) の見積り行数と実測行数を比較し、pg_stat_user_tablesのlast_analyze／last_autoanalyzeを確認します。
- **検証項目**:
  - hll列を含むテーブルでANALYZEが正常にpg_statsを更新することを確認する。
  - 主要なロールアップGROUP BYクエリの行数見積りを確認する。
  - データ分布変化後に拡張統計が再収集されていることを確認する。

## icu_ext (`1.11.0`, PG18)

### EN
- **Statistics behavior**: ANALYZE builds most-common-value and histogram statistics using column collation semantics, so ICU collation choices shape text range selectivity.
- **Estimation risks**: Expressions wrapping text columns with ICU helper functions may bypass base column histograms and fall back to default selectivity guesses.
- **ANALYZE practice**: Create expression indexes and run ANALYZE when querying normalized or transformed ICU expressions frequently.
- **Diagnostics**: Inspect pg_stats histogram_bounds and compare EXPLAIN (ANALYZE, BUFFERS) estimates on range and equality predicates.
- **Verification items**:
  - Verify ANALYZE refreshes pg_stats for ICU-collated text columns.
  - Check selectivity estimates on expression-indexed ICU queries.
  - Confirm range-query plans do not degrade after bulk locale-varied inserts.

### JA
- **統計情報の挙動**: ANALYZEは列の照合順序に従って頻出値・ヒストグラム統計を構築するため、ICU照合の選択がテキスト範囲選択率に影響します。
- **見積りリスク**: テキスト列をICUヘルパー関数で包む式は元列のヒストグラムを使えず、既定の選択率見積りに落ちる可能性があります。
- **ANALYZE運用**: ICU変換式を頻繁に検索する場合は式インデックスを作成し、その後にANALYZEを実行します。
- **診断方法**: pg_statsのhistogram_boundsを確認し、範囲／等価述語のEXPLAIN (ANALYZE, BUFFERS)見積り行数を実測値と比較します。
- **検証項目**:
  - ICU照合列に対してANALYZEがpg_statsを正常更新することを確認する。
  - 式インデックスを用いたICUクエリの選択率見積りを確認する。
  - 多様なロケール文字の大量投入後に範囲クエリ計画が悪化しないことを確認する。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15–19)

### EN
- **Statistics behavior**: PostgreSQL relies on remote catalog feedback or local ANALYZE snapshots for foreign tables; foreign table statistics are not automatically refreshed by autovacuum.
- **Estimation risks**: Stale or missing foreign table statistics cause severe misestimates on cross-database joins, often selecting suboptimal Nested Loop or Hash Join plans.
- **ANALYZE practice**: Schedule explicit ANALYZE on foreign tables after major remote data changes, and verify driver/server support for remote sampling.
- **Diagnostics**: Inspect EXPLAIN (ANALYZE, BUFFERS) row counts returned by Foreign Scan nodes vs planner estimates.
- **Verification items**:
  - Confirm explicit ANALYZE populates or refreshes foreign table stats as supported.
  - Compare estimated vs actual rows on core odbc_fdw join queries.
  - Verify scheduled stats refresh covers newly added foreign tables.

### JA
- **統計情報の挙動**: 外部テーブルの統計情報は自動vacuumでは更新されず、外部からの取得情報や明示的なANALYZE結果に依存します。
- **見積りリスク**: 統計情報が古いまたは欠損していると、クロスDB結合の行数見積りが大きく外れ、不適切なNested Loop／Hash Joinが選ばれます。
- **ANALYZE運用**: 接続先のデータ量が大きく変わった後に外部テーブルへ明示的ANALYZEを実行する運用を設けます。
- **診断方法**: EXPLAIN (ANALYZE, BUFFERS) でForeign Scanの見積り行数と実際の返却行数を比較します。
- **検証項目**:
  - 主要な外部テーブルで明示的ANALYZEが正常に完了することを確認する。
  - 主要odbc_fdw結合クエリの見積り行数と実測行数を比較する。
  - 新規追加した外部テーブルが定期統計更新対象に含まれていることを確認する。

## pg_graphql (`1.6.3`, PG15–18)

### EN
- **Statistics behavior**: pg_graphql translates GraphQL queries into SQL over base tables, so query-plan quality depends directly on accurate statistics for underlying columns and foreign keys.
- **Estimation risks**: Missing extended statistics on multi-column filters exposed through GraphQL inputs can produce bad nested-relation join plans.
- **ANALYZE practice**: Keep autoanalyze active on exposed tables and add extended statistics for frequently combined filter fields.
- **Diagnostics**: Capture underlying SQL plans with EXPLAIN (ANALYZE, BUFFERS) for slow GraphQL operations and check row-count estimation gaps.
- **Verification items**:
  - Verify base tables exposed via pg_graphql have recent ANALYZE timestamps.
  - Compare estimated vs actual rows for multi-filter GraphQL queries.
  - Confirm newly added filter indexes are accompanied by ANALYZE.

### JA
- **統計情報の挙動**: pg_graphqlはGraphQLクエリをベーステーブルへのSQLへ変換するため、実行計画の品質は元テーブル列・外部キーの統計精度に直接依存します。
- **見積りリスク**: GraphQL入力でよく併用される複数列フィルタに拡張統計がないと、ネスト結合の計画が悪化する恐れがあります。
- **ANALYZE運用**: 公開対象テーブルでautoanalyzeを有効に保ち、頻出の複合フィルタ列に拡張統計の追加を検討します。
- **診断方法**: 遅いGraphQL操作の背後SQLでEXPLAIN (ANALYZE, BUFFERS)を取得し、見積り行数と実測行数の乖離を確認します。
- **検証項目**:
  - pg_graphql公開テーブルのANALYZE日時が最新であることを確認する。
  - 複合フィルタGraphQLクエリの見積り行数と実測行数を比較する。
  - フィルタ用インデックス追加後にANALYZEが実行されていることを確認する。

## pg_hashids (`1.2.1`, PG18)

### EN
- **Statistics behavior**: pg_hashids encodes/decodes integer keys dynamically; the planner relies on statistics of the underlying numeric primary or foreign key columns.
- **Estimation risks**: Wrapping an indexed integer column with id_encode inside a WHERE clause prevents direct use of base column histograms and indexes.
- **ANALYZE practice**: Decode the incoming Hashid parameter once before filtering on the base integer column so standard statistics and B-tree indexes apply.
- **Diagnostics**: Inspect EXPLAIN (ANALYZE, BUFFERS) to confirm predicates target raw integer columns with accurate row estimates.
- **Verification items**:
  - Confirm lookup queries decode Hashid inputs rather than wrapping table columns.
  - Verify base numeric key columns have current ANALYZE statistics.
  - Check row estimates for representative single-row and batch ID lookups.

### JA
- **統計情報の挙動**: pg_hashidsは整数キーを動的にエンコード／デコードするため、実行計画は元の数値主キー／外部キー列の統計に依存します。
- **見積りリスク**: WHERE句でインデックス付き整数列をid_encodeで包むと、元列のヒストグラムとインデックスが活用できません。
- **ANALYZE運用**: 入力Hashid値を先にデコードして元の整数列で絞り込み、通常の統計とB-treeインデックスが効く形にします。
- **診断方法**: EXPLAIN (ANALYZE, BUFFERS) で述語が元整数列を対象としており行数見積りが正確か確認します。
- **検証項目**:
  - 検索クエリが列側ではなく入力側でデコードしていることを確認する。
  - 元数値キー列のANALYZE統計が最新であることを確認する。
  - 単一行および複数ID検索の見積り行数を確認する。

## pg_jieba (`2.0.1`, PG15–19)

### EN
- **Statistics behavior**: ANALYZE computes lexeme most-common-element statistics on tsvector columns populated by pg_jieba, driving full-text selectivity estimates.
- **Estimation risks**: After custom dictionary changes or bulk text loads, stale tsvector statistics can make the planner misjudge rare vs common Chinese search terms.
- **ANALYZE practice**: Run ANALYZE immediately after bulk re-tokenization, dictionary updates, or GIN index rebuilds.
- **Diagnostics**: Inspect pg_stats most_common_elems on tsvector columns and compare EXPLAIN (ANALYZE, BUFFERS) estimates for common vs rare terms.
- **Verification items**:
  - Confirm ANALYZE updates tsvector statistics after dictionary-driven refreshes.
  - Check estimated vs actual row counts for common and rare Chinese queries.
  - Verify GIN index scan vs sequential scan choices match expectations.

### JA
- **統計情報の挙動**: ANALYZEはpg_jiebaで生成したtsvector列に対して語彙の頻出要素統計を収集し、全文検索の選択率見積りに利用します。
- **見積りリスク**: カスタム辞書変更や大量投入後にtsvector統計が古いままだと、頻出語と希少語の選択率見積りを誤りやすくなります。
- **ANALYZE運用**: 一括再トークン化・辞書更新・GINインデックス再構築の直後にANALYZEを実行します。
- **診断方法**: tsvector列のpg_stats（most_common_elems）を確認し、頻出語／希少語検索のEXPLAIN (ANALYZE, BUFFERS)見積りを比較します。
- **検証項目**:
  - 辞書更新に伴う再生成後にANALYZEでtsvector統計が更新されることを確認する。
  - 頻出語・希少語の中国語検索で見積り行数と実測行数を比較する。
  - GINスキャンと逐次スキャンの選択が想定どおりか確認する。

## pg_jsonschema (`0.3.4`, PG15–18)

### EN
- **Statistics behavior**: pg_jsonschema enforces CHECK constraints on JSON columns; PostgreSQL statistics apply to the stored json/jsonb column or expression indexes derived from it.
- **Estimation risks**: Queries filtering deep JSON paths without expression indexes or matching statistics fall back to generic selectivity estimates.
- **ANALYZE practice**: Create expression indexes for frequently filtered validated JSON fields and run ANALYZE so per-expression statistics exist.
- **Diagnostics**: Compare EXPLAIN (ANALYZE, BUFFERS) estimates on JSON-path predicates before and after adding expression statistics/indexes.
- **Verification items**:
  - Verify core validated JSON tables have up-to-date ANALYZE stats.
  - Check row estimates for frequently queried JSON-path predicates.
  - Confirm CHECK constraint updates do not stall scheduled autoanalyze.

### JA
- **統計情報の挙動**: pg_jsonschemaはJSON列にCHECK制約を適用し、PostgreSQL統計は保存json／jsonb列および派生の式インデックスを対象に収集されます。
- **見積りリスク**: 式インデックスや対応統計がない深いJSONパス条件では、汎用的な選択率見積りへ落ちやすくなります。
- **ANALYZE運用**: 頻出の検証済みJSONフィールドには式インデックスを作成し、ANALYZEで式単位の統計を生成します。
- **診断方法**: JSONパス条件のEXPLAIN (ANALYZE, BUFFERS)見積り行数を式インデックス／統計追加前後で比較します。
- **検証項目**:
  - 検証済みJSONテーブルのANALYZE統計が最新であることを確認する。
  - 頻出JSONパス述語の行数見積りを確認する。
  - CHECK制約追加後も定期autoanalyzeが正常動作することを確認する。

## pg_parquet (`0.6.2`, PG18)

### EN
- **Statistics behavior**: Parquet files loaded into local tables trigger normal autoanalyze thresholds; direct COPY operations benefit from an explicit post-load ANALYZE before heavy querying.
- **Estimation risks**: Querying freshly loaded Parquet tables before ANALYZE completes can cause stale zero-row or small-table plans on large datasets.
- **ANALYZE practice**: Append explicit ANALYZE as the final step of bulk Parquet ingestion pipelines.
- **Diagnostics**: Check pg_stat_user_tables last_analyze vs n_tup_ins after Parquet loads and inspect EXPLAIN (ANALYZE, BUFFERS) estimates.
- **Verification items**:
  - Confirm Parquet load pipelines run ANALYZE before releasing tables to queries.
  - Verify row-count estimates match loaded Parquet batch sizes.
  - Check that downstream joins pick appropriate plans right after load.

### JA
- **統計情報の挙動**: ローカルテーブルへ読み込んだParquetデータは通常のautoanalyze閾値で統計更新されますが、大規模COPY直後のクエリには明示的ANALYZEが有効です。
- **見積りリスク**: 大量投入直後にANALYZE未完了のまま検索すると、古い小規模テーブル統計で不適切な実行計画が選ばれます。
- **ANALYZE運用**: Parquet一括取込パイプラインの最終ステップとして明示的ANALYZEを組み込みます。
- **診断方法**: 取込後のpg_stat_user_tables（last_analyzeとn_tup_ins）およびEXPLAIN (ANALYZE, BUFFERS)見積りを確認します。
- **検証項目**:
  - Parquet取込パイプラインが公開前にANALYZEを実行することを確認する。
  - 行数見積りが取込バッチ件数と整合することを確認する。
  - 取込直後の後続結合で適切な実行計画が選ばれることを確認する。

## pg_similarity (`1.0`, PG15–19)

### EN
- **Statistics behavior**: Similarity function calls in WHERE clauses are treated as opaque predicates unless backed by dedicated operator indexes, leading to generic selectivity estimates.
- **Estimation risks**: Misestimated selectivity on similarity filters often triggers premature Nested Loop joins or full table scans on large text datasets.
- **ANALYZE practice**: Keep source column statistics fresh and pair similarity scoring with indexed pre-filtering predicates so the planner estimates candidate sets accurately.
- **Diagnostics**: Inspect EXPLAIN (ANALYZE, BUFFERS) for large gaps between estimated and actual rows on pg_similarity filter nodes.
- **Verification items**:
  - Confirm candidate pre-filter columns have fresh ANALYZE statistics.
  - Compare estimated vs actual row counts on representative similarity queries.
  - Verify join order remains stable after bulk text updates.

### JA
- **統計情報の挙動**: WHERE句の類似度関数呼び出しは専用演算子インデックスがないと不透明述語として扱われ、汎用的な選択率見積りになりがちです。
- **見積りリスク**: 類似度フィルタの選択率誤認により、大規模テキストで不適切なNested Loop結合や全表走査が選ばれる恐れがあります。
- **ANALYZE運用**: 元列の統計を最新に保ち、インデックス付き事前フィルタと組み合わせて候補件数の見積り精度を確保します。
- **診断方法**: EXPLAIN (ANALYZE, BUFFERS) でpg_similarityフィルタノードの見積り行数と実測行数の乖離を確認します。
- **検証項目**:
  - 候補事前フィルタ列のANALYZE統計が最新であることを確認する。
  - 代表的な類似度クエリで見積り行数と実測行数を比較する。
  - 大量テキスト更新後も結合順序が安定していることを確認する。

## pg_stat_kcache (`2.3.2`, PG15–19)

### EN
- **Statistics behavior**: pg_stat_kcache does not alter table statistics directly; it surfaces CPU and I/O regressions that frequently follow stale statistics or bad planner estimates.
- **Estimation risks**: Without comparing plan estimates against OS resource stats, teams may misattribute bad-plan CPU/I/O spikes to hardware saturation.
- **ANALYZE practice**: Correlate sudden pg_stat_kcache read/CPU jumps with pg_stat_user_tables last_autoanalyze gaps and EXPLAIN plan changes.
- **Diagnostics**: Cross-check top resource-consuming queryid entries against estimated vs actual row counts in EXPLAIN (ANALYZE, BUFFERS).
- **Verification items**:
  - Confirm runbooks link pg_stat_kcache spikes to ANALYZE/plan-regression checks.
  - Verify baseline telemetry exists for key workloads after fresh ANALYZE.
  - Check stats views remain readable by monitoring roles.

### JA
- **統計情報の挙動**: pg_stat_kcache自体はテーブル統計を変更しませんが、統計陳腐化や見積り誤りに伴うCPU／I/O悪化を早期に検知できます。
- **見積りリスク**: 実行計画の見積りとOSリソース統計を突き合わせないと、計画悪化による負荷増をハードウェア不足と誤認しがちです。
- **ANALYZE運用**: pg_stat_kcacheの読込／CPU急増を、pg_stat_user_tablesのlast_autoanalyze遅延や計画変化と関連付けて確認します。
- **診断方法**: 高負荷queryidの上位エントリをEXPLAIN (ANALYZE, BUFFERS)の見積り行数と実測行数に照合します。
- **検証項目**:
  - 運用手順でpg_stat_kcacheスパイク時のANALYZE確認が紐付いていることを確認する。
  - 最新ANALYZE後の主要ワークロード基準テレメトリを取得する。
  - 監視ロールから統計ビューが継続参照できることを確認する。

## pg_statsinfo (`18.0`, PG18)

### EN
- **Statistics behavior**: pg_statsinfo captures periodic snapshots of pg_stat_user_tables and activity stats, helping track autoanalyze lag across retention windows.
- **Estimation risks**: If the statsinfo repository tables themselves fall behind on ANALYZE, trend and alert reports can slow down due to poor plan choices.
- **ANALYZE practice**: Ensure both monitored workload databases and the statsinfo repository keep autoanalyze enabled and review snapshot gaps regularly.
- **Diagnostics**: Query snapshot history for tables with growing n_mod_since_analyze and overdue last_autoanalyze timestamps.
- **Verification items**:
  - Verify statsinfo snapshots record last_analyze/last_autoanalyze trends accurately.
  - Confirm statsinfo repository tables maintain fresh statistics.
  - Check alert thresholds catch stalled autoanalyze on busy tables.

### JA
- **統計情報の挙動**: pg_statsinfoはpg_stat_user_tablesや稼働統計のスナップショットを定期記録し、autoanalyze遅延の推移把握に役立ちます。
- **見積りリスク**: statsinfoリポジトリ側のテーブル統計が古いままだと、トレンド／アラートレポートの実行計画が悪化し遅くなります。
- **ANALYZE運用**: 監視対象DBとstatsinfoリポジトリの双方でautoanalyzeを有効に保ち、スナップショット欠損がないか点検します。
- **診断方法**: n_mod_since_analyzeが増加しつつlast_autoanalyzeが更新されていないテーブルをスナップショット履歴から抽出します。
- **検証項目**:
  - statsinfoスナップショットがANALYZE履歴推移を正しく記録していることを確認する。
  - statsinfoリポジトリテーブル自体の統計が最新であることを確認する。
  - 高更新テーブルのautoanalyze停止を検知できることを確認する。

## pg_tokenizer (`0.1.1`, PG15–18)

### EN
- **Statistics behavior**: ANALYZE inspects stored token array columns as generic array data; skewed token frequency distributions can challenge default array selectivity estimates.
- **Estimation risks**: Queries filtering rare vs ultra-common token IDs may receive inaccurate row estimates when statistics target values are too low for skewed corpora.
- **ANALYZE practice**: Run ANALYZE after bulk tokenization and evaluate higher per-column statistics targets only on validated skewed columns.
- **Diagnostics**: Compare EXPLAIN (ANALYZE, BUFFERS) row estimates across high-frequency and rare token queries.
- **Verification items**:
  - Confirm ANALYZE completes cleanly after bulk tokenization runs.
  - Check selectivity estimates for both frequent and rare token lookups.
  - Verify statistics target adjustments stay documented and reproducible.

### JA
- **統計情報の挙動**: ANALYZEは保存済みトークン配列列を一般配列として解析するため、トークン頻度分布が偏ると既定選択率の見積りが難しくなります。
- **見積りリスク**: 統計ターゲットが低いと、偏りの大きいコーパスで頻出／希少トークン検索の行数見積りが大きく外れることがあります。
- **ANALYZE運用**: 一括トークン化後にANALYZEを実行し、偏りが確認された列にのみ統計ターゲットの調整を検討します。
- **診断方法**: 頻出トークン・希少トークンそれぞれのEXPLAIN (ANALYZE, BUFFERS)見積り行数を実測値と比較します。
- **検証項目**:
  - 一括トークン化後にANALYZEが正常完了することを確認する。
  - 頻出・希少トークン検索の選択率見積りを確認する。
  - 統計ターゲット調整内容が再現可能な形で記録されていることを確認する。

## pg_uuidv7 (`1.8.0`, PG15–19)

### EN
- **Statistics behavior**: Because UUIDv7 embeds a monotonic timestamp prefix, B-tree correlation is typically high for append-mostly tables—a strong signal for ANALYZE histograms.
- **Estimation risks**: When querying only the newest inserted UUIDv7 range before autoanalyze runs, upper-bound histogram gaps can underestimate recent row counts.
- **ANALYZE practice**: Tune autoanalyze responsiveness on high-append UUIDv7 tables so newest-boundary histograms stay current.
- **Diagnostics**: Check pg_stats correlation and upper histogram_bounds on UUIDv7 key columns against recent-window EXPLAIN (ANALYZE, BUFFERS) estimates.
- **Verification items**:
  - Verify UUIDv7 key columns show expected correlation in pg_stats after ANALYZE.
  - Check recent-range query estimates immediately following burst inserts.
  - Confirm autoanalyze keeps pace with append-heavy ingestion.

### JA
- **統計情報の挙動**: UUIDv7は単調増加する時刻プレフィックスを内包するため、追記中心テーブルでは高い相関値（correlation）がANALYZEで得られます。
- **見積りリスク**: autoanalyze実行前に直近投入されたUUIDv7範囲を検索すると、ヒストグラム上限外の行数が過小見積りされる恐れがあります。
- **ANALYZE運用**: 高追記なUUIDv7テーブルではautoanalyzeの追従性を確保し、最新境界ヒストグラムを新鮮に保ちます。
- **診断方法**: UUIDv7キー列のpg_stats（correlation／histogram_bounds）と直近範囲検索のEXPLAIN (ANALYZE, BUFFERS)見積りを照合します。
- **検証項目**:
  - ANALYZE後にUUIDv7キー列のcorrelationが想定どおりであることを確認する。
  - バースト投入直後の直近範囲クエリ見積りを確認する。
  - 追記中心の投入ペースにautoanalyzeが追従していることを確認する。

## sqlite_fdw (`2.5.0`, PG18)

### EN
- **Statistics behavior**: Foreign SQLite tables do not receive automatic PostgreSQL autovacuum/autoanalyze; planner estimates depend on explicit ANALYZE refreshes.
- **Estimation risks**: If the backing SQLite file grows without re-analyzing the foreign table, PostgreSQL may pick nested-loop scans over a much larger remote table.
- **ANALYZE practice**: Schedule explicit ANALYZE on sqlite_fdw foreign tables after replacing or bulk-updating the backing SQLite file.
- **Diagnostics**: Compare Foreign Scan estimated vs actual rows in EXPLAIN (ANALYZE, BUFFERS) for joins against local tables.
- **Verification items**:
  - Confirm explicit ANALYZE refreshes foreign table statistics after SQLite updates.
  - Check estimated vs actual row counts on core sqlite_fdw joins.
  - Verify newly mounted SQLite foreign tables are included in refresh jobs.

### JA
- **統計情報の挙動**: SQLite外部テーブルはPostgreSQLの自動vacuum／autoanalyze対象外であり、実行計画見積りは明示的なANALYZE更新に依存します。
- **見積りリスク**: 背後SQLiteファイルが増加したのに外部テーブルを再ANALYZEしないと、巨大な外部表に対してNested Loop走査が選ばれやすくなります。
- **ANALYZE運用**: 背後SQLiteファイルの差替・一括更新後に、sqlite_fdw外部テーブルへ明示的ANALYZEを実行します。
- **診断方法**: ローカル表との結合クエリでEXPLAIN (ANALYZE, BUFFERS)のForeign Scan見積り行数と実測行数を比較します。
- **検証項目**:
  - SQLite更新後に明示的ANALYZEで外部テーブル統計が更新されることを確認する。
  - 主要sqlite_fdw結合の見積り行数と実測行数を比較する。
  - 新規追加のSQLite外部テーブルが統計更新対象に含まれていることを確認する。

## vectorscale (`0.9.1`, PG15–18)

### EN
- **Statistics behavior**: Vector embedding columns hold high-dimensional payloads; ANALYZE samples basic column stats while hybrid metadata filters rely heavily on scalar column histograms.
- **Estimation risks**: Stale statistics on metadata filter columns (category, tenant, timestamp) frequently cause poor hybrid-query plans combining DiskANN scans with filters.
- **ANALYZE practice**: Run ANALYZE after bulk embedding + metadata loads and add extended statistics on correlated metadata filter pairs.
- **Diagnostics**: Compare EXPLAIN (ANALYZE, BUFFERS) estimated vs actual rows on metadata filter nodes before and after ANALYZE.
- **Verification items**:
  - Confirm ANALYZE completes cleanly on tables with vectorscale DiskANN indexes.
  - Verify metadata filter selectivity estimates on core hybrid queries.
  - Check that bulk embedding loads refresh stats before serving live traffic.

### JA
- **統計情報の挙動**: ベクトル埋め込み列は高次元データを保持するため、ANALYZEは基本統計を収集し、ハイブリッド検索の絞り込み精度はメタデータ列ヒストグラムに強く依存します。
- **見積りリスク**: カテゴリ・テナント・時刻等のメタデータ列統計が古いと、DiskANN検索とフィルタを組み合わせたハイブリッド実行計画が悪化します。
- **ANALYZE運用**: 埋め込み＋メタデータ大量投入後にANALYZEを実行し、相関のあるメタデータ列ペアには拡張統計を検討します。
- **診断方法**: ANALYZE前後でハイブリッドクエリのEXPLAIN (ANALYZE, BUFFERS)見積り行数と実測行数を比較します。
- **検証項目**:
  - DiskANNインデックス付きテーブルでANALYZEが正常完了することを確認する。
  - 主要ハイブリッドクエリのメタデータ選択率見積りを確認する。
  - 大規模ベクトル投入後に本番トラフィック投入前に統計更新されることを確認する。

## zhparser (`2.3`, PG15–19)

### EN
- **Statistics behavior**: ANALYZE gathers most-common-element statistics for zhparser-generated tsvector columns to estimate Chinese full-text match selectivity.
- **Estimation risks**: Bulk document loads or custom dictionary updates leave tsvector statistics stale until ANALYZE runs, skewing GIN vs sequential scan decisions.
- **ANALYZE practice**: Execute ANALYZE immediately after corpus refreshes, dictionary updates, or full reindexing.
- **Diagnostics**: Inspect pg_stats most_common_elems and compare EXPLAIN (ANALYZE, BUFFERS) row estimates for common vs rare Chinese terms.
- **Verification items**:
  - Confirm ANALYZE updates tsvector stats after zhparser dictionary updates.
  - Check estimated vs actual rows on representative Chinese search queries.
  - Verify GIN index choices align with actual match selectivity.

### JA
- **統計情報の挙動**: ANALYZEはzhparserが生成したtsvector列から頻出要素統計を収集し、中国語全文検索の一致選択率を見積もります。
- **見積りリスク**: 大量文書投入やカスタム辞書更新後にANALYZE未実行だと統計が古くなり、GINスキャンと逐次スキャンの判断が歪みます。
- **ANALYZE運用**: コーパス更新・辞書変更・全再インデックスの直後にANALYZEを実行します。
- **診断方法**: pg_stats（most_common_elems）を確認し、頻出語／希少語の中国語検索でEXPLAIN (ANALYZE, BUFFERS)見積り行数を比較します。
- **検証項目**:
  - zhparser辞書更新後にANALYZEでtsvector統計が更新されることを確認する。
  - 代表的な中国語検索クエリで見積り行数と実測行数を比較する。
  - GINインデックス選択が実測選択率と整合することを確認する。
