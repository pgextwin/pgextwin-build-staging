# Group B4 中央接続・機能契約候補直接入力（`wrappers`）

- 対象グループ: **グループB4（4件対象・`zombodb`据え置き除外）**
- 今回の進捗: **B4中央接続・機能契約候補ready `0/4 → 1/4`**（`wrappers` 完了）
- 正式分子（不変）: グループB候補 **`14/26`**・グループB4正式 **`0/5`**（単一枠 dispatch 実行成功・オーナー承認まで不変）
- 根拠PR: `#1763` / `#1784` / `#1836` / `#1847` / `#1851` / `#1852` / `#1854` / `#1862` / `#1866` / `#1867` / `#1876`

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
- ライセンス: `Apache-2.0`（上流 `LICENSE` blob `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64`、サブクレート `supabase-wrappers/LICENSE`・`supabase-wrappers-macros/LICENSE`、採用 FDW 閉包の `THIRD-PARTY-NOTICES.md` はオーナー承認前ゲート）
- PG枠実測:
  - PG 18: `#1836` Run `52366182325` PASS（優先 dispatch 枠）
  - PG 17: `#1847` Run `52373730604` PASS
  - PG 16: `#1851` Run `52374610474`（`#1862` 記録の Run `52375201983` cancelled あり・再実行対象）
  - PG 15: `#1852` Run `52374616587`（`#1862` 記録の Run `52375209591` cancelled あり・再実行対象）
  - PG 19: `#1854` Run `52386324844` PASS（実験枠のみ・正式採用対象外）

## 3. 中央 adapter・K4 配置・機能保証 SQL（Test Contract v2）

- `candidate/wrappers-central-win32/adapter.ps1`: 中央 4 引数（`$PgRoot`, `$UpstreamDir`, `$BuildOutputDir`, `$PostgreSqlMajor`）、上流コミット厳密照合、`cargo pgrx package --no-default-features --features pg<major>,auth0_fdw` で `Release/` へ `wrappers.dll`・`wrappers.control`・`wrappers--0.6.4.sql` を配置
- `candidate/wrappers-central-win32/extension.template.json`: K4 ライセンス配置（`licenses/LICENSE` 上流 blob 厳密照合、`licenses/THIRD-PARTY-NOTICES.md` は採用 FDW 閉包の棚卸し完了後に固定）とパッケージ配置マッピングを定義
- `candidate/wrappers-central-win32/tests/test-contract.json`: Test Contract v2（5 シナリオ・PG 15–18、`scripts/validate-test-contract.py` でスキーマ検証 PASS）
- `candidate/wrappers-central-win32/tests/smoke.sql` / `smoke-test.ps1`: `#1876` 根拠の 21 機能検証ケース（bootstrap 統計テーブル、Auth0 handler/validator、21 列全行一致・フィルタ・射影、2 ページ 51 行ページネーション、validator エラー・HTTP 401・不正 JSON・HTTPS→平文 HTTP 拒否・エラー後再クエリ・`wrappers_fdw_stats.create_times`）をローカルループバック（`127.0.0.1:3796`）のみで完結実行

## 4. 未検証項目（正式収録前ゲート）

1. 正式配布に含める FDW feature 構成範囲のオーナー決定（現行候補は `auth0_fdw` 単体フィクスチャ）
2. PG 15（`#1852`）・PG 16（`#1851`）単枠プローブ再実行 PASS、および実験的 PG 19（`#1854`）採否を含む確定対応 PG 範囲のオーナー承認
3. 確定 FDW feature 閉包に対する Rust クレート全量棚卸し・GPL/AGPL 非混入確認・`THIRD-PARTY-NOTICES.md` 確定
4. 採用 FDW 集合での Windows x64 ビルド時間・DLL サイズ・信頼済み TLS 動作実測（現行は負方向プロトコル不一致のみ確認）
5. 中央テスト入口からの固定上流フィクスチャ（`wrappers/dockerfiles/auth0/server.py`）引渡し接続、および正式ビルド・署名・`package-limitations.json` 要否確定
