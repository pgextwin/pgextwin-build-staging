# Approved 16 Query Timeout, Cancellation & Runaway Query Control Cards (EN/JA, 32 Units)
# 正式収録16拡張 statement_timeout・キャンセル・暴走クエリ制御確認カード（EN/JA 32単位）

- **Status**: `PRE_PUBLICATION_DRAFT` (staging draft only)
- **Author**: GeminiアプリTask担当 (`Gemini App Task`)
- **Branch**: `rehearsal/approved-16-query-timeout-cancel-cards-en-ja-v1`
- **Pivot Note**: Requested theme `監査・コンプライアンス対応確認カード` overlaps existing PR `#2016` (`36f0c6ee2ea3a12af530b72fba4528f098a7571e`, `rehearsal/approved-16-audit-log-evidence-cards-en-ja-v1`), so this draft switches to the uncovered theme `statement_timeout・キャンセル・暴走クエリ制御` (0 hits across `#1945`–`#2067`).
- **Counts**: `ready EN 16 / JA 16` (total 32 units), `placeholder 0`
- **Scope Note**: No unverified versions, dates, URLs, contacts, or fixed numeric thresholds are included.

## hll (`2.21`, PG18)

### EN
- **Timeout targets**: Apply statement_timeout to ad-hoc hll_union_agg queries, lock_timeout to rollup DDL, and idle_in_transaction_session_timeout on analytics sessions.
- **Cancellation behavior**: hll aggregation executes inside PostgreSQL and checks interrupts normally, so cancellations abort promptly without corrupting stored sketches.
- **Runaway query risks**: Unbounded full-history sketch unions across wide partitions can consume CPU and temp space if left without a query timeout.
- **Operational policy**: Set shorter timeouts for interactive dashboards than scheduled rollup jobs, and avoid automatic blind retries on timed-out heavy unions.
- **Verification items**:
  - Verify an oversized hll_union_agg test query terminates cleanly on statement_timeout.
  - Confirm canceled sketch updates roll back without partial state.
  - Check application handlers surface timeout errors cleanly to callers.

### JA
- **タイムアウト設定対象**: アドホックなhll_union_aggへstatement_timeout、ロールアップDDLへlock_timeout、分析セッションへidle_in_transaction_session_timeoutを適用します。
- **キャンセル挙動**: hll集計はPostgreSQL内部で通常の割込確認を行うため、キャンセル時は保存済みスケッチを壊さず速やかに中断されます。
- **暴走クエリリスク**: タイムアウトなしで広いパーティションの全期間スケッチ結合を実行すると、CPUや一時領域を長時間占有する恐れがあります。
- **運用方針**: 対話ダッシュボード用には定期ロールアップより短いタイムアウトを設定し、時間切れになった重い結合の盲目的な自動リトライを避けます。
- **検証項目**:
  - 過大なhll_union_aggテストクエリがstatement_timeoutで正常停止することを確認する。
  - キャンセルしたスケッチ更新が部分状態を残さずロールバックすることを確認する。
  - 呼び出し元がタイムアウトエラーを適切に処理できることを確認する。

## icu_ext (`1.11.0`, PG18)

### EN
- **Timeout targets**: Use statement_timeout for collation-heavy sort/search queries and lock_timeout for ICU index DDL changes.
- **Cancellation behavior**: ICU string operations run in-process inside PostgreSQL backends and honor standard query cancellation signals.
- **Runaway query risks**: Unindexed ORDER BY or pattern queries over large multilingual text columns can exceed latency budgets under peak concurrency.
- **Operational policy**: Bound user-facing text search timeouts and route batch collation transformations through dedicated sessions with explicit limits.
- **Verification items**:
  - Verify long-running ICU sort queries cancel cleanly on statement_timeout.
  - Confirm lock_timeout prevents ICU index DDL from blocking live reads indefinitely.
  - Check failed batch sessions release all locks promptly.

