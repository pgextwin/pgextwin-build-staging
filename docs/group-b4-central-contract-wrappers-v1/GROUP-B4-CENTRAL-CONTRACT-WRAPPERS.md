# Group B4 中央接続・機能契約候補直接入力（`wrappers`）

- 対象グループ: **グループB4（4件対象・`zombodb`据え置き除外）**
- 今回の進捗: **B4中央接続・機能契約候補ready `0/4 → 1/4`**（`wrappers` 完了）／**条件付き確認入力 `0/1 → 1/1`**（PG15/16 カバー範囲照合・dispatch-ready 入力補完）
- 正式分子（不変）: グループB候補 **`14/26`**・グループB4正式 **`0/5`**（単一枠 dispatch 実行成功・オーナー承認まで不変）
- 根拠PR: `#1763` / `#1784` / `#1836` / `#1847` / `#1851` / `#1852` / `#1854` / `#1862` / `#1866` / `#1867` / `#1876` / `#1889` / `#1894`

## 1. グループB4 対象選定監査（重複・dot担当・据え置き除外）

| 拡張 | 区分 | 選定結果 | 根拠 |
|---|---|---|---|
| `wrappers` | B4 対象（非dot担当） | **今回選定（0/4→1/4）** | `#1876` は probe 単体（`centralAdapterAndFullManifest: false`）。中央 adapter・K4 配置・中央 Test Contract v2 が未着手 |
| `pg_graphql` | B4 対象（dot担当） | 除外（dot担当・既着手） | `#1872` で中央 adapter・K4 配置・機能契約候補が作成済み |
| `pg_jsonschema` | B4 対象（dot担当） | 除外（dot担当） | `#1871`（dot担当領域・重複回避） |
| `vectorscale` | B4 対象（dot担当） | 除外（dot担当） | `#1874`（dot担当領域・重複回避） |
| `zombodb` | B4 据え置き | 除外（対象外・据え置き） | `#1862`/`#1866` で `kept-non-included`（上流アーカイブ済み・PG 13–15 のみ） |

※ 並行候補の `pg_parquet`（`#1875`）も dot 担当領域のため重複回避し、非 dot 担当の `wrappers` を選定しました。グループA・`odbc_fdw`・据え置き5件（`citus` / `documentdb` / `pg_net` / `zombodb` / `pg_mooncake`）および共有 `scripts/`・正式 `extensions/` には一切触れていません。

## 2. `wrappers` 固定版・ライセンス・PG枠実測

- 上流: `supabase/wrappers` タグ `v0.6.4` / コミット `1f5b3f6905bd5b2c5d0299957c374994297cf373`
- ビルド基盤: Rust `1.97.1` / `pgrx =0.19.2` / `x86_64-pc-windows-msvc` / `Cargo.lock` 1010 クレート（候補スコープは `--no-default-features --features pg<major>,auth0_fdw`）
- ライセンス: `Apache-2.0`（上流 `LICENSE` blob `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64`、サブクレート `supabase-wrappers/LICENSE`・`supabase-wrappers-macros/LICENSE`、採用 FDW 閉包の `THIRD-PARTY-NOTICES.md` はオーナー承認前ゲート・`#1894` 参照）
- PG枠実測:
  - PG 18: `#1836` Run `52366182325` PASS（基本プローブ）、`#1876` Run `52418443528` PASS（21 件機能保証実測・PG18 単枠）
  - PG 17: `#1847` Run `52373730604` PASS（基本プローブ）
  - PG 16: `#1851` Run `52374610474` PASS（`PostgreSQL 16.16` 基本プローブ・`representativeSqlPassed: true`、Run `52375201983` cancelled あり・21 件機能保証スイートは未搭載）
  - PG 15: `#1852` Run `52374616587` PASS（`PostgreSQL 15.20` 基本プローブ・`representativeSqlPassed: true`、Run `52375209591` cancelled あり・21 件機能保証スイートは未搭載）
  - PG 19: `#1854` Run `52386324844` PASS（実験枠のみ・正式採用対象外）

## 3. 中央 adapter・K4 配置・機能保証 SQL（Test Contract v2）

- `candidate/wrappers-central-win32/adapter.ps1`: 中央 4 引数（`$PgRoot`, `$UpstreamDir`, `$BuildOutputDir`, `$PostgreSqlMajor`）、上流コミット厳密照合、`cargo pgrx package --no-default-features --features pg<major>,auth0_fdw` で `Release/` へ `wrappers.dll`・`wrappers.control`・`wrappers--0.6.4.sql` を配置
- `candidate/wrappers-central-win32/extension.template.json`: K4 ライセンス配置（`licenses/LICENSE` 上流 blob 厳密照合、`licenses/THIRD-PARTY-NOTICES.md` は採用 FDW 閉包の棚卸し完了後に固定）とパッケージ配置マッピングを定義
- `candidate/wrappers-central-win32/tests/test-contract.json`: Test Contract v2（5 シナリオ・PG 15–18、`scripts/validate-test-contract.py` でスキーマ検証 PASS）
- `candidate/wrappers-central-win32/tests/smoke.sql` / `smoke-test.ps1`: `#1876` 根拠の 21 機能検証ケース（bootstrap 統計テーブル、Auth0 handler/validator、21 列全行一致・フィルタ・射影、2 ページ 51 行ページネーション、validator エラー・HTTP 401・不正 JSON・HTTPS→平文 HTTP 拒否・エラー後再クエリ・`wrappers_fdw_stats.create_times`）をローカルループバック（`127.0.0.1:3796`）のみで完結実行

