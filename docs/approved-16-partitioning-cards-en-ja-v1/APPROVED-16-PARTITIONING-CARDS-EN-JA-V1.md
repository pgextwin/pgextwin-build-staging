# 正式収録16拡張 パーティショニング確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-partitioning-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2050`（テーマ重複 0件 / 直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator storing HLL sketches in summary tables.
- **Partitioning checks**:
  - Partition key and boundaries: aligning HLL rollup partitions (e.g., time bucket or region) with the same boundary granularity used to aggregate sketches, and watching for unexpected rows landing in the default partition.
  - Pruning and lifecycle: ensuring queries filter on the raw partition key so pruning eliminates old buckets, and confirming detach/archive operations keep remaining rollup unions valid.
  - Constraint and index propagation: verifying unique keys and indexes propagate to new partitions so concurrent HLL merges cannot create duplicate bucket rows across partitions.
- **Pre-change verification**: Create a staged partitioned HLL table with a default partition, test boundary inserts and pruning EXPLAIN plans, and rehearse attach/detach of an aged bucket.
- **Troubleshooting**: If rollup scans read all partitions or rows accumulate in default, check boundary gaps, verify query predicates avoid wrapping the partition key, and inspect child index propagation.

### JA (`hll-ja`)
- **役割**: HLLスケッチをサマリー表に保持する確率的カーディナリティ推定拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: HLL集計パーティション（時刻バケット・地域など）を集約粒度と揃え、既定パーティションへの想定外流入を監視すること。
  - プルーニングと運用: クエリ条件が分割キーを直接参照して不要バケットを除外でき、切り離し/保持期限運用後も残存ロールアップ和集合が整合すること。
  - 制約・インデックス伝播: 一意制約とインデックスが新規パーティションへ伝播し、並行HLLマージで重複バケット行が生じないこと。
- **移行や設定変更前の検証手順**: 検証環境で既定パーティション付きHLL分割表を作成し、境界挿入・EXPLAINプルーニング・古いバケットの追加/切り離しを確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: 全パーティション走査や既定パーティション流入が起きた場合は、境界の隙間、分割キーへの関数適用有無、子パーティション索引伝播を切り分けます。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Partitioning checks**:
  - Partition key and boundaries: avoiding locale-sensitive text keys for range partitions unless collation is pinned explicitly, and monitoring default-partition spillover caused by unexpected characters.
  - Pruning and lifecycle: confirming query filters match the partition key's exact collation so partition pruning activates reliably across multilingual clients.
  - Constraint and index propagation: verifying collation-dependent indexes and CHECK constraints propagate identically to every attached partition.
- **Pre-change verification**: Test range/list inserts with mixed-case and accented strings under target locales in staging; inspect EXPLAIN pruning and child-partition collation definitions.
- **Troubleshooting**: If rows land in default or pruning fails for multilingual filters, compare session/query collations against the partition key definition and check child index definitions.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: 照合順序を明示固定しない限り範囲分割キーへロケール依存文字列を使わず、想定外文字による既定パーティション流入を監視すること。
  - プルーニングと運用: 多言語クライアント全体でクエリ条件の照合順序が分割キーと一致し、プルーニングが確実に働くこと。
  - 制約・インデックス伝播: 照合依存のインデックスやCHECK制約が追加・接続される全パーティションへ同一条件で伝播すること。
- **移行や設定変更前の検証手順**: 検証環境で大小文字混在・アクセント記号付き文字列を対象ロケール下で挿入し、EXPLAINプルーニングと子パーティション照合定義を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: 既定パーティションへの流入やプルーニング無効が起きた場合は、クエリ/セッション照合順序と分割キー定義の差異、子索引定義を切り分けます。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Partitioning checks**:
  - Partition key and boundaries: using clean partition boundaries when mixing local hot partitions with foreign ODBC archive partitions, and preventing unintended writes from routing to default.
  - Pruning and lifecycle: ensuring pruning eliminates remote ODBC partitions for local-only queries so avoidable external network scans never occur.
  - Constraint and index propagation: confirming CHECK constraints on foreign partitions remain consistent with remote data guarantees and noting local indexes do not apply to foreign children.
