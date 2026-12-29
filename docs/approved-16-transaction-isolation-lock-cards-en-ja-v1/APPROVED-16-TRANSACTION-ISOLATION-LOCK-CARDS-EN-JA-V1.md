# 正式収録16拡張 トランザクション分離・ロック競合確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-transaction-isolation-lock-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2048`（テーマ重複 0件 / 直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator for distinct counts stored in HLL sketch columns.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: verifying whether concurrent writers merging into shared HLL summary rows run under READ COMMITTED vs. REPEATABLE READ/SERIALIZABLE without losing sketch updates.
  - Row and table lock contention: minimizing hot-row contention when many sessions update the same rollup HLL bucket simultaneously (e.g., staging deltas or consistent lock ordering).
  - Deadlocks, serialization retries, and long transactions: ensuring retry loops re-read and re-merge sketches idempotently, and preventing long reads from blocking vacuum cleanup of updated HLL summary rows.
- **Impact summary**: Lost updates or hot-row locking on summary HLL rows skew distinct-count dashboards and stall ingest pipelines; long-running analytical reads inflate dead-tuple bloat.
- **Pre-change verification**: Simulate concurrent merges against the same bucket key under the target isolation level in staging, confirm retry behavior on serialization failure, and verify bloat/vacuum recovery.
- **Troubleshooting**: When HLL write waits spike or retries repeat, inspect lock-wait chains on hot summary rows, confirm deterministic row update ordering, and check for long-running snapshots holding back dead-tuple cleanup.

### JA (`hll-ja`)
- **役割**: HLLスケッチ列へユニーク件数の近似状態を保存・統合する確率的カーディナリティ推定拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: 共有HLLサマリー行へ複数セッションが同時マージする際、READ COMMITTED／REPEATABLE READ／SERIALIZABLEの選択で更新消失が起きないこと。
  - 行ロック・テーブルロックの競合: 同一集計バケットへの集中更新によるホットロウ競合を抑えるため、差分集約や一貫したロック取得順序を設けること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 再試行時に最新スケッチを再読込して冪等に再マージし、長時間参照が更新済みHLL行の不要タプル回収を妨げないこと。
- **影響まとめ**: サマリー行の更新消失やホットロウ競合はユニーク数表示の歪みや取込遅延を生み、長時間分析クエリはデッドタプル肥大化を招きます。
- **移行や設定変更前の検証手順**: 検証環境で同一バケットキーへの同時マージを対象分離レベルで実行し、直列化失敗時の再試行結果とVACUUM回収挙動を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: HLL更新待ちや再試行が増えた場合は、ホットサマリー行のロック待ち連鎖、更新順の決定性、古いスナップショットを保持する長時間トランザクションを切り分けます。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: verifying that locale/collation changes do not occur mid-transaction in ways that alter unique-constraint or comparison outcomes.
  - Row and table lock contention: checking DDL/index lock scope when rebuilding collation-dependent indexes or constraints.
  - Deadlocks, serialization retries, and long transactions: ensuring retries preserve session locale settings and long-running transactions do not stall collation maintenance operations.
- **Impact summary**: Inconsistent collation state across concurrent sessions triggers surprising serialization conflicts or lock queues during index maintenance.
- **Pre-change verification**: Run concurrent read/write tests across sessions sharing identical ICU collation settings and verify lock acquisition scope during staged index maintenance.
- **Troubleshooting**: If waits climb during collation or index updates, check for active long transactions blocking DDL locks and verify consistent locale/collation settings across retry attempts.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: トランザクション途中でロケール/照合順序が変わらず、一意制約や比較結果が一貫すること。
  - 行ロック・テーブルロックの競合: 照合順序に依存するインデックスや制約の再構築時のDDL/インデックスロック範囲を確認すること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 再試行時もセッションのロケール設定が保持され、長時間トランザクションが照合保守を阻害しないこと。
