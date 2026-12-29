# 正式収録16拡張 拡張機能バージョン更新手順確認カード（EN/JA 32単位）

- ステータス: `PRE_PUBLICATION_DRAFT`（staging ドラフト / 未公開）
- 作成者表記: `GeminiアプリTask担当`（`Gemini App Task`）
- ブランチ: `rehearsal/approved-16-extension-upgrade-procedure-cards-en-ja-v1`
- 重複確認範囲: `#1945`〜`#2052`（テーマ重複 0件 / 拡張機能自体のバージョン更新手順に特化して直接作成）
- 構成: `ready EN 16 / JA 16`（計 32 単位）、`placeholder 0`
- 方針: 事実でない版数・URL・連絡先や未確定の固定数値は含めていません。

---

## hll (`2.21`, PG18)

### EN (`hll-en`)
- **Role**: Probabilistic cardinality estimator storing HLL sketches in tables.
- **Version upgrade procedure checks**:
  - Pre/post version check: record installed extension version (`pg_extension`) and available target version (`pg_available_extension_versions`) before and after replacing binaries and running `ALTER EXTENSION hll UPDATE`.
  - Update script & dependency impact: confirm matching `hll--<old>--<new>.sql` upgrade path exists; review existing HLL columns, views, aggregates, and stored sketch binary format compatibility.
  - Restart & rollback: check whether the binary replacement requires a PostgreSQL restart/library reload, confirm snapshot backup before updating (since SQL-level downgrade scripts are typically absent), and verify sketch read/union behavior after rollback or upgrade.
- **Pre/post upgrade verification**: Before updating, capture baseline sketch counts, unions, and query plans on a test copy. After updating, confirm `extversion` matches target, existing sketches decode cleanly, and new inserts/merges succeed.
- **Failure troubleshooting**: If `ALTER EXTENSION hll UPDATE` fails or sketches error on read, check for missing intermediate SQL upgrade scripts, mismatched DLL/control files vs. `pg_extension`, or stale backend sessions holding the old shared library.

### JA (`hll-ja`)
- **役割**: HLLスケッチをテーブルに保持する確率的カーディナリティ推定拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: バイナリ入替と `ALTER EXTENSION hll UPDATE` の前後で `pg_extension` と `pg_available_extension_versions` の版数を記録すること。
  - 更新スクリプトと依存影響: 必要な `hll--<old>--<new>.sql` 更新経路の有無・適用順を確認し、既存のHLL列・ビュー・集約・保存済みスケッチ形式への影響を確認すること。
  - 再起動要否と切り戻し: 共有ライブラリ入替に伴うPostgreSQL再起動要否を確認し、ダウングレードスクリプト非提供を前提に更新前バックアップを確保した上で、切り戻し手順を事前確認すること。
- **更新前後の検証項目**: 更新前に検証コピーで既存スケッチ件数・和集合・実行計画を記録し、更新後に `extversion` 一致、既存スケッチの復号、新規挿入/マージ成功を確認します。
- **更新失敗時の切り分け**: 更新や読込が失敗した場合は、中間SQL更新スクリプト欠落、DLL/controlファイルと `pg_extension` の版ずれ、旧ライブラリを保持したままの既存バックエンドセッションを切り分けます。

## icu_ext (`1.11.0`, PG18)

### EN (`icu_ext-en`)
- **Role**: ICU-based internationalization and collation/formatting helper extension.
- **Version upgrade procedure checks**:
  - Pre/post version check: capture `pg_extension` version, available versions, and installed ICU library linkage before and after executing `ALTER EXTENSION icu_ext UPDATE`.
  - Update script & dependency impact: confirm sequential upgrade scripts exist; verify dependent views, functions, and any indexes/constraints referencing icu_ext collations or helpers.
  - Restart & rollback: check whether shared library replacement requires restarting PostgreSQL; document backup-based rollback because extension SQL downgrades are generally unavailable.
- **Pre/post upgrade verification**: Test collation sorting, formatting, and dependent index lookups before and after upgrading in staging; verify `extversion` matches target.
- **Failure troubleshooting**: If upgrade errors or collation mismatches appear, check missing upgrade path scripts, stale backend sessions with old libraries, and index consistency on text columns.

