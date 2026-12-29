# 正式収録16拡張 LISTEN／NOTIFY・非同期通知確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-listen-notify-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2060`（キーワード一致 0件 / テーマ重複 0件・直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator for HLL sketch rollups.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: emitting only compact bucket IDs in `pg_notify` payloads (never serialized HLL sketches) to stay well within PostgreSQL's notification payload length limit.
  - Commit semantics & missed events: relying on commit-time delivery so rolled-back HLL merges do not alert consumers, and pairing notifications with durable rollup timestamps/queues to handle missed events.
  - Reconnect resubscription: using dedicated session-mode listener connections (not transaction pooling) that re-issue `LISTEN` and reconcile latest bucket state on reconnect.
- **Verification**: Send a staged HLL bucket notification across commit and rollback transactions, simulate a disconnect/reconnect, and verify compact payload handling and catch-up reconciliation.

### JA (`hll-ja`)
- **役割**: HLLスケッチ集計を行う確率的カーディナリティ推定拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: PostgreSQLの通知ペイロード長上限に抵触しないよう、HLLスケッチ本体ではなく軽量なバケットIDのみを送ること。
  - 確定タイミングと取りこぼし対策: コミット確定時のみ配信される前提を活用してロールバック時の誤通知を防ぎ、永続テーブル/時刻管理と併用して取りこぼしを補完すること。
  - 接続断時の再購読: トランザクションプーリングではなく専用セッション接続で `LISTEN` し、再接続時に再購読と最新バケット突合を行うこと。
- **検証項目**: 検証環境でコミット/ロールバック時の通知挙動と切断・再接続を再現し、軽量ペイロード処理と取りこぼし復旧を確認します。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: keeping `pg_notify` payloads as ASCII/UTF-8 canonical keys rather than long localized display text so multibyte byte-length never overflows the payload limit.
  - Commit semantics & missed events: ensuring listeners fetch localized strings from committed rows after notification rather than relying on transient payload prose.
  - Reconnect resubscription: verifying client reconnect logic re-subscribes cleanly and handles locale-independent channel names.
- **Verification**: Test notifications referencing multibyte localized rows in staging across commit/rollback and reconnect, verifying payload byte-size safety and consistent re-reads.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: 多バイト文字のバイト長超過を防ぐため、`pg_notify` には長い表示文ではなく正規キーのみを載せること。
  - 確定タイミングと取りこぼし対策: 通知受信後にコミット済み行から多言語表示を取得し、永続状態と併用して取りこぼしに備えること。
  - 接続断時の再購読: ロケール非依存のチャネル名を用い、再接続後に確実に再購読すること。
- **検証項目**: 検証環境で多バイト文字行を参照する通知をコミット/ロールバック/再接続で確認し、ペイロード長安全性と整合読込を検証します。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: noting remote ODBC data changes do not automatically emit PostgreSQL `NOTIFY` events; send compact sync-job IDs locally after mirror refreshes.
  - Commit semantics & missed events: emitting `NOTIFY` only after local staging/mirror commit completes, backed by a durable sync log so missed notifications can be replayed.
  - Reconnect resubscription: keeping listener connections separate from ODBC worker sessions and re-subscribing automatically after disconnects.
- **Verification**: Test local `NOTIFY` emission after a staged ODBC sync commit (and verify silence on rollback), plus listener reconnect catch-up.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: リモートODBC側の変更は自動で `NOTIFY` を発火しないため、ローカルミラー更新後に軽量な同期IDのみ通知すること。
  - 確定タイミングと取りこぼし対策: ローカル確定後に通知し、取りこぼしに備えて永続的な同期ログを併用すること。
  - 接続断時の再購読: 購読接続をODBC作業セッションと分離し、切断時は自動再購読と差分再確認を行うこと。
- **検証項目**: 検証環境でODBC同期コミット時のみ通知が飛ぶこと（ロールバック時は非送信）と再接続後の追いつきを確認します。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: sending compact entity IDs/types via `pg_notify` to trigger GraphQL cache invalidation or subscription fan-out instead of embedding full GraphQL response documents.
  - Commit semantics & missed events: ensuring listeners invalidate caches only on committed mutations and reconcile missed changes via updated-at polling or durable event tables.
  - Reconnect resubscription: using dedicated session connections for listeners (separate from pooled GraphQL request connections) with automatic resubscription.
