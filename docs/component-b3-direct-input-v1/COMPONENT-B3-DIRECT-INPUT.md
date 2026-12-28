# 構成部品条件グループB（B3 4件）直接入力バンドル

- 対象: `parquet_fdw` / `parquet_s3_fdw` / `pg_parquet` / `pg_mooncake`（4件）
- 進捗対象: `B3直接入力 0/4 → 4/4`
- 状態フラグ: `sent: false` / `approved: false` / `published: false` / `dispatched: false`
- グループ件数（個別名非開示）: A `8` / B `26` / C `12` / D `2` = 計 `48`（本資料で扱うのは B3 の 4 件のみ）
- 上流実測日: `2026-12-28`（GitHub API・各タグの `Makefile` / `Cargo.toml` / `LICENSE` / `.gitmodules` / `src/` 直接参照）

## 1. 一覧・固定バージョン・初回 dispatch 枠

| 拡張 | 上流リポジトリ | 固定タグ | 固定 commit SHA | 拡張ライセンス | 主ビルド系 | 重い依存 | 初回 dispatch 枠 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `pg_parquet` | `CrunchyData/pg_parquet` | `v0.6.2` | `65c5cef62a63c67a0852352f6cf78a9837320ea3` | PostgreSQL License | Rust / `pgrx = 0.19.3` | Pure Rust `arrow`/`parquet` 60、`object_store` 0.14、`aws-config` (`rustls`) | PG 17 x64（推奨先行） |
| `parquet_fdw` | `adjust/parquet_fdw` | `v0.2.1` | `086e567bdb0f2ce33602e9d290172c93e5053988` | PostgreSQL License | C/C++11 PGXS | Apache Arrow / Parquet C++ | PG 17 x64（単枠可否判定） |
| `parquet_s3_fdw` | `pgspider/parquet_s3_fdw` | `v1.1.1` | `73c5ae540910b1d85378aad4e7133d568648653c` | PostgreSQL 相当（Toshiba + adjust） | C/C++17 PGXS | Apache Arrow / Parquet C++ 10+、AWS SDK for C++ (`core`, `s3`) | PG 17 x64（単枠可否判定） |
| `pg_mooncake` | `Mooncake-Labs/pg_mooncake` | `v0.3` | `cc86f5fe845c8e65e2bb2a15bc80f819c3899db7` | MIT | Rust / `pgrx = 0.16.1` + DuckDB C++ (`v1.4.1`) + 3 submodule | `duckdb_mooncake`、`pg_duckdb`、`moonlink` | 即 dispatch 不可（Unix 移植設計判断が先） |

## 2. 各件の直接入力詳細

### 2.1 `pg_parquet`（`CrunchyData/pg_parquet` `v0.6.2` / `65c5cef62a63c67a0852352f6cf78a9837320ea3`）

- **依存と単枠 Windows ビルド可否判定の直接入力**:
  - 外部 C++ の Arrow/Parquet や AWS SDK for C++ は不要。`Cargo.toml` 上は pure Rust の `arrow = "60"`、`parquet = "60"`、`object_store = "0.14"`（`aws` / `azure` / `fs` / `gcp` / `http`）、`aws-config = "1"`（`rustls` + `rt-tokio`）、`pgrx = "=0.19.3"`（`pg14`–`pg19` 対応、`default = ["pg19"]`）。
  - 単枠ビルド確認では `--no-default-features --features pg17` を指定し、MSVC ツールチェーン + `cargo-pgrx 0.19.3` で `cdylib` 生成可否、`zlib-rs` / `lz4` / `zstd` / `brotli` / `snap` のビルド通過、`rustls` による Windows 証明書検証動作、`CREATE EXTENSION pg_parquet;` およびローカル Parquet 読み書きを確認する。
- **リンク形態と通知条件**:
  - Rust クレートは拡張 DLL へ静的リンクされる構成。
  - `LICENSE`（PostgreSQL License / Crunchy Data Solutions, Inc.）と、静的リンクされる主要クレート（Apache-2.0 / MIT / BSD 等）の第三者通知（`THIRD_PARTY_NOTICES.txt`）を配布 ZIP に同梱する。
- **POSIX 前提コードの移植要否と規模感**:
  - `src/parquet_copy_hook.rs` に直接の `libc::` / `std::os::unix` / `fork` 呼び出しは検出されず、`Cargo.toml` にも `libc` は `default-features = false` で含まれるのみ。
  - 移植要否: **低（原則不要〜軽微）**。ただし `pgrx = "=0.19.3"` 自身の Windows x64 MSVC ビルド安定性と、`build.rs` / `patch_arn_xml.py` のパス処理確認が主リスク。
- **初回 dispatch 枠**: `PG 17 x64`（B3 の中で最初に単枠検証する最有力候補）。
- **オーナー判断事項**: **判断不要・着手可**（単枠ビルドで通るかを確認後、PG18/PG19 展開を判定）。

