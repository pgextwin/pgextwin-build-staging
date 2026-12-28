# 正式収録対象・条件付き対象 11件 機能保証充実化 直接入力（direct input v1）

- **根拠判断表**: `staging PR #1866`（`rehearsal/formal-inclusion-decision-table-16-direct-input-v1`, HEAD `e240040e97c991710b1c727b538eafd533c10b84`）
- **対象件数**: **11 件**（16 件判定表のうち `functionalGuarantee: required` の全 11 件）
  - B3（3件）: `parquet_fdw`, `parquet_s3_fdw`, `pg_parquet`
  - B4（4件）: `pg_graphql`, `pg_jsonschema`, `vectorscale`, `wrappers`
  - C1（3件）: `pg_jieba`, `pg_tokenizer`, `zhparser`
  - 監視一式（1件）: `pg_statsinfo`
- **除外件数（対象外据え置き 5 件）**: `pg_mooncake`・`zombodb`・`citus`・`documentdb`・`pg_net`（およびグループ A・`odbc_fdw` は対象外のため含めない）。
- **進捗増分**: 対象 11 件の機能保証直接入力 **`0/11 → 11/11`**（16 件判定表の対象分すべて完備）。正式収録・公開・正式候補数の分子は不変。**新しい分母・ゲート・未完了項目は一切追加しない。**
- **安全ガード**: `draftOnly: true` / `merged: false` / `published: false` / `formallyIncluded: false` / `signed: false` / `upstreamSent: false` / `billed: false` / `noNewDenominatorsOrGates: true`
- **照合日**: `2026-12-29`（JST）

---

## 1. 対象 11 件のファイル単位 機能保証直接入力

### 1.1 `parquet_fdw`（B3 / `#1861` / `adjust/parquet_fdw@086e567b`）
- **未被覆の上流テスト**: 候補プローブ未実施（`0/5` 枠）。上流のローカル Parquet 読み取り・型変換・述語プッシュダウン・マルチファイル FOREIGN TABLE テストを Windows 候補スモークへ組み込む。
- **Windows 固有確認**: MSVC x64 ビルド定義（`.def`/export）、vcpkg 動的 Apache Arrow / Parquet DLL 解決、Windows パス区切り文字（`\` / ドライブレター）でのローカル Parquet ファイル読み取り。
- **ライセンス / NOTICE 確認**: 上流 `LICENSE.md`（PostgreSQL License）＋同梱 Apache Arrow / Parquet DLL の `THIRD-PARTY-NOTICES.md` を最終 ZIP に同梱照合。

### 1.2 `parquet_s3_fdw`（B3 / `#1861` / `pgspider/parquet_s3_fdw@73c5ae54`）
- **未被覆の上流テスト**: 候補プローブ未実施（`0/5` 枠）。上流 `expected/13.12/parquet_s3_fdw_local.out`・`expected/13.12/parquet_s3_fdw_modify_local.out`・`expected/13.12/import_local.out` 相当のローカル経路と、`parquet_s3_fdw_post_server.out` 相当の S3 経路（または制限注記）を検証対象化。
- **Windows 固有確認**: MSVC C++17 ビルド、Arrow / Parquet ＋ AWS SDK DLL 解決、WinHTTP / Schannel TLS バックエンド動作、Windows パスでのローカル Parquet 読み書き。
- **ライセンス / NOTICE 確認**: 上流 `LICENSE.md`（Toshiba＋adjust PostgreSQL 相当）＋Arrow / Parquet / AWS SDK の `THIRD-PARTY-NOTICES.md` 同梱照合。

### 1.3 `pg_parquet`（B3 / `#1861` / `CrunchyData/pg_parquet@65c5cef6`）
- **未被覆の上流テスト**: 既存プローブ（`#1775/#1794/#1802/#1817`）は PG 16–19 ローカルファイル COPY のみ確認。PG 15（`#1822`）完走、`sql/bootstrap.sql`・アップグレード経路（`sql/pg_parquet--*.sql`）、およびオブジェクトストレージ（S3/Azure/GCS）経路検証または制限注記の確定。
- **Windows 固有確認**: Windows パスでの `COPY ... TO/FROM` Parquet 圧縮オプション・日本語/Unicode パス・並列ワーカー動作・`hasPatches: true` 適用差分の再現確認。
- **ライセンス / NOTICE 確認**: 上流 `LICENSE`（PostgreSQL License）＋静的リンク Rust クレート（`arrow` / `parquet` / `object_store` 等）の配布閉包 `THIRD-PARTY-NOTICES.md` 同梱照合。

