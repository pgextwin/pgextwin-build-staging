# 正式収録16拡張 トリガー・イベントトリガー確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-trigger-event-trigger-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2056`（キーワード一致 0件 / テーマ重複 0件・直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator for incremental HLL sketch updates.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: keeping row-level BEFORE/AFTER triggers that merge values into HLL summary rows strictly ordered so concurrent or cascading triggers do not lose updates or recurse.
  - Disable behavior & DDL events: documenting how disabling a rollup trigger causes HLL summaries to drift stale, and confirming DDL event triggers do not block `ALTER EXTENSION hll`.
  - Failure troubleshooting: isolating slow or failing inserts caused by trigger-driven HLL sketch merges or rollback-cascading exceptions.
- **Verification**: Test insert/update/delete paths with the HLL trigger enabled and temporarily disabled in staging; confirm firing order, recursion guards, and clean DDL execution with event triggers active.

### JA (`hll-ja`)
- **役割**: 増分HLLスケッチ更新を行う確率的カーディナリティ推定拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: HLLサマリー行へ統合するBEFORE/AFTERトリガの発火順を固定し、再帰や更新消失を防ぐこと。
  - 無効化時の挙動とDDLイベント: 集計トリガ無効化でHLLサマリーが陳腐化する影響を記録し、イベントトリガが `ALTER EXTENSION hll` を妨げないこと。
  - 障害時の切り分け: トリガ駆動のHLLマージに起因する書込遅延・失敗・ロールバック連鎖を切り分けること。
- **検証項目**: 検証環境でHLLトリガ有効/無効時の挿入・更新・削除を確認し、発火順・再帰ガード・イベントトリガ下でのDDL正常終了を検証します。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: ensuring BEFORE triggers normalizing localized text run before validation/audit triggers and never re-fire recursively on unchanged values.
  - Disable behavior & DDL events: recording how disabling normalization triggers affects downstream search/sort consistency, and confirming event triggers allow collation-related DDL.
  - Failure troubleshooting: separating locale/encoding errors inside trigger functions from DDL event-trigger blocks.
- **Verification**: Insert accented/mixed-case strings through normalization triggers in staging; verify deterministic firing order, no recursion, and event-trigger compatibility.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: ローカライズ文字列を正規化するBEFOREトリガが検証/監査トリガより先に発火し、無変化値で再帰しないこと。
  - 無効化時の挙動とDDLイベント: 正規化トリガ無効化時の検索・ソート不整合影響を記録し、イベントトリガが照合関連DDLを阻害しないこと。
  - 障害時の切り分け: トリガ関数内のロケール/文字コードエラーとDDLイベントトリガによる拒否を切り分けること。
- **検証項目**: 検証環境で発音記号・大小文字混在文字列を挿入し、発火順の決定性・再帰なし・イベントトリガ互換性を確認します。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: avoiding heavy remote ODBC lookups inside high-frequency row triggers, and ensuring local audit/sync triggers never trigger cascading remote writes.
  - Disable behavior & DDL events: documenting behavior when sync triggers are disabled during ODBC maintenance, and checking event triggers covering `CREATE/ALTER FOREIGN TABLE`.
  - Failure troubleshooting: checking whether insert/update errors originate from remote ODBC calls inside a trigger rather than the base local table.
- **Verification**: Test local DML with ODBC-facing triggers active and disabled in staging, including a simulated remote outage verifying clean error handling.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: 高頻度行トリガ内で重いリモートODBC照会を避け、同期/監査トリガが連鎖的な外部書込を起こさないこと。
  - 無効化時の挙動とDDLイベント: ODBC保守中の同期トリガ無効化時の挙動を明記し、`CREATE/ALTER FOREIGN TABLE` に対するイベントトリガ影響を確認すること。
  - 障害時の切り分け: 挿入/更新エラーがローカル表ではなくトリガ内ODBC通信由来か切り分けること。
- **検証項目**: 検証環境でODBC連携トリガの有効/無効時DMLと外部障害模擬を実施し、安全なエラー処理を確認します。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: confirming event triggers that refresh GraphQL schema caches handle `CREATE/ALTER/DROP` DDL cleanly without recursive DDL loops.
  - Disable behavior & DDL events: documenting stale GraphQL schema symptoms when schema-rebuild event triggers are disabled during bulk migrations.
  - Failure troubleshooting: separating GraphQL mutation failures caused by table triggers from schema-cache event-trigger errors.
