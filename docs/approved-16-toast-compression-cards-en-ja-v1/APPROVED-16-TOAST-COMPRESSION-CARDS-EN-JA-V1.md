# Approved 16 TOAST, Compression & Large-Column Check Cards (EN/JA, 32 Units)
# 正式収録16拡張 TOAST・圧縮・大容量列確認カード（EN/JA 32単位）

- **Status**: `PRE_PUBLICATION_DRAFT` (staging draft only)
- **Author**: GeminiアプリTask担当 (`Gemini App Task`)
- **Branch**: `rehearsal/approved-16-toast-compression-cards-en-ja-v1`
- **Pivot Note**: Requested theme `拡張同士の競合・導入順序確認カード` overlaps existing PR `#2014` (`fa23b2dea153230ce9c8acf021324ed3437d9171`, `rehearsal/approved-16-dependency-compat-precheck-en-ja-v1`), so this draft switches to the uncovered theme `TOAST・圧縮・大容量列` (0 hits across `#1945`–`#2066`).
- **Counts**: `ready EN 16 / JA 16` (total 32 units), `placeholder 0`
- **Scope Note**: No unverified versions, dates, URLs, contacts, or fixed numeric thresholds are included.

## hll (`2.21`, PG18)

### EN
- **TOAST behavior**: High-register hll sketches can exceed inline page limits and move into TOAST tables as extended varlena values.
- **Compression choice**: Evaluate lz4 vs pglz compression where supported; sketches with high entropy may compress modestly, so benchmark actual ratios before changing defaults.
- **I/O & bloat impact**: Frequent hll_union_agg scans over TOASTed sketches incur extra detoast reads and CPU decompression; frequent sketch updates leave dead TOAST chunks until vacuumed.
- **Operational guidance**: Separate frequently updated sketch columns into narrow rollup tables and avoid selecting raw sketch bytes when only hll_cardinality is needed.
- **Verification items**:
  - Check pg_total_relation_size vs TOAST relation size on representative hll tables.
  - Benchmark hll_union_agg read latency with existing storage/compression settings.
  - Confirm autovacuum reclaims dead TOAST chunks after rollup updates.

### JA
- **TOAST挙動**: 高レジスタ数のhllスケッチはインラインページ上限を超えるとTOASTテーブルへ格納されます。
- **圧縮戦略**: 対応環境ではlz4／pglz圧縮を比較します。エントロピーの高いスケッチは圧縮率が伸びない場合があるため、変更前に実測します。
- **I/O・肥大化影響**: TOAST化されたスケッチへの頻繁なhll_union_agg走査ではdetoast読込と伸長CPU負荷が増え、高頻度更新は不要TOASTチャンクを蓄積します。
- **運用指針**: 高頻度更新のスケッチ列は狭いロールアップ表へ分離し、件数推定のみで足りる場合は生スケッチ列を取得しないようにします。
- **検証項目**:
  - 代表hll表で本体サイズとTOASTサイズ比率を確認する。
  - 現行圧縮設定でhll_union_agg参照レイテンシを計測する。
  - ロールアップ更新後にautovacuumが不要TOASTチャンクを回収することを確認する。

## icu_ext (`1.11.0`, PG18)

### EN
- **TOAST behavior**: Long multilingual text columns processed by icu_ext are stored in TOAST when exceeding inline thresholds.
- **Compression choice**: Natural-language text typically benefits from compression (pglz or lz4 where available); keep default EXTENDED strategy unless benchmarking proves otherwise.
- **I/O & bloat impact**: Calling ICU transformation or collation helpers across full TOASTed text columns forces detoasting per evaluated row.
- **Operational guidance**: Filter on non-TOASTed metadata columns first, and avoid projecting large text bodies in list queries.
- **Verification items**:
  - Verify TOAST size ratio on representative multilingual text tables.
  - Check query plans avoid detoasting large text columns unnecessarily.
  - Confirm compression method changes match restore/replica support.