- **影響まとめ**: セッション間の照合順序不整合は予期しない直列化競合を招き、インデックス保守時のロック待ちを拡大させます。
- **移行や設定変更前の検証手順**: 同一ICU照合順序の複数セッションで同時読み書きを検証し、検証環境でのインデックス保守時のロック範囲を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: 照合・インデックス更新時の待ち時間が増えた場合は、DDLロックを塞ぐ長時間トランザクションと再試行時のロケール設定一貫性を切り分けます。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: recognizing that PostgreSQL local isolation levels do not automatically enforce distributed snapshot consistency across external ODBC sources.
  - Row and table lock contention: avoiding local row locks held open while waiting on slow remote ODBC reads or network timeouts.
  - Deadlocks, serialization retries, and long transactions: ensuring application retry logic accounts for non-transactional external side effects and short remote timeouts.
- **Impact summary**: Holding PostgreSQL locks across slow ODBC calls amplifies blocking chains, while mismatched remote snapshots yield inconsistent read views inside a single local transaction.
- **Pre-change verification**: Test concurrent local updates combined with simulated slow ODBC reads in staging; verify lock duration, timeout behavior, and partial-failure recovery.
- **Troubleshooting**: If blocking chains grow during remote lookups, inspect whether local transactions hold row/table locks across ODBC round-trips and check remote connection responsiveness.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: PostgreSQLローカルの分離レベルだけでは外部ODBCソース間の分散スナップショット一貫性は自動保証されない点を確認すること。
  - 行ロック・テーブルロックの競合: 遅延するリモートODBC読込やネットワーク待ちの間、ローカル行ロックを保持し続けないこと。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 再試行処理が外部側の非トランザクション副作用を考慮し、リモート待機で長時間トランザクション化しないこと。
- **影響まとめ**: 遅延ODBC通信中にローカルロックを保持するとブロック連鎖が拡大し、リモート側のスナップショット差で同一トランザクション内の読取整合性が崩れます。
- **移行や設定変更前の検証手順**: 検証環境でローカル更新と遅延ODBC照会を同時実行し、ロック保持時間・タイムアウト挙動・部分失敗からの復旧を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: リモート照会中にブロックが増えた場合は、ODBC往復中にローカルの行/テーブルロックが保持されていないかとリモート応答性を切り分けます。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: verifying whether nested GraphQL reads and mutations execute within a single consistent transaction snapshot or across multiple queries.
  - Row and table lock contention: enforcing predictable mutation lock ordering when batch GraphQL updates touch multiple related rows.
  - Deadlocks, serialization retries, and long transactions: handling serialization/deadlock errors cleanly in API responses and preventing oversized GraphQL queries from creating long-lived transactions.
- **Impact summary**: Multi-row mutations without canonical ordering increase deadlock risk under concurrency, while unguarded nested reads hold snapshots longer and bloat tables.
- **Pre-change verification**: Execute concurrent batch mutations targeting overlapping records in staging, verify deadlock/serialization retry behavior, and confirm consistent nested read snapshots.
- **Troubleshooting**: When API mutation errors or latency spike, inspect GraphQL error logs for deadlock/serialization codes, lock waits on related tables, and query duration profiles.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: ネストしたGraphQL読込・更新が単一スナップショットで実行されるか複数クエリに分かれるかを確認すること。
  - 行ロック・テーブルロックの競合: バッチ更新で複数関連行を触る際、決定的なロック取得順序を保つこと。
  - デッドロック・直列化失敗再試行と長時間トランザクション: デッドロック/直列化失敗時の再試行・エラー応答を整理し、過大なGraphQLクエリによる長時間トランザクション化を防ぐこと。
- **影響まとめ**: 更新順序が不定なバッチミューテーションは並行実行時のデッドロックを増やし、過大な読込はスナップショット長期保持と肥大化を招きます。
- **移行や設定変更前の検証手順**: 検証環境で重複レコードを更新する並行バッチミューテーションを実行し、デッドロック/直列化失敗時の再試行とネスト読込の一貫性を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: API更新エラーや遅延が増えた場合は、ログのデッドロック/直列化コード、関連テーブルのロック待ち、クエリ実行時間を切り分けます。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: verifying decode/encode calls remain pure and deterministic across repeated reads within any isolation level.
  - Row and table lock contention: ensuring lock ordering during multi-row updates follows canonical integer primary keys rather than arbitrary hashid strings.
  - Deadlocks, serialization retries, and long transactions: confirming retries reuse identical salt/alphabet settings and do not alter target row identity.