- **Verification**: Execute staged table DDL with pg_graphql event triggers enabled and disabled; verify schema rebuild completes cleanly and mutations honor row triggers.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: GraphQLスキーマキャッシュを更新するイベントトリガが `CREATE/ALTER/DROP` DDLで再帰ループを起こさないこと。
  - 無効化時の挙動とDDLイベント: 大量移行中にスキーマ再構築イベントトリガを無効化した際の古いスキーマ残留影響を記録すること。
  - 障害時の切り分け: ミューテーション失敗の原因がテーブルトリガか、スキーマ更新イベントトリガかを切り分けること。
- **検証項目**: 検証環境でpg_graphqlイベントトリガ有効/無効時のDDL実行と、行トリガを伴うミューテーション動作を確認します。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: firing BEFORE triggers that populate encoded hashid columns prior to unique/audit triggers, guarding against recursion on subsequent updates.
  - Disable behavior & DDL events: noting missing/NULL hashids when triggers are disabled during bulk loads, and confirming DDL event triggers allow hashid column/index updates.
  - Failure troubleshooting: checking trigger execution order and salt/alphabet config if newly inserted rows receive NULL or mismatched hashids.
- **Verification**: Insert and update rows in staging with hashid triggers active and disabled; confirm deterministic ID encoding and clean backfill behavior.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: hashid列を埋めるBEFOREトリガを一意/監査トリガより先に発火させ、後続更新時の不要な再帰を防ぐこと。
  - 無効化時の挙動とDDLイベント: 大量投入時にトリガを無効化した場合のNULL/未設定発生を記録し、イベントトリガが列/索引DDLを阻害しないこと。
  - 障害時の切り分け: 新規行のhashidがNULLまたは不一致の場合、トリガ発火順とsalt/alphabet設定を切り分けること。
- **検証項目**: 検証環境でhashidトリガ有効/無効時の挿入・更新を確認し、決定的なID符号化とバックフィル動作を検証します。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: keeping `tsvector` update triggers ordered cleanly before search-audit triggers and scoped to text-column changes (`UPDATE OF`) to avoid needless re-firing.
  - Disable behavior & DDL events: documenting stale full-text indexes when triggers are disabled for bulk imports, and checking event triggers allow text-search configuration DDL.
  - Failure troubleshooting: isolating slow writes caused by jieba tokenization inside triggers versus dictionary/permission errors.
- **Verification**: Test insert/update of Chinese text rows with `tsvector` triggers enabled and disabled; verify search hits update only when relevant columns change.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: `tsvector` 更新トリガを対象列変更時（`UPDATE OF`）に限定し、不要な再発火・再帰を防ぐこと。
  - 無効化時の挙動とDDLイベント: 大量取込でトリガ無効化した際の検索索引陳腐化を記録し、テキスト検索設定DDLがイベントトリガに阻害されないこと。
  - 障害時の切り分け: トリガ内jieba形態素解析による書込遅延と辞書/権限エラーを切り分けること。
- **検証項目**: 検証環境で中国語テキストの挿入・更新をトリガ有効/無効で試し、対象列変更時のみ検索語が更新されることを確認します。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: ensuring BEFORE validation triggers run after payload-normalization triggers and before downstream audit/publishing triggers.
  - Disable behavior & DDL events: warning that disabling validation triggers lets malformed JSON bypass invariants, and verifying event triggers allow constraint/schema updates.
  - Failure troubleshooting: separating schema validation rejections raised in triggers from DDL event-trigger errors or casting failures.
- **Verification**: Test valid/invalid JSON payloads with triggers enabled and disabled in staging, verifying firing order and clear rejection messages.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: 検証BEFOREトリガを正規化トリガの後・監査/配信トリガの前に配置し、発火順を明確にすること。
  - 無効化時の挙動とDDLイベント: 検証トリガ無効化時は不正JSONが通過し得る影響を明記し、制約/スキーマ更新DDLがイベントトリガで妨げられないこと。
  - 障害時の切り分け: トリガ内のスキーマ検証拒否と、型変換エラーやDDLイベントトリガエラーを切り分けること。
- **検証項目**: 検証環境で正負JSONデータをトリガ有効/無効で投入し、発火順と拒否メッセージの明確性を確認します。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: avoiding per-row Parquet file writes inside row triggers (preferring outbox/queue tables), preventing runaway cascading triggers.
  - Disable behavior & DDL events: documenting whether triggers are intentionally bypassed during bulk staging loads, and confirming DDL event triggers allow staging-table rotations.
  - Failure troubleshooting: checking whether bulk-load errors stem from active row triggers or file-I/O failures during queued exports.
- **Verification**: Rehearse a staged Parquet bulk load with normal and disabled trigger profiles; confirm expected downstream row counts and clean DDL rotation.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: 行トリガ内での逐次Parquet書出を避け（キュー/outbox表を活用）、連鎖トリガ暴走を防ぐこと。
  - 無効化時の挙動とDDLイベント: 大量ステージング取込時にトリガをバイパスする手順を明記し、DDLイベントトリガが表ローテーションを妨げないこと。
  - 障害時の切り分け: 大量取込エラーが稼働中の行トリガ由来か、ファイルI/O失敗由来かを切り分けること。