### JA (`icu_ext-ja`)
- **役割**: ICUベースの国際化・照合順序・書式整形補助拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: `ALTER EXTENSION icu_ext UPDATE` 実行前後で `pg_extension`・利用可能版数・ICUライブラリ連携を確認すること。
  - 更新スクリプトと依存影響: 連続した更新スクリプトの有無を確認し、依存ビュー・関数・照合順序利用インデックス/制約への影響を把握すること。
  - 再起動要否と切り戻し: 共有ライブラリ入替に伴う再起動要否を確認し、ダウングレード非対応を前提にバックアップベースの切り戻し手順を用意すること。
- **更新前後の検証項目**: 検証環境で更新前後の照合ソート・書式整形・依存インデックス検索を比較し、`extversion` の一致を確認します。
- **更新失敗時の切り分け**: 更新失敗や照合不一致が出た場合は、更新スクリプト欠落、旧ライブラリ保持セッション、テキスト列インデックス整合性を切り分けます。

## odbc_fdw (`0.5.2.3 (rev 2)`, PG15-19)

### EN (`odbc_fdw-en`)
- **Role**: Foreign data wrapper for querying external ODBC data sources.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version, control-file default version, and packaged revision label before and after updating binaries and running `ALTER EXTENSION odbc_fdw UPDATE`.
  - Update script & dependency impact: verify update script presence (or whether binary-only revision replacement applies); inspect existing foreign servers, user mappings, and foreign tables for option changes.
  - Restart & rollback: confirm whether active sessions must disconnect or PostgreSQL must restart to load the new library, and prepare binary+metadata backup rollback steps.
- **Pre/post upgrade verification**: Run read/filter smoke checks against a staged foreign table before and after updating; verify `extversion`, option parsing, and ODBC driver connectivity.
- **Failure troubleshooting**: If foreign table queries fail after update, check for mismatched DLL vs. control/SQL files, changed foreign-server options, or cached old library handles in long-lived sessions.

### JA (`odbc_fdw-ja`)
- **役割**: 外部ODBCデータソースを照会するための外部データラッパー拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: バイナリ更新・`ALTER EXTENSION odbc_fdw UPDATE` 前後で `pg_extension` 版数・control既定版・リビジョン表記を記録すること。
  - 更新スクリプトと依存影響: SQL更新スクリプト有無（またはバイナリのみの改訂入替か）を確認し、既存外部サーバー・ユーザーマッピング・外部テーブルのオプション影響を確認すること。
  - 再起動要否と切り戻し: 新ライブラリ読込のためのセッション再接続または再起動要否を確認し、旧バイナリ・メタデータ復元による切り戻し手順を用意すること。
- **更新前後の検証項目**: 検証用外部テーブルで更新前後の読込・条件検索スモーク確認を行い、`extversion`・オプション解析・ODBCドライバ接続を確認します。
- **更新失敗時の切り分け**: 更新後に外部テーブル照会が失敗する場合は、DLLとcontrol/SQLファイルの不一致、外部サーバーオプション変更、長時間セッションに残る旧ライブラリを切り分けます。

## pg_graphql (`1.6.3`, PG15-18)

### EN (`pg_graphql-en`)
- **Role**: GraphQL API layer exposing PostgreSQL tables, functions, and filters.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version and available upgrade targets before and after running `ALTER EXTENSION pg_graphql UPDATE`.
  - Update script & dependency impact: verify sequential SQL update scripts exist; check generated GraphQL schema introspection, exposed views/functions, and client query compatibility.
  - Restart & rollback: verify if library reload/restart is needed and ensure database backup/restore rollback procedure is ready before applying schema-level updates.
- **Pre/post upgrade verification**: Compare GraphQL introspection output and sample read/mutation queries before and after upgrade in staging; confirm `extversion` matches target.
- **Failure troubleshooting**: If upgrade or GraphQL queries fail, inspect missing intermediate update scripts, changed schema directives/types, and cached prepared/old-library sessions.