### JA
- **TOAST挙動**: icu_extが扱う長文多言語テキスト列はインライン閾値を超えるとTOASTへ格納されます。
- **圧縮戦略**: 自然言語テキストは圧縮効果が出やすいため、実測上問題がなければ既定のEXTENDED戦略（pglz／対応環境ではlz4）を維持します。
- **I/O・肥大化影響**: TOAST化された長文列全体にICU変換・照合ヘルパーを適用すると、評価行ごとにdetoastが発生します。
- **運用指針**: 先に非TOASTのメタデータ列で絞り込み、一覧クエリで長文テキスト本体を射影しないようにします。
- **検証項目**:
  - 代表的な多言語テキスト表でTOASTサイズ比率を確認する。
  - 不要な長文列detoastが走っていないことを実行計画で確認する。
  - 圧縮方式変更時に復元先・レプリカ互換があることを確認する。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15–19)

### EN
- **TOAST behavior**: Foreign tables do not store local TOAST tables in PostgreSQL; large remote text/binary columns are fetched directly from the remote ODBC source.
- **Compression choice**: Local PostgreSQL TOAST compression applies only after copying remote values into local tables or materialized views.
- **I/O & bloat impact**: Selecting wide remote BLOB/TEXT columns over ODBC increases network transfer and local memory footprint even without local TOAST I/O.
- **Operational guidance**: Omit large remote columns unless explicitly needed, and apply appropriate TOAST/compression strategies when landing snapshots locally.
- **Verification items**:
  - Confirm queries over odbc_fdw foreign tables project only required columns.
  - Check local staging tables apply suitable compression for wide imported columns.
  - Verify wide remote column reads handle driver buffer limits cleanly.

### JA
- **TOAST挙動**: 外部テーブルはPostgreSQL側にローカルTOAST表を持たず、大きな外部テキスト／バイナリ列はODBC接続先から直接取得されます。
- **圧縮戦略**: PostgreSQL側のTOAST圧縮は、ローカルテーブルやマテリアライズドビューへ複製した後にのみ適用されます。
- **I/O・肥大化影響**: ローカルTOAST I/Oがなくても、大きな外部BLOB／TEXT列の選択はネットワーク転送量とローカルメモリ消費を増やします。
- **運用指針**: 不要な大容量外部列は射影から外し、ローカルスナップショット表に適切なTOAST／圧縮戦略を設定します。
- **検証項目**:
  - odbc_fdw外部テーブル参照が必要列のみ射影していることを確認する。
  - ローカル取込表で大容量列に適切な圧縮が適用されていることを確認する。
  - 大容量外部列取得がドライババッファ制約で失敗しないことを確認する。

## pg_graphql (`1.6.3`, PG15–18)

### EN
- **TOAST behavior**: Large text, jsonb, or document columns exposed via GraphQL commonly reside in TOAST; GraphQL responses materialize detoasted values into JSON payloads.
- **Compression choice**: Use EXTENDED compression on large exposed document/jsonb columns to lower disk footprint; compare lz4 vs pglz for read-heavy endpoints where supported.
- **I/O & bloat impact**: Queries requesting oversized TOASTed fields across many rows trigger repeated detoast reads and large response serialization overhead.
- **Operational guidance**: Design GraphQL schemas to separate summary list fields from heavy body fields so clients opt in only on detail views.
- **Verification items**:
  - Check list-endpoint GraphQL queries exclude large TOASTed body columns by default.
  - Measure latency and I/O on detail queries returning large jsonb/text fields.
  - Confirm autovacuum handles TOAST churn on frequently updated GraphQL-backed tables.

### JA
- **TOAST挙動**: GraphQLで公開する長文テキストやjsonb列はTOASTへ格納されることが多く、応答JSON生成時にdetoastされます。
- **圧縮戦略**: 公開対象の大容量文書／jsonb列にはEXTENDED圧縮を適用し、参照中心APIでは対応環境でlz4とpglzの比較を行います。
- **I/O・肥大化影響**: 多数行の大容量TOAST列を一括取得するGraphQLクエリは、detoast読込とJSONシリアライズ負荷を増大させます。
- **運用指針**: 一覧用フィールドと大容量本文フィールドをスキーマ上で分離し、詳細画面のみ明示取得する設計にします。
- **検証項目**:
  - 一覧系GraphQLクエリが既定で大容量TOAST列を含まないことを確認する。
  - 大容量jsonb／テキスト取得の詳細クエリで遅延とI/Oを計測する。
  - 高頻度更新テーブルのTOAST回収をautovacuumが処理していることを確認する。

