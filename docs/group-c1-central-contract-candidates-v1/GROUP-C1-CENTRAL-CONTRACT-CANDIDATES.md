# グループ C1 中央接続・機能契約候補 直接入力（`pg_jieba` / `zhparser`）

- **対象進捗**: `C1中央接続候補ready` `0/3 → 2/3`（`pg_jieba`, `zhparser`）
- **正式 C1 候補分子**: `0/3`（不変。単一枠 dispatch 成功およびオーナー承認まで動かさない）
- **根拠 PR**:
  - `pg_jieba`: `pgextwin/pgextwin-build-staging#1780`（PG18 baseline）、`#1792`（PG15/16/17/19 単枠）、`#1860` / `#1864` / `#1867`
  - `zhparser`: `pgextwin/pgextwin-build-staging#1782`（PG18 baseline）、`#1791`（PG15/16/17/19 単枠）、`#1860` / `#1864` / `#1867`
- **非重複範囲**: dot 担当 4 拡張（`vectorscale`・`pg_parquet`・`pg_jsonschema`・`pg_graphql`）、グループ A（旧 1）、`odbc_fdw`（旧 2）には一切触れない。共有 `scripts/` や正式 `extensions/` も変更しない。
- **安全ガード**: ドラフト PR のみ。dispatch 実行・正式収録・公開・署名・マージ・上流送信は未実施。

---

## 1. `pg_jieba`（C1 中央接続候補 1/2）

### 固定版・ソース
- **上流**: `https://github.com/jaiminpan/pg_jieba`
- **固定タグ / コミット / ツリー**: `v2.0.1` / `8120aaf1f7ef70c0efbcdf22f0c9884141ad8b8b` / `ca729479bf113976ca9636dfc66fc3006b29b3cb`（`control` 既定版: `1.1.0`）
- **サブモジュール**: `libjieba` (`yanyiwu/cppjieba` v5.0.0) `45809955f5a345886ec3d49cbed3ec68ced70b1c`（tree `3ee1270de4391f34238f82ce1920d5dbf642cebe`）
- **パッチ**: `patches/0001-fix-jieba_lextype-palloc-size.patch`（`#1780`、`jieba_lextype()` の off-by-one `palloc` 修正により Windows ヒープ破損 `0xC0000374` を防止、`hasPatches: true`）

### ライセンス・K4 照合配置
- **主ライセンス**: `BSD-3-Clause`（`LICENSE`、upstream blob `61d60f8999dbfb02b790c25c5248543abf749746`、`verify-license-bytes.py` 厳密照合対象）
- **同梱サードパーティ通知**: `cppjieba` v5.0.0（MIT）、`limonp`（MIT）、同梱 UTF-8 辞書 5 ファイル（MIT、`share/tsearch_data/jieba.dict.utf8`・`hmm_model.utf8`・`user.dict.utf8`・`stop_words.utf8`・`idf.utf8`）→ `licenses/cppjieba-LICENSE`・`licenses/limonp-LICENSE`・`licenses/jieba-LICENSE`・`licenses/THIRD-PARTY-NOTICES.md`
- **中央配置候補**:
  - `candidate/pg_jieba-central-win32/extension.template.json`（`dll-sql-tsearch-data` 配置定義）
  - `candidate/pg_jieba-central-win32/adapter.ps1`（中央 4 引数 `$PgRoot`, `$UpstreamDir`, `$BuildOutputDir`, `$PostgreSqlMajor`）
  - `candidate/pg_jieba-central-win32/tests/test-contract.json`（Test Contract v2、`schema/test-contract.schema.json` 準拠）
  - `candidate/pg_jieba-central-win32/tests/smoke-test.ps1` / `tests/smoke.sql`