### JA
- **タイムアウト設定対象**: 照合負荷の高いソート／検索クエリにstatement_timeout、ICUインデックスDDLにlock_timeoutを設定します。
- **キャンセル挙動**: ICU文字列処理はPostgreSQLバックエンド内部で動作し、通常のクエリキャンセル信号に応答します。
- **暴走クエリリスク**: 大規模多言語テキスト列へのインデックスなしORDER BYやパターン検索は、高並列時に応答枠を超過しえます。
- **運用方針**: 利用者向け検索には短いタイムアウトを設定し、バッチ照合変換は明示上限付きの専用セッションで実行します。
- **検証項目**:
  - 長時間ICUソートクエリがstatement_timeoutで安全に停止することを確認する。
  - lock_timeoutでICUインデックスDDLが本番参照を無期限ブロックしないことを確認する。
  - 失敗セッションがロックを速やかに解放することを確認する。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15–19)

### EN
- **Timeout targets**: Pair PostgreSQL statement_timeout and idle_in_transaction_session_timeout with ODBC driver-level connect and query timeouts.
- **Cancellation behavior**: During blocking remote ODBC calls, PostgreSQL cancellation may wait until the driver call returns or times out externally.
- **Runaway query risks**: Unresponsive remote databases or network drops can leave sessions stalled holding local resources and connections if driver timeouts are unset.
- **Operational policy**: Always configure finite remote connection/query timeouts in the ODBC DSN or server layer, and document escalation when pg_cancel_backend does not clear a stalled session promptly.
- **Verification items**:
  - Test unreachable remote host behavior against configured ODBC connect timeout.
  - Verify slow remote queries terminate without leaving orphaned local locks.
  - Confirm escalation procedure distinguishes pg_cancel_backend vs pg_terminate_backend.

### JA
- **タイムアウト設定対象**: PostgreSQLのstatement_timeout／idle_in_transaction_session_timeoutに加え、ODBCドライバ側の接続／クエリタイムアウトを併用します。
- **キャンセル挙動**: リモートODBC呼び出しでブロックしている間、PostgreSQL側のキャンセルはドライバ応答または外部タイムアウトまで待機する場合があります。
- **暴走クエリリスク**: 外部DB無応答やネットワーク断の際にドライバタイムアウトが未設定だと、セッションが滞留しローカル接続や資源を保持し続けます。
- **運用方針**: ODBC DSN／サーバー層に有限の接続・クエリタイムアウトを必ず設定し、pg_cancel_backendで解除できない場合のエスカレーション手順を定めます。
- **検証項目**:
  - 接続先到達不可時に設定したODBC接続タイムアウトで終了することを確認する。
  - 低速リモートクエリ終了後にローカルロックが残存しないことを確認する。
  - pg_cancel_backendとpg_terminate_backendの使い分け手順を確認する。

## pg_graphql (`1.6.3`, PG15–18)

### EN
- **Timeout targets**: Enforce strict statement_timeout on API-facing database roles serving pg_graphql, plus gateway-level HTTP request timeouts aligned below client timeouts.
- **Cancellation behavior**: pg_graphql translates requests into SQL executed in the caller's session, honoring PostgreSQL statement cancellation normally.
- **Runaway query risks**: Deeply nested GraphQL queries or unpaginated list requests can tie up database workers unless capped by both pagination limits and timeouts.
- **Operational policy**: Align database statement_timeout shorter than the API gateway timeout so timed-out queries abort at PostgreSQL rather than continuing as orphaned work.
- **Verification items**:
  - Verify slow GraphQL queries abort at the database before gateway timeout.
  - Confirm client disconnects do not leave long-running orphaned SQL statements.
  - Check timeout error payloads avoid leaking internal SQL or schema details.

### JA
- **タイムアウト設定対象**: pg_graphqlを扱うAPI用DBロールに厳格なstatement_timeoutを設定し、ゲートウェイHTTPタイムアウトをクライアント上限より短く整合させます。
- **キャンセル挙動**: pg_graphqlは呼び出し元セッションでSQLを実行するため、通常のPostgreSQLキャンセル信号に応答します。
- **暴走クエリリスク**: 深いネストやページングなしの大量リスト要求は、件数上限とタイムアウトの両方がないとDBワーカーを占有します。
- **運用方針**: APIゲートウェイよりDBのstatement_timeoutを短く設定し、時間切れクエリが裏で継続実行されないようにします。
- **検証項目**:
  - 遅いGraphQLクエリがゲートウェイより先にDB側で中断されることを確認する。
  - クライアント切断後に長時間SQLが孤立実行され続けないことを確認する。
  - タイムアウト応答が内部SQLやスキーマ詳細を漏洩しないことを確認する。