## pg_hashids (`1.2.1`, PG18)

### EN
- **TOAST behavior**: Hashid strings generated from integer keys are short and remain inline on heap pages; they do not normally trigger TOAST storage.
- **Compression choice**: No custom compression tuning is needed for Hashid values themselves.
- **I/O & bloat impact**: TOAST I/O overhead is unaffected unless queries also fetch unrelated large columns from the same row.
- **Operational guidance**: Store the compact numeric key rather than persisting wide redundant encoded representations, keeping heap rows narrow.
- **Verification items**:
  - Confirm Hashid-indexed tables show negligible TOAST size for ID columns.
  - Verify queries looking up rows by Hashid avoid fetching unnecessary TOASTed columns.
  - Check row width stays compact on primary entity tables.

### JA
- **TOAST挙動**: 整数キーから生成されるHashid文字列は短くヒープページ内にインライン格納されるため、通常TOAST化されません。
- **圧縮戦略**: Hashid値自体への特別な圧縮チューニングは不要です。
- **I/O・肥大化影響**: 同一行の無関係な大容量列を併せて取得しない限り、TOAST I/O負荷は生じません。
- **運用指針**: 冗長なエンコード文字列を大量保存せずコンパクトな数値キーを保持し、行幅を小さく保ちます。
- **検証項目**:
  - Hashid関連テーブルのID列でTOAST領域が増えていないことを確認する。
  - Hashid検索クエリが不要なTOAST列を取得しないことを確認する。
  - 主要テーブルの行幅がコンパクトに維持されていることを確認する。

## pg_jieba (`2.0.1`, PG15–19)

### EN
- **TOAST behavior**: Large source text columns and generated tsvector columns for long Chinese documents frequently spill into TOAST storage.
- **Compression choice**: Text and tsvector values compress well; verify lz4 vs pglz trade-offs on high-read search workloads where supported.
- **I/O & bloat impact**: Computing ts_headline or re-tokenizing full TOASTed documents on the fly causes heavy detoast and CPU overhead.
- **Operational guidance**: Store tsvector separately or avoid SELECT * in search queries; only detoast source text when rendering snippets for the final top-N results.
- **Verification items**:
  - Measure TOAST size for both source text and tsvector columns.
  - Confirm search queries apply LIMIT before calling ts_headline on TOASTed text.
  - Verify bulk tsvector rebuilds account for temporary TOAST bloat and vacuum.

### JA
- **TOAST挙動**: 長文中国語文書の元テキスト列および生成tsvector列はTOAST格納になりやすいです。
- **圧縮戦略**: テキスト・tsvectorは圧縮効果が高いため、参照中心の検索系では対応環境でlz4とpglzを比較します。
- **I/O・肥大化影響**: ts_headline生成や都度再トークン化をTOAST化長文へ適用すると、大きなdetoastおよびCPU負荷が発生します。
- **運用指針**: 検索クエリでSELECT *を避け、最終上位N件のスニペット描画時にのみ元テキストをdetoastします。
- **検証項目**:
  - 元テキスト列・tsvector列それぞれのTOASTサイズを計測する。
  - ts_headline呼び出し前にLIMITで件数を絞っていることを確認する。
  - 一括tsvector更新時の一時TOAST肥大化とvacuum計画を確認する。

## pg_jsonschema (`0.3.4`, PG15–18)

### EN
- **TOAST behavior**: Validated json/jsonb documents exceeding inline page limits are stored in TOAST tables.
- **Compression choice**: Keep EXTENDED compression on large JSON columns; evaluate lz4 vs pglz where supported for read/write latency balance.
- **I/O & bloat impact**: CHECK constraints re-validate submitted JSON payloads on write, and updating a single nested key inside a large TOASTed jsonb column rewrites the entire TOASTed value.
- **Operational guidance**: Separate frequently mutated scalar fields from mostly immutable large JSON payloads to avoid repeated full-document TOAST rewrites.
- **Verification items**:
  - Monitor TOAST table growth on high-update JSON tables.
  - Check whether hot scalar fields are split out of large TOASTed JSON blobs.
  - Confirm pg_jsonschema validation latency stays acceptable on largest expected payloads.