### 2.2 `parquet_fdw`（`adjust/parquet_fdw` `v0.2.1` / `086e567bdb0f2ce33602e9d290172c93e5053988`）

- **依存と単枠 Windows ビルド可否判定の直接入力**:
  - `Makefile` で `SHLIB_LINK = -lm -lstdc++ -lparquet -larrow`（C++11）。
  - 単枠ビルドでは MSVC で `src/*.cpp`（`common`, `reader`, `exec_state`, `parquet_impl`, `parquet_fdw`）をビルドするため、Windows x64 版 Apache Arrow / Parquet C++ 開発ライブラリ（vcpkg の `arrow[parquet]:x64-windows` 等、または固定バージョン公式/conda バイナリ）とヘッダ・`.lib` の導入、`PGXS` ではなく MSVC 向けビルド定義（CMake / Ninja 等）が必要。
  - 上流最終 push は `2024-08-27` のため、PG 17 での FDW API 互換確認（コンパイルエラーの有無）を単枠判定の必須項目に含める。
- **リンク形態と通知条件**:
  - 推奨は Arrow / Parquet C++ の**動的リンク**（DLL 同梱または分離方式）で、まずはビルド可否・バイナリサイズ・ランタイム依存 DLL 一覧を実測する。静的リンクは推移依存（compression 系・Abseil・Boost 等）の膨張が大きいため非推奨。
  - `LICENSE.md`（PostgreSQL License / adjust GmbH）に加え、Apache Arrow / Parquet（Apache-2.0）および同梱圧縮ライブラリの著作権・NOTICE を ZIP へ同梱する。
- **POSIX 前提コードの移植要否と規模感**:
  - `Makefile` が `g++` / `-lstdc++` / `clang` LLVM bitcode 規則前提。コード自体は C++ 標準ライブラリ中心だが、ビルドスクリプト移植と MSVC C++11/17 警告・シンボルの調整が必要。
  - 移植要否: **中（主にビルド系 MSVC 化＋PG17 互換確認、数ファイル規模）**。
- **初回 dispatch 枠**: `PG 17 x64`（単枠可否判定）。
- **オーナー判断事項**: 依存 Arrow/Parquet C++ の供給元（(a) vcpkg 動的ビルドを都度調達【推奨】 / (b) 事前ビルド済みバイナリ固定）と、`pushed_at: 2024-08-27` のため PG17 互換パッチが必要になった場合に自前維持するか `pg_parquet` 優先とするか。

### 2.3 `parquet_s3_fdw`（`pgspider/parquet_s3_fdw` `v1.1.1` / `73c5ae540910b1d85378aad4e7133d568648653c`）

- **依存と単枠 Windows ビルド可否判定の直接入力**:
  - `Makefile` で `SHLIB_LINK = -lm -lstdc++ -lparquet -larrow -laws-cpp-sdk-core -laws-cpp-sdk-s3`（C++17）。
  - 単枠ビルドでは Arrow / Parquet C++ 10+ に加え、AWS SDK for C++（`core`, `s3` コンポーネント）を Windows x64 MSVC で供給する必要がある（vcpkg の `arrow[parquet]:x64-windows` + `aws-sdk-cpp[s3]:x64-windows`）。
  - 上流最終 push は `2025-03-18`。`parquet_fdw` の単枠 Arrow/Parquet ビルド手順が確立してから着手すると重複投資を避けられる。
- **リンク形態と通知条件**:
  - Arrow / Parquet C++ および AWS SDK for C++ は**動的リンク**を第一候補とし、依存 DLL・TLS バックエンド（Windows WinHTTP / Schannel を優先し OpenSSL 二重同梱を回避）を単枠で実測する。
  - `LICENSE.md` は Toshiba Corporation および元実装 adjust GmbH の著作権表示必須（PostgreSQL 相当ライセンス）。加えて Apache Arrow（Apache-2.0）、AWS SDK for C++（Apache-2.0）の著作権・NOTICE を ZIP に同梱する。
- **POSIX 前提コードの移植要否と規模感**:
  - `parquet_fdw` 同様に PGXS `Makefile`・`g++` / `-lstdc++`・`-Wno-register` 前提。S3 接続は AWS SDK 経由のためソケット層の直接 POSIX 依存は小さいが、ビルド定義の MSVC 化と依存解決の規模は `parquet_fdw` より大きい。
  - 移植要否: **中〜大（ビルド系 MSVC 化＋Arrow と AWS SDK の C++ 同時整合）**。