- **Verification**: Run GraphQL mutations in staging across commit and rollback paths, confirming listeners receive compact notifications and recover cleanly after disconnect.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: GraphQL応答全体ではなく軽量なエンティティID/種別を `pg_notify` へ載せ、キャッシュ無効化や購読配信のトリガに使うこと。
  - 確定タイミングと取りこぼし対策: コミット確定済みの更新時のみ通知し、取りこぼし対策として更新時刻ポーリングや永続イベント表を併用すること。
  - 接続断時の再購読: プール接続のGraphQL要求と購読接続を分離し、切断時は自動再購読と状態追いつきを行うこと。
- **検証項目**: 検証環境でGraphQL更新のコミット/ロールバックと切断再接続を再現し、軽量通知と復旧動作を確認します。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: using short encoded hashids or raw integer IDs inside compact `pg_notify` payloads to stay well below payload size limits.
  - Commit semantics & missed events: avoiding duplicate/phantom work on rolled-back inserts by emitting notifications only inside the committing transaction and keeping a durable queue/table.
  - Reconnect resubscription: confirming listener processes re-issue `LISTEN` on reconnect and decode IDs with matching salt/alphabet settings.
- **Verification**: Emit notifications carrying sample hashids in staging across commit/rollback and reconnect, verifying clean decode and zero missed updates.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: ペイロード上限内に十分収めるため、`pg_notify` には短いhashidまたは整数IDのみを載せること。
  - 確定タイミングと取りこぼし対策: ロールバック時の誤処理を防ぎ、永続キュー/表と併用して取りこぼしを補完すること。
  - 接続断時の再購読: 再接続後に `LISTEN` を再実行し、同一salt/alphabet設定で復号できること。
- **検証項目**: 検証環境でhashid通知のコミット/ロールバック/再接続を確認し、正常復号と取りこぼし補償を検証します。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: sending only document IDs in `pg_notify` payloads rather than segmented Chinese text or `tsvector` output.
  - Commit semantics & missed events: notifying downstream search indexers only after committed Chinese document writes, backed by a durable dirty-document table for missed events.
  - Reconnect resubscription: re-subscribing listener workers on disconnect and scanning unindexed documents since the last checkpoint.
- **Verification**: Simulate Chinese document commits, rollbacks, and listener disconnects in staging; confirm indexers process compact notifications and catch up cleanly.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: 分割済み中国語本文や `tsvector` ではなく文書IDのみを `pg_notify` へ送ること。
  - 確定タイミングと取りこぼし対策: コミット後の文書更新のみ通知し、永続的な未処理文書表で取りこぼしを救済すること。
  - 接続断時の再購読: 再接続時に再購読し、最終チェックポイント以降の未索引文書を追いつき処理すること。
- **検証項目**: 検証環境で中国語文書のコミット/ロールバック/購読切断を再現し、軽量通知と追いつき処理を確認します。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: avoiding embedding full validated JSON payloads inside `pg_notify`; emit compact record IDs/schema tags instead.
  - Commit semantics & missed events: verifying rejected/invalid JSON transactions never send notifications, and backing async consumers with durable tables.
  - Reconnect resubscription: configuring listener reconnect loops to re-issue `LISTEN` and fetch any missed validated rows.
- **Verification**: Test valid and schema-rejected JSON writes in staging; confirm invalid writes emit zero notifications and listeners recover on reconnect.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: 検証済みJSON全体ではなく軽量なレコードID/スキーマタグを `pg_notify` で送ること。
  - 確定タイミングと取りこぼし対策: 検証拒否・ロールバック時は通知されないことを確認し、永続表で取りこぼしを補うこと。
  - 接続断時の再購読: 切断時に `LISTEN` を再発行し、未処理の検証済み行を追いつき取得すること。
- **検証項目**: 検証環境で正常/検証拒否JSONを投入し、拒否時の非通知と再接続復旧を確認します。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: using `pg_notify` to transmit compact batch/job identifiers signaling Parquet export/import completion rather than embedding file contents.
  - Commit semantics & missed events: firing completion notifications only after the job status row commits, paired with durable job tables for recovery.
  - Reconnect resubscription: ensuring downstream orchestrators re-subscribe after reconnect and scan pending jobs.