### JA
- **TOAST挙動**: 検証対象のjson／jsonb文書がインライン上限を超えるとTOASTテーブルへ格納されます。
- **圧縮戦略**: 大容量JSON列ではEXTENDED圧縮を維持し、対応環境では読み書き遅延に応じてlz4／pglzを比較します。
- **I/O・肥大化影響**: CHECK制約は書込時にJSONを再検証し、TOAST化された大容量jsonbの1キー更新でも値全体が書き直されます。
- **運用指針**: 高頻度更新されるスカラー項目と変更の少ない大容量JSON本体を分離し、不要な全量TOAST書換を防ぎます。
- **検証項目**:
  - 高更新JSONテーブルのTOASTサイズ増加を監視する。
  - 高頻度更新項目が大容量JSONから分離されているか確認する。
  - 想定最大ペイロードでのpg_jsonschema検証時間を確認する。

## pg_parquet (`0.6.2`, PG18)

### EN
- **TOAST behavior**: Parquet files themselves use columnar compression externally; once loaded into PostgreSQL tables, wide text/json/bytea columns use standard PostgreSQL TOAST.
- **Compression choice**: Avoid double-compressing already-compressed binary payloads inside TOAST (consider EXTERNAL storage for pre-compressed blobs when beneficial).
- **I/O & bloat impact**: Bulk importing wide columns into PostgreSQL expands columnar Parquet data into row-based heap and TOAST pages, inflating write I/O and WAL.
- **Operational guidance**: Compare storage strategy per wide column before large imports and keep analytical Parquet files external when row-level PostgreSQL access is unnecessary.
- **Verification items**:
  - Verify imported wide-column tables fit expected heap + TOAST disk budgets.
  - Check whether pre-compressed binary columns benefit from EXTERNAL storage.
  - Confirm bulk Parquet loads monitor WAL and TOAST growth.

### JA
- **TOAST挙動**: Parquetファイル自体は外部で列指向圧縮されますが、PostgreSQL表へ読み込んだ後の大容量text／json／bytea列には標準TOASTが適用されます。
- **圧縮戦略**: 既に圧縮済みのバイナリ列へTOAST二重圧縮をかけるのを避け、有効な場合はEXTERNAL戦略を検討します。
- **I/O・肥大化影響**: 大容量列をPostgreSQLへ一括取込すると行指向ヒープ＋TOASTページへ展開され、書込I/OとWALが増大します。
- **運用指針**: 大量取込前に大容量列ごとの格納戦略を確認し、行単位アクセスが不要な分析データはParquetのまま保持する選択肢も検討します。
- **検証項目**:
  - 取込後のヒープ＋TOAST容量が想定ディスク枠に収まることを確認する。
  - 圧縮済みバイナリ列でEXTERNAL戦略が有効か確認する。
  - Parquet一括取込時のWAL・TOAST増加傾向を確認する。

## pg_similarity (`1.0`, PG15–19)

### EN
- **TOAST behavior**: Similarity comparisons over long text columns read TOASTed values whenever candidate rows are not filtered out early.
- **Compression choice**: Keep standard text compression; compression reduces disk footprint while pre-filtering minimizes detoast frequency.
- **I/O & bloat impact**: Scanning large tables with pg_similarity functions forces detoasting and full decompression of every compared string.
- **Operational guidance**: Restrict comparison inputs to concise title/name columns or pre-filter with selective predicates before scoring long bodies.
- **Verification items**:
  - Confirm similarity queries avoid scanning large TOASTed body columns directly.
  - Check EXPLAIN (ANALYZE, BUFFERS) for excessive heap/TOAST reads during scoring.
  - Measure latency impact on maximum expected text length.

### JA
- **TOAST挙動**: 長文テキスト列の類似度比較では、事前フィルタで絞れなかった候補行ごとにTOAST値が読み込まれます。
- **圧縮戦略**: 通常のテキスト圧縮を維持し、ディスク削減と事前フィルタによるdetoast回数削減を両立します。
- **I/O・肥大化影響**: pg_similarity関数での全表走査は、比較対象となる全文字列のdetoastと伸長を強制します。
- **運用指針**: 比較対象を短いタイトル・名称列に限定するか、長文比較前に選択的条件で候補を絞り込みます。
- **検証項目**:
  - 類似度クエリが大容量TOAST本文列を直接全表走査しないことを確認する。
  - EXPLAIN (ANALYZE, BUFFERS)で過大なヒープ／TOAST読込がないか確認する。
  - 想定最大文字列長でのレイテンシを確認する。