- **初回 dispatch 枠**: `PG 17 x64`（`parquet_fdw` の Arrow ビルド基盤確認後の単枠可否判定）。
- **オーナー判断事項**: S3 機能は `pg_parquet`（pure Rust、`object_store` + `rustls`）でもカバー可能なため、(a) `pg_parquet` 先行後に余力で単枠検証【推奨】 / (b) `parquet_fdw` と並列で Arrow/AWS SDK C++ を構築、の優先度判断。

### 2.4 `pg_mooncake`（`Mooncake-Labs/pg_mooncake` `v0.3` / `cc86f5fe845c8e65e2bb2a15bc80f819c3899db7`）

- **依存と単枠 Windows ビルド可否判定の直接入力**:
  - 3つの git submodule を同梱する複合構成: `duckdb_mooncake`（`DUCKDB_VERSION := v1.4.1`、Ninja ビルド）、`pg_duckdb`（`v1.0.0-mooncake` ブランチ）、`moonlink`（`moonlink_rpc` / `moonlink_service`）。
  - Rust は `rust-version = "1.88"`、`pgrx = "=0.16.1"`（`default = ["bgworker", "pg18"]`）、`native-tls = "0.2"`、`tokio = "1.48"`、`libc = "0.2"`、カスタム `rust-postgres` rev `14c8e599f5551a8caa96ff5023685a6f537a1455` を要求。
  - 現状のソースは Unix 前提のため、**現行タグ無改変での単枠 Windows dispatch は失敗が確実**。単枠検証に進める前に、Windows 移植方針の確定が必須。
- **リンク形態と通知条件**:
  - `pg_mooncake` 本体（Rust `cdylib` + `pgrx_embed_pg_mooncake`）、`pg_duckdb`（C++ 拡張）、`duckdb_mooncake`（DuckDB 拡張）の 3 成果物構成。
  - ルートは MIT License。配布時は MIT 表示に加え、DuckDB（MIT）、`pg_duckdb`、`moonlink`、`rust-postgres` および同梱 Rust クレートのライセンス通知を集約する必要がある。
- **POSIX 前提コードの移植規模切り分け（実測箇所）**:
  - **IPC / ソケット層（大）**: `src/data_directory.rs` が `moonlink.sock` のパス長検査と `libc::socket(libc::AF_UNIX, ...)` を実装。`src/utils.rs` が `tokio::net::UnixStream` と `libc::recv(..., MSG_PEEK | MSG_DONTWAIT)` に直接依存。`src/duckdb_mooncake.rs` が `URI '{socket}'` で DuckDB を接続。Windows 化には Named Pipe または loopback TCP への置換が `pg_mooncake`・`moonlink`・`duckdb_mooncake` の3リポジトリ横断で必要。
  - **ファイル権限・排他制御層（中）**: `src/data_directory.rs` が `std::os::unix::fs::{DirBuilderExt, MetadataExt, OpenOptionsExt}`、`libc::geteuid()`、`libc::access(..., W_OK | X_OK)`、`libc::flock(..., LOCK_EX | LOCK_NB)`、`libc::getpid()` を使用。Windows ACL / `LockFileEx` / プロセス ID 処理への書き換えが必要。
  - **バックグラウンドワーカー・シグナル層（中〜大）**: `src/bgworker.rs` が `SignalWakeFlags::SIGTERM`、`libc::sigset_t`、`libc::sigemptyset`、`libc::sigaddset`、`libc::pthread_sigmask`、`libc::raise(libc::SIGTERM)` を使用。Windows の `bgworker` 終了・再起動ライフサイクルとの再設計が必要。
  - **複合ビルド系・依存整合（特大）**: `pg_duckdb` + `duckdb_mooncake`（DuckDB `v1.4.1`）+ `pgrx 0.16.1` + `moonlink` の同時 MSVC ビルドと `rust-postgres` rev 固定維持。
  - **総合移植規模**: **特大（3リポジトリ横断の大規模フォーク/上流移植レベル）**。
- **初回 dispatch 枠**: **即 dispatch 不可**（上流 Windows 対応待ち、または移植スコープ承認後の専用実験枠で PG 17 x64 を設計）。
- **オーナー判断事項**: (a) 上流の Windows 対応（Unix domain socket / POSIX signal / `pg_duckdb` 対応）が出るまで保留【推奨】 / (b) 独自フォークで Named Pipe / TCP 化と 3 リポジトリ横断移植に着手。

## 3. 推奨着手順序とオーナー判断サマリ

1. `pg_parquet`（判断不要・最優先で `PG 17 x64` 単枠検証に着手可）
2. `parquet_fdw`（vcpkg Arrow/Parquet C++ 供給方針を確認後、`PG 17 x64` 単枠可否判定）
3. `parquet_s3_fdw`（`pg_parquet` の結果と `parquet_fdw` の Arrow 基盤を踏まえ、`PG 17 x64` 単枠可否判定）
4. `pg_mooncake`（大規模 Unix 移植が前提のため、上流対応待ち保留を推奨）
