# wrappers 1B stage2 workflow_dispatch 直接入力（#2133 現行定義からの機械抽出）

- 抽出元PR: `pgextwin/pgextwin-build-staging#2133`（branch `candidate/wrappers-1b-staged-measurement-v1`、抽出時点HEAD `75f352a4e4581d35367777623591fb152ac5c56c`、`#2133` 自体は未編集）
- stage1 実測完了前提（`headSha` `75f352a4e4581d35367777623591fb152ac5c56c`）: PG15 `53066015244` / PG16 `53066026972` / PG17 `53066038308` / PG18 `53065656182`（全4件 `success`）
- 境界: `candidateOnly=true`, `formalInclusion=false`, `publication=false`, `signature=false`, 新規分母・ゲート・未完了項目追加なし

## 1. stage2 対象FDW一覧・PG枠・既知不足3件の停止影響（全14件）

| # | FDW | 区分 | PG枠 | `CDLA-Permissive-2.0` | `Apache-2.0 WITH LLVM-exception` | `duckdb LICENSE 原本` |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `auth0_fdw` | stage1土台 | PG15-18 | 影響なし | 影響なし | 影響なし |
| 2 | `stripe_fdw` | stage1土台 | PG15-18 | 影響なし | 影響なし | 影響なし |
| 3 | `logflare_fdw` | stage1土台 | PG15-18 | 影響なし | 影響なし | 影響なし |
| 4 | `airtable_fdw` | stage1土台 | PG15-18 | 影響なし | 影響なし | 影響なし |
| 5 | `firebase_fdw` | stage1土台 | PG15-18 | 影響なし | 影響なし | 影響なし |
| 6 | `bigquery_fdw` | stage2追加 | PG15-18 | **停止** (`webpki-roots`) | 影響なし | 影響なし |
| 7 | `clickhouse_fdw` | stage2追加 | PG15-18 | 影響なし | 影響なし | 影響なし |
| 8 | `cognito_fdw` | stage2追加 | PG15-18 | 影響なし | 影響なし | 影響なし |
| 9 | `dynamodb_fdw` | stage2追加 | PG15-18 | 影響なし | 影響なし | 影響なし |
| 10 | `s3vectors_fdw` | stage2追加 | PG15-18 | 影響なし | 影響なし | 影響なし |
| 11 | `mssql_fdw` | stage2追加 | PG15-18 | 影響なし | 影響なし | 影響なし |
| 12 | `mysql_fdw` | stage2追加 | PG15-18 | **停止** (`webpki-roots`) | 影響なし | 影響なし |
| 13 | `mongodb_fdw` | stage2追加 | PG15-18 | **停止** (`webpki-roots`) | 影響なし | 影響なし |
| 14 | `redis_fdw` | stage2追加 | PG15-18 | 影響なし | 影響なし | 影響なし |

### 既知不足3件の stage2 停止判定サマリ

- **`CDLA-Permissive-2.0`**: **stage2 を停止させる（直接要因3件: `bigquery_fdw`, `mysql_fdw`, `mongodb_fdw`）**。`stage2` は14件一括で `cargo-about` / `cargo-deny` を実行するため、未修正のままでは `licenses` 段階で全枠失敗する。
  - `bigquery_fdw`: `gcp-bigquery-client 0.25.1` (`rust-tls` → `reqwest/rustls-tls`) → `webpki-roots 1.0.3`
  - `mysql_fdw`: `mysql_async 0.36.1` (`default-rustls` → `rustls-tls`) → `webpki-roots 0.26.11` → `1.0.3`
  - `mongodb_fdw`: `mongodb 3.7.0` (`rustls-tls`) → `webpki-roots 1.0.3`
- **`Apache-2.0 WITH LLVM-exception`**: **stage2 では停止なし（0件）**。該当クレート（`wasmtime` / `cranelift-*`）は `stage3` の `wasm_fdw` のみ。
- **`duckdb LICENSE 原本`**: **stage2 では停止なし（0件）**。`duckdb_fdw` は `stage3` のみ。

## 2. `workflow_dispatch` 直接入力値・dispatch順序

- `workflow`: `.github/workflows/wrappers-win32-probe.yml`
- `ref`: `candidate/wrappers-1b-staged-measurement-v1`
- 入力キー（`wrappers-win32-probe.yml` 定義）: `expected_commit`, `probe_feature`

| 順序 | PG枠 | `workflow` | `ref` | `expected_commit`（抽出時点値） | `probe_feature` | 想定receipt artifact |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1（先頭カナリア） | PG18 (`18.7-4`) | `.github/workflows/wrappers-win32-probe.yml` | `candidate/wrappers-1b-staged-measurement-v1` | `75f352a4e4581d35367777623591fb152ac5c56c` | `stage2-pg18` | `wrappers-stage2-pg18-receipt` |
| 2 | PG17 (`17.12-4`) | `.github/workflows/wrappers-win32-probe.yml` | `candidate/wrappers-1b-staged-measurement-v1` | `75f352a4e4581d35367777623591fb152ac5c56c` | `stage2-pg17` | `wrappers-stage2-pg17-receipt` |
| 3 | PG16 (`16.16-4`) | `.github/workflows/wrappers-win32-probe.yml` | `candidate/wrappers-1b-staged-measurement-v1` | `75f352a4e4581d35367777623591fb152ac5c56c` | `stage2-pg16` | `wrappers-stage2-pg16-receipt` |
| 4 | PG15 (`15.20-4`) | `.github/workflows/wrappers-win32-probe.yml` | `candidate/wrappers-1b-staged-measurement-v1` | `75f352a4e4581d35367777623591fb152ac5c56c` | `stage2-pg15` | `wrappers-stage2-pg15-receipt` |

## 3. 詰まり・要確認事項

1. **dispatch前ブロッカー**: 抽出時点の `#2133` HEAD (`75f352a4e4581d35367777623591fb152ac5c56c`) では `probe.ps1` L148 `$accept` に `CDLA-Permissive-2.0` が未追加のため、このまま `stage2` を dispatch すると `bigquery_fdw` / `mysql_fdw` / `mongodb_fdw` の `webpki-roots` で `licenses` 段階が必ず失敗します。
2. **`expected_commit` の更新必須**: dot による `#2133` 修正コミット反映後、上記表の `expected_commit` は `#2133` の**修正後最新40桁HEAD**へ差し替えてから `stage2-pg18` → `stage2-pg17` → `stage2-pg16` → `stage2-pg15` の順で単一枠 dispatch してください。
