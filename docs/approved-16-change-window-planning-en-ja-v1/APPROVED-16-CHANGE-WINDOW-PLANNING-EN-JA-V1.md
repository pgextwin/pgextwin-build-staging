# Approved 16 Extensions: Maintenance Window & Change-Planning Cards (EN/JA)

Pivoted from overlapping backup/restore request (`#1993` `93fc854b2713166e65bcb2e8d6233f23626c5fc6`).
Covers change-window coordination, stakeholder notification, and post-change sign-off items for planned updates to any of the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, signing, merge, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: When scheduling a maintenance window for hll 2.21 (PG18), notify analytics teams in advance about potential impact on reporting/aggregation queries. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm reporting/aggregation queries runs normally.
- **JA**: hll 2.21（対応: PG18）の定期メンテナンス／変更ウィンドウを計画する際は、レポート・集計クエリ への影響について 分析・集計担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が レポート・集計クエリ の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: When scheduling a maintenance window for icu_ext 1.11.0 (PG18), notify application and locale owners in advance about potential impact on collation-sensitive sorting and search. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm collation-sensitive sorting and search runs normally.
- **JA**: icu_ext 1.11.0（対応: PG18）の定期メンテナンス／変更ウィンドウを計画する際は、照合順序依存の並び替え・検索 への影響について アプリ・ロケール担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が 照合順序依存の並び替え・検索 の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: When scheduling a maintenance window for odbc_fdw 0.5.2.3 (rev 2) (PG15–19), notify integration and external-DB owners in advance about potential impact on external ODBC read/write jobs. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm external ODBC read/write jobs runs normally.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の定期メンテナンス／変更ウィンドウを計画する際は、外部 ODBC 連携ジョブ への影響について 外部連携・DB接続担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が 外部 ODBC 連携ジョブ の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: When scheduling a maintenance window for pg_graphql 1.6.3 (PG15–18), notify API and frontend consumers in advance about potential impact on GraphQL endpoint schema stability. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm GraphQL endpoint schema stability runs normally.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の定期メンテナンス／変更ウィンドウを計画する際は、GraphQL エンドポイントのスキーマ整合 への影響について API・フロントエンド担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が GraphQL エンドポイントのスキーマ整合 の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: When scheduling a maintenance window for pg_hashids 1.2.1 (PG18), notify application owners in advance about potential impact on ID encode/decode workflows. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm ID encode/decode workflows runs normally.
- **JA**: pg_hashids 1.2.1（対応: PG18）の定期メンテナンス／変更ウィンドウを計画する際は、ID エンコード／デコード処理 への影響について アプリ開発担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が ID エンコード／デコード処理 の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: When scheduling a maintenance window for pg_jieba 2.0.1 (PG15–19), notify search and content teams in advance about potential impact on Chinese full-text search indexing. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm Chinese full-text search indexing runs normally.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の定期メンテナンス／変更ウィンドウを計画する際は、中国語全文検索インデックス更新 への影響について 検索・コンテンツ担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が 中国語全文検索インデックス更新 の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: When scheduling a maintenance window for pg_jsonschema 0.3.4 (PG15–18), notify API and data-validation owners in advance about potential impact on JSON payload validation writes. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm JSON payload validation writes runs normally.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の定期メンテナンス／変更ウィンドウを計画する際は、JSON 検証付きの書き込み処理 への影響について API・データ検証担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が JSON 検証付きの書き込み処理 の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: When scheduling a maintenance window for pg_parquet 0.6.2 (PG18), notify data engineering teams in advance about potential impact on Parquet import/export pipelines. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm Parquet import/export pipelines runs normally.
- **JA**: pg_parquet 0.6.2（対応: PG18）の定期メンテナンス／変更ウィンドウを計画する際は、Parquet 入出力パイプライン への影響について データ基盤担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が Parquet 入出力パイプライン の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: When scheduling a maintenance window for pg_similarity 1.0 (PG15–19), notify search and matching owners in advance about potential impact on string-similarity scoring queries. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm string-similarity scoring queries runs normally.
- **JA**: pg_similarity 1.0（対応: PG15–19）の定期メンテナンス／変更ウィンドウを計画する際は、文字列類似度スコア算出クエリ への影響について 検索・類似判定担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が 文字列類似度スコア算出クエリ の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: When scheduling a maintenance window for pg_stat_kcache 2.3.2 (PG15–19), notify SRE and performance owners in advance about potential impact on resource-statistics collection windows. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm resource-statistics collection windows runs normally.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の定期メンテナンス／変更ウィンドウを計画する際は、資源統計の収集継続性 への影響について SRE・性能管理担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が 資源統計の収集継続性 の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: When scheduling a maintenance window for pg_statsinfo 18.0 (PG18), notify DBA and capacity-planning owners in advance about potential impact on snapshot schedules and reporting. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm snapshot schedules and reporting runs normally.
- **JA**: pg_statsinfo 18.0（対応: PG18）の定期メンテナンス／変更ウィンドウを計画する際は、スナップショット定期実行・レポート への影響について DBA・容量管理担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が スナップショット定期実行・レポート の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: When scheduling a maintenance window for pg_tokenizer 0.1.1 (PG15–18), notify search pipeline owners in advance about potential impact on tokenization batch and query jobs. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm tokenization batch and query jobs runs normally.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の定期メンテナンス／変更ウィンドウを計画する際は、トークン化バッチ・検索処理 への影響について 検索パイプライン担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が トークン化バッチ・検索処理 の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: When scheduling a maintenance window for pg_uuidv7 1.8.0 (PG15–19), notify application and schema owners in advance about potential impact on primary-key UUIDv7 generation flows. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm primary-key UUIDv7 generation flows runs normally.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の定期メンテナンス／変更ウィンドウを計画する際は、主キー UUIDv7 生成フロー への影響について アプリ・スキーマ担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が 主キー UUIDv7 生成フロー の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: When scheduling a maintenance window for sqlite_fdw 2.5.0 (PG18), notify data integration owners in advance about potential impact on SQLite foreign-table sync jobs. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm SQLite foreign-table sync jobs runs normally.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の定期メンテナンス／変更ウィンドウを計画する際は、SQLite 外部テーブル連携処理 への影響について データ連携担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が SQLite 外部テーブル連携処理 の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: When scheduling a maintenance window for vectorscale 0.9.1 (PG15–18), notify ML and search teams in advance about potential impact on vector index builds and similarity search. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm vector index builds and similarity search runs normally.
- **JA**: vectorscale 0.9.1（対応: PG15–18）の定期メンテナンス／変更ウィンドウを計画する際は、ベクトル索引更新・類似検索 への影響について ML・検索基盤担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が ベクトル索引更新・類似検索 の正常稼働を確認したうえで変更ウィンドウを完了としてください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: When scheduling a maintenance window for zhparser 2.3 (PG15–19), notify search and localization teams in advance about potential impact on SCWS Chinese text search operations. Confirm the target PostgreSQL major matches the change ticket, record the pre-change version, and close the window only after stakeholders confirm SCWS Chinese text search operations runs normally.
- **JA**: zhparser 2.3（対応: PG15–19）の定期メンテナンス／変更ウィンドウを計画する際は、SCWS 中国語全文検索の稼働 への影響について 検索・多言語担当 へ事前通知してください。変更チケットの対象 PostgreSQL メジャー一致と変更前バージョンの記録を済ませ、関係者が SCWS 中国語全文検索の稼働 の正常稼働を確認したうえで変更ウィンドウを完了としてください。