- **Verification**: Rehearse a staged Parquet job emitting a completion notification; test rollback silence and orchestrator catch-up after disconnect.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: ファイル内容ではなく、入出力完了を示す軽量バッチ/ジョブIDのみを `pg_notify` で送ること。
  - 確定タイミングと取りこぼし対策: ジョブ状態行のコミット確定後に通知し、永続ジョブ表で取りこぼしを補うこと。
  - 接続断時の再購読: 後段オーケストレータが再接続後に再購読し、未処理ジョブを再走査すること。
- **検証項目**: 検証環境でParquetジョブ完了通知・ロールバック非送信・切断後の追いつき動作を確認します。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: notifying async similarity workers with compact record IDs instead of raw strings or large candidate lists.
  - Commit semantics & missed events: keeping notification triggers tied to committed updates and backed by a durable work queue table.
  - Reconnect resubscription: re-subscribing similarity workers after disconnects and scanning unqueued/pending rows.
- **Verification**: Test staged similarity-job notifications across commit/rollback and worker disconnect/reconnect.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: 原文文字列や大きな候補リストではなく軽量なレコードIDを非同期ワーカーへ通知すること。
  - 確定タイミングと取りこぼし対策: コミット確定更新に連動させ、永続キュー表を併用して取りこぼしを防ぐこと。
  - 接続断時の再購読: 切断後に再購読し、未処理行を追いつき処理すること。
- **検証項目**: 検証環境で類似度ジョブ通知のコミット/ロールバックとワーカー再接続を確認します。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: emitting compact alert/snapshot identifiers via `pg_notify` when external collectors detect kcache anomalies (never dumping large query texts in payloads).
  - Commit semantics & missed events: pairing anomaly notifications with persisted snapshot history so dropped alerts can still be audited.
  - Reconnect resubscription: ensuring monitoring alert listeners run on dedicated session connections and resubscribe on reconnect.
- **Verification**: Trigger a test alert notification referencing a staged kcache snapshot, verifying compact payload size and listener reconnect recovery.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: kcache異常検知時は長いクエリ文ではなく軽量なアラート/スナップショットIDのみを通知すること。
  - 確定タイミングと取りこぼし対策: 永続スナップショット履歴と併用し、通知取りこぼし時も監査可能にすること。
  - 接続断時の再購読: 監視リスナを専用セッション接続で動かし、切断時は自動再購読すること。
- **検証項目**: 検証環境でkcacheスナップショット参照のテスト通知を発火し、ペイロード長と再接続復旧を確認します。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: sending compact snapshot-ID or alert-code notifications via `pg_notify` rather than full report payloads.
  - Commit semantics & missed events: persisting alerts in monitoring tables so missed async notifications never cause silent blind spots.
  - Reconnect resubscription: monitoring listener health and verifying automatic `LISTEN` re-issue after PostgreSQL restart or network blip.
- **Verification**: Simulate a snapshot-ready notification and listener restart in staging; confirm missed events are reconciled from persisted snapshot tables.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: レポート全体ではなく軽量なスナップショットID・アラートコードのみ通知すること。
  - 確定タイミングと取りこぼし対策: アラートを監視テーブルへ永続化し、通知欠落による監視盲点を防ぐこと。
  - 接続断時の再購読: 再起動や瞬断後に自動再購読し、リスナ健全性を監視すること。
- **検証項目**: 検証環境でスナップショット完了通知とリスナ再起動を再現し、永続表からの取りこぼし補完を確認します。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: passing only document IDs in `pg_notify` payloads rather than serialized token arrays.
  - Commit semantics & missed events: emitting notifications only after committed document edits, backed by a durable tokenization queue.
  - Reconnect resubscription: re-subscribing tokenization workers on reconnect and polling un-tokenized documents.
- **Verification**: Run staged document commits, rollbacks, and worker reconnects to confirm compact payloads and complete catch-up.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: シリアライズ済みトークン配列ではなく文書IDのみを `pg_notify` で送ること。
  - 確定タイミングと取りこぼし対策: コミット後の文書編集のみ通知し、永続トークン化キューで取りこぼしを防ぐこと。
  - 接続断時の再購読: 再接続時に再購読し、未処理文書をポーリング補完すること。
