# Approved 16 Extensions: Team Onboarding & Handoff Cards (EN/JA)

Pivoted from overlapping troubleshooting/log-triage request (`#1979` `21573c71a7e9`, `#1947` `5cf69a549a2b`, `#2007` `4dbdb978bf7f`).
Covers concise team ownership split and runbook handoff essentials for onboarding new DBAs or developers to any of the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, signing, merge, upstream outreach, or external registration.

## hll (`2.21` / `PG18` / `analytics/data-type`)

- **EN**: When handing off hll 2.21 (PG18, analytics/data-type) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: app engineers maintain estimator queries; DBAs track version and PG18 lifecycle.
- **JA**: hll 2.21（対応: PG18、領域: analytics/data-type）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: アプリ担当は推定クエリを管理し、DBA担当は導入版とPG18ライフサイクルを管理。

## icu_ext (`1.11.0` / `PG18` / `collation/locale`)

- **EN**: When handing off icu_ext 1.11.0 (PG18, collation/locale) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: app engineers verify sorting expectations; DBAs record database collation baselines.
- **JA**: icu_ext 1.11.0（対応: PG18、領域: collation/locale）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: アプリ担当は並び替え仕様を確認し、DBA担当はDB照合順序の基準値を記録。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19` / `foreign-data-wrapper`)

- **EN**: When handing off odbc_fdw 0.5.2.3 (rev 2) (PG15–19, foreign-data-wrapper) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: app/data engineers maintain foreign table mappings; DBAs manage ODBC driver host readiness.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19、領域: foreign-data-wrapper）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: アプリ／データ担当は外部テーブル定義を管理し、DBA担当はODBCドライバ環境を管理。

## pg_graphql (`1.6.3` / `PG15–18` / `api/graphql`)

- **EN**: When handing off pg_graphql 1.6.3 (PG15–18, api/graphql) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: API engineers own exposed schema contracts; DBAs track extension version and upgrade windows.
- **JA**: pg_graphql 1.6.3（対応: PG15–18、領域: api/graphql）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: API担当は公開スキーマ契約を管理し、DBA担当は拡張版と更新時間帯を管理。

## pg_hashids (`1.2.1` / `PG18` / `encoding/utility`)

- **EN**: When handing off pg_hashids 1.2.1 (PG18, encoding/utility) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: app engineers manage salt/alphabet configuration policy; DBAs confirm installed version parity.
- **JA**: pg_hashids 1.2.1（対応: PG18、領域: encoding/utility）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: アプリ担当はエンコード設定方針を管理し、DBA担当は導入版の一致を確認。

## pg_jieba (`2.0.1` / `PG15–19` / `full-text-search`)

- **EN**: When handing off pg_jieba 2.0.1 (PG15–19, full-text-search) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: search engineers tune text-search configs; DBAs ensure dictionary placement consistency across nodes.
- **JA**: pg_jieba 2.0.1（対応: PG15–19、領域: full-text-search）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: 検索担当は全文検索設定を調整し、DBA担当はノード間の辞書配置整合性を維持。

## pg_jsonschema (`0.3.4` / `PG15–18` / `validation/json`)

- **EN**: When handing off pg_jsonschema 0.3.4 (PG15–18, validation/json) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: app engineers own JSON Schema definitions; DBAs govern constraint rollout and catalog version.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18、領域: validation/json）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: アプリ担当はJSON Schema定義を管理し、DBA担当は制約導入とカタログ版を管理。

## pg_parquet (`0.6.2` / `PG18` / `storage/parquet`)

- **EN**: When handing off pg_parquet 0.6.2 (PG18, storage/parquet) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: data engineers own Parquet job schedules and formats; DBAs manage host storage access boundaries.
- **JA**: pg_parquet 0.6.2（対応: PG18、領域: storage/parquet）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: データ担当はParquet処理設計を管理し、DBA担当はホスト側アクセス境界を管理。

## pg_similarity (`1.0` / `PG15–19` / `search/similarity`)

- **EN**: When handing off pg_similarity 1.0 (PG15–19, search/similarity) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: app/search engineers tune similarity thresholds; DBAs document installed version across environments.
- **JA**: pg_similarity 1.0（対応: PG15–19、領域: search/similarity）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: アプリ／検索担当は類似度閾値を調整し、DBA担当は各環境の導入版を台帳化。

## pg_stat_kcache (`2.3.2` / `PG15–19` / `observability/stats`)

- **EN**: When handing off pg_stat_kcache 2.3.2 (PG15–19, observability/stats) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: SRE/DBAs own stats collection posture; app engineers consume read-only performance insights.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19、領域: observability/stats）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: SRE／DBA担当は統計収集構成を管理し、アプリ担当は参照系の性能分析結果を活用。

## pg_statsinfo (`18.0` / `PG18` / `observability/monitoring`)

- **EN**: When handing off pg_statsinfo 18.0 (PG18, observability/monitoring) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: DBAs own snapshot retention and scheduling; platform leads review capacity trends.
- **JA**: pg_statsinfo 18.0（対応: PG18、領域: observability/monitoring）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: DBA担当はスナップショット保持・実行計画を管理し、基盤担当は容量傾向を確認。

## pg_tokenizer (`0.1.1` / `PG15–18` / `full-text-search`)

- **EN**: When handing off pg_tokenizer 0.1.1 (PG15–18, full-text-search) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: search engineers manage tokenization rules; DBAs confirm PG major alignment in each environment.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18、領域: full-text-search）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: 検索担当はトークン化規則を管理し、DBA担当は各環境のPGメジャー整合性を確認。

## pg_uuidv7 (`1.8.0` / `PG15–19` / `data-type/uuid`)

- **EN**: When handing off pg_uuidv7 1.8.0 (PG15–19, data-type/uuid) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: app engineers standardize UUIDv7 key usage; DBAs track version parity across replicas and staging.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19、領域: data-type/uuid）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: アプリ担当はUUIDv7キー利用方針を統一し、DBA担当は検証・本番間の版整合性を管理。

## sqlite_fdw (`2.5.0` / `PG18` / `foreign-data-wrapper`)

- **EN**: When handing off sqlite_fdw 2.5.0 (PG18, foreign-data-wrapper) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: data engineers manage SQLite source lifecycle; DBAs control host path access and read/write scope.
- **JA**: sqlite_fdw 2.5.0（対応: PG18、領域: foreign-data-wrapper）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: データ担当はSQLite元データの運用を管理し、DBA担当はパス権限と参照／更新範囲を管理。

## vectorscale (`0.9.1` / `PG15–18` / `ai/vector`)

- **EN**: When handing off vectorscale 0.9.1 (PG15–18, ai/vector) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: ML/app engineers own embedding dimensions and recall targets; DBAs govern index build windows.
- **JA**: vectorscale 0.9.1（対応: PG15–18、領域: ai/vector）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: ML／アプリ担当は埋め込み次元・精度目標を管理し、DBA担当は索引作成時間帯を管理。

## zhparser (`2.3` / `PG15–19` / `full-text-search`)

- **EN**: When handing off zhparser 2.3 (PG15–19, full-text-search) to a new team member, record the exact catalog version and target PostgreSQL major in the team runbook. Ownership split: search engineers maintain Chinese search dictionaries; DBAs confirm uniform placement per node.
- **JA**: zhparser 2.3（対応: PG15–19、領域: full-text-search）を新しい担当者へ引き継ぐ際は、カタログ基準バージョンと対象 PostgreSQL メジャーを運用台帳に記録してください。役割分担: 検索担当は中国語検索辞書方針を管理し、DBA担当は各ノードへの均一配置を確認。