## pg_hashids (`1.2.1`, PG18)

### EN
- **Timeout targets**: Standard role-level statement_timeout and lock_timeout apply; Hashid encoding/decoding itself adds minimal latency.
- **Cancellation behavior**: Scalar encode/decode calls respect standard PostgreSQL interrupt checks.
- **Runaway query risks**: Full-table scans applying id_encode/id_decode to unindexed columns in WHERE clauses can still stall queries unexpectedly.
- **Operational policy**: Combine role timeouts with query conventions that decode input parameters before filtering on indexed numeric keys.
- **Verification items**:
  - Confirm standard statement_timeout protects bulk Hashid backfill queries.
  - Verify lookup queries decode parameters rather than scanning full tables.
  - Check timeout errors roll back partial backfill batches cleanly.

### JA
- **タイムアウト設定対象**: 標準のロール単位statement_timeoutおよびlock_timeoutを適用します。Hashid変換自体の遅延はごく小さいため通常構成で足ります。
- **キャンセル挙動**: スカラーencode／decode呼び出しは通常のPostgreSQL割込確認に応答します。
- **暴走クエリリスク**: WHERE句で非インデックス列をid_encode／id_decodeで包む全表走査は、想定外の長時間実行を招きます。
- **運用方針**: ロールのタイムアウト設定と、入力側デコード後に数値キー検索するクエリ規約を併用します。
- **検証項目**:
  - 一括Hashidバックフィルがstatement_timeoutで保護されていることを確認する。
  - 検索クエリが全表走査ではなく入力デコードで動作することを確認する。
  - タイムアウト時に部分バックフィルがロールバックすることを確認する。

## pg_jieba (`2.0.1`, PG15–19)

### EN
- **Timeout targets**: Set statement_timeout for interactive full-text search roles and separate timeout profiles for batch tokenization or GIN index rebuild jobs.
- **Cancellation behavior**: Tokenization and GIN search run inside PostgreSQL and respond to standard cancellation checks between processing steps.
- **Runaway query risks**: Broad queries matching ultra-common terms with ranking or ts_headline can consume excessive CPU and run past interactive SLOs.
- **Operational policy**: Cap interactive search timeouts tightly, enforce LIMIT before ranking/snippets, and schedule batch reindexing with explicit lock_timeout guards.
- **Verification items**:
  - Verify broad Chinese search queries terminate cleanly on statement_timeout.
  - Confirm batch tokenization scripts handle timeout/cancel retries idempotently.
  - Check lock_timeout guards dictionary-related DDL or reindexing.

### JA
- **タイムアウト設定対象**: 対話全文検索ロールには短いstatement_timeoutを、一括トークン化やGIN再構築ジョブには別プロファイルのタイムアウトを設定します。
- **キャンセル挙動**: トークン化とGIN検索はPostgreSQL内部で動作し、通常のキャンセル確認に応答します。
- **暴走クエリリスク**: 頻出語に大量一致するランキングやts_headline算出はCPUを大きく消費し、対話SLOを超過しえます。
- **運用方針**: 対話検索タイムアウトを厳格に設定し、ランキング／スニペット前にLIMITを必須化し、一括再構築DDLにはlock_timeoutを付けます。
- **検証項目**:
  - 広範な中国語検索クエリがstatement_timeoutで正常停止することを確認する。
  - 一括トークン化ジョブがタイムアウト後の再試行を冪等に処理できることを確認する。
  - 辞書更新に伴うDDL／再構築にlock_timeoutが機能することを確認する。

## pg_jsonschema (`0.3.4`, PG15–18)

### EN
- **Timeout targets**: Apply statement_timeout to bulk JSON validation loads and lock_timeout when adding or updating JSON schema CHECK constraints.
- **Cancellation behavior**: Validation executes per row inside PostgreSQL and honors cancellation cleanly, rolling back aborted transactions.
- **Runaway query risks**: Validating large complex JSON batches against deeply nested schemas in a single transaction can hold locks and time out mid-load.
- **Operational policy**: Chunk bulk JSON imports into bounded transactions and guard DDL constraint additions with lock_timeout to protect live writers.
- **Verification items**:
  - Verify oversized JSON batch loads roll back cleanly upon statement_timeout.
  - Confirm CHECK constraint DDL uses lock_timeout during maintenance windows.
  - Check idle_in_transaction_session_timeout closes abandoned import sessions.

