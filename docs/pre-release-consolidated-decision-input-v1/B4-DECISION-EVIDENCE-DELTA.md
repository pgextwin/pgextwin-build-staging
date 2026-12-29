# グループB4 正式収録判断用 Evidence Delta 直接入力

- 対象: **グループ B4 対象4件（`pg_graphql`・`pg_jsonschema`・`vectorscale`・`wrappers`）＋ `zombodb` 据え置き判断 `0/1`**
- 対象基準: `#1889`（HEAD `364d2957ebaae7243c529e15a7891b257592e6af`）／`#1895`（HEAD `370d7986fbbdab83d2cf9e26deeda5edd76f0e99`）
- 今回の進捗: **B4 evidence delta `0/1 → 1/1`**（+1件、新規分母・新規ゲート・新規未完了項目の追加なし）
- 親分子・既存正式分子（不変）: グループB候補 **`14/26`**・グループB4 **`0/5`**・`zombodb` 据え置き判断 **`0/1`**（正式収録判断は公開直前にまとめて行うため未確定）

## 1. B4 対象4件＋据え置き1件の実証拠確定マトリクス

| 拡張 | 既存機能保証プローブ（Run緑＋receipt検収） | 中央接続 ready（stagingドラフトPR＋静的テストPASS） | 中央接続実測（最新 dot 中央 Run緑＋receipt検収） | 残論点・判断材料 |
|---|---|---|---|---|
| **`pg_graphql`** | **PASS**（`#1872` Run `52412980044` / artifact `18100068492`、`#1888` Run `52422276696` / artifact `18104131476`） | **READY**（`#1872` HEAD `00b6c5d2...`・`#1888` HEAD `dc7324e8...`） | **PASS（検収済み）**（Run `52412980044`・`52422276696`、17 zip members 実測済み） | `aggregate_notice_bytes`（89 texts, `persistentBytesSupplied=false`）、PG15–18 範囲判断 |
| **`pg_jsonschema`** | **PASS**（`#1871` Run `52409062714` / artifact `18098257124`, 30/30 passed） | **READY**（`#1885` HEAD `df9be53d...`） | **PASS（検収済み）**（dot 最新 PG18 probe Run `52429655004` `success` / artifact `18106247960`, `30/30 passed`, `adapterOutputExact=3`, `exactZipPlacements=17`） | `aggregate_notice_bytes`（97 texts, `persistentAggregateSupplied=false`）、`not-included.json` 同時削除 |
| **`vectorscale`** | **PASS**（`#1874` Run `52412324972` / artifact `18100405552`, 19/19 passed） | **READY（静的候補のみ）**（`#1887` HEAD `134dda25...`） | **未達（FAIL・原因未確定）**（dot 最新 PG18 probe Run `52429666400` **`failure`** / artifact `18107223297` — 成功扱いしない） | **Run `52429666400` 失敗（原因未確定）**、`aggregate_notice_bytes`（110 texts）、`actualOldBinaryUpgradeMeasured=false`、`avx2`/`fma`、`pgvector` 前提 |
| **`wrappers`** | **PASS**（`#1876` Run `52418443528` / artifact `18101929663`, PG18 `auth0_fdw` 21/21 passed） | **READY（静的候補のみ）**（`#1884` HEAD `7958e011...`, PG15/16 条件付き確認 5/5 PASS） | **未達（FAIL・原因未確定）**（dot 最新中央アダプタ Run `52429660963` **`failure`** / artifact `18107190603` — 成功扱いしない） | **Run `52429660963` 失敗（原因未確定）**、`formalFeatureScopeSelected=false`、`tlsPositiveVerified=false`、`aggregate_notice_bytes`（121 texts） |
| **`zombodb`**（据え置き） | 対象外 | 対象外 | 対象外 | **据え置き判断 `0/1`**（`#1862`/`#1866`、`kept-non-included`、上流アーカイブ済・PG 13–15 のみ） |

## 2. 加算条件に基づく正確な分子集計

- **既存機能保証プローブ（Run緑＋receipt検収）**: **`4/4`**（`pg_graphql`・`pg_jsonschema`・`vectorscale`・`wrappers`）
- **中央接続 ready（stagingドラフトPR＋静的テストPASS）**: **`4/4`**（`#1872`/`#1888`, `#1885`, `#1887`, `#1884`）
- **中央接続実測（dot 最新中央 Run緑＋receipt検収）**: **`2/4`**（PASS 検収済み: `pg_graphql`・`pg_jsonschema` Run `52429655004`／**未達 2 件**: `wrappers` Run `52429660963` `failure`・`vectorscale` Run `52429666400` `failure` はいずれも **原因未確定・成功扱いしない**）
- **`zombodb` 据え置き判断**: **`0/1`**／**B4 正式収録判断**: **`0/5`**（不変）

## 3. 安全ガード

- 候補確認・判断入力のみ（`candidateOnly: true`, `formalDecisionsMade: false`, `noNewDenominatorsOrGates: true`, `noDispatchExecuted: true`）。
- 正式収録・公開・署名・マージ・上流送信・`workflow_dispatch` 実行・`parquet` 系の深追い・グループA／`odbc_fdw`／据え置き案の新規準備は一切行っていません。
