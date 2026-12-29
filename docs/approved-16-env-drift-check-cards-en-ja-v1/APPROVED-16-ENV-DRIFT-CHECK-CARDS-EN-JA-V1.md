# Approved 16 Extensions: Cross-Environment Configuration Drift Check Cards (EN/JA)

Pivoted from overlapping audit-evidence/change-history request (`#2016` `36f0c6ee2ea3a12af530b72fba4528f098a7571e`, `#2010` `5381bfe43f8a4c4e28fc370c2abf6d07297957e3`).
Covers periodic drift checks across dev, staging, and production environments for the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Authoring role**: Gemini App Task draft input.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, rename, visibility change, deletion, billing, new denominator, or new gate.

## hll (`2.21` / `PG18`)

- **EN**: To detect configuration drift for hll 2.21 (PG18), compare installed hll version, PostgreSQL major (PG18), and sketch precision policies across dev, staging, and production. Check procedure: compare pg_extension.extversion and rollup-job configs across dev, staging, and prod. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: hll 2.21（対応: PG18）の多環境構成ドリフト点検では、開発・検証・本番間で 導入済み hll 版・PG メジャー（PG18）・スケッチ精度方針 を比較してください。確認手順: 開発／検証／本番で pg_extension.extversion と集計ジョブ設定を比較する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: To detect configuration drift for icu_ext 1.11.0 (PG18), compare database encoding, ICU collation baselines, and OS locale levels across dev, staging, and production. Check procedure: verify collation metadata and sort outcomes match across every environment. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: icu_ext 1.11.0（対応: PG18）の多環境構成ドリフト点検では、開発・検証・本番間で DB 文字コード・ICU 照合順序基準・OS ロケール版 を比較してください。確認手順: 全環境で照合順序メタデータと並び替え結果が一致するか確認する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: To detect configuration drift for odbc_fdw 0.5.2.3 (rev 2) (PG15–19), compare Windows ODBC driver versions, DSN option layouts, and foreign-server definitions across dev, staging, and production. Check procedure: diff non-secret server options and driver versions between staging and prod hosts. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）の多環境構成ドリフト点検では、開発・検証・本番間で Windows ODBC ドライバ版・DSN 設定構成・外部サーバ定義 を比較してください。確認手順: 検証・本番ホスト間で非秘密のサーバオプションとドライバ版を突合する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: To detect configuration drift for pg_graphql 1.6.3 (PG15–18), compare extension versions, exposed schema boundaries, and GraphQL query-limit settings across dev, staging, and production. Check procedure: compare introspected schema shapes and version records across environments. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: pg_graphql 1.6.3（対応: PG15–18）の多環境構成ドリフト点検では、開発・検証・本番間で 拡張版・公開スキーマ境界・GraphQL クエリ制限設定 を比較してください。確認手順: 環境間でスキーマ構造とバージョン記録を比較する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: To detect configuration drift for pg_hashids 1.2.1 (PG18), compare installed extension versions and non-secret encoding policy parameters across dev, staging, and production. Check procedure: verify config parity metadata without exporting or comparing raw salts in logs. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: pg_hashids 1.2.1（対応: PG18）の多環境構成ドリフト点検では、開発・検証・本番間で 導入済み拡張版と非秘密のエンコード方針パラメータ を比較してください。確認手順: 生ソルトをログへ出さずに設定一致メタデータのみ確認する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: To detect configuration drift for pg_jieba 2.0.1 (PG15–19), compare extension versions, text-search configurations, and custom dictionary revisions across dev, staging, and production. Check procedure: compare dictionary file identifiers and tokenization outputs on fixed sample text. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: pg_jieba 2.0.1（対応: PG15–19）の多環境構成ドリフト点検では、開発・検証・本番間で 拡張版・全文検索設定・カスタム辞書改訂版 を比較してください。確認手順: 固定サンプル文書で辞書改訂識別子とトークン化出力を比較する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: To detect configuration drift for pg_jsonschema 0.3.4 (PG15–18), compare active JSON Schema definitions, constraint names, and extension versions across dev, staging, and production. Check procedure: diff schema revision identifiers and constraint definitions across dev, staging, and prod. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）の多環境構成ドリフト点検では、開発・検証・本番間で 有効な JSON Schema 定義・制約名・拡張版 を比較してください。確認手順: 開発／検証／本番でスキーマ改訂識別子と制約定義の差分を確認する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: To detect configuration drift for pg_parquet 0.6.2 (PG18), compare extension versions, Parquet output path patterns, and compression/format choices across dev, staging, and production. Check procedure: verify staging mirrors production storage-path rules without sharing live buckets. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: pg_parquet 0.6.2（対応: PG18）の多環境構成ドリフト点検では、開発・検証・本番間で 拡張版・Parquet 出力パス規約・圧縮／形式設定 を比較してください。確認手順: 本番バケットを共有せず出力パス規約のみ検証環境へ揃っているか確認する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: To detect configuration drift for pg_similarity 1.0 (PG15–19), compare installed extension versions, chosen similarity functions, and threshold policies across dev, staging, and production. Check procedure: compare scoring settings and test outputs on a fixed string-pair fixture. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: pg_similarity 1.0（対応: PG15–19）の多環境構成ドリフト点検では、開発・検証・本番間で 導入済み拡張版・選択類似度関数・閾値方針 を比較してください。確認手順: 固定文字列ペア fixture でスコア設定と出力結果を比較する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: To detect configuration drift for pg_stat_kcache 2.3.2 (PG15–19), compare extension versions, stats-collection settings, and monitoring dashboard queries across dev, staging, and production. Check procedure: confirm staging captures the same metric shape as prod to validate dashboards. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）の多環境構成ドリフト点検では、開発・検証・本番間で 拡張版・統計収集設定・監視ダッシュボードクエリ を比較してください。確認手順: ダッシュボード検証のため検証環境と本番で取得指標構成が一致するか確認する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: To detect configuration drift for pg_statsinfo 18.0 (PG18), compare extension versions, snapshot interval settings, and repository retention rules across dev, staging, and production. Check procedure: compare collection configs and repository schema versions across monitored nodes. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: pg_statsinfo 18.0（対応: PG18）の多環境構成ドリフト点検では、開発・検証・本番間で 拡張版・スナップショット間隔設定・格納表保持ルール を比較してください。確認手順: 監視対象ノード間で収集設定と格納表スキーマ版を比較する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: To detect configuration drift for pg_tokenizer 0.1.1 (PG15–18), compare extension versions, tokenization pipeline rules, and preprocessing configs across dev, staging, and production. Check procedure: verify sample text yields identical token arrays across dev, staging, and prod. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）の多環境構成ドリフト点検では、開発・検証・本番間で 拡張版・トークン化パイプライン規則・前処理設定 を比較してください。確認手順: 開発／検証／本番でサンプル文が同一トークン配列を返すか確認する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: To detect configuration drift for pg_uuidv7 1.8.0 (PG15–19), compare extension versions, default-key expressions, and host time-sync configurations across dev, staging, and production. Check procedure: compare table default definitions and clock-sync posture across environments. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）の多環境構成ドリフト点検では、開発・検証・本番間で 拡張版・既定キー生成式・ホスト時刻同期設定 を比較してください。確認手順: 環境間でテーブル既定式と時刻同期構成を比較する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: To detect configuration drift for sqlite_fdw 2.5.0 (PG18), compare extension versions, foreign-server path conventions, and read/write mode options across dev, staging, and production. Check procedure: diff non-sensitive server options and confirm staging uses isolated SQLite copies. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: sqlite_fdw 2.5.0（対応: PG18）の多環境構成ドリフト点検では、開発・検証・本番間で 拡張版・外部サーバパス規約・参照／更新モード設定 を比較してください。確認手順: 非機密のサーバ設定差分を確認し検証環境が独立 SQLite 複製を使うか点検する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: To detect configuration drift for vectorscale 0.9.1 (PG15–18), compare extension versions, embedding dimensions, and index build/search parameters across dev, staging, and production. Check procedure: verify index-definition parity and query behavior across staging and prod. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: vectorscale 0.9.1（対応: PG15–18）の多環境構成ドリフト点検では、開発・検証・本番間で 拡張版・埋め込み次元数・索引構築／検索パラメータ を比較してください。確認手順: 検証・本番間で索引定義と検索挙動の一致を確認する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。

## zhparser (`2.3` / `PG15–19`)

- **EN**: To detect configuration drift for zhparser 2.3 (PG15–19), compare extension versions, SCWS dictionary revisions, and parser config bindings across dev, staging, and production. Check procedure: compare dictionary identifiers and search outputs on fixed Chinese sample phrases. Log any intentional environment differences explicitly with reason and owner role (avoid raw secrets).
- **JA**: zhparser 2.3（対応: PG15–19）の多環境構成ドリフト点検では、開発・検証・本番間で 拡張版・SCWS 辞書改訂版・パーサー設定紐付け を比較してください。確認手順: 固定中国語フレーズで辞書識別子と検索結果を比較する。意図的な環境差がある場合は、秘密情報を除き理由と担当ロールを明記して記録してください。