## pg_stat_kcache (`2.3.2`, PG15–19)

### EN
- **TOAST behavior**: pg_stat_kcache stores no user TOAST tables; it exposes OS CPU and disk I/O metrics that help detect detoasting/decompression bottlenecks.
- **Compression choice**: No TOAST compression configuration applies to pg_stat_kcache views.
- **I/O & bloat impact**: High CPU time paired with elevated physical reads in pg_stat_kcache frequently points to queries repeatedly detoasting and decompressing large columns.
- **Operational guidance**: Use pg_stat_kcache alongside pg_statio_user_tables (toast_blks_read/hit) to prioritize queries driving TOAST I/O.
- **Verification items**:
  - Verify observability queries join or pair kcache stats with TOAST block counters.
  - Confirm test queries over TOASTed columns register expected I/O and CPU deltas.
  - Ensure monitoring dashboards flag sudden detoast-driven CPU spikes.

### JA
- **TOAST挙動**: pg_stat_kcache自体はユーザーTOASTテーブルを持ちませんが、detoast／伸長ボトルネックを検知するOS CPU／ディスクI/O指標を提供します。
- **圧縮戦略**: pg_stat_kcacheビューに対するTOAST圧縮設定は不要です。
- **I/O・肥大化影響**: pg_stat_kcacheでCPU時間と物理読込が同時に高い場合、大容量列の反復detoast・伸長が疑われます。
- **運用指針**: pg_statio_user_tables（toast_blks_read／hit）と組み合わせてTOAST I/Oを押し上げるクエリを特定します。
- **検証項目**:
  - 観測手順でkcache統計とTOASTブロック統計を突き合わせられることを確認する。
  - TOAST列参照テストクエリで想定どおりI/O・CPU差分が出ることを確認する。
  - 急激なdetoast起因のCPUスパイクを検知できることを確認する。

## pg_statsinfo (`18.0`, PG18)

### EN
- **TOAST behavior**: Historical snapshots holding long SQL texts, EXPLAIN plans, or wide log entries in the statsinfo repository can populate TOAST tables.
- **Compression choice**: Default EXTENDED compression suits repetitive SQL/log text stored in repository tables well.
- **I/O & bloat impact**: Unbounded retention of verbose log/SQL snapshots inflates repository TOAST size and slows archival pruning.
- **Operational guidance**: Apply retention policies and monitor repository TOAST growth alongside normal table size trends.
- **Verification items**:
  - Check repository TOAST table sizes relative to snapshot retention settings.
  - Verify scheduled snapshot pruning reclaims obsolete TOAST space.
  - Confirm log truncation policies keep snapshot rows reasonably sized.

### JA
- **TOAST挙動**: statsinfoリポジトリに保存する長いSQLテキスト・実行計画・ログ履歴はTOASTテーブルを使用します。
- **圧縮戦略**: 反復的なSQL／ログテキストには既定のEXTENDED圧縮が適しています。
- **I/O・肥大化影響**: 詳細なログ／SQLスナップショットを無期限保持するとリポジトリTOASTが肥大化し、削除処理も重くなります。
- **運用指針**: 保持期間ポリシーを適用し、本体サイズと併せてリポジトリTOAST増加傾向を監視します。
- **検証項目**:
  - 保持設定に対してリポジトリTOASTサイズが妥当か確認する。
  - 定期削除で不要TOAST領域が回収されることを確認する。
  - ログ切詰設定によりスナップショット行が過大化しないことを確認する。

## pg_tokenizer (`0.1.1`, PG15–18)

### EN
- **TOAST behavior**: Long token arrays produced from large documents commonly spill into TOAST storage.
- **Compression choice**: Repeated integer token IDs can compress reasonably with EXTENDED storage; benchmark lz4 vs pglz where supported for search-heavy tables.
- **I/O & bloat impact**: Fetching or updating entire TOASTed token arrays per document triggers detoast reads and full-value rewrites.
- **Operational guidance**: Keep token array columns out of summary SELECT lists and batch re-tokenization updates to avoid sudden TOAST bloat.
- **Verification items**:
  - Measure TOAST size of token array columns on representative corpora.
  - Confirm list queries avoid projecting raw token arrays unnecessarily.
  - Check autovacuum cleans up dead TOAST chunks after re-tokenization runs.