### PG 枠実測（Windows x64、`#1780` / `#1792`）
| PG 枠 | 実測 Run ID | SDK ファイル / SHA-256（`#1792` 固定値） | 備考 |
| --- | --- | --- | --- |
| PG 15 | `52336549909` | `postgresql-15.20-1-windows-x64-binaries.zip` (`6fbe06a1c3d63494baa7a76ad6426968fa5b6cfdd37fbfd5c2febd3be748eb09`) | PASS |
| PG 16 | `52337383733` | `postgresql-16.16-1-windows-x64-binaries.zip` (`5c0d06f3d26a929ecb36dd931409f1e51a4181355794a259b90aae8bffc57a9f`) | PASS |
| PG 17 | `52338113759` | `postgresql-17.12-4-windows-x64-binaries.zip` (`a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`) | PASS |
| PG 18 | `52316716307` | `#1780` PG 18.7 単枠 baseline | PASS（初回 dispatch 推奨枠） |
| PG 19 | `52338420411` | `postgresql-19.0-1-windows-x64-binaries.zip` (`bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff`) | PASS |

### 機能保証 SQL（`candidate/pg_jieba-central-win32/tests/smoke.sql`）
- `CREATE EXTENSION pg_jieba` および `extversion=1.1.0` 確認
- `ts_token_type('jieba')` 境界試験（`0001-fix-jieba_lextype-palloc-size.patch` 検証）
- `ts_parse('jieba' / 'jiebaqry')`・`to_tsvector('jiebacfg' / 'jiebaqry' / 'jiebahmm' / 'jiebamp')` 網羅確認
- `share/tsearch_data/` 同梱 UTF-8 辞書・ユーザー辞書語（`李小福` / `云计算` / `区块链`）・ストップワード除外・`DROP EXTENSION pg_jieba CASCADE` 確認

### 未検証項目（`pg_jieba`）
1. 同梱 UTF-8 辞書コーパス来歴の最終配布可否および `THIRD-PARTY-NOTICES.md` へのオーナー承認（K4 正式固定前ゲート）
2. 正式採用バージョン表記（`v2.0.1` / `control 1.1.0`）・`packagingRevision`・PG 15–19 採用枠のオーナー承認
3. 中央 `adapter.ps1`＋拡張機能保証 SQL（`jiebahmm` / `jiebamp` 追加分）および複数バックエンド同時検索の Windows 実ランナー単一枠 dispatch 検証
4. 正式ビルド公開日・アセット URL・SHA-256・署名付き install grant

---

## 2. `zhparser`（C1 中央接続候補 2/2）

### 固定版・ソース
- **上流**: `https://github.com/amutu/zhparser`
- **固定タグ / コミット / ツリー**: `v2.3`（2025-01-24） / `dd292fd591edbcb7ebee79d3c3cdc969e9cddced` / `6219ed2b63cde58fea4c5ef800f72f2d8ef4bd81`（`control` 既定版: `2.3`）
- **静的リンク依存**: `hightman/scws` `1.2.3` / `a04ef5e655213eb6b07fb57761d0eac72c281ad4`（tree `668fac3b12492fb0bfae5f432c856e4c6fa6565e`、静的リンク・追加実行時 DLL なし）
- **PG 19 shim**: `#1791` で `extensions/zhparser/compat/windows-compat.h` に PG 19 向け最小 shim を適用（正式採用可否および `hasPatches` 確定はオーナー判断待ち）

### ライセンス・K4 照合配置
- **主ライセンス**: `PostgreSQL`（`COPYRIGHT`、upstream blob `047740bda63daaa3dd99a4a8e984516bb9cd244d`）
- **静的依存ライセンス**: `hightman/scws` 1.2.3 `COPYING`（`BSD-3-Clause`、upstream blob `cca9b78e8fe847ce212879872bd244b345666292`、`libscws/lock.c`・`lock.h` の `PHP-3.01` / University of Washington 通知を `licenses/THIRD-PARTY-NOTICES.md` に収録）
- **同梱辞書・ルール**: `share/tsearch_data/dict.utf8.xdb`・`share/tsearch_data/rules.utf8.ini`（`amutu/zhparser` v2.3 同梱）
- **中央配置候補**:
  - `candidate/zhparser-central-win32/extension.template.json`（`dll-sql-tsearch_data` 配置定義）
  - `candidate/zhparser-central-win32/adapter.ps1`（中央 4 引数 `$PgRoot`, `$UpstreamDir`, `$BuildOutputDir`, `$PostgreSqlMajor`）
  - `candidate/zhparser-central-win32/tests/test-contract.json`（Test Contract v2、`schema/test-contract.schema.json` 準拠）
  - `candidate/zhparser-central-win32/tests/smoke-test.ps1` / `tests/smoke.sql`