- **検証項目**: 検証環境で文書コミット/ロールバック/ワーカー再接続を試し、軽量ペイロードと追いつきを確認します。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: using compact UUIDv7 string identifiers as `pg_notify` payloads to stay minimal while preserving event ordering cues.
  - Commit semantics & missed events: remembering rolled-back UUIDv7 inserts do not notify, and backing listeners with durable cursor tables for replay.
  - Reconnect resubscription: re-subscribing listeners on disconnect and catching up from the last processed UUIDv7/timestamp cursor.
- **Verification**: Emit test notifications with UUIDv7 payloads across commit/rollback and reconnect, verifying cursor-based catch-up.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: 軽量かつ順序手がかりを持つUUIDv7文字列のみを `pg_notify` ペイロードへ載せること。
  - 確定タイミングと取りこぼし対策: ロールバック時は通知されない前提を活かし、永続カーソル表でリプレイ可能にすること。
  - 接続断時の再購読: 切断後の再購読時に最終処理UUIDv7/時刻カーソルから追いつくこと。
- **検証項目**: 検証環境でUUIDv7通知のコミット/ロールバック/再接続を実行し、カーソル追いつきを確認します。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: noting direct edits to SQLite files never fire PostgreSQL `NOTIFY`; emit compact local sync IDs only after staging imports commit.
  - Commit semantics & missed events: pairing local `NOTIFY` triggers with a durable sync-status table so dropped events can be replayed.
  - Reconnect resubscription: isolating listener sessions from SQLite FDW queries and re-subscribing automatically after disconnects.
- **Verification**: Verify `NOTIFY` fires only after committed local mirror updates (not on rollback) and confirm reconnect catch-up.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: SQLiteファイルへの直接更新は `NOTIFY` を発火しないため、ローカル取込確定後に軽量同期IDのみ通知すること。
  - 確定タイミングと取りこぼし対策: 永続的な同期状態表を併用し、通知取りこぼしをリプレイ可能にすること。
  - 接続断時の再購読: 購読セッションをFDW照会と分離し、切断時に自動再購読すること。
- **検証項目**: 検証環境でローカルミラー確定時のみ `NOTIFY` が飛ぶことと再接続後の追いつきを確認します。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: sending compact record/embedding-job IDs via `pg_notify` (never raw float vectors) to trigger async embedding workers.
  - Commit semantics & missed events: firing notifications only on committed source updates, backed by a durable embedding-queue table.
  - Reconnect resubscription: re-subscribing embedding workers on reconnect and draining pending rows since the last checkpoint.
- **Verification**: Test embedding-job notifications across commit/rollback and worker disconnect/reconnect in staging.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: 生の浮動小数ベクトルではなく軽量なレコード/埋め込みジョブIDのみを `pg_notify` で送ること。
  - 確定タイミングと取りこぼし対策: コミット確定済みの更新時のみ通知し、永続埋め込みキュー表で取りこぼしを防ぐこと。
  - 接続断時の再購読: 再接続後に再購読し、最終チェックポイント以降の未処理行を消化すること。
- **検証項目**: 検証環境で埋め込みジョブ通知のコミット/ロールバック/ワーカー再接続を確認します。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **LISTEN/NOTIFY & async notification checks**:
  - Interaction & payload limit: emitting only document IDs in `pg_notify` payloads rather than segmented Chinese text or `tsvector` values.
  - Commit semantics & missed events: notifying indexers only after committed Chinese text updates, backed by a durable dirty-record table.
  - Reconnect resubscription: re-subscribing on reconnect and catching up any missed Chinese document updates.
- **Verification**: Simulate Chinese document commits, rollbacks, and listener reconnects in staging; confirm compact payloads and complete catch-up.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **LISTEN／NOTIFY・非同期通知の確認観点**:
  - 相互作用とペイロード上限: 分割済み中国語テキストや `tsvector` ではなく文書IDのみを `pg_notify` へ送ること。
  - 確定タイミングと取りこぼし対策: コミット後の更新のみ通知し、永続未処理表で取りこぼしを救済すること。
  - 接続断時の再購読: 再接続後に再購読し、未反映の中国語文書更新を追いつき処理すること。
- **検証項目**: 検証環境で中国語文書のコミット/ロールバック/再接続を再現し、軽量ペイロードと追いつきを確認します。

