# Approved 16 Extensions: Audit Log & Evidence Retention Cards (EN/JA)

- **Overlap check**: Checked open draft PRs (`#1945`–`#2014`, 100 open PRs queried); 0 overlapping doc PRs cover operational audit logs & evidence retention cards (hits on `log`/`audit` were `catalog` substring matches, `#1992` CI release-asset audit, and `#1918` `pgauditlogtofile` build probe).
- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (no fabricated versions, URLs, or contacts; grounded strictly in `#1964` / `#1960` versions and PG majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: For hll 2.21 (PG18), retain extension install/upgrade records, pg_extension.extversion history, and sketch precision change notes as operational audit evidence. Set retention periods based on reporting audit cycles and historical rollup reproducibility requirements. When escalating an investigation, share PostgreSQL minor version, installed hll version, and the failing aggregate query pattern (sanitized of credentials or private data) to speed up triage.
- **JA**: hll 2.21（対応: PG18）の運用証跡として、導入・更新履歴、pg_extension.extversion の変更記録、スケッチ精度設定の変更メモ を保持してください。保持期間は レポート監査周期と過去集計結果の再現要件 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PostgreSQL マイナー版、導入済み hll 版、再現する集計クエリ概要 を添えると切り分けが早くなります。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: For icu_ext 1.11.0 (PG18), retain database collation baselines, OS locale update records, and extension version logs as operational audit evidence. Set retention periods based on compliance or contract requirements tied to consistent sorting and text comparison. When escalating an investigation, share database encoding/collation metadata, OS locale level, and sample misordered strings (sanitized of credentials or private data) to speed up triage.
- **JA**: icu_ext 1.11.0（対応: PG18）の運用証跡として、DB 照合順序の基準記録、OS ロケール更新履歴、拡張バージョン変更ログ を保持してください。保持期間は 並び替え・文字列比較の一貫性に関わる契約・監査要件 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた DB 文字コード・照合順序情報、OS ロケール版、並び順異常の例 を添えると切り分けが早くなります。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: For odbc_fdw 0.5.2.3 (rev 2) (PG15–19), retain foreign-server definition change logs, Windows ODBC driver version history, and connection error logs as operational audit evidence. Set retention periods based on external data-integration SLAs and credential-rotation audit windows. When escalating an investigation, share target PostgreSQL major, ODBC driver version, sanitized DSN option summary, and exact error text (sanitized of credentials or private data) to speed up triage.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の運用証跡として、外部サーバ定義の変更履歴、Windows ODBC ドライバ版履歴、接続エラーログ を保持してください。保持期間は 外部データ連携の SLA と認証情報ローテーション監査期間 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた 対象 PG メジャー、ODBC ドライバ版、マスク済み DSN 設定概要、エラー文 を添えると切り分けが早くなります。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: For pg_graphql 1.6.3 (PG15–18), retain exposed schema change history, extension upgrade records, and API error/latency logs as operational audit evidence. Set retention periods based on API consumer audit requirements and schema-version rollback windows. When escalating an investigation, share GraphQL operation shape (sanitized), PostgreSQL major, and pg_graphql version (sanitized of credentials or private data) to speed up triage.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の運用証跡として、公開スキーマ変更履歴、拡張更新記録、API エラー・応答ログ を保持してください。保持期間は API 利用側の監査要件およびスキーマ切戻し検証期間 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた マスク済み GraphQL クエリ構造、PG メジャー、pg_graphql 版 を添えると切り分けが早くなります。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: For pg_hashids 1.2.1 (PG18), retain non-secret encoding policy change history (without raw salts) and extension version records as operational audit evidence. Set retention periods based on external ID traceability and customer-support lookup windows. When escalating an investigation, share PostgreSQL minor version, installed pg_hashids version, and anonymized encode/decode mismatch count (sanitized of credentials or private data) to speed up triage.
- **JA**: pg_hashids 1.2.1（対応: PG18）の運用証跡として、生ソルトを含まないエンコード方針変更履歴と拡張バージョン記録 を保持してください。保持期間は 外部 ID 追跡要件およびサポート照会対応期間 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG マイナー版、導入済み pg_hashids 版、匿名化した不一致件数 を添えると切り分けが早くなります。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: For pg_jieba 2.0.1 (PG15–19), retain custom dictionary revision history, text-search config changes, and index rebuild logs as operational audit evidence. Set retention periods based on search-quality audit intervals and content-indexing compliance windows. When escalating an investigation, share PostgreSQL major, dictionary revision identifier, and sanitized sample input producing unexpected tokens (sanitized of credentials or private data) to speed up triage.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の運用証跡として、カスタム辞書改訂履歴、全文検索設定変更記録、索引再作成ログ を保持してください。保持期間は 検索品質検証の周期および文書索引の監査期間 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG メジャー、辞書改訂識別子、想定外トークンとなるサンプル入力 を添えると切り分けが早くなります。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: For pg_jsonschema 0.3.4 (PG15–18), retain JSON Schema revision logs, constraint rollout history, and validation-failure counts as operational audit evidence. Set retention periods based on data-governance and regulatory audit requirements for rejected payloads. When escalating an investigation, share PostgreSQL major, schema draft version used, and minimal anonymized failing JSON sample (sanitized of credentials or private data) to speed up triage.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の運用証跡として、JSON Schema 改訂履歴、制約適用ログ、検証エラー件数記録 を保持してください。保持期間は 不正ペイロード記録に関するデータガバナンス・監査要件 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG メジャー、使用スキーマ仕様版、匿名化した最小の失敗 JSON 例 を添えると切り分けが早くなります。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: For pg_parquet 0.6.2 (PG18), retain export/import job logs, output path/file-count records, and storage permission change logs as operational audit evidence. Set retention periods based on data-pipeline lineage audits and downstream analytics replay windows. When escalating an investigation, share PostgreSQL minor version, sanitized storage path type, job timestamp, and exact error message (sanitized of credentials or private data) to speed up triage.
- **JA**: pg_parquet 0.6.2（対応: PG18）の運用証跡として、入出力ジョブ実行ログ、出力先・ファイル数記録、保存先権限変更ログ を保持してください。保持期間は データパイプライン系譜監査および再処理対象期間 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG マイナー版、マスク済み保存先種別、ジョブ実行時刻、エラー全文 を添えると切り分けが早くなります。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: For pg_similarity 1.0 (PG15–19), retain algorithm/threshold change notes, matching job run logs, and extension version history as operational audit evidence. Set retention periods based on matching-decision explainability and dispute-review retention periods. When escalating an investigation, share PostgreSQL major, selected function name, and anonymized sample pair illustrating score drift (sanitized of credentials or private data) to speed up triage.
- **JA**: pg_similarity 1.0（対応: PG15–19）の運用証跡として、アルゴリズム・閾値変更メモ、照合ジョブ実行ログ、拡張バージョン履歴 を保持してください。保持期間は 照合判定の説明可能性要件および異議確認保持期間 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG メジャー、使用関数名、スコア変動を示す匿名サンプル組 を添えると切り分けが早くなります。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: For pg_stat_kcache 2.3.2 (PG15–19), retain collection configuration changes, stats-snapshot export logs, and extension load logs as operational audit evidence. Set retention periods based on incident postmortem lookback windows and capacity-trend reporting cycles. When escalating an investigation, share PostgreSQL major, pg_stat_kcache version, and timestamp window of missing or anomalous stats (sanitized of credentials or private data) to speed up triage.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の運用証跡として、収集設定変更履歴、統計スナップショット出力ログ、拡張ロードログ を保持してください。保持期間は 障害事後分析の遡及期間および容量推移レポート周期 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG メジャー、pg_stat_kcache 版、欠損・異常が発生した時間帯 を添えると切り分けが早くなります。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: For pg_statsinfo 18.0 (PG18), retain snapshot execution logs, repository maintenance records, and service restart logs as operational audit evidence. Set retention periods based on DBA audit retention agreements and seasonal performance-review windows. When escalating an investigation, share PostgreSQL minor version, pg_statsinfo version, snapshot interval setting, and last successful snapshot timestamp (sanitized of credentials or private data) to speed up triage.
- **JA**: pg_statsinfo 18.0（対応: PG18）の運用証跡として、スナップショット実行ログ、格納表保守記録、サービス再起動ログ を保持してください。保持期間は DBA 監査保持合意および季節変動分析の参照期間 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG マイナー版、pg_statsinfo 版、取得間隔、最終成功時刻 を添えると切り分けが早くなります。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: For pg_tokenizer 0.1.1 (PG15–18), retain tokenization rule revision records, pipeline run logs, and index refresh history as operational audit evidence. Set retention periods based on search-pipeline reproducibility and content-audit retention requirements. When escalating an investigation, share PostgreSQL major, rule revision note, and minimal sanitized text reproducing the issue (sanitized of credentials or private data) to speed up triage.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の運用証跡として、トークン化ルール改訂記録、パイプライン実行ログ、索引更新履歴 を保持してください。保持期間は 検索パイプライン再現性およびコンテンツ監査保持要件 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG メジャー、ルール改訂メモ、現象再現用の最小サンプル文 を添えると切り分けが早くなります。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: For pg_uuidv7 1.8.0 (PG15–19), retain extension install/upgrade records, schema default-expression changes, and partition lifecycle logs as operational audit evidence. Set retention periods based on database schema audit cycles and record-ordering investigation windows. When escalating an investigation, share PostgreSQL major, pg_uuidv7 version, and sanitized timestamp/ordering observation summary (sanitized of credentials or private data) to speed up triage.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の運用証跡として、導入・更新履歴、既定値式変更記録、パーティション運用ログ を保持してください。保持期間は スキーマ監査周期および生成順序調査の対象期間 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG メジャー、pg_uuidv7 版、匿名化した時刻・順序異常の概要 を添えると切り分けが早くなります。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: For sqlite_fdw 2.5.0 (PG18), retain foreign-server option change history, SQLite source-file sync logs, and host permission change notes as operational audit evidence. Set retention periods based on source-file integrity audits and read-only consumer reconciliation windows. When escalating an investigation, share PostgreSQL minor version, sqlite_fdw version, file-access mode, and exact FDW error text (sanitized of credentials or private data) to speed up triage.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の運用証跡として、外部サーバ設定変更履歴、SQLite 元ファイル同期ログ、ホスト権限変更メモ を保持してください。保持期間は 元ファイル整合性監査および参照側突合期間 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG マイナー版、sqlite_fdw 版、アクセスモード、FDW エラー全文 を添えると切り分けが早くなります。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: For vectorscale 0.9.1 (PG15–18), retain vector index build/rebuild logs, parameter change history, and query-latency baseline snapshots as operational audit evidence. Set retention periods based on ML model-lifecycle audits and search-quality regression review windows. When escalating an investigation, share PostgreSQL major, vectorscale version, embedding dimension, index build timestamp, and error summary (sanitized of credentials or private data) to speed up triage.
- **JA**: vectorscale 0.9.1（対応: PG15–18）の運用証跡として、ベクトル索引構築・再作成ログ、パラメータ変更履歴、検索応答基準記録 を保持してください。保持期間は ML モデル更新監査および検索精度劣化レビュー期間 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG メジャー、vectorscale 版、埋め込み次元、構築時刻、エラー概要 を添えると切り分けが早くなります。

## zhparser (`2.3` / `PG15–19`)

- **EN**: For zhparser 2.3 (PG15–19), retain SCWS dictionary update records, parser config change logs, and full-text index rebuild logs as operational audit evidence. Set retention periods based on Chinese search quality review cycles and compliance retention expectations. When escalating an investigation, share PostgreSQL major, zhparser version, dictionary update identifier, and minimal sample text (sanitized of credentials or private data) to speed up triage.
- **JA**: zhparser 2.3（対応: PG15–19）の運用証跡として、SCWS 辞書更新記録、パーサー設定変更ログ、全文検索索引再作成ログ を保持してください。保持期間は 中国語検索品質レビュー周期および保持要件 を観点に決定してください。問題調査時には、認証情報や非公開データを除いた PG メジャー、zhparser 版、辞書更新識別子、最小サンプル文 を添えると切り分けが早くなります。