### JA
- **タイムアウト設定対象**: JSON一括検証投入へstatement_timeout、JSONスキーマCHECK制約の追加／変更DDLへlock_timeoutを適用します。
- **キャンセル挙動**: 検証はPostgreSQL内で行単位に実行され、キャンセル時はトランザクションがクリーンにロールバックします。
- **暴走クエリリスク**: 複雑なスキーマで大規模JSONを一括トランザクション投入すると、ロック保持時間が延び途中でタイムアウトしやすくなります。
- **運用方針**: 一括投入を小バッチへ分割し、制約DDLにはlock_timeoutを付与して既存書込処理を保護します。
- **検証項目**:
  - 過大なJSON一括投入がstatement_timeout時にロールバックすることを確認する。
  - CHECK制約DDLにlock_timeoutが効くことを確認する。
  - 放置されたインポートセッションをidle_in_transaction_session_timeoutが切断することを確認する。

## pg_parquet (`0.6.2`, PG18)

### EN
- **Timeout targets**: Use dedicated batch timeout profiles (statement_timeout and idle_in_transaction_session_timeout) for Parquet export/import sessions, plus remote HTTP/storage timeouts where applicable.
- **Cancellation behavior**: Canceling a long local Parquet transfer rolls back database transaction state; inspect staging paths afterward to clear any partial output files.
- **Runaway query risks**: Unbounded full-table exports or slow object-storage endpoints can stall sessions indefinitely without explicit timeouts.
- **Operational policy**: Split large transfers by partition or date window, enforce finite storage client timeouts, and include post-cancel staging file cleanup in job scripts.
- **Verification items**:
  - Verify stalled remote Parquet transfers terminate via configured timeouts.
  - Confirm partial export files are removed or quarantined after cancellation.
  - Check database locks are released immediately when an import times out.

### JA
- **タイムアウト設定対象**: Parquet入出力セッションには専用のバッチタイムアウト（statement_timeout／idle_in_transaction_session_timeout）と、必要に応じ外部ストレージ通信タイムアウトを設定します。
- **キャンセル挙動**: 長時間Parquet転送をキャンセルするとDBトランザクションはロールバックされますが、一時出力ファイルが残っていないか後確認します。
- **暴走クエリリスク**: 明示タイムアウトなしで全表出力や低速オブジェクトストレージ通信を行うと、セッションが長時間滞留します。
- **運用方針**: パーティション／期間単位で転送を分割し、有限のストレージ通信タイムアウトとキャンセル後の一時ファイル清掃をジョブへ組み込みます。
- **検証項目**:
  - 停滞したリモートParquet転送が設定タイムアウトで終了することを確認する。
  - キャンセル後の部分出力ファイルが削除／隔離されることを確認する。
  - インポート時間切れ時にDBロックが即座に解放されることを確認する。

## pg_similarity (`1.0`, PG15–19)

### EN
- **Timeout targets**: Enforce strict statement_timeout on interactive similarity lookups and bounded batch timeouts on deduplication jobs.
- **Cancellation behavior**: Similarity scoring runs inside PostgreSQL backends and responds to standard query cancellation.
- **Runaway query risks**: Unfiltered pairwise comparisons or accidental cross-joins scale quadratically and can saturate CPU until canceled.
- **Operational policy**: Require selective candidate pre-filters in application queries and cap ad-hoc similarity roles with conservative statement_timeout.
- **Verification items**:
  - Verify an unfiltered wide similarity test query cancels cleanly on statement_timeout.
  - Confirm canceled batch matching jobs leave target tables intact.
  - Check idle sessions opened by matching scripts time out properly.

