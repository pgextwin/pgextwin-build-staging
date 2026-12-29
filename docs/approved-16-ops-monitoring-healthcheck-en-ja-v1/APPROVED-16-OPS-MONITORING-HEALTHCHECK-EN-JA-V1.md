# Approved 16 Extensions: Day-2 Operational Monitoring & Health-Check Cards (EN/JA)

Pivoted from overlapping upgrade/migration requests (`#1949` `fe669dd93678`, `#1988` `219cc63e8cb9`).
Covers ongoing day-2 monitoring signals, post-patch drift cues, and escalation triggers for the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, signing, merge, upstream outreach, or external registration.

## hll (`2.21` / `PG18` / `data-type/analytics`)

- **EN**: For ongoing day-2 monitoring of hll 2.21 (PG18, data-type/analytics), track its installed version in pg_extension.extversion against the published catalog baseline and observe aggregate and estimate queries after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: hll 2.21（対応: PG18、区分: data-type/analytics）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に 集計・推定クエリ の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## icu_ext (`1.11.0` / `PG18` / `collation/locale`)

- **EN**: For ongoing day-2 monitoring of icu_ext 1.11.0 (PG18, collation/locale), track its installed version in pg_extension.extversion against the published catalog baseline and observe collation behavior after OS/PostgreSQL updates after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: icu_ext 1.11.0（対応: PG18、区分: collation/locale）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に OS・PostgreSQL 更新後の照合順序動作 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19` / `foreign-data-wrapper`)

- **EN**: For ongoing day-2 monitoring of odbc_fdw 0.5.2.3 (rev 2) (PG15–19, foreign-data-wrapper), track its installed version in pg_extension.extversion against the published catalog baseline and observe external ODBC connectivity and driver health after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19、区分: foreign-data-wrapper）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に 外部 ODBC 接続性とドライバ健全性 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## pg_graphql (`1.6.3` / `PG15–18` / `api/graphql`)

- **EN**: For ongoing day-2 monitoring of pg_graphql 1.6.3 (PG15–18, api/graphql), track its installed version in pg_extension.extversion against the published catalog baseline and observe schema reflection and GraphQL query latency after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: pg_graphql 1.6.3（対応: PG15–18、区分: api/graphql）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に スキーマ反映と GraphQL クエリ応答 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## pg_hashids (`1.2.1` / `PG18` / `encoding/utility`)

- **EN**: For ongoing day-2 monitoring of pg_hashids 1.2.1 (PG18, encoding/utility), track its installed version in pg_extension.extversion against the published catalog baseline and observe ID encoding/decoding consistency after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: pg_hashids 1.2.1（対応: PG18、区分: encoding/utility）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に ID エンコード／デコード整合性 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## pg_jieba (`2.0.1` / `PG15–19` / `full-text-search`)

- **EN**: For ongoing day-2 monitoring of pg_jieba 2.0.1 (PG15–19, full-text-search), track its installed version in pg_extension.extversion against the published catalog baseline and observe dictionary availability and Chinese tokenization after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: pg_jieba 2.0.1（対応: PG15–19、区分: full-text-search）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に 辞書配置と中国語トークン化結果 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## pg_jsonschema (`0.3.4` / `PG15–18` / `validation/json`)

- **EN**: For ongoing day-2 monitoring of pg_jsonschema 0.3.4 (PG15–18, validation/json), track its installed version in pg_extension.extversion against the published catalog baseline and observe JSON Schema constraint validation paths after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18、区分: validation/json）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に JSON Schema 制約検証の動作 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## pg_parquet (`0.6.2` / `PG18` / `storage/parquet`)

- **EN**: For ongoing day-2 monitoring of pg_parquet 0.6.2 (PG18, storage/parquet), track its installed version in pg_extension.extversion against the published catalog baseline and observe Parquet read/write jobs and storage access after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: pg_parquet 0.6.2（対応: PG18、区分: storage/parquet）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に Parquet 読み書き処理と保存先アクセス の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## pg_similarity (`1.0` / `PG15–19` / `search/similarity`)

- **EN**: For ongoing day-2 monitoring of pg_similarity 1.0 (PG15–19, search/similarity), track its installed version in pg_extension.extversion against the published catalog baseline and observe similarity function output stability after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: pg_similarity 1.0（対応: PG15–19、区分: search/similarity）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に 類似度関数の出力安定性 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## pg_stat_kcache (`2.3.2` / `PG15–19` / `observability/stats`)

- **EN**: For ongoing day-2 monitoring of pg_stat_kcache 2.3.2 (PG15–19, observability/stats), track its installed version in pg_extension.extversion against the published catalog baseline and observe kernel resource stats collection continuity after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19、区分: observability/stats）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に カーネル資源統計の収集継続性 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## pg_statsinfo (`18.0` / `PG18` / `observability/monitoring`)

- **EN**: For ongoing day-2 monitoring of pg_statsinfo 18.0 (PG18, observability/monitoring), track its installed version in pg_extension.extversion against the published catalog baseline and observe periodic stats snapshot collection status after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: pg_statsinfo 18.0（対応: PG18、区分: observability/monitoring）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に 定期統計スナップショットの収集状態 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## pg_tokenizer (`0.1.1` / `PG15–18` / `full-text-search`)

- **EN**: For ongoing day-2 monitoring of pg_tokenizer 0.1.1 (PG15–18, full-text-search), track its installed version in pg_extension.extversion against the published catalog baseline and observe tokenization pipeline availability after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18、区分: full-text-search）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に トークン化パイプラインの可用性 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## pg_uuidv7 (`1.8.0` / `PG15–19` / `data-type/uuid`)

- **EN**: For ongoing day-2 monitoring of pg_uuidv7 1.8.0 (PG15–19, data-type/uuid), track its installed version in pg_extension.extversion against the published catalog baseline and observe UUIDv7 generation continuity after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19、区分: data-type/uuid）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に UUIDv7 生成処理の継続性 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## sqlite_fdw (`2.5.0` / `PG18` / `foreign-data-wrapper`)

- **EN**: For ongoing day-2 monitoring of sqlite_fdw 2.5.0 (PG18, foreign-data-wrapper), track its installed version in pg_extension.extversion against the published catalog baseline and observe SQLite file accessibility and FDW read paths after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: sqlite_fdw 2.5.0（対応: PG18、区分: foreign-data-wrapper）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に SQLite ファイルへのアクセス性と FDW 参照 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## vectorscale (`0.9.1` / `PG15–18` / `ai/vector`)

- **EN**: For ongoing day-2 monitoring of vectorscale 0.9.1 (PG15–18, ai/vector), track its installed version in pg_extension.extversion against the published catalog baseline and observe vector index availability and query latency after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: vectorscale 0.9.1（対応: PG15–18、区分: ai/vector）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に ベクトル索引の可用性と検索応答 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。

## zhparser (`2.3` / `PG15–19` / `full-text-search`)

- **EN**: For ongoing day-2 monitoring of zhparser 2.3 (PG15–19, full-text-search), track its installed version in pg_extension.extversion against the published catalog baseline and observe SCWS dictionary loading and search parser health after Windows or PostgreSQL minor updates. Escalate for review if the extension disappears from pg_available_extensions, reports an unexpected version drift, or logs recurring load/runtime errors.
- **JA**: zhparser 2.3（対応: PG15–19、区分: full-text-search）の継続的な運用監視では、pg_extension.extversion の導入版が公開カタログ基準と一致しているかを追跡し、Windows や PostgreSQL のマイナー更新後に SCWS 辞書の読込と検索パーサー健全性 の異常有無を確認してください。pg_available_extensions からの消失、想定外のバージョン差異、または継続的な読込・実行エラーが見られた場合は確認・切り分けへエスカレーションしてください。
