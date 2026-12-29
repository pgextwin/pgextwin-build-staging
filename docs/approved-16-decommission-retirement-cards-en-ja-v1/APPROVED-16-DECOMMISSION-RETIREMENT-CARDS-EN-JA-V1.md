# Approved 16 Extensions: Sunset, Decommission & Retirement Planning Cards (EN/JA)

Pivoted from overlapping security/vulnerability request (`#1982` `02b20ce65470de3350f66b71ed41dfa25c701d14`, `#2012` `0ce70a322693480b483153a93d244f0f21fd8a5d`, `#2016` `36f0c6ee2ea3a12af530b72fba4528f098a7571e`).
Covers business/team decommission planning—inventorying consumers, preserving final archives, and retiring runbooks/monitoring—for the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: When planning retirement of hll 2.21 (PG18) from a system, first inventory all dependent BI dashboards, rollup jobs, and stored sketch columns. Before decommission, export final historical aggregate totals needed for reporting continuity. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: hll 2.21（対応: PG18）をシステムから廃止・リタイアする際は、まず依存している BI ダッシュボード・集計ジョブ・保存スケッチ列 を棚卸ししてください。撤去前の必須準備: レポート継続に必要な過去集計値を最終出力すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: When planning retirement of icu_ext 1.11.0 (PG18) from a system, first inventory all dependent indexes, sort-dependent queries, and locale helper calls. Before decommission, document database collation fallbacks before removing extension references. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: icu_ext 1.11.0（対応: PG18）をシステムから廃止・リタイアする際は、まず依存している 索引・並び替え依存クエリ・ロケール補助関数呼び出し を棚卸ししてください。撤去前の必須準備: 拡張参照を外す前に DB 照合順序の代替方針を記録すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: When planning retirement of odbc_fdw 0.5.2.3 (rev 2) (PG15–19) from a system, first inventory all dependent foreign servers, user mappings, DSNs, and scheduled integration jobs. Before decommission, revoke external-DB credentials and clean up host DSN configs after cutover. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）をシステムから廃止・リタイアする際は、まず依存している 外部サーバ・ユーザーマッピング・DSN・定期連携ジョブ を棚卸ししてください。撤去前の必須準備: 切替後に外部 DB 認証情報の失効とホスト DSN 整理を行うこと。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: When planning retirement of pg_graphql 1.6.3 (PG15–18) from a system, first inventory all dependent external GraphQL API clients, gateways, and code-generation pipelines. Before decommission, confirm zero active client traffic remains before retiring the exposed schema. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）をシステムから廃止・リタイアする際は、まず依存している 外部 GraphQL API クライアント・ゲートウェイ・コード生成処理 を棚卸ししてください。撤去前の必須準備: 公開スキーマ停止前に稼働中クライアント通信がゼロであることを確認すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: When planning retirement of pg_hashids 1.2.1 (PG18) from a system, first inventory all dependent APIs, links, and services encoding or decoding Hashids identifiers. Before decommission, preserve lookup mappings for any previously issued external IDs. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: pg_hashids 1.2.1（対応: PG18）をシステムから廃止・リタイアする際は、まず依存している Hashids 識別子を変換・参照する API・リンク・サービス を棚卸ししてください。撤去前の必須準備: 発行済み外部 ID の参照に必要な対応表を保持すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: When planning retirement of pg_jieba 2.0.1 (PG15–19) from a system, first inventory all dependent Chinese search configs, tsvector columns, and custom dictionary assets. Before decommission, archive custom dictionary revisions and confirm replacement search indexing. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）をシステムから廃止・リタイアする際は、まず依存している 中国語検索設定・tsvector 列・カスタム辞書資産 を棚卸ししてください。撤去前の必須準備: カスタム辞書改訂版を保管し代替検索索引への切替完了を確認すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: When planning retirement of pg_jsonschema 0.3.4 (PG15–18) from a system, first inventory all dependent table constraints and application write paths relying on JSON validation. Before decommission, verify replacement validation lives in the app or database before dropping constraints. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）をシステムから廃止・リタイアする際は、まず依存している JSON 検証制約および依存するアプリ書込経路 を棚卸ししてください。撤去前の必須準備: 制約解除前に代替検証がアプリ／DB 側で稼働していることを確認すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: When planning retirement of pg_parquet 0.6.2 (PG18) from a system, first inventory all dependent scheduled export/import pipelines and downstream Parquet file consumers. Before decommission, confirm archival ownership of existing Parquet files before retiring jobs. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: pg_parquet 0.6.2（対応: PG18）をシステムから廃止・リタイアする際は、まず依存している 定期入出力パイプラインおよび後続 Parquet 参照ツール を棚卸ししてください。撤去前の必須準備: ジョブ停止前に既存 Parquet ファイルの保管責任先を確定すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: When planning retirement of pg_similarity 1.0 (PG15–19) from a system, first inventory all dependent deduplication jobs, matching queries, and auxiliary similarity cache tables. Before decommission, verify replacement matching logic meets accuracy needs before decommission. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: pg_similarity 1.0（対応: PG15–19）をシステムから廃止・リタイアする際は、まず依存している 名寄せジョブ・照合クエリ・類似度キャッシュ補助表 を棚卸ししてください。撤去前の必須準備: 廃止前に代替照合ロジックが精度要件を満たすことを確認すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: When planning retirement of pg_stat_kcache 2.3.2 (PG15–19) from a system, first inventory all dependent monitoring scrapers, dashboards, and historical performance-export jobs. Before decommission, archive historical stats baselines and silence obsolete alert rules. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）をシステムから廃止・リタイアする際は、まず依存している 監視コレクター・ダッシュボード・性能履歴出力ジョブ を棚卸ししてください。撤去前の必須準備: 過去統計ベースラインを保管し不要アラートルールを無効化すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: When planning retirement of pg_statsinfo 18.0 (PG18) from a system, first inventory all dependent snapshot schedules, repository tables, and automated DBA report scripts. Before decommission, export required audit/capacity snapshots before retiring repository tables. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: pg_statsinfo 18.0（対応: PG18）をシステムから廃止・リタイアする際は、まず依存している 定期スナップショット処理・格納表・自動運用レポート を棚卸ししてください。撤去前の必須準備: 格納表整理前に必要な監査／容量スナップショットを出力すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: When planning retirement of pg_tokenizer 0.1.1 (PG15–18) from a system, first inventory all dependent tokenization rules, ingestion pipelines, and downstream search indexes. Before decommission, archive rule notes and verify downstream pipelines no longer invoke the extension. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）をシステムから廃止・リタイアする際は、まず依存している トークン化ルール・取込パイプライン・後続検索索引 を棚卸ししてください。撤去前の必須準備: ルールメモを保管し後続パイプラインからの呼び出し停止を確認すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: When planning retirement of pg_uuidv7 1.8.0 (PG15–19) from a system, first inventory all dependent default-key expressions, insert pipelines, and ORM mappings using UUIDv7. Before decommission, confirm existing UUIDv7 values remain valid keys under the replacement generator. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）をシステムから廃止・リタイアする際は、まず依存している 既定キー生成式・挿入経路・UUIDv7 利用 ORM マッピング を棚卸ししてください。撤去前の必須準備: 代替生成方式へ移っても既存 UUIDv7 値が有効なキーとして維持されることを確認すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: When planning retirement of sqlite_fdw 2.5.0 (PG18) from a system, first inventory all dependent foreign tables, sync jobs, and host paths pointing to SQLite files. Before decommission, confirm final archival of SQLite source files before removing host access. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）をシステムから廃止・リタイアする際は、まず依存している 外部テーブル・同期ジョブ・SQLite ファイル参照パス を棚卸ししてください。撤去前の必須準備: ホストアクセス削除前に SQLite 元ファイルの最終保管を確認すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: When planning retirement of vectorscale 0.9.1 (PG15–18) from a system, first inventory all dependent embedding pipelines, vector indexes, and semantic-search clients. Before decommission, export needed embeddings and confirm client fallback search works before removal. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: vectorscale 0.9.1（対応: PG15–18）をシステムから廃止・リタイアする際は、まず依存している 埋め込み生成処理・ベクトル索引・意味検索クライアント を棚卸ししてください。撤去前の必須準備: 必要ベクトルを出力しクライアント側代替検索の稼働を確認すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: When planning retirement of zhparser 2.3 (PG15–19) from a system, first inventory all dependent Chinese full-text search indexes, parser bindings, and SCWS dictionaries. Before decommission, archive SCWS custom dictionaries and verify replacement search coverage. After removal, confirm zero lingering references and retire associated runbooks, alerts, and monitoring entries.
- **JA**: zhparser 2.3（対応: PG15–19）をシステムから廃止・リタイアする際は、まず依存している 中国語全文検索索引・パーサー設定・SCWS 辞書 を棚卸ししてください。撤去前の必須準備: SCWS カスタム辞書を保管し代替検索の網羅性を確認すること。廃止後は、残存参照がゼロであることと、関連する運用手順書・アラート・監視項目の整理完了を確認してください。