- **Pre-change verification**: Run EXPLAIN plans for local-range and cross-boundary queries against a staged hybrid local+ODBC partitioned table; verify remote partitions are pruned when excluded.
- **Troubleshooting**: If local queries unexpectedly wait on ODBC, check pruning predicates in EXPLAIN, verify foreign-partition boundary definitions, and confirm default-partition row counts.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: ローカルのホットパーティションとODBC外部アーカイブパーティションを組み合わせる際、境界を厳密に保ち既定パーティションへの誤流入を防ぐこと。
  - プルーニングと運用: ローカル範囲のみのクエリでリモートODBCパーティションがプルーニングされ、不要な外部通信が発生しないこと。
  - 制約・インデックス伝播: 外部パーティションのCHECK制約がリモート実データと整合し、ローカルインデックスは外部子表には適用されない点を明記すること。
- **移行や設定変更前の検証手順**: 検証環境でローカル＋ODBCハイブリッド分割表に対しEXPLAINを実行し、対象外のリモートパーティションが確実に除外されることを確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: ローカル検索でODBC待ちが発生した場合は、EXPLAINのプルーニング条件、外部パーティション境界、既定パーティション件数を切り分けます。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Partitioning checks**:
  - Partition key and boundaries: encouraging API filter contracts that include the partition key so GraphQL queries hit minimal partitions and never overflow default silently.
  - Pruning and lifecycle: verifying GraphQL date/range filters translate cleanly into prunable SQL predicates and remain intact across partition attach/detach cycles.
  - Constraint and index propagation: confirming parent-table constraints and indexes propagate to new partitions so GraphQL pagination and joins stay fast.
- **Pre-change verification**: Execute sample GraphQL queries over a staged partitioned table covering narrow-range and cross-boundary filters; inspect resulting SQL plans for pruning.
- **Troubleshooting**: If GraphQL latency spikes on large tables, check whether client filters omitted the partition key, inspect generated SQL predicates, and verify child indexes exist.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: APIフィルタ契約で分割キー指定を推奨し、最小パーティション参照と既定パーティション流入防止を両立させること。
  - プルーニングと運用: GraphQLの日付/範囲フィルタがプルーニング可能なSQL述語へ変換され、パーティション追加・切り離し後も維持されること。
  - 制約・インデックス伝播: 親テーブルの制約とインデックスが新規パーティションへ伝播し、GraphQLページング・結合速度が保たれること。
- **移行や設定変更前の検証手順**: 検証環境の分割表へ狭範囲・境界またぎのGraphQLクエリを実行し、生成SQLの実行計画でプルーニング稼働を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: 大規模表でGraphQL応答が悪化した場合は、クライアント条件での分割キー欠落、生成SQL述語、子パーティション索引有無を切り分けます。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Partitioning checks**:
  - Partition key and boundaries: partitioning on raw integer keys or timestamps rather than encoded hashid strings so boundaries stay numeric and predictable.
  - Pruning and lifecycle: ensuring queries decode hashids before filtering on the partition key so partition pruning activates instead of scanning all children.
  - Constraint and index propagation: confirming unique/hashid lookup indexes propagate cleanly across partitions while documenting global uniqueness limits on partitioned keys.
- **Pre-change verification**: Compare EXPLAIN plans for queries filtering by raw integer key versus un-decoded hashid string on a staged partitioned table.
- **Troubleshooting**: If lookups scan every partition, inspect whether predicates compared encoded hashid strings instead of decoded partition keys and check propagated indexes.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: 境界予測性と数値比較を保つため、符号化済みhashid文字列ではなく元の整数キーや時刻列で分割すること。
  - プルーニングと運用: 絞り込み前にhashidを復号して分割キーへ条件適用し、全子パーティション走査ではなくプルーニングを効かせること。
  - 制約・インデックス伝播: hashid検索インデックスが各パーティションへ伝播することと、分割キーを含む一意制約の制限を整理すること。