### JA
- **TOAST挙動**: 長文文書から生成した長いトークン配列はTOAST格納になりやすいです。
- **圧縮戦略**: 整数トークンID列はEXTENDED圧縮で一定の削減効果が見込めるため、参照中心表では対応環境でlz4／pglzを比較します。
- **I/O・肥大化影響**: 文書単位でTOAST化トークン配列全体を取得・更新するとdetoast読込と全量書換が発生します。
- **運用指針**: 一覧クエリの射影からトークン配列を外し、再トークン化はバッチ分割して急激なTOAST肥大化を抑えます。
- **検証項目**:
  - 代表コーパスでトークン配列列のTOASTサイズを計測する。
  - 一覧クエリが不要に生トークン配列を取得しないことを確認する。
  - 再トークン化後にautovacuumが不要TOASTチャンクを回収することを確認する。

## pg_uuidv7 (`1.8.0`, PG15–19)

### EN
- **TOAST behavior**: UUIDv7 values are fixed-size 16-byte values and are always stored inline; they never trigger TOAST storage.
- **Compression choice**: No TOAST compression setting applies to UUIDv7 columns.
- **I/O & bloat impact**: UUIDv7 key scans incur zero detoast overhead; keep wide payload columns separated if hot key-only scans dominate.
- **Operational guidance**: Leverage covering indexes on UUIDv7 keys to satisfy lookup queries without touching TOASTed sibling columns.
- **Verification items**:
  - Confirm UUIDv7 key columns generate zero TOAST storage.
  - Verify key-only queries avoid unnecessary detoasting of wide payload columns.
  - Check heap row density stays optimal on UUIDv7-keyed tables.

### JA
- **TOAST挙動**: UUIDv7値は固定長16バイトで常にインライン格納され、TOAST化されることはありません。
- **圧縮戦略**: UUIDv7列に対するTOAST圧縮設定は不要です。
- **I/O・肥大化影響**: UUIDv7キー走査にはdetoast負荷が一切ありません。キー参照が中心の表では大容量ペイロード列を分離するとさらに効果的です。
- **運用指針**: UUIDv7キーのカバーリングインデックス等を活用し、大容量TOAST列へ触れずに検索を完結させます。
- **検証項目**:
  - UUIDv7キー列がTOAST領域を使用していないことを確認する。
  - キー参照中心のクエリが不要なTOAST列detoastを起こさないことを確認する。
  - UUIDv7主キー表のヒープ密度が適切に維持されていることを確認する。

## sqlite_fdw (`2.5.0`, PG18)

### EN
- **TOAST behavior**: Foreign SQLite tables have no local PostgreSQL TOAST table; large TEXT/BLOB values reside in SQLite overflow pages on disk.
- **Compression choice**: Local PostgreSQL TOAST compression applies only after copying SQLite rows into local PostgreSQL tables.
- **I/O & bloat impact**: Selecting wide BLOB/TEXT columns across sqlite_fdw reads SQLite overflow pages and copies bytes into PostgreSQL backend memory.
- **Operational guidance**: Omit unneeded wide columns in foreign queries, and keep SQLite file maintenance aligned with overflow page growth.
- **Verification items**:
  - Confirm sqlite_fdw queries project only necessary columns.
  - Check local copy tables apply appropriate TOAST/compression settings for wide values.
  - Verify large SQLite BLOB reads stay within memory and latency expectations.