## 4. PG15/16 条件付き確認入力（`#1884` × Run `52418443528` 照合）

### 4.1 カバー範囲の照合結果

| 対象 | 根拠 PR / Run | 実測済み範囲 | Run `52418443528`（PG18 21件）との差分・不足 |
|---|---|---|---|
| **PG18** | `#1876` Run `52418443528` (`PostgreSQL 18.7`) | `pg18,auth0_fdw` ビルド・`representativeSqlPassed: true`・**`functional: 21/21 PASS`**（loopback-only） | PG18 単枠のみ。PG15・PG16 は対象外 |
| **PG15** | `#1852` Run `52374616587` (`PostgreSQL 15.20`, PASS) / Run `52375209591` (cancelled) | `pg15,auth0_fdw` ビルド・ZIP `1,620,232` bytes（11 members）・`lock: 1010`・`notices: 121`・`nonDevClosureCount: 209`・`representativeSqlPassed: true` | **21 件機能保証（`functional` ブロック）未実行**（`#1852` は基本代表 SQL プローブのみ）。正式 FDW 範囲（`formalFeatureScopeSelected: false`）未決定 |
| **PG16** | `#1851` Run `52374610474` (`PostgreSQL 16.16`, PASS) / Run `52375201983` (cancelled) | `pg16,auth0_fdw` ビルド・ZIP `1,623,630` bytes（11 members）・`lock: 1010`・`notices: 121`・`nonDevClosureCount: 209`・`representativeSqlPassed: true` | **21 件機能保証（`functional` ブロック）未実行**（`#1851` は基本代表 SQL プローブのみ）。正式 FDW 範囲（`formalFeatureScopeSelected: false`）未決定 |
| **中央契約** | `#1884` (`candidate/wrappers-central-win32/*`) | `majors: [15, 16, 17, 18]`・`cargoFeaturesByMajor`（PG15/16/17/18）・Test Contract v2（21 件 `smoke.sql` 含む）定義済み | 候補契約のみ（未マージ・未実行）。オーナーの PG 範囲・正式 FDW 構成判断後に適用 |

### 4.2 Muse 条件付き単枠 dispatch-ready 入力（PG15 / PG16）

- 登録済み workflow: `.github/workflows/wrappers-win32-probe.yml`（Workflow ID: `471968673`、`active`、`windows-2022`、`timeout-minutes: 120`、単枠実行）
- **PG15 単枠プローブ（`#1852`）**:
  - `workflow`: `.github/workflows/wrappers-win32-probe.yml`（ID `471968673`）
  - `ref`: `candidate/wrappers-pg15-win32-probe`
  - `inputs`: `expected_commit=49531ea2365cede4da893238fb362ab92348d184`, `probe_feature=auth0_fdw`
  - 単枠: **はい（PG15 x64 単枠）**
- **PG16 単枠プローブ（`#1851`）**:
  - `workflow`: `.github/workflows/wrappers-win32-probe.yml`（ID `471968673`）
  - `ref`: `candidate/wrappers-pg16-win32-probe`
  - `inputs`: `expected_commit=990f59aaaf3c372963e14fc5f0e449b4673090b6`, `probe_feature=auth0_fdw`
  - 単枠: **はい（PG16 x64 単枠）**
- **運用メモ**: 基本代表 SQL プローブ自体は PG15（Run `52374616587`）・PG16（Run `52374610474`）とも PASS 済みです。キャンセル済み Run（`52375209591` / `52375201983`）の再確認を単独で行いたい場合のみ上記単枠 dispatch を使用し、21 件機能保証を PG15/16 へ通す場合はオーナー判断（`#1889` HEAD `8f8ded772ae8f0aaf30c29e12b25c02afbedde15`）で正式 FDW 構成と対応 PG 範囲が確定した後に `#1884` の中央契約（Test Contract v2）を適用します。

## 5. 未検証項目（正式収録前ゲート）

1. 正式配布に含める FDW feature 構成範囲のオーナー決定（現行候補は `auth0_fdw` 単体フィクスチャ）
2. PG 15（`#1852` Run `52374616587` 基本プローブ PASS／21 件機能保証未実行）・PG 16（`#1851` Run `52374610474` 基本プローブ PASS／21 件機能保証未実行）、および実験的 PG 19（`#1854`）採否を含む確定対応 PG 範囲のオーナー承認
3. 確定 FDW feature 閉包に対する Rust クレート全量棚卸し・GPL/AGPL 非混入確認・`THIRD-PARTY-NOTICES.md` 確定（`#1894`）
4. 採用 FDW 集合での Windows x64 ビルド時間・DLL サイズ・信頼済み TLS 動作実測（現行は負方向プロトコル不一致のみ確認）
5. 中央テスト入口からの固定上流フィクスチャ（`wrappers/dockerfiles/auth0/server.py`）引渡し接続、および正式ビルド・署名・`package-limitations.json` 要否確定