- **Impact summary**: Updating rows in hashid-string order instead of integer key order introduces avoidable lock-order inversions and deadlocks during concurrent batches.
- **Pre-change verification**: Test concurrent multi-row updates using overlapping ID sets in staging, confirming deterministic integer-key ordering prevents deadlocks.
- **Troubleshooting**: If deadlocks occur in batch updates referencing hashids, inspect whether application loops locked rows in hashid order rather than sorted underlying integer IDs.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: どの分離レベルでも復号・符号化が純粋かつ決定的であり、再読込で結果がぶれないこと。
  - 行ロック・テーブルロックの競合: 複数行更新時のロック取得順序をhashid文字列順ではなく正規の整数主キー順に統一すること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 再試行時も同一のsalt/alphabet設定を維持し、対象行の識別性が変わらないこと。
- **影響まとめ**: 整数キー順でなくhashid文字列順で更新するとロック順序逆転が生じ、並行バッチでのデッドロックを誘発します。
- **移行や設定変更前の検証手順**: 検証環境で重複ID集合に対する並行複数行更新を実施し、整数キー順ソートでデッドロックが回避されることを確認します。
- **待ち時間や失敗が増えた場合の切り分け**: hashid参照のバッチ更新でデッドロックが出た場合は、アプリ側ループが整列済み整数IDではなくhashid順でロックを取得していないかを切り分けます。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: keeping dictionary reloads isolated from active write transactions so concurrent queries tokenize consistently within a transaction.
  - Row and table lock contention: planning lock-safe timing for GIN/GiST index updates or rebuilds supporting Chinese full-text columns.
  - Deadlocks, serialization retries, and long transactions: ensuring large bulk re-tokenization updates run in bounded batches rather than one long transaction.
- **Impact summary**: Single massive re-tokenization transactions hold row locks and snapshots for extended periods, delaying concurrent edits and inflating index maintenance cost.
- **Pre-change verification**: Test batched re-tokenization alongside concurrent reads/writes in staging, verifying lock duration, index bloat, and dictionary-reload isolation.
- **Troubleshooting**: When write latency spikes on Chinese-indexed tables, check for bulk re-indexing transactions, pending GIN list flushes, or concurrent dictionary maintenance.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: 辞書リロードを稼働中の書き込みトランザクションと分離し、トランザクション内の形態素解析結果が一貫すること。
  - 行ロック・テーブルロックの競合: 中国語全文検索列を支えるGIN/GiSTインデックス更新・再構築時のロック範囲を事前に見積もること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 大規模な再トークン化を単一の長時間トランザクションではなく分割バッチで実行すること。
- **影響まとめ**: 巨大な一括再トークン化トランザクションは行ロックとスナップショットを長期保持し、並行更新待ちとインデックス肥大化を引き起こします。
- **移行や設定変更前の検証手順**: 検証環境で並行読み書き中に分割再トークン化を実行し、ロック保持時間・インデックス肥大化・辞書リロード時の整合性を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: 中国語索引テーブルの書込遅延が増えた場合は、一括再索引トランザクション、GINペンディングリスト反映待ち、辞書保守競合を切り分けます。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: verifying CHECK constraints invoking schema validation evaluate consistently against the row image being written.
  - Row and table lock contention: accounting for table-level validation locks when adding or altering JSON Schema constraints on live tables.
  - Deadlocks, serialization retries, and long transactions: keeping retry paths safe when validation errors coexist with serialization or lock-timeout failures.
- **Impact summary**: Validating a new strict constraint synchronously on a large live table can block concurrent writers, while long batch backfills increase lock waits.
- **Pre-change verification**: Stage schema-constraint updates using non-blocking validation patterns where appropriate, measuring lock wait impact under concurrent test writes.
- **Troubleshooting**: If writes stall after a schema update, inspect lock waits on ALTER TABLE/constraint validation and separate validation-error rejections from serialization retries.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: スキーマ検証を呼ぶCHECK制約が書き込み対象の行イメージに対して一貫して評価されること。
  - 行ロック・テーブルロックの競合: 稼働中テーブルへJSON Schema制約を追加・変更する際のテーブルレベル検証ロックを考慮すること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 検証エラーと直列化/ロックタイムアウト失敗を明確に区別し、再試行経路を安全に保つこと。