### JA
- **タイムアウト設定対象**: 対話類似検索には厳格なstatement_timeoutを、重複検出バッチには制限付きタイムアウトを設定します。
- **キャンセル挙動**: 類似度計算はPostgreSQLバックエンド内で動作し、通常のクエリキャンセルに応答します。
- **暴走クエリリスク**: 事前フィルタなしのペアワイズ比較や誤った直積結合は二乗規模で膨張し、キャンセルまでCPUを占有します。
- **運用方針**: アプリクエリで選択的事前フィルタを必須化し、アドホック利用ロールに控えめなstatement_timeoutを設定します。
- **検証項目**:
  - フィルタなしの広範類似度テストクエリがstatement_timeoutで停止することを確認する。
  - 中断されたバッチ突合が対象テーブルを壊さないことを確認する。
  - 突合スクリプトの放置アイドルセッションが適切に切断されることを確認する。

## pg_stat_kcache (`2.3.2`, PG15–19)

### EN
- **Timeout targets**: Apply short statement_timeout to monitoring scraper queries reading pg_stat_kcache views so observability never piles up connections.
- **Cancellation behavior**: View reads are lightweight in-memory lookups and cancel cleanly.
- **Runaway query risks**: If scraper connections hang during heavy database load, unbounded monitoring retries can worsen connection pressure.
- **Operational policy**: Pair short scraper timeouts with backoff retry intervals and monitor pg_stat_kcache trends for rising timeout-aborted workloads.
- **Verification items**:
  - Confirm monitoring scraper sessions enforce short statement_timeout.
  - Verify backoff prevents retry storms when the database is saturated.
  - Check kcache stats remain readable after canceled workload queries.

### JA
- **タイムアウト設定対象**: pg_stat_kcacheビューを参照する監視スクレイパーへ短いstatement_timeoutを設定し、観測接続の滞留を防ぎます。
- **キャンセル挙動**: ビュー参照は軽量なメモリ読取であり安全にキャンセルできます。
- **暴走クエリリスク**: 高負荷時に監視接続が滞留したまま無制限リトライを行うと、接続逼迫を悪化させます。
- **運用方針**: 短いタイムアウトとバックオフ付き再試行を併用し、タイムアウト多発ワークロードの傾向把握にkcacheを活用します。
- **検証項目**:
  - 監視スクレイパーセッションに短いstatement_timeoutが適用されていることを確認する。
  - 高負荷時にバックオフがリトライ嵐を防ぐことを確認する。
  - クエリキャンセル後もkcache統計が正常取得できることを確認する。

## pg_statsinfo (`18.0`, PG18)

### EN
- **Timeout targets**: Set statement_timeout on ad-hoc repository trend queries and finite connect timeouts on remote repository links.
- **Cancellation behavior**: Repository reporting queries cancel normally; snapshot writer retries should avoid stacking overlapping runs.
- **Runaway query risks**: Overly broad historical snapshot queries or slow remote repositories can stall collection cycles and inflate open connections.
- **Operational policy**: Bound report time ranges, enforce connect/query timeouts for repository jobs, and alert on consecutive missed snapshot intervals.
- **Verification items**:
  - Verify oversized historical trend reports abort cleanly on statement_timeout.
  - Confirm repository network stalls do not stack concurrent collector runs.
  - Check missed snapshot alerts fire when collection times out repeatedly.

### JA
- **タイムアウト設定対象**: アドホックなリポジトリ推移レポートにはstatement_timeoutを、リモートリポジトリ接続には有限の接続タイムアウトを設定します。
- **キャンセル挙動**: レポートクエリは通常どおりキャンセルできます。スナップショット書込の再試行が多重起動しないよう制御します。
- **暴走クエリリスク**: 期間指定の広い履歴クエリや低速リモートリポジトリは、収集周期の停滞と接続数増加を招きます。
- **運用方針**: レポート期間を制限し、リポジトリ接続にタイムアウトを設定し、収集欠損の連続発生をアラート検知します。
- **検証項目**:
  - 過大な履歴レポートがstatement_timeoutで正常停止することを確認する。
  - リポジトリ遅延時にコレクタが多重滞留しないことを確認する。
  - 収集タイムアウト連続時に欠損アラートが発報することを確認する。

## pg_tokenizer (`0.1.1`, PG15–18)

### EN
- **Timeout targets**: Separate short statement_timeout for interactive lookups from bounded batch timeouts for corpus tokenization jobs.
- **Cancellation behavior**: In-database tokenization checks interrupts and rolls back aborted transactions cleanly.
- **Runaway query risks**: Tokenizing very large unchunked document batches inside a single transaction risks timeouts and long lock retention.
- **Operational policy**: Process corpora in small repeatable chunks and set idle_in_transaction_session_timeout on ETL worker connections.
- **Verification items**:
  - Verify oversized tokenization test batches terminate on statement_timeout cleanly.
  - Confirm canceled runs roll back without partial token updates.
  - Check chunked ETL resumes cleanly after a transient timeout.

