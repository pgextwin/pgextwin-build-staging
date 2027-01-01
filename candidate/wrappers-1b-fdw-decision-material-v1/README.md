# `wrappers` 判断1B（他FDW拡大）判断材料：対象FDW候補一覧・PG対応範囲・追加作業量見通し

既存記録（PR `#2116` `798821f4`・`#2118` `4b3da899`・`#1897` `277054c3`・上流 `supabase/wrappers` `v0.6.4` `1f5b3f69` の `wrappers/Cargo.toml` blob `1416362a`）から、`auth0_fdw` 以外の全18件のFDW候補を整理した判断材料です。

- **境界条件**: `candidateOnly=true` / `ownerSelectionConfirmed=false` / `formalInclusion=false` / `formalPublication=false` / `addsNewDenominatorsOrGates=false`
- **PG対応範囲の共通前提**: 上流 `wrappers/Cargo.toml` の宣言は `pg13`〜`pg18`、pgextwin の非実験候補枠は **PG15–18**（PG19 は `#2116` のとおり実験扱い）。Windows x64 実測済みなのは現状 **`auth0_fdw` 単体のみ** であり、以下18件はすべて **Windows 未実測**。

## 1B 共通の追加作業（1件でも追加する場合に必須）
1. 選択した複数 FDW 構成での **PG15–18 全4枠 Windows ビルド・オフラインスモーク再実測**（既存 `#1836/#1847/#1851/#1852/#1897` は `auth0_fdw` 単体のみ）
2. 選択構成での `cargo-about` / `cargo-deny` による **`THIRD_PARTY_NOTICES` 原本再生成＋PG15–18 4枠 binding 再作成**（既存 `#2118` `185,413 bytes` は `auth0_fdw` 単体限定）
3. `#2118` / `#2121` / `#2122` の `enabledFdws`・`limitations`・`catalogSummary` の 1B 構成への更新

## 対象FDW候補一覧（`auth0_fdw` 除く全18件）

| 区分 | FDW候補（計18件） | `native_fdws` / `all_fdws` | PG対応範囲 | 追加作業量見通し | 主な根拠・留意点 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1: 純Rust HTTP/REST系（4件）** | `stripe_fdw`, `logflare_fdw`, `airtable_fdw`, `firebase_fdw` | すべて含む | PG15–18（上流 pg13–18） | **小〜中** | `auth0_fdw` と同一の `reqwest` スタック共有（`firebase_fdw` のみ `yup-oauth2` 追加）。ネイティブ C/C++ 依存なし。1B 拡大時の最軽量候補。 |
| **Tier 2: 純Rust クラウドSDK / DBプロトコル系（9件）** | `bigquery_fdw`, `clickhouse_fdw`, `cognito_fdw`, `dynamodb_fdw`, `s3vectors_fdw`, `mssql_fdw`, `mysql_fdw`, `mongodb_fdw`, `redis_fdw` | すべて含む | PG15–18（上流 pg13–18） | **中** | AWS SDK/Smithy・GCP・DBドライバで依存クレート数と NOTICE 閉包が拡大。`mssql`/`mysql`/`mongodb`/`redis`/`clickhouse` は既存 catalog 収録拡張（`tds_fdw` 等）と機能重複あり。 |
| **Tier 3: 重厚 Arrow・C++ / Wasm ランタイム系（4件）** | `s3_fdw`, `iceberg_fdw`, `duckdb_fdw`, `wasm_fdw` | `wasm_fdw` のみ `all_fdws` 専用（他3件は両方） | PG15–18（上流 pg13–18・MSVC 未確認） | **大** | `s3`/`iceberg` は Arrow/Parquet 巨大依存、`duckdb_fdw` は C++ `libduckdb` MSVC ビルド（既存独立 `duckdb_fdw` と重複）、`wasm_fdw` は Wasmtime JIT ランタイム同梱でビルド・NOTICE・実行境界検証コスト大。 |
| **Tier 4: サンプル（1件）** | `helloworld_fdw` | 双方から除外 | PG15–18（上流 pg13–18） | **収録非推奨** | 上流 `Cargo.toml` で実用性なし（general uselessness）として `native_fdws`/`all_fdws` から除外済み。 |