- **影響まとめ**: 大規模稼働テーブルへの厳格制約の同期検証は並行書込をブロックし、長いバックフィルはロック待ちを増大させます。
- **移行や設定変更前の検証手順**: 検証環境で段階的な制約検証手順をテストし、並行書込テスト下のロック待ち影響を測定します。
- **待ち時間や失敗が増えた場合の切り分け**: スキーマ変更後に書込が停滞した場合は、ALTER TABLE/制約検証のロック待ちを確認し、検証エラー拒否と直列化再試行を切り分けます。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: capturing exports under a consistent snapshot (such as REPEATABLE READ) so exported Parquet files reflect a single point in time.
  - Row and table lock contention: avoiding long exclusive locks during bulk Parquet imports by staging data before atomic swap or batched merge.
  - Deadlocks, serialization retries, and long transactions: chunking very large exports/imports so long transactions do not block vacuum cleanup across unrelated tables.
- **Impact summary**: Non-chunked Parquet exports hold snapshots open and inflate dead-tuple bloat, while direct un-staged imports contend with concurrent readers/writers.
- **Pre-change verification**: Run a representative Parquet export/import alongside simulated concurrent writes in staging; verify snapshot consistency, lock scope, and vacuum recovery.
- **Troubleshooting**: If bloat or lock waits climb during Parquet jobs, inspect transaction duration of COPY/export statements and check whether imports write directly to live hot tables.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: 出力Parquetファイルが単一時点を表すよう、一貫スナップショット（REPEATABLE READ等）でエクスポートすること。
  - 行ロック・テーブルロックの競合: 大量Parquet取込時はステージング先へ読込後に切替/分割マージし、長い排他ロックを避けること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 超大規模入出力を分割し、長時間トランザクションが他テーブルのVACUUM回収を妨げないこと。
- **影響まとめ**: 未分割のParquetエクスポートはスナップショット長期保持で肥大化を招き、直接取込は並行読み書きと競合します。
- **移行や設定変更前の検証手順**: 検証環境で並行書込中に代表規模のParquet入出力を実行し、スナップショット整合性・ロック範囲・VACUUM回復を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: Parquetジョブ中に肥大化やロック待ちが増えた場合は、エクスポートのトランザクション時間と本番ホットテーブルへの直接取込有無を切り分けます。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: verifying similarity scoring runs cleanly against the transaction's snapshot without mutating shared global settings mid-transaction.
  - Row and table lock contention: avoiding holding row locks (e.g., FOR UPDATE) while running expensive pairwise similarity comparisons.
  - Deadlocks, serialization retries, and long transactions: scoping heavy deduplication scans into bounded batches so long read transactions do not stall maintenance.
- **Impact summary**: Running costly similarity comparisons inside locked update transactions stretches lock hold times and triggers avoidable timeouts or deadlocks.
- **Pre-change verification**: Measure lock hold durations for candidate deduplication queries separated into read-score then short-update phases under concurrent load.
- **Troubleshooting**: If timeouts rise during similarity-driven updates, inspect whether expensive similarity checks run while row locks are held and verify batch sizes.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: トランザクション途中で共有設定を変更せず、同一スナップショットに対して類似度計算が一貫実行されること。
  - 行ロック・テーブルロックの競合: 高負荷なペアwise類似度比較を実行している間、行ロック（FOR UPDATE等）を保持しないこと。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 重い重複排除走査を分割バッチにし、長時間読取が保守処理を阻害しないこと。
- **影響まとめ**: ロックを握ったまま高負荷な類似度計算を行うとロック保持時間が延び、タイムアウトやデッドロックを招きます。
- **移行や設定変更前の検証手順**: 候補抽出・スコア算出と短時間更新を分離したクエリで、並行負荷下のロック保持時間を測定します。
- **待ち時間や失敗が増えた場合の切り分け**: 類似度を使う更新でタイムアウトが増えた場合は、行ロック保持中に重い類似度計算が走っていないかとバッチサイズを切り分けます。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: recognizing kcache reflects cumulative OS resource telemetry rather than transactional row snapshots.
  - Row and table lock contention: using CPU/I/O deltas alongside lock-wait views to tell genuine resource saturation apart from blocked-on-lock waits.
  - Deadlocks, serialization retries, and long transactions: tracking elevated CPU/I/O churn caused by repeated serialization-failure retries or long-running scans.