- **検証項目**: 検証環境でトリガ有効/無効条件のParquet大量取込を実施し、後段件数一致とDDLローテーション成功を確認します。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: avoiding expensive multi-row similarity scans inside row-level triggers and guarding against recursive updates on matched records.
  - Disable behavior & DDL events: documenting stale cached similarity flags if triggers are disabled during bulk imports, and checking DDL event-trigger compatibility.
  - Failure troubleshooting: isolating slow writes caused by similarity GUC/function calls inside triggers.
- **Verification**: Test DML latency and firing behavior with similarity triggers enabled vs. disabled in staging; confirm no recursion when updating match flags.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: 行トリガ内での高負荷な複数行類似度走査を避け、一致フラグ更新による再帰をガードすること。
  - 無効化時の挙動とDDLイベント: 大量取込でトリガ無効化した場合のキャッシュ類似度陳腐化を記録し、DDLイベントトリガ互換性を確認すること。
  - 障害時の切り分け: トリガ内の類似度関数/GUC呼び出しに起因する書込遅延を切り分けること。
- **検証項目**: 検証環境で類似度トリガ有効/無効時のDML応答と発火挙動を比較し、再帰なしを確認します。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: using kcache OS CPU/I/O deltas to detect hidden resource overhead caused by heavy or recursive row triggers.
  - Disable behavior & DDL events: noting kcache does not rely on user table triggers, while DDL event triggers should permit extension updates.
  - Failure troubleshooting: comparing kcache deltas before and after disabling a suspect trigger to quantify its real OS cost.
- **Verification**: Capture baseline kcache CPU/I/O deltas during a staged write workload with heavy triggers active vs. disabled.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: 重い行トリガや再帰トリガが生む隠れたOS CPU/I/O負荷をkcache差分で検知すること。
  - 無効化時の挙動とDDLイベント: kcache自体はユーザートリガに依存しないが、DDLイベントトリガが拡張更新を阻害しないこと。
  - 障害時の切り分け: 問題候補トリガの有効/無効前後でkcache差分を比較し、実OSコストを切り分けること。
- **検証項目**: 検証環境で重いトリガ有効/無効時の書込負荷に対するkcache CPU/I/O差分ベースラインを取得します。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: tracking trigger-induced slow DML or DDL event-trigger failures inside snapshot logs and alert pipelines.
  - Disable behavior & DDL events: ensuring DDL event triggers auditing extension/schema changes coexist safely with pg_statsinfo maintenance tasks.
  - Failure troubleshooting: reviewing pg_statsinfo logs and lock/wait snapshots when trigger recursion or event-trigger errors interrupt operations.
- **Verification**: Simulate a failing DDL event trigger and heavy row trigger in staging, confirming pg_statsinfo captures diagnostic evidence cleanly.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: トリガ起因のDML遅延やDDLイベントトリガ失敗をスナップショットログ・アラートで捕捉すること。
  - 無効化時の挙動とDDLイベント: 拡張/スキーマ変更を監査するDDLイベントトリガがpg_statsinfoの保守処理と競合しないこと。
  - 障害時の切り分け: トリガ再帰やイベントトリガエラーで運用が中断した際、pg_statsinfoログと待機スナップショットから原因を追うこと。
- **検証項目**: 検証環境で失敗DDLイベントトリガと高負荷行トリガを再現し、pg_statsinfoで診断情報が取得できることを確認します。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: scoping tokenization triggers to `UPDATE OF` on content columns so metadata updates never re-fire tokenization recursively.
  - Disable behavior & DDL events: documenting stale token columns when triggers are disabled during bulk loads, and verifying DDL event triggers allow tokenizer updates.
  - Failure troubleshooting: separating tokenizer runtime errors inside triggers from DDL event-trigger rejections.
- **Verification**: Test content vs. non-content column updates in staging to confirm selective trigger firing and clean token refresh.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: トークン化トリガを本文列の `UPDATE OF` に限定し、メタデータ更新で不要再発火しないこと。
  - 無効化時の挙動とDDLイベント: 大量取込時のトリガ無効化でトークン列が陳腐化する影響を記録し、イベントトリガが拡張更新を妨げないこと。
  - 障害時の切り分け: トリガ内トークナイザ実行エラーとDDLイベントトリガ拒否を切り分けること。