### JA (`pg_graphql-ja`)
- **役割**: PostgreSQLテーブル・関数・フィルタを公開するGraphQL APIレイヤー拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: `ALTER EXTENSION pg_graphql UPDATE` 前後で `pg_extension` 版数と利用可能な更新対象版を記録すること。
  - 更新スクリプトと依存影響: 連続SQL更新スクリプト有無を確認し、GraphQLイントロスペクション結果・公開ビュー/関数・クライアントクエリへの影響を確認すること。
  - 再起動要否と切り戻し: ライブラリ再読込/再起動要否を確認し、更新前にデータベースバックアップからの切り戻し手順を確保すること。
- **更新前後の検証項目**: 検証環境で更新前後のGraphQLイントロスペクションと代表読込/更新クエリを比較し、`extversion` 一致を確認します。
- **更新失敗時の切り分け**: 更新やGraphQL照会が失敗した場合は、中間更新スクリプト欠落、スキーマ型/ディレクティブ変更、旧ライブラリを保持するセッションを切り分けます。

## pg_hashids (`1.2.1`, PG18)

### EN (`pg_hashids-en`)
- **Role**: Reversible short-ID encoding extension for integer identifiers.
- **Version upgrade procedure checks**:
  - Pre/post version check: verify `pg_extension` and available extension versions before and after updating binaries and running `ALTER EXTENSION pg_hashids UPDATE`.
  - Update script & dependency impact: confirm whether SQL upgrade scripts exist for the step; check dependent generated columns, functions, defaults, and indexes calling encode/decode routines.
  - Restart & rollback: confirm library reload/restart requirement and ensure backup rollback covers both binaries and any metadata changes.
- **Pre/post upgrade verification**: Round-trip encode/decode known integer IDs (with active salt/alphabet settings) before and after update; confirm identical output strings and `extversion`.
- **Failure troubleshooting**: If encode/decode fails or outputs shift after updating, check control/SQL vs. DLL version alignment, stale sessions, and salt/alphabet argument signatures.

### JA (`pg_hashids-ja`)
- **役割**: 整数識別子を可逆的な短縮IDへ符号化する拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: バイナリ更新・`ALTER EXTENSION pg_hashids UPDATE` 前後で `pg_extension` と利用可能版数を確認すること。
  - 更新スクリプトと依存影響: 該当ステップのSQL更新スクリプト有無を確認し、encode/decodeを呼ぶ生成列・関数・デフォルト・インデックスへの影響を確認すること。
  - 再起動要否と切り戻し: ライブラリ再読込/再起動要否を確認し、旧バイナリとメタデータ双方の切り戻し手順を用意すること。
- **更新前後の検証項目**: 更新前後で既知整数IDの符号化・復号（現行salt/alphabet設定）を往復確認し、出力文字列と `extversion` の一致を検証します。
- **更新失敗時の切り分け**: 更新後に符号化/復号が失敗・出力変化した場合は、control/SQLとDLLの版整合、古いセッション残留、引数シグネチャ差異を切り分けます。

## pg_jieba (`2.0.1`, PG15-19)

### EN (`pg_jieba-en`)
- **Role**: Chinese full-text segmentation extension for PostgreSQL.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version, available versions, and installed dictionary files before and after `ALTER EXTENSION pg_jieba UPDATE`.
  - Update script & dependency impact: verify SQL upgrade script path; review dependent text-search configurations, `tsvector` columns, triggers, and GIN/GiST indexes (noting dictionary changes may require re-indexing).
  - Restart & rollback: check whether shared library replacement requires restart and preserve previous binaries/dictionaries and DB backup for rollback.
- **Pre/post upgrade verification**: Compare sample Chinese tokenization outputs and full-text search hits before and after updating in staging; confirm `extversion` and dictionary loading.
- **Failure troubleshooting**: If upgrade or tokenization fails, inspect dictionary file paths/permissions, missing update scripts, stale sessions, and whether existing `tsvector` indexes need refresh.