- **Impact summary**: Misreading low CPU during a lock wait as healthy capacity hides severe concurrency bottlenecks; unmonitored retry storms consume OS CPU and I/O silently.
- **Pre-change verification**: Capture baseline kcache deltas during normal concurrency and during a staged contention test to distinguish lock waits from CPU/I/O saturation.
- **Troubleshooting**: When waits rise while kcache CPU stays flat, pivot immediately to lock-wait inspection; when both CPU and retries spike, investigate serialization retry loops.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: kcacheはトランザクション行スナップショットではなく累計OSリソース統計を表す点を確認すること。
  - 行ロック・テーブルロックの競合: CPU/I/O差分とロック待ちビューを併用し、リソース飽和とロック待機を区別すること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 直列化失敗の再試行嵐や長時間走査によるCPU/I/O増大を追跡すること。
- **影響まとめ**: ロック待ち時の低CPUを健全と誤認すると並行ボトルネックを見逃し、監視外の再試行嵐はOSリソースを静かに消費します。
- **移行や設定変更前の検証手順**: 通常負荷時と検証用競合テスト時のkcache差分ベースラインを取得し、ロック待ちとCPU/I/O飽和の見分け方を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: 待ち時間が増えているのにkcacheのCPUが低い場合はロック待ち調査へ切り替え、CPUと再試行が共に跳ねた場合は直列化再試行ループを切り分けます。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: verifying snapshot collection runs with minimal footprint and consistent reporting timestamps across intervals.
  - Row and table lock contention: surfacing recurring lock waits, blocking PIDs, and affected relations in periodic operational snapshots.
  - Deadlocks, serialization retries, and long transactions: alerting on idle-in-transaction sessions and long-running transactions that stall vacuum or cause wraparound risk.
- **Impact summary**: Unobserved idle-in-transaction sessions hold locks and xmin horizons indefinitely, accelerating bloat and triggering production blocking incidents.
- **Pre-change verification**: Confirm pg_statsinfo captures staged lock-wait and idle-in-transaction simulations cleanly without interfering with application traffic.
- **Troubleshooting**: When concurrency incidents occur, review pg_statsinfo snapshots around the incident window for blocking sessions, idle-in-transaction counts, and deadlock spikes.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: スナップショット収集が低負荷で実行され、区間間で一貫した報告時刻を保つこと。
  - 行ロック・テーブルロックの競合: 定期運用スナップショットで定常的なロック待ち・ブロッキングPID・対象リレーションを可視化すること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: idle-in-transactionセッションやVACUUM回収を止める長時間トランザクションを検知すること。
- **影響まとめ**: 未監視のidle-in-transactionセッションはロックとxmin地平を保持し続け、肥大化と本番ブロック障害を招きます。
- **移行や設定変更前の検証手順**: 検証環境で意図的なロック待ち・idle-in-transactionを再現し、アプリ負荷へ影響なくpg_statsinfoで捕捉できることを確認します。
- **待ち時間や失敗が増えた場合の切り分け**: 並行障害が発生した際は、該当時間帯のpg_statsinfoスナップショットからブロッキングセッション・idle-in-transaction件数・デッドロック増加を切り分けます。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: ensuring tokenizer model/config updates do not disrupt active transactions reading/writing tokenized columns.
  - Row and table lock contention: staging bulk re-tokenization updates in small batches so concurrent document edits are not blocked by long lock holds.
  - Deadlocks, serialization retries, and long transactions: ordering batch row updates consistently by primary key to minimize deadlock exposure.
- **Impact summary**: Unbatched re-tokenization jobs lock wide row ranges simultaneously, stalling concurrent document workflows and triggering deadlock retries.
- **Pre-change verification**: Run batched re-tokenization alongside concurrent test edits in staging; verify consistent lock ordering and zero runaway deadlocks.
- **Troubleshooting**: If document updates fail or wait during pipeline refreshes, check active re-tokenization batch size, primary-key lock order, and tokenizer config lock waits.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: トークナイザ設定/モデル更新が稼働中トランザクションのトークン列読み書きを乱さないこと。
  - 行ロック・テーブルロックの競合: 一括再トークン化を小バッチへ分割し、長いロック保持で並行文書編集を妨げないこと。
  - デッドロック・直列化失敗再試行と長時間トランザクション: デッドロックを避けるため、バッチ更新行を主キー順で一貫して処理すること。
