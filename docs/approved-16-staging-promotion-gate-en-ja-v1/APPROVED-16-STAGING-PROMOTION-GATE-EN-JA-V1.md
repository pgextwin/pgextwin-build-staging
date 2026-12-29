# Approved 16 Extensions: Staging-to-Production Promotion Gate Cards (EN/JA)

Pivoted from overlapping security/provenance request (`#1982` `02b20ce65470de3350f66b71ed41dfa25c701d14`).
Covers non-production staging verification criteria and staged rollout posture before promoting any of the 16 approved extensions to production (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, signing, merge, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: Before promoting hll 2.21 (PG18) to production, run representative HyperLogLog aggregation and union queries on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: hll 2.21（対応: PG18）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 代表的な HyperLogLog 集計・結合クエリ を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: Before promoting icu_ext 1.11.0 (PG18) to production, run locale sorting, case folding, and collation comparisons on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: icu_ext 1.11.0（対応: PG18）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで ロケール並び替え・大文字小文字変換・照合比較 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: Before promoting odbc_fdw 0.5.2.3 (rev 2) (PG15–19) to production, run read-only connectivity against a staging ODBC data source on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 検証用 ODBC データソースへの参照接続 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: Before promoting pg_graphql 1.6.3 (PG15–18) to production, run staging schema reflection and read-only GraphQL queries on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 検証用スキーマ反映と参照系 GraphQL クエリ を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: Before promoting pg_hashids 1.2.1 (PG18) to production, run round-trip ID encoding and decoding test vectors on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: pg_hashids 1.2.1（対応: PG18）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで ID エンコード／デコードの往復テスト を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: Before promoting pg_jieba 2.0.1 (PG15–19) to production, run sample Chinese document tokenization and index queries on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 中国語サンプル文書のトークン化と索引検索 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: Before promoting pg_jsonschema 0.3.4 (PG15–18) to production, run valid and invalid JSON payload constraint tests on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 正常・異常 JSON ペイロードの制約検証 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: Before promoting pg_parquet 0.6.2 (PG18) to production, run sample Parquet read/write tasks in isolated staging storage on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: pg_parquet 0.6.2（対応: PG18）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 隔離された検証用保存先での Parquet 読み書き を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: Before promoting pg_similarity 1.0 (PG15–19) to production, run baseline string-similarity scoring queries on fixture rows on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: pg_similarity 1.0（対応: PG15–19）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 固定テスト行を用いた文字列類似度スコア確認 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: Before promoting pg_stat_kcache 2.3.2 (PG15–19) to production, run workload sampling to confirm stats visibility in staging on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 検証用負荷での統計可視化確認 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: Before promoting pg_statsinfo 18.0 (PG18) to production, run snapshot scheduling and repository checks in staging on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: pg_statsinfo 18.0（対応: PG18）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 検証環境でのスナップショット取得・格納確認 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: Before promoting pg_tokenizer 0.1.1 (PG15–18) to production, run tokenization pipeline checks on representative search text on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 代表検索テキストでのトークン化パイプライン確認 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: Before promoting pg_uuidv7 1.8.0 (PG15–19) to production, run insert ordering and primary-key index tests with UUIDv7 on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで UUIDv7 を用いた挿入順序・主キー索引テスト を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: Before promoting sqlite_fdw 2.5.0 (PG18) to production, run foreign table queries against a copy of a staging SQLite DB on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 検証用 SQLite ファイル複製への外部テーブル参照 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: Before promoting vectorscale 0.9.1 (PG15–18) to production, run vector index build and recall/latency tests on staging data on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: vectorscale 0.9.1（対応: PG15–18）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで 検証データでのベクトル索引作成と精度・応答確認 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: Before promoting zhparser 2.3 (PG15–19) to production, run SCWS-based Chinese text search indexing and ranking checks on an isolated staging database matching your target PostgreSQL major. Start with a pilot database or canary window, confirm application behavior and rollback readiness, and promote broadly only after staging checks pass cleanly.
- **JA**: zhparser 2.3（対応: PG15–19）を本番環境へ昇格する前に、対象 PostgreSQL メジャーと一致する隔離された検証用データベースで SCWS 中国語全文検索の索引化・ランキング確認 を実施してください。まずはパイロット DB または限定時間帯から段階導入し、アプリ動作と切り戻し手順を確認したうえで、検証項目が問題なく通過した場合に限り全体展開してください。