- **移行や設定変更前の検証手順**: 検証環境の分割表で整数キー直接指定と未復号hashid文字列指定のEXPLAIN計画を比較します。
- **境界漏れや性能低下が起きた場合の切り分け**: 参照が全パーティション走査になる場合は、条件が復号済み分割キーではなくhashid文字列を比較していないかと伝播済み索引を切り分けます。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Partitioning checks**:
  - Partition key and boundaries: partitioning large Chinese document corpora by time, tenant, or source rather than tokenized text, and monitoring default-partition growth.
  - Pruning and lifecycle: combining jieba full-text predicates with partition-key filters so older partitions are pruned before scanning GIN indexes.
  - Constraint and index propagation: verifying GIN/GiST full-text indexes propagate to every newly attached partition prior to live ingest.
- **Pre-change verification**: Test combined Chinese keyword + partition-key queries on a staged partitioned table, confirming EXPLAIN pruning and active GIN indexes on all child partitions.
- **Troubleshooting**: If Chinese searches slow sharply after adding a partition, verify the new child received its GIN index and confirm queries include partition-key filters.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: 大規模中国語文書コーパスはトークン文字列ではなく時刻・テナント・ソース等で分割し、既定パーティション増加を監視すること。
  - プルーニングと運用: jieba全文述語と分割キー条件を併用し、GINインデックス走査前に古いパーティションを除外すること。
  - 制約・インデックス伝播: 本番投入前に新規追加パーティションへGIN/GiST全文インデックスが確実に伝播していること。
- **移行や設定変更前の検証手順**: 検証環境の分割表で中国語キーワード＋分割キー複合クエリを実行し、EXPLAINプルーニングと全子表GIN索引を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: パーティション追加後に中国語検索が急減速した場合は、新子表へのGIN索引伝播漏れとクエリ内の分割キー条件欠落を切り分けます。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Partitioning checks**:
  - Partition key and boundaries: extracting the partition key into a validated typed column rather than partitioning on raw JSON expressions, preventing unexpected default-partition spillover.
  - Pruning and lifecycle: keeping schema validation rules compatible with historical detached/archived partitions during schema evolution.
  - Constraint and index propagation: confirming CHECK constraints invoking JSON Schema validation propagate cleanly to new partitions without stalling attaches.
- **Pre-change verification**: Attach a new partition in staging with inherited JSON Schema CHECK constraints, test valid/invalid inserts, and confirm pruning uses the extracted typed partition key.
- **Troubleshooting**: If partition attach blocks or rows hit default, inspect CHECK validation cost on existing child data and verify extracted partition-key population.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: 生JSON式ではなく検証済み型付き列へ抽出した分割キーを用い、想定外の既定パーティション流入を防ぐこと。
  - プルーニングと運用: スキーマ進化中も、切り離し/アーカイブ予定の過去パーティションとの検証規則互換性を維持すること。
  - 制約・インデックス伝播: JSON Schema検証CHECK制約が新規パーティションへ問題なく伝播し、接続時の長時間ロックを起こさないこと。
- **移行や設定変更前の検証手順**: 検証環境でJSON Schema CHECK制約付き親表へ新パーティションを接続し、正負データ挿入と抽出列でのプルーニングを確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: パーティション接続が詰まる・既定表に流れる場合は、既存子データに対するCHECK検証負荷と抽出分割キーの値設定を切り分けます。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Partitioning checks**:
  - Partition key and boundaries: aligning Parquet export/import file slices with PostgreSQL partition boundaries so detaching or archiving a partition maps cleanly to Parquet artifacts.
  - Pruning and lifecycle: loading incoming Parquet files into standalone staging tables first, adding constraints, then attaching to minimize lock impact and default-partition leakage.
  - Constraint and index propagation: ensuring new attached partitions receive required indexes and CHECK constraints before serving analytical queries.