### JA (`pg_jieba-ja`)
- **役割**: PostgreSQL向け中国語全文形態素解析拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: `ALTER EXTENSION pg_jieba UPDATE` 前後で `pg_extension` 版数・利用可能版数・辞書ファイル配置を確認すること。
  - 更新スクリプトと依存影響: SQL更新スクリプト経路を確認し、依存テキスト検索設定・`tsvector` 列・トリガ・GIN/GiST索引（辞書変更時の再索引要否含む）を確認すること。
  - 再起動要否と切り戻し: 共有ライブラリ入替の再起動要否を確認し、切り戻し用に旧バイナリ・辞書・DBバックアップを保管すること。
- **更新前後の検証項目**: 検証環境で更新前後の中国語形態素解析出力と全文検索ヒットを比較し、`extversion` 一致と辞書読込成功を確認します。
- **更新失敗時の切り分け**: 更新や分割が失敗した場合は、辞書ファイル配置/権限、更新スクリプト欠落、旧ライブラリ保持セッション、既存 `tsvector` 再索引要否を切り分けます。

## pg_jsonschema (`0.3.4`, PG15-18)

### EN (`pg_jsonschema-en`)
- **Role**: JSON Schema validation extension for JSON and JSONB payloads.
- **Version upgrade procedure checks**:
  - Pre/post version check: capture `pg_extension` version and available targets before and after replacing binaries and running `ALTER EXTENSION pg_jsonschema UPDATE`.
  - Update script & dependency impact: verify SQL update script chain; inspect existing CHECK constraints and functions calling schema validation functions against current stored rows.
  - Restart & rollback: check library reload/restart requirement and ensure backup-based rollback is documented since SQL downgrades are generally unavailable.
- **Pre/post upgrade verification**: Run positive and negative JSON Schema validation fixtures before and after updating in staging; verify existing table constraints and `extversion`.
- **Failure troubleshooting**: If updates fail or previously valid payloads reject, check missing intermediate SQL scripts, library/control version mismatch, and validator strictness changes.

### JA (`pg_jsonschema-ja`)
- **役割**: JSON / JSONBデータに対するJSON Schema検証拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: バイナリ入替と `ALTER EXTENSION pg_jsonschema UPDATE` 前後で `pg_extension` 版数と利用可能対象を記録すること。
  - 更新スクリプトと依存影響: SQL更新スクリプト連鎖を確認し、既存のCHECK制約・検証関数利用処理と保存済み行への影響を確認すること。
  - 再起動要否と切り戻し: ライブラリ再読込/再起動要否を確認し、ダウングレード非対応を前提にバックアップベースの切り戻し手順を整備すること。
- **更新前後の検証項目**: 検証環境で更新前後の正負JSON Schemaテストデータを検証し、既存テーブル制約と `extversion` の一致を確認します。
- **更新失敗時の切り分け**: 更新失敗や従来正常データの拒否が出た場合は、中間SQLスクリプト欠落、ライブラリ/control版ずれ、検証厳密化の影響を切り分けます。

## pg_parquet (`0.6.2`, PG18)

### EN (`pg_parquet-en`)
- **Role**: Parquet file import/export extension using Apache Arrow/Parquet I/O.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version and available upgrade paths before and after replacing binaries and running `ALTER EXTENSION pg_parquet UPDATE`.
  - Update script & dependency impact: confirm matching SQL update scripts exist; check scheduled export/import jobs, COPY options, and Parquet schema compatibility for existing downstream consumers.
  - Restart & rollback: verify whether PostgreSQL restart is required to reload the updated shared library, and keep previous binaries plus DB backup for rollback.
- **Pre/post upgrade verification**: Execute a round-trip Parquet export and re-import on a sample table before and after updating in staging; verify `extversion`, row counts, and type parity.
- **Failure troubleshooting**: If update or Parquet I/O fails, check for missing update scripts, changed COPY option signatures, mismatched DLL/control versions, or stale backend sessions.

