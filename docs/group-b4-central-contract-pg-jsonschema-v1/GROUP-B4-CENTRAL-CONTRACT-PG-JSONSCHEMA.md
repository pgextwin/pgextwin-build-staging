# Group B4 中央接続・機能契約候補直接入力（`pg_jsonschema`）

- 対象グループ: **グループB4（4件対象・`zombodb`据え置き除外）**
- 今回の進捗: **B4中央接続・機能契約候補ready `1/4 → 2/4`**（`wrappers` `#1884` 済み + `pg_jsonschema` 今回完了）
- 正式分子（不変）: グループB候補 **`14/26`**・グループB4正式 **`0/5`**（単一枠 dispatch 実行成功・オーナー承認まで不変）
- 根拠PR: `#1763` / `#1776` / `#1784` / `#1801` / `#1806` / `#1810` / `#1862` / `#1866` / `#1867` / `#1871` / `#1884`

## 1. グループB4 対象選定監査（重複確認）

| 拡張 | 区分 | 選定結果 | 根拠 |
|---|---|---|---|
| `wrappers` | B4 対象 | 既完了（1/4） | `#1884`（`candidate/b4-central-contract-wrappers-v1`）で中央契約作成済み |
| `pg_jsonschema` | B4 対象 | **今回選定（1/4→2/4）** | `#1871` は PG18 probe 単体（`centralAdapterAndFullPackagingManifest: false`）。中央 4 引数 adapter・K4 配置・中央 Test Contract v2 が未着手のため重複なし |
| `pg_graphql` | B4 対象 | 既存あり | `#1872` で中央契約候補あり |
| `vectorscale` | B4 対象 | 残件（次順） | `#1874`（probe 単体） |
| `zombodb` | B4 据え置き | 除外（対象外・据え置き） | `#1862`/`#1866` で `kept-non-included`（上流アーカイブ済み・PG 13–15 のみ） |

※ 共有 `scripts/`・正式 `extensions/`・グループA・`odbc_fdw`・据え置き5件（`citus` / `documentdb` / `pg_net` / `zombodb` / `pg_mooncake`）には一切触れていません。

## 2. `pg_jsonschema` 固定版・ライセンス・PG枠実測

- 上流: `supabase/pg_jsonschema` タグ `v0.3.4` / コミット `cbe74b570d38aa0c4d42914e7a118bcb3adaee7a`
- ビルド基盤: Rust `1.96.0` / `pgrx =0.16.1` / `x86_64-pc-windows-msvc` / `Cargo.lock` 269 クレート（`--no-default-features --features pg<major>`）
- ライセンス: `Apache-2.0`（上流 `LICENSE` blob `79a3213f44e8da136230ab6b003b9f207b951e35`、`#1784` で `Cargo.lock` 269 クレート棚卸し済み、実配布 DLL 閉包の `THIRD-PARTY-NOTICES.md` はオーナー承認前ゲート）
- PG枠実測（PG 15–18 全 4 枠 PASS、PG 19 は `pgrx =0.16.1` 固定のため未対応）:
  - PG 15: `#1810` Run `52352562033` PASS
  - PG 16: `#1806` Run `52349242685` PASS
  - PG 17: `#1776` Run `52342502024` PASS
  - PG 18: `#1801` Run `52345836529` PASS（優先 dispatch 枠）

## 3. 中央 adapter・K4 配置・機能保証 SQL（Test Contract v2）

- `candidate/pg_jsonschema-central-win32/adapter.ps1`: 中央 4 引数（`$PgRoot`, `$UpstreamDir`, `$BuildOutputDir`, `$PostgreSqlMajor`）、上流コミット厳密照合、`cargo pgrx package --no-default-features --features pg<major>` で `Release/` へ `pg_jsonschema.dll`・`pg_jsonschema.control`・`pg_jsonschema--0.3.4.sql` を配置
- `candidate/pg_jsonschema-central-win32/extension.template.json`: K4 ライセンス配置（`licenses/LICENSE` 上流 blob 厳密照合、`licenses/THIRD-PARTY-NOTICES.md` は実配布 DLL 閉包確認・オーナー承認後に固定）とパッケージ配置マッピングを定義
- `candidate/pg_jsonschema-central-win32/tests/test-contract.json`: Test Contract v2（5 シナリオ・PG 15–18、`scripts/validate-test-contract.py` でスキーマ検証 PASS）
- `candidate/pg_jsonschema-central-win32/tests/smoke.sql` / `smoke-test.ps1`: `#1871` 根拠の 30 機能検証ケース（JSON/JSONB スキーマ一致・任意精度数値・厳格 NULL、スキーマ検証・0/1/複数/不正スキーマエラー、Draft 04/07/2020-12、CHECK 制約連携、4096 行 128 KiB 超の大容量 JSONB 検証）をオフライン単一トランザクションで完結実行

## 4. 未検証項目（正式収録前ゲート）

1. Windows x64 配布 DLL に実際にリンクされる依存閉包（actual distributed closure）に基づく `THIRD-PARTY-NOTICES.md` 生成および OR ライセンス選択・scope・expression 要確認項目のオーナー承認（`#1784` は lock 全体 269 クレート棚卸し）
2. 確定対応 PG 範囲（PG 15–18 承認）および PG 19 非対応表記（`package-limitations.json` 記載要否）のオーナー承認
3. `registry/current.json` 正式収録時の `site/data/not-included.json`（`in-progress`）からの同時削除適用確認
4. Windows x64 ネイティブ環境での中央契約 `smoke.sql`（30 ケース・大容量 JSONB 含む）実測、正式ビルド・署名・`hasPatches`・`packagingRevision`・公開アセット確定