### JA
- **タイムアウト設定対象**: 対話検索向けの短いstatement_timeoutと、コーパス一括トークン化バッチ向けの制限付きタイムアウトを分離します。
- **キャンセル挙動**: DB内トークン化は割込確認を行い、中断時はトランザクションをクリーンにロールバックします。
- **暴走クエリリスク**: 未分割の巨大文書群を単一トランザクションで処理すると、タイムアウトや長期ロック保持を招きます。
- **運用方針**: コーパスを小さく再実行可能なチャンクへ分割し、ETLワーカー接続にidle_in_transaction_session_timeoutを設定します。
- **検証項目**:
  - 過大なトークン化テストバッチがstatement_timeoutで正常停止することを確認する。
  - 中断時に部分トークン更新が残らないことを確認する。
  - 一時タイムアウト後にチャンクETLが安全に再開できることを確認する。

## pg_uuidv7 (`1.8.0`, PG15–19)

### EN
- **Timeout targets**: Standard role-level statement_timeout, lock_timeout, and idle_in_transaction_session_timeout apply.
- **Cancellation behavior**: UUIDv7 generation is constant-time in-memory work and cancels immediately with any surrounding query.
- **Runaway query risks**: Long-running queries only occur from broad scans or locks on large UUIDv7-keyed tables, not from key generation itself.
- **Operational policy**: Apply normal OLTP timeout policies and guard maintenance DDL on UUIDv7-keyed tables with lock_timeout.
- **Verification items**:
  - Confirm standard statement_timeout governs queries on UUIDv7-keyed tables.
  - Verify lock_timeout protects live inserts during UUIDv7 table DDL.
  - Check idle transaction timeouts prevent abandoned sessions from holding locks.

### JA
- **タイムアウト設定対象**: 標準のロール単位statement_timeout・lock_timeout・idle_in_transaction_session_timeoutを適用します。
- **キャンセル挙動**: UUIDv7生成は定数時間のメモリ処理であり、外側のクエリとともに即座にキャンセルされます。
- **暴走クエリリスク**: 長時間実行はキー生成自体ではなく、大規模UUIDv7キー表の広範な走査やロック待ちによって発生します。
- **運用方針**: 通常のOLTPタイムアウト方針を適用し、保守DDLにはlock_timeoutを設定します。
- **検証項目**:
  - UUIDv7キー表のクエリに標準statement_timeoutが効くことを確認する。
  - DDL実行時のlock_timeoutが本番INSERTを保護することを確認する。
  - 放置アイドルセッションがタイムアウトで切断されることを確認する。

## sqlite_fdw (`2.5.0`, PG18)

### EN
- **Timeout targets**: Pair PostgreSQL statement_timeout and lock_timeout with SQLite busy-timeout expectations to handle file lock contention cleanly.
- **Cancellation behavior**: During SQLite file lock waits, cancellation speed depends on SQLite busy-wait completion and OS I/O responsiveness.
- **Runaway query risks**: Concurrent writes from multiple PostgreSQL sessions or external processes can stall on SQLite file locks and hold backend connections.
- **Operational policy**: Keep write concurrency minimal, apply finite query timeouts, and ensure external SQLite readers/writers do not leave long open transactions.
- **Verification items**:
  - Test behavior when an external process holds a SQLite write lock.
  - Verify stalled sqlite_fdw sessions terminate cleanly under timeout policy.
  - Confirm no residual PostgreSQL locks remain after canceling a blocked scan.

### JA
- **タイムアウト設定対象**: PostgreSQLのstatement_timeout／lock_timeoutとSQLite側のbusy timeout挙動を組み合わせ、ファイルロック競合へ備えます。
- **キャンセル挙動**: SQLiteファイルロック待ち中のキャンセル速度は、busy待機完了やOS I/O応答性に依存します。
- **暴走クエリリスク**: 複数PostgreSQLセッションや外部プロセスからの同時書込はSQLiteロック待ちを起こし、バックエンド接続を滞留させます。
- **運用方針**: 書込並列度を最小限に抑え、有限のクエリタイムアウトを設定し、外部SQLite処理が長時間トランザクションを保持しないようにします。
- **検証項目**:
  - 外部プロセスがSQLite書込ロック保持中の挙動をテストする。
  - 滞留したsqlite_fdwセッションがタイムアウト方針に従い終了することを確認する。
  - キャンセル後にPostgreSQL側ロックが残存しないことを確認する。