### JA
- **TOAST挙動**: SQLite外部テーブルはPostgreSQL側のローカルTOAST表を持たず、大きなTEXT／BLOB値はSQLite側のオーバーフローページに格納されます。
- **圧縮戦略**: PostgreSQL側のTOAST圧縮はローカルPostgreSQL表へ複製した後にのみ適用されます。
- **I/O・肥大化影響**: sqlite_fdw経由で大容量BLOB／TEXT列を取得すると、SQLiteオーバーフローページの読込とバックエンドメモリ転送が発生します。
- **運用指針**: 外部クエリで不要な大容量列を除外し、オーバーフローページ増加に合わせてSQLiteファイル保守を行います。
- **検証項目**:
  - sqlite_fdwクエリが必要列のみ射影していることを確認する。
  - ローカル複製表に適切なTOAST／圧縮設定が適用されていることを確認する。
  - 大容量SQLite BLOB読込がメモリ・遅延の想定内に収まることを確認する。

## vectorscale (`0.9.1`, PG15–18)

### EN
- **TOAST behavior**: High-dimensional vector embeddings frequently exceed inline page limits and are stored in TOAST tables.
- **Compression choice**: Dense floating-point vectors are often poorly compressible; test EXTERNAL vs EXTENDED storage carefully to avoid spending CPU compressing incompressible bytes.
- **I/O & bloat impact**: Detoasting and decompressing high-dimensional vectors on every non-indexed scan or re-rank step adds substantial CPU and I/O overhead.
- **Operational guidance**: Benchmark storage/compression strategies on representative embeddings, use DiskANN index scans with LIMIT, and keep metadata columns non-TOASTed.
- **Verification items**:
  - Compare compression ratio and read latency of EXTENDED vs EXTERNAL on sample vectors.
  - Confirm top-K queries use DiskANN scans before fetching full vector/text payloads.
  - Monitor TOAST table growth during bulk embedding updates.

### JA
- **TOAST挙動**: 高次元ベクトル埋め込みはインラインページ上限を超えやすく、TOASTテーブルに格納されます。
- **圧縮戦略**: 密な浮動小数点ベクトルは圧縮率が伸びないことが多いため、非圧縮性データの圧縮CPU負荷を避ける目的でEXTERNALとEXTENDEDを比較検証します。
- **I/O・肥大化影響**: インデックス外走査や再ランキングごとに高次元ベクトルをdetoast／伸長すると、大きなCPU・I/O負荷が発生します。
- **運用指針**: 代表埋め込みで格納／圧縮戦略を実測し、LIMIT付きDiskANNスキャンを活用してメタデータ列は非TOASTのまま維持します。
- **検証項目**:
  - サンプルベクトルでEXTENDEDとEXTERNALの圧縮率・読込遅延を比較する。
  - 上位K件検索がDiskANNスキャンで絞り込んだ後に大容量列を取得することを確認する。
  - 埋め込み一括更新時のTOASTサイズ増加を監視する。

## zhparser (`2.3`, PG15–19)

### EN
- **TOAST behavior**: Long Chinese source documents and corresponding zhparser-generated tsvector columns commonly move into TOAST storage.
- **Compression choice**: Text and tsvector payloads compress effectively; evaluate lz4 vs pglz where supported for search-oriented workloads.
- **I/O & bloat impact**: Running ts_headline or unindexed scans against TOASTed Chinese documents forces repeated detoasting and decompression.
- **Operational guidance**: Keep search list projections lightweight, apply LIMIT before snippet generation, and monitor TOAST churn after dictionary-driven re-tokenization.
- **Verification items**:
  - Measure TOAST size ratios on representative Chinese text and tsvector columns.
  - Confirm snippet generation runs only on limited top-N result rows.
  - Verify autovacuum reclaims dead TOAST chunks following corpus refreshes.

### JA
- **TOAST挙動**: 長文中国語文書およびzhparserで生成したtsvector列はTOAST格納になりやすいです。
- **圧縮戦略**: テキスト・tsvectorは圧縮効率が良いため、検索中心の負荷では対応環境でlz4とpglzを比較します。
- **I/O・肥大化影響**: TOAST化中国語文書へts_headlineや非インデックス走査を実行すると、反復detoastと伸長負荷が発生します。
- **運用指針**: 検索一覧の射影を軽量に保ち、LIMIT適用後にスニペット生成を行い、辞書更新後のTOAST変化を監視します。
- **検証項目**:
  - 代表中国語テキスト列・tsvector列のTOASTサイズ比率を計測する。
  - スニペット生成がLIMIT後の上位N件のみに限定されていることを確認する。
  - コーパス更新後にautovacuumが不要TOASTチャンクを回収することを確認する。