### PG 枠実測（Windows x64、`#1782` / `#1791`）
| PG 枠 | 実測 Run ID | SDK ファイル / SHA-256（`#1791` 固定値） | 備考 |
| --- | --- | --- | --- |
| PG 15 | `52335680827` | `postgresql-15.20-1-windows-x64-binaries.zip` (`6fbe06a1c3d63494baa7a76ad6426968fa5b6cfdd37fbfd5c2febd3be748eb09`) | PASS |
| PG 16 | `52336542555` | `postgresql-16.16-1-windows-x64-binaries.zip` (`5c0d06f3d26a929ecb36dd931409f1e51a4181355794a259b90aae8bffc57a9f`) | PASS |
| PG 17 | `52337376566` | `postgresql-17.12-4-windows-x64-binaries.zip` (`a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`) | PASS |
| PG 18 | `52310653249` | `#1782` PG 18.7 単枠 baseline | PASS（初回 dispatch 推奨枠） |
| PG 19 | `52338106660` | `postgresql-19.0-1-windows-x64-binaries.zip` (`bc397f1e58f018e364262074c2e9d960f6169e7436892dbe6e73313d1bb201ff`) | PASS（`#1791` PG 19 shim） |

### 機能保証 SQL（`candidate/zhparser-central-win32/tests/smoke.sql`）
- `CREATE EXTENSION zhparser`・`extversion=2.3`・`ts_token_type('zhparser')` 確認
- `share/tsearch_data/dict.utf8.xdb` 複数語分割・`rules.utf8.ini` 特殊語（`C++`）・`to_tsvector` / `plainto_tsquery` 一致確認
- GUC 切替（`zhparser.punctuation_ignore = true`、`zhparser.multi_short = true`）および `DROP EXTENSION zhparser CASCADE` 確認

### 未検証項目（`zhparser`）
1. SCWS サブコンポーネント通知（`PHP-3.01` / University of Washington）および `dict.utf8.xdb` / `rules.utf8.ini` 来歴の最終配布確認・オーナー承認（K4 正式固定前ゲート）
2. PG 19 shim（`#1791`）採否・`hasPatches`・`packagingRevision`・確定対応 PG 範囲（PG 15–19 vs PG 15–18 限定）のオーナー決定
3. 中央 `adapter.ps1`＋拡張機能保証 SQL（`zhparser.multi_short`・上流 `sql/zhparser.sql` 差分）および静的リンク DLL 依存検証の Windows 実ランナー単一枠 dispatch 検証
4. 正式ビルド公開日・アセット URL・SHA-256・署名付き install grant

---

## 3. Muse Preflight・単一枠 Dispatch 直接入力

| 拡張 | 既存候補 Workflow | 根拠ブランチ / PR | 推奨単一枠 | 入力パラメータ | 期待成果物・停止条件 |
| --- | --- | --- | --- | --- | --- |
| `pg_jieba` | `.github/workflows/pg_jieba-candidate.yml` | `#1780` / `#1792`＋本 PR 中央接続候補 | PG 18（既存 `#1792` 枠は `15/16/17/19`） | `pg_major`, `expected_commit=<レビュー済み40桁SHA>` | receipt JSON のみ（バイナリ非アップロード）。`expected_commit` 不一致または `smoke.sql` 失敗時は即時停止 |
| `zhparser` | `.github/workflows/zhparser-candidate.yml` | `#1782` / `#1791`＋本 PR 中央接続候補 | PG 18（既存 `#1791` 枠は `15/16/17/19`） | `pg_major`, `expected_commit=<レビュー済み40桁SHA>` | receipt JSON のみ（バイナリ非アップロード、`scwsLinkage=static`）。`expected_commit` 不一致または `smoke.sql` 失敗時は即時停止 |