- **Pre-change verification**: Rehearse loading a Parquet batch into a staged table, validating partition bounds, attaching it to the parent, and running a pruned EXPLAIN query.
- **Troubleshooting**: If Parquet archive/attach jobs fail or leak into default, check boundary alignment against source data ranges and inspect child constraints/indexes.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: パーティションの切り離し/アーカイブをParquetファイル単位へ明確に対応づけるため、入出力スライスを分割境界と揃えること。
  - プルーニングと運用: 流入Parquetは一度独立ステージング表へ取り込み、制約付与後にATTACHしてロック影響と既定パーティション流入を抑えること。
  - 制約・インデックス伝播: 分析クエリ受付前に接続先パーティションへ必要なインデックス・CHECK制約が伝播していること。
- **移行や設定変更前の検証手順**: 検証環境でParquet読込→境界検証→ATTACH→プルーニング付きEXPLAINまでの一連手順を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: Parquetアーカイブ/接続が失敗・既定表へ漏れる場合は、元データ範囲との境界不一致と子表の制約/索引状態を切り分けます。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Partitioning checks**:
  - Partition key and boundaries: partitioning large candidate tables by structured attributes (date, category, region) rather than similarity scores.
  - Pruning and lifecycle: pairing similarity predicates with explicit partition-key filters so pruning narrows candidate partitions before expensive pairwise comparisons.
  - Constraint and index propagation: verifying supporting text/trigram indexes propagate to every partition prior to running similarity searches.
- **Pre-change verification**: Benchmark similarity queries with and without partition-key filters in staging; verify EXPLAIN pruning removes excluded partitions.
- **Troubleshooting**: If similarity lookups suddenly scan too many rows, check whether queries dropped the partition-key predicate or targeted a new child missing its supporting index.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: 大規模候補表は類似度スコアではなく構造属性（日付・カテゴリ・地域など）で分割すること。
  - プルーニングと運用: 類似度述語と分割キー条件を併用し、高負荷な比較前にプルーニングで対象パーティションを絞り込むこと。
  - 制約・インデックス伝播: 類似度検索実行前に補助テキスト/トライグラム系インデックスが全パーティションへ伝播していること。
- **移行や設定変更前の検証手順**: 検証環境で分割キー条件あり/なしの類似度クエリを比較し、EXPLAINで不要パーティション除外を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: 類似度検索が急に広範囲走査になった場合は、分割キー述語の欠落と新子パーティションの索引未伝播を切り分けます。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Partitioning checks**:
  - Partition key and boundaries: noting kcache itself is an in-memory/extension telemetry view rather than a user-partitioned table, while monitoring I/O effects of partition layouts.
  - Pruning and lifecycle: comparing CPU/I/O deltas between pruned single-partition queries and unpruned all-partition scans.
  - Constraint and index propagation: detecting elevated disk reads when a newly attached partition lacks expected indexes.
- **Pre-change verification**: Capture baseline kcache CPU/I/O deltas for a pruned query versus an unpruned query in staging to validate monitoring sensitivity.
- **Troubleshooting**: If kcache disk-read deltas jump after a partition rollover, verify pruning is active in EXPLAIN and inspect indexes on the newest partition.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: kcache自体は分割表ではないが、パーティション設計がもたらすOS I/O負荷差の観測に活用すること。
  - プルーニングと運用: 単一パーティションへ絞り込まれたクエリと全パーティション走査のCPU/I/O差分を比較すること。
  - 制約・インデックス伝播: 新規接続パーティションの索引欠落によるディスク読込増加をI/O差分で早期検知すること。
- **移行や設定変更前の検証手順**: 検証環境でプルーニング有効時/無効時のkcache CPU・I/O差分ベースラインを取得し、観測感度を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: パーティション切替後にkcache読込差分が跳ね上がった場合は、EXPLAINのプルーニング有無と最新子表の索引状態を切り分けます。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Partitioning checks**:
  - Partition key and boundaries: planning time-based partitioning or retention rotation for high-volume monitoring history tables to keep cleanup fast.
  - Pruning and lifecycle: ensuring retention purges use fast partition drops/detaches where supported rather than massive row-by-row DELETEs, and watching default-partition spillover.
  - Constraint and index propagation: tracking missing child partitions, failed pre-creation jobs, and index presence in operational alerts.
