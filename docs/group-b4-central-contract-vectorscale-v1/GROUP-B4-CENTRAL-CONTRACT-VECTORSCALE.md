# Group B4 中央接続・機能契約候補直接入力（`vectorscale`）

- 対象グループ: **グループB4（4件対象・`zombodb`据え置き除外）**
- 今回の進捗: **B4 central ready `2/4 → 3/4`**（`wrappers` `#1884` + `pg_jsonschema` `#1885` + `vectorscale` 今回完了）
- 正式分子（不変）: グループB候補 **`14/26`**・グループB4正式 **`0/5`**（単一枠 dispatch 実行成功・オーナー承認まで不変）
- 根拠PR: `#1763` / `#1777` / `#1804` / `#1809` / `#1816` / `#1859` / `#1862` / `#1866` / `#1867` / `#1874` / `#1884` / `#1885`

## 1. 既存PR照合・対象選定根拠

| 拡張 | 区分 | 選定結果 | 根拠 |
|---|---|---|---|
| `wrappers` | B4 対象 | 既完了（1/4） | `#1884`（中央契約済み、`#1876` は probe 単体） |
| `pg_jsonschema` | B4 対象 | 既完了（2/4） | `#1885`（中央契約済み、`#1871` は probe 単体） |
| `vectorscale` | B4 対象 | **今回選定（2/4→3/4）** | `#1874` は PG18 probe 単体（`centralAdapterAndFullManifest: false`）。中央 4 引数 adapter・K4 配置・中央パッケージ契約が未着手のため重複なし |
| `pg_graphql` | B4 対象 | 既存中央候補あり | `#1872`（中央契約候補あり） |
| `pg_parquet` | B3 並行候補 | 次順候補 | `#1875`（PG18 probe 単体） |
| `zombodb` | B4 据え置き | 除外（対象外・据え置き） | `#1862`/`#1866` で `kept-non-included` |

※ 共有 `scripts/`・正式 `extensions/`・グループA・`odbc_fdw`・据え置き5件（`citus`/`documentdb`/`pg_net`/`zombodb`/`pg_mooncake`）・parquet系 probe には一切触れていません。

## 2. `vectorscale` 固定版・ライセンス・PG枠実測

- 上流: `timescale/pgvectorscale` タグ `0.9.1` / コミット `9d9851ce9966f01cdbbdc80e510d4938e3cd26bf`
- ビルド基盤: Rust `1.96.0` / `pgrx =0.16.1` / `x86_64-pc-windows-msvc` / 生成固定 `Cargo.lock`（306 クレート、SHA-256 `d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e`、`#1859` 棚卸し済み）
- ライセンス: `PostgreSQL`（上流 `LICENSE` blob `96649f79774026ea468940e6957955db7ab97c82`、`NOTICE`、実配布 DLL 閉包の `THIRD-PARTY-NOTICES.md` はオーナー承認前ゲート）
- PG枠実測（PG 15–18 全 4 枠 PASS、PG 19 は `pgrx =0.16.1` 固定のため未対応）:
  - PG 15: `#1816` Run `52355376615` PASS
  - PG 16: `#1809` Run `52352033734` PASS
  - PG 17: `#1777` Run `52344440991` PASS
  - PG 18: `#1804` Run `52348674193` PASS（優先 dispatch 枠）

## 3. 中央 adapter・K4 配置・機能保証 SQL（Test Contract v2）

- `candidate/vectorscale-central-win32/adapter.ps1`: 中央 4 引数（`$PgRoot`, `$UpstreamDir`, `$BuildOutputDir`, `$PostgreSqlMajor`）、上流コミットおよび固定 `Cargo.lock` SHA-256 照合、`cargo pgrx package --no-default-features --features pg<major>` で `Release/` へ `vectorscale.dll`・`vectorscale.control`・`vectorscale--0.9.1.sql`・`vectorscale--0.9.0--0.9.1.sql` を配置
- `candidate/vectorscale-central-win32/extension.template.json`: K4 ライセンス配置（`licenses/LICENSE` 上流 blob 厳密照合、`licenses/NOTICE` 検証、`licenses/THIRD-PARTY-NOTICES.md` 実配布閉包ゲート）および `vector` 実行時依存（非同梱）を明記
- `candidate/vectorscale-central-win32/tests/test-contract.json`: Test Contract v2（5 シナリオ・PG 15–18、`scripts/validate-test-contract.py` でスキーマ検証 PASS）
- `candidate/vectorscale-central-win32/tests/smoke.sql` / `smoke-test.ps1`: `#1874` 根拠の 19 機能検証ケース（`vector` 未導入時拒否 + `CASCADE` 作成、cosine diskann CRUD/NULL/可視性、256D L2 diskann + 更新、memory_optimized IP・ラベルフィルタ、0.9.0→0.9.1 カタログ更新パス確認）

## 4. 未検証項目（正式収録前ゲート）

1. Windows x64 配布 DLL 実リンク閉包（actual distributed closure）に基づく `THIRD-PARTY-NOTICES.md` 生成、choice(6)/scope(7)/expression(8) の確認、および正式ビルドでの生成 `Cargo.lock` 固定運用のオーナー承認
2. 確定対応 PG 範囲（PG 15–18）、`pgvector` 前提および PG 19 非対応の `package-limitations.json` 記載要否のオーナー承認
3. 旧版 0.9.0 DLL を用いた実 `ALTER EXTENSION vectorscale UPDATE TO '0.9.1'` 検証（現行はカタログ更新パス存在確認のみ）
4. Windows x64 ネイティブ環境での中央契約 `smoke.sql`（19 ケース）実測、上流 `NOTICE` blob 確定、および正式ビルド・署名・公開アセット確定