## vectorscale (`0.9.1`, PG15–18)

### EN
- **Timeout targets**: Set strict statement_timeout on interactive vector similarity API roles, and separate timeout settings for DiskANN index builds and bulk embedding loads.
- **Cancellation behavior**: Index scans and similarity queries check interrupts inside PostgreSQL; canceling a heavy DiskANN index build rolls back cleanly without leaving an invalid live index behind.
- **Runaway query risks**: Unbounded hybrid queries or unindexed exact vector scans over large corpora can saturate CPU and memory until canceled.
- **Operational policy**: Require LIMIT clauses on vector queries, align API timeouts with database statement_timeout, and run DiskANN rebuilds in dedicated maintenance sessions.
- **Verification items**:
  - Verify an unindexed wide vector scan cancels cleanly on statement_timeout.
  - Confirm canceling a DiskANN index build leaves existing queries operational.
  - Check lock_timeout guards index swap or maintenance DDL.

### JA
- **タイムアウト設定対象**: 対話ベクトル類似検索APIロールへ厳格なstatement_timeoutを、DiskANN構築や一括埋め込み投入へ別タイムアウトを設定します。
- **キャンセル挙動**: インデックススキャンと類似検索はPostgreSQL内で割込確認を行い、構築キャンセル時も既存の本番検索を壊さずロールバックします。
- **暴走クエリリスク**: 大規模コーパスに対する無制限ハイブリッドクエリや非インデックス厳密走査は、キャンセルまでCPU・メモリを占有します。
- **運用方針**: ベクトル検索クエリにLIMITを必須化し、APIタイムアウトとDB statement_timeoutを整合させ、再構築は専用保守セッションで実行します。
- **検証項目**:
  - 非インデックスの広範ベクトル走査がstatement_timeoutで停止することを確認する。
  - DiskANN構築キャンセル時に既存検索が継続できることを確認する。
  - 保守DDLにlock_timeoutが機能することを確認する。

## zhparser (`2.3`, PG15–19)

### EN
- **Timeout targets**: Apply short statement_timeout to interactive Chinese full-text search roles and dedicated batch timeouts to dictionary-driven re-tokenization jobs.
- **Cancellation behavior**: Segmentation and GIN queries execute inside PostgreSQL and respond to standard cancellation checks.
- **Runaway query risks**: Broad searches matching high-frequency segmented terms with ranking/snippets can stall workers unless bounded by LIMIT and timeouts.
- **Operational policy**: Enforce LIMIT before snippet generation, bound interactive search timeouts tightly, and guard reindexing DDL with lock_timeout.
- **Verification items**:
  - Verify broad zhparser searches terminate cleanly on statement_timeout.
  - Confirm canceled re-tokenization batches roll back cleanly.
  - Check lock_timeout prevents dictionary-related DDL from blocking live reads indefinitely.

### JA
- **タイムアウト設定対象**: 対話中国語全文検索ロールへ短いstatement_timeoutを、辞書更新に伴う再トークン化ジョブへ専用バッチタイムアウトを設定します。
- **キャンセル挙動**: 分割処理とGINクエリはPostgreSQL内部で実行され、通常のキャンセル確認に応答します。
- **暴走クエリリスク**: 頻出分割語に大量一致するランキング／スニペット検索は、LIMITとタイムアウトがないとワーカーを占有します。
- **運用方針**: スニペット生成前にLIMITを必須化し、対話タイムアウトを厳格に設定し、再構築DDLへlock_timeoutを付けます。
- **検証項目**:
  - 広範なzhparser検索がstatement_timeoutで正常停止することを確認する。
  - 中断された再トークン化バッチがクリーンにロールバックすることを確認する。
  - 辞書更新関連DDLがlock_timeoutで本番参照を無期限ブロックしないことを確認する。