### JA (`pg_parquet-ja`)
- **役割**: Apache Arrow/Parquet I/Oを用いてParquetファイルを入出力する拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: バイナリ入替と `ALTER EXTENSION pg_parquet UPDATE` 前後で `pg_extension` 版数と更新経路を記録すること。
  - 更新スクリプトと依存影響: 対応するSQL更新スクリプト有無を確認し、定期入出力ジョブ・COPYオプション・後段消費側のParquetスキーマ互換性を確認すること。
  - 再起動要否と切り戻し: 共有ライブラリ再読込のための再起動要否を確認し、切り戻し用に旧バイナリとDBバックアップを保持すること。
- **更新前後の検証項目**: 検証環境で更新前後にサンプル表のParquet書出・再読込を実施し、`extversion`・件数・型一致を確認します。
- **更新失敗時の切り分け**: 更新やParquet入出力が失敗した場合は、更新スクリプト欠落、COPYオプション変更、DLL/control版ずれ、旧ライブラリ保持セッションを切り分けます。

## pg_similarity (`1.0`, PG15-19)

### EN (`pg_similarity-en`)
- **Role**: String and token similarity scoring extension supporting multiple algorithms.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version and available versions before and after updating binaries and running `ALTER EXTENSION pg_similarity UPDATE`.
  - Update script & dependency impact: check whether an SQL upgrade script exists for the version transition; review dependent views, operators, and custom GUC parameters used in queries.
  - Restart & rollback: confirm whether shared library replacement requires a restart and ensure prior binaries plus DB backup remain available for rollback.
- **Pre/post upgrade verification**: Compare sample similarity scores and operator results before and after updating in staging; confirm `extversion` matches target.
- **Failure troubleshooting**: If upgrade or scoring queries fail, check missing update scripts, changed operator/GUC definitions, DLL/control mismatch, or stale sessions.

### JA (`pg_similarity-ja`)
- **役割**: 複数アルゴリズムに対応する文字列・トークン類似度スコア拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: バイナリ更新・`ALTER EXTENSION pg_similarity UPDATE` 前後で `pg_extension` 版数と利用可能版数を記録すること。
  - 更新スクリプトと依存影響: 版遷移用SQL更新スクリプトの有無を確認し、依存ビュー・演算子・クエリ利用GUCパラメータへの影響を確認すること。
  - 再起動要否と切り戻し: 共有ライブラリ入替に伴う再起動要否を確認し、切り戻し用の旧バイナリとDBバックアップを確保すること。
- **更新前後の検証項目**: 検証環境で更新前後の代表類似度スコアと演算子結果を比較し、`extversion` の一致を確認します。
- **更新失敗時の切り分け**: 更新やスコア計算が失敗した場合は、更新スクリプト欠落、演算子/GUC定義変更、DLL/control不一致、古いセッション残留を切り分けます。

## pg_stat_kcache (`2.3.2`, PG15-19)

### EN (`pg_stat_kcache-en`)
- **Role**: OS-level CPU and I/O resource statistics extension paired with query tracking.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version, `shared_preload_libraries` status, and available targets before and after `ALTER EXTENSION pg_stat_kcache UPDATE`.
  - Update script & dependency impact: verify sequential SQL upgrade scripts exist and confirm compatibility with `pg_stat_statements` and monitoring dashboards querying kcache views.
  - Restart & rollback: note that replacing a `shared_preload_libraries` module typically requires a PostgreSQL restart; preserve prior binaries and snapshot baselines for rollback.
- **Pre/post upgrade verification**: After restart and update in staging, verify `extversion`, check view columns against monitoring collectors, and confirm fresh OS CPU/I/O deltas increment.
- **Failure troubleshooting**: If kcache fails to load or views break, inspect startup logs for preload/version mismatch, verify `pg_stat_statements` load order, and check missing SQL update scripts.

### JA (`pg_stat_kcache-ja`)
- **役割**: クエリ追跡と組み合わせてOSレベルのCPU・I/O統計を取得する拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: `ALTER EXTENSION pg_stat_kcache UPDATE` 前後で `pg_extension` 版数・`shared_preload_libraries` 設定・利用可能版数を記録すること。
  - 更新スクリプトと依存影響: 連続SQL更新スクリプトの有無を確認し、`pg_stat_statements` やkcacheビュー参照監視ダッシュボードとの互換性を確認すること。
  - 再起動要否と切り戻し: `shared_preload_libraries` 対象モジュールの入替は原則PostgreSQL再起動が必要なため、旧バイナリと手順を事前に確保すること。