- **検証項目**: 検証環境で本文列/非本文列の更新を試し、選択的発火とトークン更新の正確性を確認します。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: preferring column `DEFAULT` expressions over triggers for simple UUIDv7 generation; where triggers are used, keeping them first among BEFORE triggers and preventing recursion.
  - Disable behavior & DDL events: noting missing/duplicate ID risks if ID-generating triggers are disabled, and ensuring DDL event triggers allow table/default changes.
  - Failure troubleshooting: checking trigger overwrite rules if imported UUIDv7 values change unexpectedly on insert.
- **Verification**: Test inserting explicit vs. omitted UUIDv7 IDs with trigger/default active and disabled in staging; confirm no unintended overwrite.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: 単純なUUIDv7生成はトリガより列 `DEFAULT` を優先し、トリガ使用時はBEFOREの先頭配置と再帰防止を行うこと。
  - 無効化時の挙動とDDLイベント: ID生成トリガ無効化時の欠落/重複リスクを記録し、DDLイベントトリガがテーブル/デフォルト変更を阻害しないこと。
  - 障害時の切り分け: 取込時に明示したUUIDv7値が書き換わる場合は、トリガの上書き条件を切り分けること。
- **検証項目**: 検証環境でUUIDv7明示/省略挿入をトリガ/デフォルト有効・無効で試し、意図しない上書きがないことを確認します。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: avoiding row-level remote SQLite writes inside local table triggers to prevent file-lock storms and cascading failures.
  - Disable behavior & DDL events: documenting trigger disablement during SQLite maintenance windows, and verifying event triggers handle foreign-table DDL cleanly.
  - Failure troubleshooting: separating SQLite `database is locked` errors raised inside trigger functions from local constraint errors.
- **Verification**: Test local DML with SQLite-referencing triggers active and disabled in staging, including simulated SQLite lock contention.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: ローカル表トリガ内での逐次リモートSQLite書込を避け、ファイルロック競合や連鎖失敗を防ぐこと。
  - 無効化時の挙動とDDLイベント: SQLite保守時のトリガ無効化手順を明記し、イベントトリガが外部表DDLを安全に扱うこと。
  - 障害時の切り分け: トリガ関数内のSQLite `database is locked` エラーとローカル制約エラーを切り分けること。
- **検証項目**: 検証環境でSQLite参照トリガ有効/無効時のローカルDMLと、SQLiteロック競合模擬を確認します。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: queuing embedding refresh jobs from row triggers rather than executing slow vector generation inline, avoiding recursion on embedding updates.
  - Disable behavior & DDL events: noting stale embeddings when queue triggers are disabled during bulk loads, and confirming DDL event triggers permit vector index builds.
  - Failure troubleshooting: isolating slow writes or deadlocks caused by inline embedding/vector-update triggers.
- **Verification**: Test content updates with embedding-queue triggers enabled and disabled in staging; confirm no self-recursion and clean vector index DDL.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: 行トリガ内での低速埋め込み生成を避けてキュー投入に留め、埋め込み更新時の自己再帰を防ぐこと。
  - 無効化時の挙動とDDLイベント: 大量取込時のトリガ無効化による埋め込み陳腐化を記録し、イベントトリガがベクトル索引構築DDLを妨げないこと。
  - 障害時の切り分け: インライン埋め込み/ベクトル更新トリガに起因する書込遅延やデッドロックを切り分けること。
- **検証項目**: 検証環境で埋め込みキュートリガ有効/無効時の更新を試し、自己再帰なしとベクトル索引DDL成功を確認します。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Trigger & event-trigger checks**:
  - Trigger interaction & firing order: restricting Chinese `tsvector` update triggers to relevant text columns (`UPDATE OF`) and ordering them before search-audit triggers.
  - Disable behavior & DDL events: documenting stale Chinese full-text indexes when triggers are disabled for bulk imports, and confirming DDL event triggers permit SCWS config changes.
  - Failure troubleshooting: distinguishing SCWS tokenization errors inside triggers from DDL event-trigger blocks.
- **Verification**: Run Chinese document insert/update tests with triggers enabled and disabled in staging; confirm selective firing and clean dictionary updates.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **トリガー・イベントトリガーの確認観点**:
  - トリガー相互作用・発火順序: 中国語 `tsvector` 更新トリガを対象テキスト列（`UPDATE OF`）に限定し、検索監査トリガより先に配置すること。
  - 無効化時の挙動とDDLイベント: 大量取込でトリガ無効化した際の索引陳腐化を記録し、SCWS設定変更DDLがイベントトリガに阻害されないこと。
  - 障害時の切り分け: トリガ内のSCWS形態素解析エラーとDDLイベントトリガ拒否を切り分けること。
- **検証項目**: 検証環境で中国語文書の挿入・更新をトリガ有効/無効で試し、選択的発火と辞書更新の整合性を確認します。

