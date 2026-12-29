# Approved 16 Extensions: Dependency & Compatibility Pre-Check Cards (EN/JA)

Pivoted from overlapping incident/support-routing request (`#1979` `21573c71a7e9`, `#1978` `cadc8acc63b1`).
Covers adjacent stack dependencies to check before updating drivers, client SDKs, OS components, or upstream data sources for any of the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, signing, merge, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: Before updating adjacent components around hll 2.21 (PG18), check compatibility with downstream BI/analytics queries and ETL pipelines reading HyperLogLog sketches. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG18), and test representative read/write paths in staging before rolling out changes.
- **JA**: hll 2.21（対応: PG18）の周辺コンポーネントを更新する前に、HyperLogLog スケッチを参照する下流 BI・分析クエリおよび ETL パイプライン との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG18）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: Before updating adjacent components around icu_ext 1.11.0 (PG18), check compatibility with OS locale updates, application sorting assumptions, and PostgreSQL ICU builds. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG18), and test representative read/write paths in staging before rolling out changes.
- **JA**: icu_ext 1.11.0（対応: PG18）の周辺コンポーネントを更新する前に、OS ロケール更新・アプリ側の並び替え前提・PostgreSQL の ICU 構成 との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG18）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: Before updating adjacent components around odbc_fdw 0.5.2.3 (rev 2) (PG15–19), check compatibility with installed Windows ODBC drivers, DSN definitions, and remote database versions. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG15–19), and test representative read/write paths in staging before rolling out changes.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の周辺コンポーネントを更新する前に、Windows 上の ODBC ドライバ・DSN 定義・接続先外部 DB バージョン との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG15–19）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: Before updating adjacent components around pg_graphql 1.6.3 (PG15–18), check compatibility with GraphQL client code generators, API gateways, and schema introspection tooling. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG15–18), and test representative read/write paths in staging before rolling out changes.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の周辺コンポーネントを更新する前に、GraphQL クライアント生成ツール・API ゲートウェイ・スキーマ取得処理 との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG15–18）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: Before updating adjacent components around pg_hashids 1.2.1 (PG18), check compatibility with application-side Hashids libraries in other languages sharing encoding contracts. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG18), and test representative read/write paths in staging before rolling out changes.
- **JA**: pg_hashids 1.2.1（対応: PG18）の周辺コンポーネントを更新する前に、エンコード契約を共有するアプリ側他言語 Hashids ライブラリ との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG18）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: Before updating adjacent components around pg_jieba 2.0.1 (PG15–19), check compatibility with custom Chinese dictionary files and application search-query tokenizers. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG15–19), and test representative read/write paths in staging before rolling out changes.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の周辺コンポーネントを更新する前に、カスタム中国語辞書ファイルおよびアプリ側の検索クエリ処理 との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG15–19）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: Before updating adjacent components around pg_jsonschema 0.3.4 (PG15–18), check compatibility with external JSON Schema specs and API request/response validation layers. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG15–18), and test representative read/write paths in staging before rolling out changes.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の周辺コンポーネントを更新する前に、外部 JSON Schema 仕様および API 入出力検証レイヤー との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG15–18）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: Before updating adjacent components around pg_parquet 0.6.2 (PG18), check compatibility with downstream Parquet readers (BI, Python, data-warehouse tools) and file paths. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG18), and test representative read/write paths in staging before rolling out changes.
- **JA**: pg_parquet 0.6.2（対応: PG18）の周辺コンポーネントを更新する前に、Parquet を読み込む後続分析ツール群と保存先パス構成 との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG18）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: Before updating adjacent components around pg_similarity 1.0 (PG15–19), check compatibility with application matching pipelines and search-ranking post-processors. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG15–19), and test representative read/write paths in staging before rolling out changes.
- **JA**: pg_similarity 1.0（対応: PG15–19）の周辺コンポーネントを更新する前に、アプリ側の照合・名寄せパイプラインおよび検索順位付け後処理 との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG15–19）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: Before updating adjacent components around pg_stat_kcache 2.3.2 (PG15–19), check compatibility with monitoring collectors, dashboards, and pg_stat_statements pairing assumptions. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG15–19), and test representative read/write paths in staging before rolling out changes.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の周辺コンポーネントを更新する前に、監視コレクター・ダッシュボードおよび統計収集の連携前提 との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG15–19）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: Before updating adjacent components around pg_statsinfo 18.0 (PG18), check compatibility with external monitoring scripts, log parsers, and snapshot-report consumers. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG18), and test representative read/write paths in staging before rolling out changes.
- **JA**: pg_statsinfo 18.0（対応: PG18）の周辺コンポーネントを更新する前に、外部監視スクリプト・ログ解析処理・スナップショットレポート利用者 との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG18）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: Before updating adjacent components around pg_tokenizer 0.1.1 (PG15–18), check compatibility with downstream search indexers and text-preprocessing pipeline stages. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG15–18), and test representative read/write paths in staging before rolling out changes.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の周辺コンポーネントを更新する前に、後続の検索インデクサーおよびテキスト前処理パイプライン との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG15–18）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: Before updating adjacent components around pg_uuidv7 1.8.0 (PG15–19), check compatibility with application ORM UUID mappings, API serializers, and replica consumers. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG15–19), and test representative read/write paths in staging before rolling out changes.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の周辺コンポーネントを更新する前に、アプリ ORM の UUID マッピング・API シリアライザ・レプリカ参照側 との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG15–19）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: Before updating adjacent components around sqlite_fdw 2.5.0 (PG18), check compatibility with external SQLite file format versions and host tools writing those files. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG18), and test representative read/write paths in staging before rolling out changes.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の周辺コンポーネントを更新する前に、外部 SQLite ファイル形式バージョンおよび更新元ホストツール との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG18）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: Before updating adjacent components around vectorscale 0.9.1 (PG15–18), check compatibility with embedding model pipelines, vector dimension contracts, and client SDKs. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG15–18), and test representative read/write paths in staging before rolling out changes.
- **JA**: vectorscale 0.9.1（対応: PG15–18）の周辺コンポーネントを更新する前に、埋め込みモデル生成パイプライン・次元数契約・クライアント SDK との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG15–18）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: Before updating adjacent components around zhparser 2.3 (PG15–19), check compatibility with custom SCWS dictionaries and Chinese search-client query builders. Verify that each dependent tool or service expects the same data format, behavior, and PostgreSQL major (PG15–19), and test representative read/write paths in staging before rolling out changes.
- **JA**: zhparser 2.3（対応: PG15–19）の周辺コンポーネントを更新する前に、SCWS カスタム辞書および中国語検索クライアントのクエリ構築部 との互換性を確認してください。各依存ツール・サービスが期待するデータ形式・動作・対象 PostgreSQL メジャー（PG15–19）が一致しているかを点検し、変更展開前に検証環境で代表的な参照／更新経路をテストしてください。