- **更新前後の検証項目**: 検証環境で再起動・更新後に `extversion` 一致、監視コレクタ参照列整合、新規OS CPU/I/O差分の増加を確認します。
- **更新失敗時の切り分け**: 起動失敗やビュー破損が起きた場合は、起動ログのpreload/版不一致、`pg_stat_statements` 読込順、SQL更新スクリプト欠落を切り分けます。

## pg_statsinfo (`18.0`, PG18)

### EN (`pg_statsinfo-en`)
- **Role**: PostgreSQL instance monitoring, snapshot, and activity reporting extension.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version, `shared_preload_libraries` configuration, and repository schema state before and after upgrading.
  - Update script & dependency impact: confirm SQL update scripts and repository migration steps exist; verify agent/collector processes, alert configs, and existing snapshot history tables.
  - Restart & rollback: plan PostgreSQL restart (for preloaded library replacement) inside a maintenance window, keeping full backup of binaries, configs, and repository tables for rollback.
- **Pre/post upgrade verification**: In staging, restart with updated binaries, execute upgrade scripts, confirm snapshot collection resumes cleanly, and verify historical snapshots remain readable.
- **Failure troubleshooting**: If snapshots stop or server startup errors occur, check preload library version logs, repository migration completion, and collector configuration compatibility.

### JA (`pg_statsinfo-ja`)
- **役割**: PostgreSQLインスタンスの監視・スナップショット・稼働レポート拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: 更新前後で `pg_extension` 版数・`shared_preload_libraries` 設定・リポジトリスキーマ状態を記録すること。
  - 更新スクリプトと依存影響: SQL更新スクリプト・リポジトリ移行手順の有無を確認し、コレクタ処理・アラート設定・既存スナップショット履歴表への影響を確認すること。
  - 再起動要否と切り戻し: preloadライブラリ入替に伴うPostgreSQL再起動を保守枠に組み込み、旧バイナリ・設定・リポジトリ表バックアップで切り戻し可能にすること。
- **更新前後の検証項目**: 検証環境で更新バイナリ再起動と更新スクリプト適用後、スナップショット収集再開と過去履歴の参照可否を確認します。
- **更新失敗時の切り分け**: スナップショット停止や起動エラーが出た場合は、起動ログのpreload版不一致、リポジトリ移行完了有無、コレクタ設定互換性を切り分けます。

## pg_tokenizer (`0.1.1`, PG15-18)

### EN (`pg_tokenizer-en`)
- **Role**: Text tokenization extension preparing document tokens for search pipelines.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version and available upgrade paths before and after replacing binaries and running `ALTER EXTENSION pg_tokenizer UPDATE`.
  - Update script & dependency impact: verify SQL update script availability; check dependent tokenizers, custom dictionaries/models, and search pipelines using generated token columns.
  - Restart & rollback: confirm whether shared library replacement requires a restart and maintain prior binaries plus DB backup for rollback.
- **Pre/post upgrade verification**: Test tokenization of representative documents before and after updating in staging; confirm `extversion` matches target and output tokens remain consistent.
- **Failure troubleshooting**: If upgrade or tokenization fails, inspect missing SQL update scripts, model/config path compatibility, DLL/control version alignment, and stale sessions.

### JA (`pg_tokenizer-ja`)
- **役割**: 検索パイプライン向けに文書をトークン化するテキスト拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: バイナリ入替と `ALTER EXTENSION pg_tokenizer UPDATE` 前後で `pg_extension` 版数と更新経路を記録すること。
  - 更新スクリプトと依存影響: SQL更新スクリプト有無を確認し、依存トークナイザ・カスタム辞書/モデル・生成トークン列を使う検索パイプラインへの影響を確認すること。
  - 再起動要否と切り戻し: 共有ライブラリ入替に伴う再起動要否を確認し、旧バイナリとDBバックアップを保持して切り戻し手順を用意すること。