### 1.4 `pg_graphql`（B4 / `#1862` / `supabase/pg_graphql@b0f17eb1`）
- **未被覆の上流テスト**: 既存プローブ（`#1778/#1798/#1803/#1807`）は PG 15–18 基本起動・クエリ中心。上流 `sql/directives.sql`・`sql/resolve.sql`・`sql/raise_exception.sql`・`test/expected/aggregate.out` 等の GraphQL リゾルバ／ディレクティブ／例外系回帰を拡張確認。
- **Windows 固有確認**: Windows x64 `cdylib` での `graphql.resolve()` 連続実行・UTF-8 クエリ処理・PG 19 非対応時の明示表記確認。
- **ライセンス / NOTICE 確認**: 上流 `LICENSE`（Apache-2.0）＋`#1784`（282 crates lock 棚卸し）から抽出した Windows 配布閉包 `THIRD-PARTY-NOTICES.md`（OR ライセンス選択・scope 確認済み）の ZIP 照合。

### 1.5 `pg_jsonschema`（B4 / `#1862` / `supabase/pg_jsonschema@cbe74b57`）
- **未被覆の上流テスト**: 既存プローブ（`#1776/#1801/#1806/#1810`）は PG 15–18 基本検証。上流の JSON Schema draft バリデーション・`CHECK` 制約連携・不正スキーマエラー処理（`#[pg_test]` 相当 SQL 検証）を拡充。
- **Windows 固有確認**: Windows x64 `cdylib` での `json_matches_schema` / `jsonb_matches_schema` 大容量 JSONB 検証・PG 19 非対応表記・`site/data/not-included.json` 同時削除の確認。
- **ライセンス / NOTICE 確認**: 上流 `LICENSE`（Apache-2.0）＋`#1784`（269 crates lock 棚卸し）から抽出した配布閉包 `THIRD-PARTY-NOTICES.md` の ZIP 照合。

### 1.6 `vectorscale`（B4 / `#1862` / `timescale/pgvectorscale@9d9851ce`）
- **未被覆の上流テスト**: 既存プローブ（`#1777/#1804/#1809/#1816`）は PG 15–18 単枠通過。`pgvector` 併用での `CREATE EXTENSION vectorscale CASCADE;`、`diskann` インデックス作成・検索・更新・アップグレード SQL（`pgvectorscale/sql/vectorscale--*.sql`）を拡充。
- **Windows 固有確認**: 固定生成 `Cargo.lock`（SHA-256 `d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e`）の再現ビルド、SIMD 命令セット（AVX2/SSE）実行時安全性、`pgvector` 未導入時エラー挙動確認。
- **ライセンス / NOTICE 確認**: 上流 `LICENSE`（PostgreSQL License）・`NOTICE`＋`#1859`（306 crates 棚卸し）から抽出した配布閉包 `THIRD-PARTY-NOTICES.md` の ZIP 照合。

### 1.7 `wrappers`（B4 / `#1862` / `supabase/wrappers@1f5b3f69`）
- **未被覆の上流テスト**: 既存プローブ（`#1836/#1847/#1854`）は Auth0 FDW 単体フィクスチャのみ（PG 15 `#1852`・PG 16 `#1851` は `cancelled`）。PG 15/16 再実行、確定した FDW feature 群ごとの初期化（`wrappers/sql/bootstrap.sql`・`wrappers/sql/finalize.sql`）およびエラーハンドリング確認。
- **Windows 固有確認**: 採用 FDW feature 集合での Windows x64 ビルド時間・バイナリサイズ・TLS（Schannel/rustls）動作・実験的 PG 19（`#1854`）採否確認。
- **ライセンス / NOTICE 確認**: 上流 `LICENSE`・`supabase-wrappers/LICENSE`・`supabase-wrappers-macros/LICENSE`（Apache-2.0）＋採用 FDW 閉包に対する Rust クレート棚卸しと `THIRD-PARTY-NOTICES.md` 照合。