- **影響まとめ**: 未分割の再トークン化ジョブは広範囲の行を同時ロックし、並行文書更新の停滞とデッドロック再試行を招きます。
- **移行や設定変更前の検証手順**: 検証環境で並行文書編集と分割再トークン化を同時実行し、ロック順序の一貫性とデッドロック発生状況を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: パイプライン更新中に文書更新が失敗・待機する場合は、再トークン化のバッチサイズ、主キー順ロック、トークナイザ設定更新のロック待ちを切り分けます。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: verifying generated UUIDv7 primary keys remain unique and independent of transaction rollback gaps.
  - Row and table lock contention: monitoring B-tree right-edge insert pressure under high concurrency while confirming canonical lock ordering on multi-row updates.
  - Deadlocks, serialization retries, and long transactions: keeping retry logic idempotent so failed/retried inserts do not collide on pre-assigned UUIDv7 keys.
- **Impact summary**: High-concurrency inserts concentrate on the latest B-tree leaf page, increasing buffer/latch contention compared with fully random UUIDs, while non-idempotent retries risk duplicate-key errors.
- **Pre-change verification**: Benchmark concurrent inserts and multi-row updates with UUIDv7 keys in staging, verifying retry idempotency on simulated serialization failures.
- **Troubleshooting**: If insert waits spike under concurrency, inspect B-tree page contention and lock-wait views; if retries throw duplicate-key errors, verify key generation timing across retries.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: 生成されるUUIDv7主キーがロールバック欠番の影響を受けず一意性を保つこと。
  - 行ロック・テーブルロックの競合: 高並行挿入時のB-tree右端ページ集中負荷を観測し、複数行更新では正規のロック順を守ること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 再試行時の主キー衝突を防ぐため、挿入リトライ処理を冪等に設計すること。
- **影響まとめ**: 高並行挿入は最新B-treeリーフページへ集中してラッチ/バッファ競合を生みやすく、非冪等な再試行は重複キーエラーを引き起こします。
- **移行や設定変更前の検証手順**: 検証環境でUUIDv7キーの並行挿入と複数行更新をベンチマークし、直列化失敗再試行時の冪等性を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: 高並行時に挿入待ちが増えた場合はB-treeページ競合とロック待ちを確認し、再試行時に重複キーが出る場合はキー生成タイミングを切り分けます。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: noting SQLite file-level locking and lack of PostgreSQL-style MVCC snapshot coordination across remote writes.
  - Row and table lock contention: avoiding concurrent write storms against a single SQLite file and preventing local PostgreSQL transactions from holding locks while waiting on SQLite busy timeouts.
  - Deadlocks, serialization retries, and long transactions: configuring short retries for SQLite busy/locked conditions and keeping cross-database transactions brief.
- **Impact summary**: Concurrent writes to SQLite through FDW trigger database-is-locked errors and stretch local PostgreSQL lock hold times, amplifying blocking across sessions.
- **Pre-change verification**: Test concurrent read/write patterns against a staging SQLite database via FDW; confirm busy-timeout handling and clean rollback without stuck local locks.
- **Troubleshooting**: If queries stall or return locked errors, check whether multiple writers target the same SQLite file, inspect journal mode, and verify transaction duration on both sides.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: SQLiteのファイル単位ロック特性と、PostgreSQL型MVCCスナップショット連携非対応を前提に設計すること。
  - 行ロック・テーブルロックの競合: 単一SQLiteファイルへの並行書込集中を避け、SQLite busy待機中にローカルPostgreSQLロックを保持しないこと。
  - デッドロック・直列化失敗再試行と長時間トランザクション: SQLiteのlocked/busy条件に対する短時間再試行を用意し、クロスDBトランザクションを短く保つこと。