- **Pre-change verification**: Rehearse future-partition creation, retention detach/drop, and alert visibility for default-partition rows in staging.
- **Troubleshooting**: If monitoring storage grows unexpectedly or queries slow, check whether pre-creation jobs stalled (spilling rows into default) and verify retention detach execution.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: 大容量の監視履歴表に対して時刻ベースの分割・保持ローテーションを設計し、清掃を高速に保つこと。
  - プルーニングと運用: 保持期限切れデータは大量DELETEではなく高速な切り離し/削除を検討し、既定パーティション流入を監視すること。
  - 制約・インデックス伝播: 未来パーティション事前作成漏れ・ジョブ失敗・索引有無を運用アラート対象に含めること。
- **移行や設定変更前の検証手順**: 検証環境で未来パーティション作成・保持切り離し・既定パーティション流入アラートを確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: 監視領域が想定外に増加・遅延した場合は、事前作成ジョブ停止による既定表流入と保持切り離し実行状況を切り分けます。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Partitioning checks**:
  - Partition key and boundaries: partitioning large tokenized document tables by ingestion date, tenant, or corpus rather than raw token arrays.
  - Pruning and lifecycle: filtering on the partition key alongside tokenized search predicates so inactive corpora are pruned.
  - Constraint and index propagation: confirming search indexes and tokenizer constraints propagate to every new partition before ingest starts.
- **Pre-change verification**: Verify EXPLAIN pruning on a staged partitioned document table and confirm newly attached partitions inherit required indexes and constraints.
- **Troubleshooting**: If token-search latency degrades after partition rotation, check child-partition index propagation and verify partition-key filters are preserved in search queries.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: 大規模トークン化文書表は生トークン配列ではなく取込日・テナント・コーパス等で分割すること。
  - プルーニングと運用: トークン検索条件と分割キー条件を併用し、非対象コーパスをプルーニングすること。
  - 制約・インデックス伝播: 取込開始前に新規パーティションへ検索索引と制約が伝播していることを確認すること。
- **移行や設定変更前の検証手順**: 検証環境の分割文書表でEXPLAINプルーニングと、新規接続パーティションの索引・制約継承を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: パーティション切替後にトークン検索が遅くなった場合は、子表の索引伝播と検索クエリ内の分割キー維持を切り分けます。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Partitioning checks**:
  - Partition key and boundaries: either partitioning by an explicit timestamp column or carefully bounding UUIDv7 ranges (avoiding accidental default-partition routing).
  - Pruning and lifecycle: ensuring queries filter directly on the partition key so pruning removes historical time slices cleanly during retention rollovers.
  - Constraint and index propagation: accounting for PostgreSQL's requirement that unique/primary keys on partitioned tables include the partition key.
- **Pre-change verification**: Test boundary inserts, pruning EXPLAIN plans, and primary-key uniqueness definitions on a staged UUIDv7 partitioned table.
- **Troubleshooting**: If rows route to default or queries scan all partitions, inspect UUIDv7/timestamp boundary alignment and ensure predicates match the exact partition key.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: 明示的な時刻列で分割するか、UUIDv7範囲境界を厳密に定義し、既定パーティションへの誤流入を避けること。
  - プルーニングと運用: クエリが分割キーを直接絞り込み、保持期限ローテーション時に過去期間が確実にプルーニングされること。
  - 制約・インデックス伝播: 分割表の一意制約・主キーには分割キーを含める必要がある制約を設計に反映すること。
- **移行や設定変更前の検証手順**: 検証環境のUUIDv7分割表で境界挿入・EXPLAINプルーニング・主キー制約定義を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: 既定表流入や全パーティション走査が起きた場合は、UUIDv7/時刻境界の整合性と述語が分割キーに一致しているかを切り分けます。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Partitioning checks**:
  - Partition key and boundaries: separating local PostgreSQL partitions from any archived foreign SQLite partitions with clear non-overlapping boundaries.
  - Pruning and lifecycle: confirming pruning prevents unnecessary SQLite file access when querying recent local partitions.
  - Constraint and index propagation: verifying CHECK constraints reflect actual SQLite partition ranges and documenting that PostgreSQL indexes do not propagate to foreign children.