### 1.8 `pg_jieba`（C1 / `#1864` / `jaiminpan/pg_jieba@8120aaf1`）
- **未被覆の上流テスト**: 既存プローブ（`#1780/#1792`）は PG 15–19 スモーク通過。日本語・中国語混在 UTF-8 テキストでの `jiebacfg` / `jiebaqry` / `jiebahmm` / `jiebamp` 各設定・カスタム辞書ロード・`palloc` パッチ箇所（`0001-fix-jieba_lextype-palloc-size.patch`）の境界テストを追加確認。
- **Windows 固有確認**: Windows 既定ロケール（CP932 等）環境下の UTF-8 DB における `share/tsearch_data/` 辞書ファイル読み込み・パス解決・複数バックエンド同時検索。
- **ライセンス / NOTICE 確認**: 上流 `LICENSE`（BSD-3-Clause）＋`cppjieba` v5.0.0（MIT）・`limonp`（MIT）・同梱 UTF-8 辞書来歴の `THIRD-PARTY-NOTICES.md` 照合。

### 1.9 `pg_tokenizer`（C1 / `#1864` / `supervc-stack/pg_tokenizer.rs@2a3afc52`）
- **未被覆の上流テスト**: 既存プローブ（`#1781`）は PG 15–18 マトリクス通過。`tests/init.sql`・`tests/sqllogictest/test.sh` のうち `gemma2b`/`wiki_tocken` 除外後に有効な `bert_base_uncased` / `llmlingua2` およびカスタムモデル登録（`tokenizer_catalog.create_huggingface_model`）の動作を拡充確認。
- **Windows 固有確認**: `shared_preload_libraries = 'pg_tokenizer'` 必須動作、Windows `EXEC_BACKEND`（バックエンドプロセス単位ロード）時のメモリ・初期化再現性、PG 19 非対応表記（`package-limitations.json`）確認。
- **ライセンス / NOTICE 確認**: 上流 `LICENSE`（Apache-2.0）＋静的リンク Rust クレート閉包の `THIRD-PARTY-NOTICES.md` 同梱照合。

### 1.10 `zhparser`（C1 / `#1864` / `amutu/zhparser@dd292fd5`）
- **未被覆の上流テスト**: 既存プローブ（`#1782/#1791`）は PG 15–19 スモーク通過。上流 `sql/zhparser.sql`（`expected/zhparser-debian.out` 照合）・各種 GUC（`zhparser.multi_short` / `zhparser.punctuation_ignore` 等）・PG 19 shim 適用時の振る舞いを拡充確認。
- **Windows 固有確認**: 静的リンク `libscws.lib`（追加実行時 DLL なし）の依存確認、`share/tsearch_data/dict.utf8.xdb` / `rules.utf8.ini` のバイナリ読み込みと Windows パス解決。
- **ライセンス / NOTICE 確認**: 上流 `COPYRIGHT`（PostgreSQL License）＋SCWS 1.2.3（BSD-3-Clause、PHP-3.01 / UW サブコンポーネント通知含む）および辞書来歴の `THIRD-PARTY-NOTICES.md` 同梱照合。

### 1.11 `pg_statsinfo`（監視一式 / `#1865` / `ossc-db/pg_statsinfo@add354cc`）
- **未被覆の上流テスト**: 既存プローブ（`#1790/#1858`）は PG 18 中央 Build の 2 スナップショット Summary（10 項目一致）まで確認済み。上流 `test/expected/function-snapshot.out`・`function-report.out`・`function-command_option.out`・`function-maintenance.out`・`function-alert.out` のうち Windows 移植対象機能の網羅範囲と非対象機能（Linux 固有 OS 統計等）の境界を明文化。
- **Windows 固有確認**: `#1857` Catalog/CLI 6 ペイロード導入契約の `cli-contract-fixtures.yml`（`windows-2022`, .NET SDK `11.0.100`）実測、デーモン停止チェック・`share/contrib` 保護ロールバック・ループバック conninfo 動作・`site/data/not-included.json` 同時削除の確認。
- **ライセンス / NOTICE 確認**: 上流 `LICENSE`（`ossc-db/pg_statsinfo` ライセンスハッシュ固定済み）＋最終配布 ZIP 6 ペイロードの `LICENSE` / `THIRD-PARTY-NOTICES.md` 照合。
