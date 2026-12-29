# グループ B3 中央接続・機能契約候補 直接入力（`parquet_fdw`）

- **対象進捗**: **`B3 中央接続・機能契約候補 ready` `0/4 → 1/4`（+1、`parquet_fdw`）**
- **正式なグループ B 候補分子**: **`14/26`（B3 正式 `0/4`）のまま不変** — 単一枠 probe / 中央 dispatch 成功およびオーナー承認まで動かさない
- **B3（4 件）照合結果と `parquet_fdw` 選定根拠**:
  1. `parquet_fdw`: `#1868`（dispatch 入力）・`#1870`（probe workflow 実体、PG17 Run `52408785312` 実行中）まで到達。**中央接続・機能契約候補（4 引数 `adapter.ps1`・K4 配置・Test Contract v2）は未着手**のため今回対象として選定。
  2. `parquet_s3_fdw`: `#1868`・`#1873`（probe workflow 実体、PG17 Run `52412060440` 実行中）まで到達。中央接続候補は次順の未着手対象として保持。
  3. `pg_parquet`: dot 担当（`#1875` `candidate/pg-parquet-pg18-functional-guarantee`）のため重複回避で除外。
  4. `pg_mooncake`: `#1861` / `#1866` / `catalog#33` にて `out-of-scope`（非収録維持、`dispatchReady: false`）のため除外。
- **根拠 PR**: `pgextwin/pgextwin-build-staging#1762`、`#1837`、`#1861`（B3 直接入力）、`#1866`（16 件判定表）、`#1867`（機能保証 11 件）、`#1868`（probe dispatch 入力）、`#1870`（probe workflow 実体）
- **非重複・安全ガード**: ドラフト PR のみ。dot 担当拡張・グループ A（旧 1）・`odbc_fdw`（旧 2）・共有 `scripts/`・正式 `extensions/` は非変更。正式収録・公開・署名・マージ・上流送信・dispatch 実行は未実施。

---

## 1. 固定版・ライセンス・K4 配置・ビルド前提

- **上流**: `https://github.com/adjust/parquet_fdw`
- **固定タグ / コミット**: `v0.2.1` / `086e567bdb0f2ce33602e9d290172c93e5053988`（`parquet_fdw.control`: `default_version = '0.2'`、`relocatable = true`）
- **主ライセンス**: `PostgreSQL License`（`LICENSE.md`、実測 upstream blob `b4eb36cd22257ba23aa743994430982b26a44ac4`、`verify-license-bytes.py` 厳密照合対象）
- **ビルド・動的依存**: MSVC x64（C++11+）＋vcpkg `x64-windows` 動的 `arrow[parquet]` DLL（`src/common.cpp`・`src/reader.cpp`・`src/exec_state.cpp`・`src/parquet_impl.cpp`・`src/parquet_fdw.c`）
- **中央配置候補**:
  - `candidate/parquet_fdw-central-win32/extension.template.json`（`dll-sql-vcpkg-dlls` 配置・K4 `LICENSE.md` blob 照合・`THIRD-PARTY-NOTICES.md` 配置定義）
  - `candidate/parquet_fdw-central-win32/adapter.ps1`（中央 4 引数 `$PgRoot`, `$UpstreamDir`, `$BuildOutputDir`, `$PostgreSqlMajor`）
  - `candidate/parquet_fdw-central-win32/tests/test-contract.json`（Test Contract v2、`schema/test-contract.schema.json` 準拠）
  - `candidate/parquet_fdw-central-win32/tests/smoke-test.ps1` / `tests/smoke.sql`（ローカル `data/simple/example1.parquet` 読み取り・型変換・述語プッシュダウン・マルチファイル FOREIGN TABLE・`DROP EXTENSION`）

---

## 2. PG 枠実測状況と未検証項目

- **実測状況**: `#1870` の PG 17 単枠 probe（Run `52408785312`）が `in_progress`。PG 15 / 16 / 18 / 19 は未実行（0/5 確定待ち）。
- **未検証項目**:
  1. PG 17 単枠 probe（Run `52408785312`）の Windows x64 MSVC ビルド・vcpkg Arrow/Parquet 動的 DLL 解決・スモーク試験合否確定
  2. PG 15 / 16 / 18 / 19 各単枠の Windows x64 ビルドおよびローカル Parquet 読み取り・マルチファイル FOREIGN TABLE 実測
  3. vcpkg `arrow[parquet]:x64-windows` 動的 DLL 閉包の確定・再配布対象 DLL 一覧および `THIRD-PARTY-NOTICES.md` へのオーナー承認（K4 正式固定前ゲート）
  4. 正式採用バージョン表記（`v0.2.1` / `control 0.2`）・`packagingRevision`・確定対応 PG 範囲・正式ビルド公開日・アセット URL・SHA-256・署名付き install grant