- **更新前後の検証項目**: 検証環境で更新前後の代表文書トークン化を比較し、`extversion` 一致と出力トークンの整合性を確認します。
- **更新失敗時の切り分け**: 更新やトークン化が失敗した場合は、SQL更新スクリプト欠落、モデル/設定パス互換性、DLL/control版整合、古いセッション残留を切り分けます。

## pg_uuidv7 (`1.8.0`, PG15-19)

### EN (`pg_uuidv7-en`)
- **Role**: Time-ordered UUIDv7 generator extension for distributed primary keys.
- **Version upgrade procedure checks**:
  - Pre/post version check: verify `pg_extension` version and available upgrade versions before and after updating binaries and running `ALTER EXTENSION pg_uuidv7 UPDATE`.
  - Update script & dependency impact: confirm whether SQL upgrade scripts exist for the transition; check table `DEFAULT` expressions, functions, and triggers calling UUIDv7 generators.
  - Restart & rollback: confirm library reload/restart requirement and ensure previous binaries plus DB backup are ready for rollback.
- **Pre/post upgrade verification**: Generate UUIDv7 values and insert test rows using table defaults before and after updating in staging; verify `extversion`, uniqueness, and timestamp ordering.
- **Failure troubleshooting**: If defaults fail or update errors occur, check missing upgrade scripts, DLL/control version mismatch, and stale backend sessions holding the old library.

### JA (`pg_uuidv7-ja`)
- **役割**: 分散主キー向けの時系列順序付きUUIDv7生成拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: バイナリ更新・`ALTER EXTENSION pg_uuidv7 UPDATE` 前後で `pg_extension` 版数と利用可能版数を確認すること。
  - 更新スクリプトと依存影響: 遷移用SQL更新スクリプト有無を確認し、UUIDv7生成関数を呼ぶテーブル `DEFAULT` 式・関数・トリガへの影響を確認すること。
  - 再起動要否と切り戻し: ライブラリ再読込/再起動要否を確認し、旧バイナリとDBバックアップで切り戻し可能にしておくこと。
- **更新前後の検証項目**: 検証環境で更新前後にテーブルデフォルト経由でUUIDv7生成・挿入を行い、`extversion`・一意性・時刻順を確認します。
- **更新失敗時の切り分け**: デフォルト挿入や更新が失敗した場合は、更新スクリプト欠落、DLL/control版ずれ、旧ライブラリ保持セッションを切り分けます。

## sqlite_fdw (`2.5.0`, PG18)

### EN (`sqlite_fdw-en`)
- **Role**: Foreign data wrapper for accessing external SQLite databases.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version and available versions before and after replacing binaries and running `ALTER EXTENSION sqlite_fdw UPDATE`.
  - Update script & dependency impact: verify SQL upgrade script availability; inspect existing foreign servers, options, and foreign tables pointing to SQLite files.
  - Restart & rollback: verify whether library replacement requires session reconnect or PostgreSQL restart, and keep previous binaries plus metadata backup for rollback.
- **Pre/post upgrade verification**: Test read/write smoke queries against a staged SQLite foreign table before and after updating; confirm `extversion`, option compatibility, and data parity.
- **Failure troubleshooting**: If foreign table access breaks after updating, inspect DLL/control version mismatch, changed FDW option names, SQLite library linkage, or stale sessions.

### JA (`sqlite_fdw-ja`)
- **役割**: 外部SQLiteデータベースへアクセスする外部データラッパー拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: バイナリ入替と `ALTER EXTENSION sqlite_fdw UPDATE` 前後で `pg_extension` 版数と利用可能版数を記録すること。
  - 更新スクリプトと依存影響: SQL更新スクリプト有無を確認し、SQLiteファイルを参照する既存外部サーバー・オプション・外部テーブルを確認すること。
  - 再起動要否と切り戻し: ライブラリ入替に伴うセッション再接続/再起動要否を確認し、旧バイナリとメタデータバックアップを保管すること。
- **更新前後の検証項目**: 検証用SQLite外部テーブルで更新前後の読み書きスモーク確認を実施し、`extversion`・オプション互換性・データ一致を確認します。
- **更新失敗時の切り分け**: 更新後に外部テーブル参照が壊れた場合は、DLL/control版不一致、FDWオプション変更、SQLiteライブラリ連携、旧セッション残留を切り分けます。

