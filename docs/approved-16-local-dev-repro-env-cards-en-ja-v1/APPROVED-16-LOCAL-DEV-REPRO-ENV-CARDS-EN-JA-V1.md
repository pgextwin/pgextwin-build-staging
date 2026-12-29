# Approved 16 Extensions: Local Dev & Repro Environment Check Cards (EN/JA)

Pivoted from overlapping troubleshooting/log-collection request (`#1979` `21573c71a7e9`, `#2016` `36f0c6ee2ea3`, `#1947` `5cf69a549a2b`).
Covers lightweight local development and reproducible test-environment setup essentials for the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, or external registration.

## hll (`2.21` / `PG18`)

- **EN**: To set up a reproducible local dev environment for hll 2.21 (PG18), prepare a clean PG18 database populated with small synthetic HyperLogLog sketch fixtures. Ensure repeatability by confirming matching hll version and deterministic sample dataset row counts across developer machines (never copy production secrets or private data into local fixtures).
- **JA**: hll 2.21（対応: PG18）のローカル開発・再現環境を整える際は、小規模な合成 HyperLogLog スケッチ fixture を投入したクリーンな PG18 DB を用意してください。再現性を確保するため、開発端末間での hll 版一致およびサンプルデータ件数の一致 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: To set up a reproducible local dev environment for icu_ext 1.11.0 (PG18), prepare a PG18 instance with documented encoding, collation, and multilingual sample strings. Ensure repeatability by confirming matching OS locale settings so sort-order tests remain reproducible locally (never copy production secrets or private data into local fixtures).
- **JA**: icu_ext 1.11.0（対応: PG18）のローカル開発・再現環境を整える際は、文字コード・照合順序・多言語サンプル文字列を明示した PG18 環境 を用意してください。再現性を確保するため、並び替えテストをローカルで再現できるよう OS ロケール設定を揃えること を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: To set up a reproducible local dev environment for odbc_fdw 0.5.2.3 (rev 2) (PG15–19), prepare an isolated local ODBC test data source with non-production credentials and DSN notes. Ensure repeatability by confirming matching Windows ODBC driver version and clear mock-data reset steps (never copy production secrets or private data into local fixtures).
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）のローカル開発・再現環境を整える際は、非本番認証情報と DSN メモ付きの隔離されたローカル ODBC テスト接続先 を用意してください。再現性を確保するため、Windows ODBC ドライバ版一致およびモックデータの初期化手順 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: To set up a reproducible local dev environment for pg_graphql 1.6.3 (PG15–18), prepare a minimal schema with seeded sample tables and read-only GraphQL test queries. Ensure repeatability by confirming documented extension version and sanitized API query fixtures without production data (never copy production secrets or private data into local fixtures).
- **JA**: pg_graphql 1.6.3（対応: PG15–18）のローカル開発・再現環境を整える際は、サンプル表と参照系 GraphQL テストクエリを揃えた最小スキーマ を用意してください。再現性を確保するため、本番データを含まないマスク済みクエリ fixture と拡張版の明記 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: To set up a reproducible local dev environment for pg_hashids 1.2.1 (PG18), prepare a fixed set of integer IDs and a dedicated non-secret test-only encoding config. Ensure repeatability by confirming clear separation between test-only salts/settings and any production secrets (never copy production secrets or private data into local fixtures).
- **JA**: pg_hashids 1.2.1（対応: PG18）のローカル開発・再現環境を整える際は、固定整数 ID 群と本番外専用のテスト用エンコード設定 を用意してください。再現性を確保するため、テスト用設定と本番シークレットの明確な分離 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: To set up a reproducible local dev environment for pg_jieba 2.0.1 (PG15–19), prepare a small Chinese sample corpus with expected tokenization outputs and custom-dict notes. Ensure repeatability by confirming matching dictionary files placed identically on every local verification instance (never copy production secrets or private data into local fixtures).
- **JA**: pg_jieba 2.0.1（対応: PG15–19）のローカル開発・再現環境を整える際は、期待トークン化結果とカスタム辞書メモを添えた小規模中国語サンプル を用意してください。再現性を確保するため、各ローカル検証環境への同一辞書ファイルの配置一致 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: To set up a reproducible local dev environment for pg_jsonschema 0.3.4 (PG15–18), prepare paired valid and invalid JSON test fixtures mapped to each validation schema. Ensure repeatability by confirming exact schema draft version noted alongside the local PostgreSQL major (never copy production secrets or private data into local fixtures).
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）のローカル開発・再現環境を整える際は、各検証スキーマに対応する正常・異常 JSON テスト fixture ペア を用意してください。再現性を確保するため、ローカル PG メジャーと使用スキーマ仕様版の併記 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: To set up a reproducible local dev environment for pg_parquet 0.6.2 (PG18), prepare a dedicated local scratch folder containing tiny synthetic Parquet sample files. Ensure repeatability by confirming clean path configuration with no references to shared production storage (never copy production secrets or private data into local fixtures).
- **JA**: pg_parquet 0.6.2（対応: PG18）のローカル開発・再現環境を整える際は、小規模な合成 Parquet サンプルを置いた専用のローカル作業フォルダ を用意してください。再現性を確保するため、本番共有ストレージを参照しない独立したローカルパス構成 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: To set up a reproducible local dev environment for pg_similarity 1.0 (PG15–19), prepare curated string-pair fixtures covering exact, near-match, and non-match cases. Ensure repeatability by confirming documented algorithm selection so local score checks stay repeatable (never copy production secrets or private data into local fixtures).
- **JA**: pg_similarity 1.0（対応: PG15–19）のローカル開発・再現環境を整える際は、完全一致・類似・非一致を網羅した文字列ペア fixture を用意してください。再現性を確保するため、ローカルのスコア検証を再現可能にするアルゴリズム選択の明記 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: To set up a reproducible local dev environment for pg_stat_kcache 2.3.2 (PG15–19), prepare a repeatable synthetic query script to generate observable kernel resource metrics. Ensure repeatability by confirming documented stats-collection settings and isolated reset steps before each run (never copy production secrets or private data into local fixtures).
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）のローカル開発・再現環境を整える際は、カーネル資源統計を観測できる再現可能な合成クエリスクリプト を用意してください。再現性を確保するため、実行前ごとの統計リセット手順と収集設定の明記 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: To set up a reproducible local dev environment for pg_statsinfo 18.0 (PG18), prepare a standalone PG18 test instance with shortened non-production snapshot test cycles. Ensure repeatability by confirming separate local repository tables and clear cleanup steps to avoid leftover logs (never copy production secrets or private data into local fixtures).
- **JA**: pg_statsinfo 18.0（対応: PG18）のローカル開発・再現環境を整える際は、非本番向けの短いスナップショット検証周期を持つ独立 PG18 テスト環境 を用意してください。再現性を確保するため、残骸ログ防止のためのローカル格納表分離と後片付け手順 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: To set up a reproducible local dev environment for pg_tokenizer 0.1.1 (PG15–18), prepare sample multilingual or domain text fixtures paired with expected token arrays. Ensure repeatability by confirming pinned preprocessing rule notes matching the target PostgreSQL major (never copy production secrets or private data into local fixtures).
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）のローカル開発・再現環境を整える際は、期待トークン配列と対になったサンプル文書 fixture を用意してください。再現性を確保するため、対象 PG メジャーと対応する前処理ルールメモの固定 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: To set up a reproducible local dev environment for pg_uuidv7 1.8.0 (PG15–19), prepare a minimal keyed test table for verifying uniqueness, format parsing, and ordering. Ensure repeatability by confirming matching host clock discipline notes for reproducible timestamp-prefix checks (never copy production secrets or private data into local fixtures).
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）のローカル開発・再現環境を整える際は、一意性・形式検証・時刻順確認用の最小主キーテスト表 を用意してください。再現性を確保するため、時刻プレフィックス確認を再現するためのホスト時刻前提の記録 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: To set up a reproducible local dev environment for sqlite_fdw 2.5.0 (PG18), prepare a tiny disposable SQLite fixture file stored in a local test directory. Ensure repeatability by confirming explicit read-only/read-write mode notes and clean reset copy before test runs (never copy production secrets or private data into local fixtures).
- **JA**: sqlite_fdw 2.5.0（対応: PG18）のローカル開発・再現環境を整える際は、ローカル検証ディレクトリに配置した使い捨て SQLite fixture ファイル を用意してください。再現性を確保するため、テスト前の複製リセット手順と参照／更新モードの明記 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: To set up a reproducible local dev environment for vectorscale 0.9.1 (PG15–18), prepare a small synthetic embedding dataset with fixed dimension and baseline test queries. Ensure repeatability by confirming documented memory expectations so developer laptops can run smoke tests reliably (never copy production secrets or private data into local fixtures).
- **JA**: vectorscale 0.9.1（対応: PG15–18）のローカル開発・再現環境を整える際は、固定次元の小規模合成埋め込みデータと基準検索クエリ を用意してください。再現性を確保するため、開発端末でも安定実行できるよう必要メモリの目安を明記すること を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。

## zhparser (`2.3` / `PG15–19`)

- **EN**: To set up a reproducible local dev environment for zhparser 2.3 (PG15–19), prepare a small Chinese phrase fixture suite and documented SCWS dictionary setup. Ensure repeatability by confirming identical dictionary placement across developer environments for repeatable segmentation (never copy production secrets or private data into local fixtures).
- **JA**: zhparser 2.3（対応: PG15–19）のローカル開発・再現環境を整える際は、小規模中国語フレーズ fixture 群と SCWS 辞書セットアップメモ を用意してください。再現性を確保するため、開発環境間での分割結果再現のための同一辞書配置 を確認してください（本番シークレットや非公開データをローカル fixture へ持ち込まないこと）。
