# グループB3 正式収録判断用 Evidence Delta 直接入力

- 対象基準: `#1889`（HEAD `8f8ded772ae8f0aaf30c29e12b25c02afbedde15`）／`#1895`（HEAD `370d7986fbbdab83d2cf9e26deeda5edd76f0e99`、C1・B4・`pg_parquet` 既存結果）
- 今回の進捗: **B3 evidence delta `0/1 → 1/1`**（新規分母・新規ゲート・新規未完了項目の追加なし）
- 正式分子（不変）: グループB候補 `14/26`・グループB4 `0/5`・グループC1 `0/3`・`pg_statsinfo` `0/1`・上流連絡 承認 `24/79`／実送信 `24/79`

## 1. 残工程図と実証拠の照合結論

残工程図の B3 記載（**対象3: probe成功 `1/3`・機能保証実測 `1/3`・中央接続ready `2/3`、`pg_mooncake` 据え置き判断 `0/1`**）は、リポジトリの一貫したグループ定義（`#1762` / `#1861` / `#1883` / `#1889` / `#1895`）における **本来の B3 対象3件（`pg_parquet`・`parquet_fdw`・`parquet_s3_fdw`）＋据え置き1件（`pg_mooncake`）** の実証拠と一致しています。

ただし、照合により以下 3 点の重要な整理・訂正点を確定しました。

1. **`pg_graphql` の所属グループ**: `pg_graphql`（`#1872` HEAD `00b6c5d257740bdcedadae74474edb1315127cbe`／`#1888` HEAD `dc7324e8d21dfd4958ab4f695a3321e73d6b6dfa`、Run `52412980044`・`52422276696` success）は `#1763`・`#1884`・`#1889`・`#1895` のすべてで **グループ B4 所属** です（`#1895` に両 Run の receipt 検証済み）。B3 へ二重計上しません。
2. **`#1889` 先頭サマリー JSON の `b3FunctionalGuarantee` 訂正**: 残工程図の **機能保証実測 `1/3`**（`pg_parquet` Run `52419530924` のみ PASS）が実証拠に一致しており正確です。`#1889` 先頭サマリー JSON に残っていた `b3FunctionalGuarantee: "2/3"` は実証拠上 **`1/3`** へ訂正します（`parquet_fdw`・`parquet_s3_fdw` は probe 失敗で未達）。
3. **B3 中央接続 ready `2/3` の内訳注意**: 静的ドラフト PR＋静的テスト PASS 基準では `2/3`（`pg_parquet` `#1886`＋`parquet_fdw` `#1883`）で図と一致しますが、`parquet_fdw` は probe 失敗により今回公開バッチから据え置き退避方針のため、**実測裏付け付きの中央接続 ready は `pg_parquet` の `1/3`** です。

## 2. 拡張別の実証拠マトリクス（B3 対象3件＋据え置き1件＋B4 参照1件）

| 拡張 | 正所属 | probe 成功 | 機能保証実測（Run緑＋receipt検収） | 中央接続 ready（stagingドラフトPR＋静的テストPASS） | 根拠 PR / HEAD / Run | 扱い・残論点 |
|---|---|---|---|---|---|---|
| **`pg_parquet`** | **B3 対象** | **PASS** | **PASS**（Run `52419530924` / artifact `18104311785` 検収済み） | **READY（実測裏付けあり）**（`#1886` HEAD `a4f3872f4d6723936f8a16aadb85acd92b4b93f9`） | `#1886`, `#1875` (`c4b86244...`), Run `52419530924` (`10/10` functionalAssertions, `k4License=true`, `cleanup=true`) | 収録候補（`redistributionNoticeComplete=false` 閉包 NOTICE と PG 範囲はオーナー判断待ち） |
| **`parquet_fdw`** | **B3 対象** | **FAIL**（Run `52408785312`, `52412643080`） | **未達** | **READY（静的候補のみ・実測裏付けなし）**（`#1883` HEAD `9f6fda2c3a70f926b3d4213466b1099b64fcdf29`） | `#1883`, `#1870`, `#1869`, Run `52408785312` / `52412643080`（MSVC Arrow C++20 `std::span` 失敗） | **据え置き退避**（2026-12-29 09:23 JST agy 方針により深追いしない） |
| **`parquet_s3_fdw`** | **B3 対象** | **FAIL**（Run `52412060440`） | **未達** | **未作成**（据え置き退避のため新規作成しない） | `#1873` (`09d5d553...`), Run `52412060440` | **据え置き退避**（agy 方針により深追いしない） |
| **`pg_mooncake`** | **B3 据え置き** | 対象外 | 対象外 | 対象外 | `#1861`, `#1866`, `catalog#33` | **据え置き判断 `0/1`**（`kept-non-included`・オーナー承認待ち） |
| `pg_graphql`（参照） | **B4 対象**（B3 非計上） | **PASS** | **PASS**（Run `52412980044` / `52422276696` 検収済み） | **READY（実測裏付けあり）**（`#1872` HEAD `00b6c5d2...` / `#1888` HEAD `dc7324e8...`） | `#1872`, `#1888`, `#1895`（両 Run 検証済み） | B4 で計上済み（B3 には含めない） |

## 3. 安全ガード

- 候補確認・判断入力のみ（`candidateOnly: true`、`formalDecisionsMade: false`、`noNewDenominatorsOrGates: true`）。
- 正式収録・公開・署名・マージ・上流送信・`workflow_dispatch` 実行・`parquet` 系 probe の深追いは一切行っていません。