## vectorscale (`0.9.1`, PG15-18)

### EN (`vectorscale-en`)
- **Role**: High-performance vector similarity indexing and search extension.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version, dependency extension versions (such as vector), and available upgrade targets before and after `ALTER EXTENSION vectorscale UPDATE`.
  - Update script & dependency impact: verify sequential SQL upgrade scripts exist; check existing ANN vector indexes for rebuild requirements or operator-class changes.
  - Restart & rollback: check whether preloaded or shared library replacement requires a restart, and capture a full DB backup before updating (since downgrades are generally unsupported).
- **Pre/post upgrade verification**: Run staged ANN search queries, check recall/latency sanity, verify index health, and confirm `extversion` matches target before promoting.
- **Failure troubleshooting**: If update or ANN queries fail, inspect missing upgrade scripts, dependency version mismatch, stale backend sessions, and index rebuild notices.

### JA (`vectorscale-ja`)
- **役割**: 高性能ベクトル類似度インデックス・検索拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: `ALTER EXTENSION vectorscale UPDATE` 前後で `pg_extension` 版数・依存拡張版数・利用可能更新先を記録すること。
  - 更新スクリプトと依存影響: 連続SQL更新スクリプトの有無を確認し、既存ANNベクトル索引の再構築要否や演算子クラス変更を確認すること。
  - 再起動要否と切り戻し: preload/共有ライブラリ入替に伴う再起動要否を確認し、ダウングレード非対応を前提に更新前DBバックアップを確保すること。
- **更新前後の検証項目**: 検証環境でANN検索を実行し、結果妥当性・索引健全性・`extversion` 一致を確認してから適用します。
- **更新失敗時の切り分け**: 更新やANN検索が失敗した場合は、更新スクリプト欠落、依存拡張版不一致、旧ライブラリ保持セッション、索引再構築要否を切り分けます。

## zhparser (`2.3`, PG15-19)

### EN (`zhparser-en`)
- **Role**: Chinese full-text parser extension built on SCWS segmentation.
- **Version upgrade procedure checks**:
  - Pre/post version check: record `pg_extension` version, available versions, and SCWS dictionary files before and after `ALTER EXTENSION zhparser UPDATE`.
  - Update script & dependency impact: confirm SQL update script path exists; review dependent text-search configurations, `tsvector` columns, and GIN/GiST indexes (noting dictionary updates may require re-indexing).
  - Restart & rollback: verify if library reload/restart is needed and keep previous binaries, dictionaries, and DB backup for rollback.
- **Pre/post upgrade verification**: Compare sample Chinese tokenization outputs and full-text query hits before and after updating in staging; confirm `extversion` matches target.
- **Failure troubleshooting**: If upgrade or parsing fails, check SCWS dictionary paths/encoding, missing update scripts, DLL/control mismatch, and stale sessions.

### JA (`zhparser-ja`)
- **役割**: SCWS形態素解析に基づく中国語全文検索パーサー拡張。
- **拡張機能バージョン更新手順の確認観点**:
  - 更新前後のバージョン確認: `ALTER EXTENSION zhparser UPDATE` 前後で `pg_extension` 版数・利用可能版数・SCWS辞書ファイルを確認すること。
  - 更新スクリプトと依存影響: SQL更新スクリプト経路を確認し、依存テキスト検索設定・`tsvector` 列・GIN/GiST索引（辞書変更時の再索引要否含む）を確認すること。
  - 再起動要否と切り戻し: ライブラリ再読込/再起動要否を確認し、切り戻し用に旧バイナリ・辞書・DBバックアップを保管すること。
- **更新前後の検証項目**: 検証環境で更新前後の中国語形態素解析出力と全文検索ヒットを比較し、`extversion` 一致を確認します。
- **更新失敗時の切り分け**: 更新や解析が失敗した場合は、SCWS辞書パス/文字コード、更新スクリプト欠落、DLL/control版ずれ、古いセッション残留を切り分けます。