- **Pre-change verification**: Test EXPLAIN plans on a staged hybrid local+sqlite_fdw partitioned table to verify excluded SQLite partitions are pruned.
- **Troubleshooting**: If local queries touch SQLite unexpectedly, check query predicates against partition boundaries, inspect EXPLAIN pruning, and check default-partition counts.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: ローカルPostgreSQLパーティションと外部SQLiteアーカイブパーティションを重複のない境界で分離すること。
  - プルーニングと運用: 最新のローカル範囲照会時に不要なSQLiteファイルアクセスが発生しないようプルーニングを効かせること。
  - 制約・インデックス伝播: CHECK制約がSQLite側の実範囲と一致していることと、PostgreSQLインデックスが外部子表へは伝播しない点を明記すること。
- **移行や設定変更前の検証手順**: 検証環境のローカル＋sqlite_fdwハイブリッド分割表でEXPLAINを実行し、対象外SQLiteパーティションの除外を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: ローカル照会がSQLiteへ到達してしまう場合は、クエリ条件と分割境界、EXPLAINプルーニング、既定パーティション件数を切り分けます。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Partitioning checks**:
  - Partition key and boundaries: partitioning large embedding stores by tenant, collection, or time window so each partition holds a manageable ANN index.
  - Pruning and lifecycle: combining ANN queries with explicit partition-key filters so inactive partitions are pruned before vector search runs.
  - Constraint and index propagation: ensuring each newly attached partition builds its vector index cleanly before serving production ANN traffic.
- **Pre-change verification**: Test ANN search latency and EXPLAIN pruning across a staged multi-partition vector table, confirming child vector index creation and attach workflow.
- **Troubleshooting**: If vector queries degrade or miss results after attaching a partition, verify vector index build completion on the new child and check partition-key filter placement.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: 大規模埋め込み表はテナント・コレクション・期間等で分割し、各パーティションのANN索引サイズを適切に保つこと。
  - プルーニングと運用: ANN検索と分割キー条件を併用し、非対象パーティションをベクトル検索前に除外すること。
  - 制約・インデックス伝播: 本番ANNトラフィック受付前に新規接続パーティションのベクトル索引構築が完了していること。
- **移行や設定変更前の検証手順**: 検証環境の分割ベクトル表でANN検索応答とEXPLAINプルーニング、子表ベクトル索引作成・ATTACH手順を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: パーティション接続後にベクトル検索が悪化/欠落した場合は、新子表のベクトル索引構築完了と分割キー条件位置を切り分けます。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Partitioning checks**:
  - Partition key and boundaries: partitioning large Chinese text archives by date, category, or tenant rather than SCWS token columns, and monitoring default spillover.
  - Pruning and lifecycle: pairing SCWS full-text filters with partition-key predicates so excluded partitions are pruned before GIN index scans.
  - Constraint and index propagation: verifying GIN/GiST full-text indexes propagate to every attached partition prior to live writes.
- **Pre-change verification**: Run combined Chinese full-text + partition-key queries in staging; inspect EXPLAIN pruning and child-partition GIN indexes.
- **Troubleshooting**: If Chinese searches slow after rollover, check whether the new partition inherited its GIN index and verify partition-key filters appear in generated SQL.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **パーティショニングの確認観点**:
  - 分割キーと境界: 大規模中国語文書アーカイブはSCWSトークン列ではなく日付・カテゴリ・テナント等で分割し、既定表流入を監視すること。
  - プルーニングと運用: SCWS全文条件と分割キー述語を併用し、GIN索引走査前に対象外パーティションを除外すること。
  - 制約・インデックス伝播: 本番書込前に全接続パーティションへGIN/GiST全文索引が伝播していること。
- **移行や設定変更前の検証手順**: 検証環境で中国語全文＋分割キー複合クエリを実行し、EXPLAINプルーニングと子表GIN索引を確認します。
- **境界漏れや性能低下が起きた場合の切り分け**: 切替後に中国語検索が遅くなった場合は、新子表へのGIN索引継承と生成SQL内の分割キー有無を切り分けます。

