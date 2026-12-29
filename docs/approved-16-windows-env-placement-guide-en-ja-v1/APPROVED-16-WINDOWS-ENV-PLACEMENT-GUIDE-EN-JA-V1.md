# Approved 16 Extensions: Windows Environment & Placement Guide (EN/JA)

Pivoted from overlapping troubleshooting/FAQ requests (`#1947` `5cf69a549a2b`, `#1979` `21573c71a7e9`, `#1974` `0301c42cd438`).
Covers Windows x64 runtime prerequisites, file-placement root verification, and service-account permission checks for the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Does not reference non-included 23, in-progress 2, `hold 48`, or private `watch 2`.
- **Placeholder**: `{{PG_INSTALL_ROOT}}` (machine-specific PostgreSQL Windows installation root; 16 EN + 16 JA = 32 occurrences).
- **Guards**: Staging draft PR only. No formal inclusion, publication, signing, merge, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: Before operating hll 2.21 (PG18, HyperLogLog cardinality estimator extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG18) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で hll 2.21（対応: PG18、HyperLogLog によるカーディナリティ推定拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG18）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: Before operating icu_ext 1.11.0 (PG18, ICU collation and Unicode helper extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG18) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で icu_ext 1.11.0（対応: PG18、ICU 照合順序・Unicode 補助拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG18）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: Before operating odbc_fdw 0.5.2.3 (rev 2) (PG15–19, ODBC foreign data wrapper extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG15–19) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19、ODBC 外部データラッパー拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG15–19）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: Before operating pg_graphql 1.6.3 (PG15–18, GraphQL API extension for PostgreSQL) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG15–18) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で pg_graphql 1.6.3（対応: PG15–18、PostgreSQL 向け GraphQL API 拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG15–18）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: Before operating pg_hashids 1.2.1 (PG18, Hashids short ID encoding extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG18) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で pg_hashids 1.2.1（対応: PG18、Hashids による短縮IDエンコード拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG18）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: Before operating pg_jieba 2.0.1 (PG15–19, Jieba Chinese full-text search parser extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG15–19) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で pg_jieba 2.0.1（対応: PG15–19、Jieba 中国語全文検索パーサー拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG15–19）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: Before operating pg_jsonschema 0.3.4 (PG15–18, JSON Schema validation extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG15–18) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で pg_jsonschema 0.3.4（対応: PG15–18、JSON Schema 検証拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG15–18）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: Before operating pg_parquet 0.6.2 (PG18, Parquet read/write integration extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG18) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で pg_parquet 0.6.2（対応: PG18、Parquet 読み書き連携拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG18）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: Before operating pg_similarity 1.0 (PG15–19, String and token similarity functions extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG15–19) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で pg_similarity 1.0（対応: PG15–19、文字列・トークン類似度関数拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG15–19）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: Before operating pg_stat_kcache 2.3.2 (PG15–19, Kernel-level query resource statistics extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG15–19) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で pg_stat_kcache 2.3.2（対応: PG15–19、カーネル層のクエリ資源統計拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG15–19）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: Before operating pg_statsinfo 18.0 (PG18, PostgreSQL statistics and monitoring helper extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG18) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で pg_statsinfo 18.0（対応: PG18、PostgreSQL 統計・監視補助拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG18）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: Before operating pg_tokenizer 0.1.1 (PG15–18, Text tokenizer extension for search pipelines) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG15–18) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で pg_tokenizer 0.1.1（対応: PG15–18、検索パイプライン向けテキストトークナイザ拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG15–18）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: Before operating pg_uuidv7 1.8.0 (PG15–19, Time-ordered UUIDv7 generator extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG15–19) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で pg_uuidv7 1.8.0（対応: PG15–19、時系列順 UUIDv7 生成拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG15–19）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: Before operating sqlite_fdw 2.5.0 (PG18, SQLite foreign data wrapper extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG18) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で sqlite_fdw 2.5.0（対応: PG18、SQLite 外部データラッパー拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG18）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: Before operating vectorscale 0.9.1 (PG15–18, High-scale vector indexing extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG15–18) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で vectorscale 0.9.1（対応: PG15–18、大規模ベクトル索引拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG15–18）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: Before operating zhparser 2.3 (PG15–19, SCWS-based Chinese full-text search parser extension) on Windows x64, confirm the target PostgreSQL instance matches a supported major (PG15–19) and install under {{PG_INSTALL_ROOT}}. Verify that the PostgreSQL Windows service account has read/execute access to placed extension files and restart the service only if your deployment procedure requires reloading shared libraries.
- **JA**: Windows x64 環境で zhparser 2.3（対応: PG15–19、SCWS ベース中国語全文検索パーサー拡張）を運用する前に、対象 PostgreSQL が対応メジャー（PG15–19）と一致することと、配置先が {{PG_INSTALL_ROOT}} 配下であることを確認してください。配置された拡張ファイルに対して PostgreSQL の Windows サービスアカウントが読み取り・実行権限を持つか確認し、共有ライブラリの再読み込みが必要な構成の場合のみサービス再起動を行ってください。