- **影響まとめ**: FDW経由の並行SQLite書込はlockedエラーとローカルPostgreSQLロック保持時間増大を引き起こし、ブロック連鎖を拡大させます。
- **移行や設定変更前の検証手順**: 検証用SQLiteに対してFDW経由の並行読み書きをテストし、busyタイムアウト処理とローカルロック残留なしを確認します。
- **待ち時間や失敗が増えた場合の切り分け**: クエリが停滞・lockedエラーになる場合は、同一SQLiteファイルへの複数書込有無、ジャーナルモード、双方のトランザクション時間を切り分けます。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: verifying concurrent vector inserts/updates remain visible consistently per transaction snapshot during ANN searches.
  - Row and table lock contention: scheduling vector index creation/rebuilds with non-blocking patterns and avoiding wide locks during streaming embedding ingests.
  - Deadlocks, serialization retries, and long transactions: batching bulk embedding updates so long transactions do not block vacuum cleanup or inflate index bloat.
- **Impact summary**: Massive embedding backfill transactions stall concurrent updates and degrade ANN index efficiency, while blocking index DDL halts live search traffic.
- **Pre-change verification**: Simulate concurrent embedding writes alongside ANN queries in staging; measure lock waits, visibility consistency, and post-batch vacuum behavior.
- **Troubleshooting**: When ANN searches or embedding writes wait, inspect DDL/index build locks, long-running backfill transactions, and dead-tuple cleanup delays.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: 並行ベクトル挿入・更新時のANN検索結果が各トランザクションのスナップショットに従い一貫して見えること。
  - 行ロック・テーブルロックの競合: ベクトルインデックス作成・再構築は非ブロッキング手順を計画し、ストリーミング取込時の広域ロックを避けること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 大量埋め込み更新を分割バッチ化し、VACUUM回収阻害やインデックス肥大化を防ぐこと。
- **影響まとめ**: 巨大な埋め込みバックフィルは並行更新を滞らせてANN効率を落とし、ブロッキングDDLは本番検索トラフィックを停止させます。
- **移行や設定変更前の検証手順**: 検証環境でANN検索と並行埋め込み書込を同時実行し、ロック待ち・可視性整合性・バッチ後のVACUUM挙動を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: ANN検索や埋め込み書込が待機する場合は、DDL/インデックス構築ロック、長時間バックフィル、不要タプル回収遅延を切り分けます。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Transaction isolation & lock contention checks**:
  - Isolation level and read consistency: isolating SCWS dictionary reloads from active transactions so tokenization behavior stays stable inside each transaction.
  - Row and table lock contention: sizing lock windows for GIN/GiST index maintenance supporting Chinese tsvector columns.
  - Deadlocks, serialization retries, and long transactions: breaking large Chinese re-indexing backfills into primary-key-ordered batches to prevent long lock holds and deadlocks.
- **Impact summary**: Single large re-indexing transactions block concurrent Chinese document updates and inflate index bloat, while uncoordinated dictionary refreshes cause inconsistent tokenization.
- **Pre-change verification**: Test batched re-indexing and concurrent writes in staging; verify consistent lock ordering, dictionary isolation, and tolerable lock-wait levels.
- **Troubleshooting**: If waits or failures rise on Chinese search tables, inspect active re-indexing batches, GIN pending-list maintenance, and concurrent dictionary reloads.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **トランザクション分離・ロック競合の確認観点**:
  - 分離レベルと読み取りの一貫性: SCWS辞書リロードを稼働中トランザクションと分離し、各トランザクション内の分割挙動を安定させること。
  - 行ロック・テーブルロックの競合: 中国語tsvector列を支えるGIN/GiSTインデックス保守時のロック範囲を事前に見積もること。
  - デッドロック・直列化失敗再試行と長時間トランザクション: 長時間ロック保持とデッドロックを防ぐため、大規模再索引を主キー順の分割バッチで行うこと。
- **影響まとめ**: 単一の巨大再索引トランザクションは並行文書更新を塞いで肥大化を招き、未調整の辞書更新は分割不整合を引き起こします。
- **移行や設定変更前の検証手順**: 検証環境で分割再索引と並行書込をテストし、ロック順序の一貫性・辞書分離・ロック待ち水準を確認します。
- **待ち時間や失敗が増えた場合の切り分け**: 中国語検索テーブルで待ち時間や失敗が増えた場合は、稼働中の再索引バッチ、GINペンディングリスト処理、辞書リロード競合を切り分けます。

