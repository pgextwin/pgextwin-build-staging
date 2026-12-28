# グループ B3 候補 4 件（`parquet_fdw`・`parquet_s3_fdw`・`pg_parquet`・`pg_mooncake`）正式候補計上に向けた未確定事項 確定入力（0/4 → 4/4, Draft Only）

- **対象**: グループ B3 4 件（`parquet_fdw`, `parquet_s3_fdw`, `pg_parquet`, `pg_mooncake`）
- **進捗**: グループ B3「正式候補計上に向けた未確定事項確定入力」 **`0/4 → 4/4`**（各 `0/1 → 1/1`、正式収録そのものは `0/4` のまま）
- **既存パックとの役割分担（重複なし）**:
  - 公開文面正本: `pgextwin/pgextwin-build-staging#1837`（HEAD `48055fa8430d38f3ca2aec6c87cd888415a8e712`）
  - 構成部品・ビルド可否入力: `pgextwin/pgextwin-build-staging#1762`（HEAD `e1497edbfd4cae87850b4d87526794d7f3add962`）
  - 本パックは上記 2 件と重複させず、`pgextwin/catalog` への正式候補計上・反映に向けた「確定済み事項／未確定事項（確定条件・確認先付き）・EN/JA 確定文面・適用手順・公開直前チェックリスト」を整理します。
- **安全ガード**: `draftOnly: true` / `published: false` / `merged: false` / `formallyIncluded: false` / `signed: false` / `sendUpstream: false` / `containsPrivateMaster: false`
- **公開範囲**: 公開確認済みの情報および既存 staging PR（`#1762`, `#1775`, `#1794`, `#1802`, `#1817`, `#1822`, `#1837`）・`pgextwin/catalog` 公開ファイルのみを使用。推測・捏造は禁止し、未確定事項は確定条件・確認先を明示して分離しています。

## 1. 全 4 件共通の確定事項（公開照合済み）

1. **新規／更新区分（確定）**: `pgextwin/catalog` `registry/current.json` との照合により、4 件はいずれも未収録（将来正式収録される場合は全件 **新規正式収録**、既収録更新 0 件）。
2. **`site/data/not-included.json` 除外・件数同期の要否（確定）**:
   - `parquet_fdw`・`parquet_s3_fdw`・`pg_parquet` の 3 件は `pgextwin/catalog` `main` および `catalog PR #33`（非収録 30 件）の `site/data/not-included.json` に**元々未掲載**のため、正式収録時の除外・非収録件数変更は**不要**。
   - `pg_mooncake` のみ `site/data/not-included.json` に **`out-of-scope`** として掲載中（`lastReviewedOn: 2026-12-21`）。現行方針では **`out-of-scope` 維持**であり、将来 Windows ネイティブ対応・方針変更により正式収録へ昇格する場合にのみ `not-included.json` からの除外と `out-of-scope`（8件）件数更新が必要。

## 2. 各件の確定済み／未確定 対応表

### 2-1. `parquet_fdw`（`staging PR #1762` / `#1837` / `catalog PR #32` 照合）

| 項目 | 区分 | 内容（確定値 または 未確定・確定条件・確認先） |
| --- | --- | --- |
| 公式リポジトリ (`officialUrl`) | **確定** | `https://github.com/adjust/parquet_fdw` |
| 候補ピン上流タグ／コミット | **確定（候補値）** | tag `v0.2.1` / commit `086e567bdb0f2ce33602e9d290172c93e5053988` |
| ライセンス・ビルド系 | **確定（候補値）** | `PostgreSQL License` / C・C++11 PGXS（MSVC ビルド定義要作成）、Apache Arrow/Parquet C++ 依存（vcpkg 動的 DLL 推奨、`dispatch_ready: true`） |
| `not-included.json` 除外・件数同期 | **確定** | **不要**（`site/data/not-included.json` に元々未掲載） |
| Windows 候補ビルド・スモーク検証完了 | **未確定** | 確定条件: Windows x64 MSVC ビルドおよびローカル Parquet 読み取りスモーク試験の PASS / 確認先: B3 候補ビルド PR・CI レシート |
| 正式採用バージョン・`hasPatches`・`packagingRevision` | **未確定** | 確定条件: 候補ビルド完了後の採用版・パッチ有無・`packagingRevision` のオーナー承認 / 確認先: 正式ビルドワークフロー・オーナー承認記録 |
| 確定対応 PostgreSQL メジャーバージョン範囲 | **未確定** | 確定条件: PG 15–19 各枠でのビルド・スモーク結果に基づくオーナー承認 / 確認先: 候補ビルド証跡・オーナー承認 |
| Apache Arrow/Parquet 依存通知・`package-limitations.json` 要否 | **未確定** | 確定条件: 同梱 DLL 構成の確定および `THIRD-PARTY-NOTICES.md`・Windows 固有制限有無の確認 / 確認先: 最終配布 ZIP |
| 公開日・アセット URL・SHA-256・署名 | **未確定** | 確定条件: 正式ビルド・署名・リリース公開完了 / 確認先: `pgextwin/build` 正式リリース・`registry/current.json` |

### 2-2. `parquet_s3_fdw`（`staging PR #1762` / `#1837` / `catalog PR #32` 照合）

| 項目 | 区分 | 内容（確定値 または 未確定・確定条件・確認先） |
| --- | --- | --- |
| 公式リポジトリ (`officialUrl`) | **確定** | `https://github.com/pgspider/parquet_s3_fdw` |
| 候補ピン上流タグ／コミット | **確定（候補値）** | tag `v1.1.1` / commit `73c5ae540910b1d85378aad4e7133d568648653c` |
| ライセンス・ビルド系 | **確定（候補値）** | `PostgreSQL-equivalent (Toshiba + adjust)` / C・C++17 PGXS（MSVC ビルド定義要作成）、Apache Arrow/Parquet ＋ AWS SDK for C++（Windows WinHTTP/Schannel TLS 推奨、動的リンク推奨、`dispatch_ready: true`） |
| `not-included.json` 除外・件数同期 | **確定** | **不要**（`site/data/not-included.json` に元々未掲載） |
| Windows 候補ビルド・スモーク検証完了 | **未確定** | 確定条件: Windows x64 MSVC ビルドおよびローカル／S3 経路スモーク試験の PASS / 確認先: B3 候補ビルド PR・CI レシート |
| 正式採用バージョン・`hasPatches`・`packagingRevision` | **未確定** | 確定条件: 候補ビルド完了後の採用版・パッチ有無・`packagingRevision` のオーナー承認 / 確認先: 正式ビルドワークフロー・オーナー承認記録 |
| 確定対応 PostgreSQL メジャーバージョン範囲 | **未確定** | 確定条件: PG 15–19 各枠でのビルド・スモーク結果に基づくオーナー承認 / 確認先: 候補ビルド証跡・オーナー承認 |
| Arrow/Parquet＋AWS SDK 依存通知・`package-limitations.json` 要否 | **未確定** | 確定条件: 同梱 DLL・TLS バックエンド（WinHTTP/Schannel）構成と `THIRD-PARTY-NOTICES.md`・S3 制約注記の確認 / 確認先: 最終配布 ZIP |
| 公開日・アセット URL・SHA-256・署名 | **未確定** | 確定条件: 正式ビルド・署名・リリース公開完了 / 確認先: `pgextwin/build` 正式リリース・`registry/current.json` |

### 2-3. `pg_parquet`（`staging PR #1762` / `#1775` / `#1794` / `#1802` / `#1817` / `#1822` / `#1837` 照合）

| 項目 | 区分 | 内容（確定値 または 未確定・確定条件・確認先） |
| --- | --- | --- |
| 公式リポジトリ (`officialUrl`) | **確定** | `https://github.com/CrunchyData/pg_parquet` |
| 候補ピン上流タグ／コミット | **確定（候補値）** | tag `v0.6.2` / commit `65c5cef62a63c67a0852352f6cf78a9837320ea3`（`PostgreSQL License`、Rust / `pgrx =0.19.3`、Rust クレート静的リンク `cdylib`） |
| 互換パッチ (`hasPatches`) | **確定** | `true`（`#1775`〜`#1822` で共通の Windows 移植パッチを適用） |
| Windows 候補プローブ実績（PG 16–19） | **確定（候補実績）** | ローカルファイル COPY プローブ PASS 済み：PG 17（`#1775` Run `52338108384`）、PG 18（`#1794` Run `52341796194`）、PG 19（`#1802` Run `52352277270`）、PG 16（`#1817` Run `52355854574`）。上流 README は PG 15–19 対応（上流 CI は Linux のみ） |
| `not-included.json` 除外・件数同期 | **確定** | **不要**（`site/data/not-included.json` に元々未掲載） |
| PG 15 候補プローブ（`#1822`）完了・確定 PG メジャー範囲 | **未確定** | 確定条件: `staging PR #1822`（PG 15）の実測結果確認および PG 15–19 採用枠のオーナー承認 / 確認先: `staging PR #1822` 実行レシート・オーナー承認 |
| オブジェクトストレージ経路検証と `package-limitations.json` 要否 | **未確定** | 確定条件: 候補検証はローカルファイル COPY のみ実施済みのため、S3/GCS/Azure 等クラウド経路の動作検証または制限注記要否の判断 / 確認先: オーナー確認・追加試験結果 |
| 正式採用バージョン・`packagingRevision`・Rust クレート通知 | **未確定** | 確定条件: 採用版・`packagingRevision` の承認および arrow/parquet/object_store 等 Rust クレートの `THIRD-PARTY-NOTICES.md` 同梱確認 / 確認先: 正式ビルド成果物・オーナー承認 |
| 公開日・アセット URL・SHA-256・署名 | **未確定** | 確定条件: 正式ビルド・署名・リリース公開完了 / 確認先: `pgextwin/build` 正式リリース・`registry/current.json` |

### 2-4. `pg_mooncake`（`staging PR #1762` / `#1837` / `catalog PR #33` 照合）

| 項目 | 区分 | 内容（確定値 または 未確定・確定条件・確認先） |
| --- | --- | --- |
| 公式リポジトリ (`officialUrl`) | **確定** | `https://github.com/Mooncake-Labs/pg_mooncake` |
| 候補ピン上流タグ／コミット | **確定（候補値）** | tag `v0.3` / commit `cc86f5fe845c8e65e2bb2a15bc80f819c3899db7`（`MIT`、Rust / `pgrx =0.16.1` ＋ DuckDB C++ v1.4.1 ＋ 3 submodules、multi-artifact `Rust cdylib + pg_duckdb + duckdb_mooncake`） |
| 現行収録可否・`not-included.json` 状態 | **確定（現行 `out-of-scope`）** | `staging PR #1762` で `dispatch_ready: false`、`catalog PR #33`（`site/data/not-included.json`）で **`out-of-scope`** 確定済み（公式 v0.3 は Linux PG18 コンテナ経路であり、Moonlink / `pg_duckdb` / DuckDB 拡張の標準 Windows 連携原本・ABI 未確認） |
| 将来昇格時の `not-included.json` 同期 | **確定（条件付き手順）** | 現行は `out-of-scope` 維持。将来 Windows ネイティブ対応により正式収録へ昇格する場合のみ `site/data/not-included.json` からの除外と `out-of-scope`（8件）件数更新が必要 |
| 上流標準 Windows 対応・ABI・収録方針変更有無 | **未確定** | 確定条件: 上流による標準 Windows ネイティブビルド・ABI 公開、またはオーナーによる複合構成収録方針の改定 / 確認先: `Mooncake-Labs/pg_mooncake` 公式リリース・オーナー判断 |
| 仮に昇格する場合の採用版・PG 範囲・依存通知・公開アセット | **未確定** | 確定条件: 上記前提解消後の Windows 候補ビルド完了・ライセンス通知（MIT＋DuckDB/pg_duckdb 等）・正式署名 / 確認先: 将来の候補 PR・`pgextwin/build`・オーナー承認 |

## 3. 正式収録時にそのまま適用できる EN / JA 確定文面

### 3-1. ライセンス・依存構成注記文面（EN / JA、`THIRD-PARTY-NOTICES.md` / カタログ補足用）

- **`parquet_fdw`**:
  - **EN**: `Licensed under the PostgreSQL License (adjust/parquet_fdw). Depends on Apache Arrow and Parquet C++ libraries; see bundled THIRD-PARTY-NOTICES.md for third-party notices.`
  - **JA**: `PostgreSQL License（adjust/parquet_fdw）で提供されます。Apache Arrow および Parquet C++ ライブラリに依存しており、第三者ライセンス表記は同梱の THIRD-PARTY-NOTICES.md を参照してください。`
- **`parquet_s3_fdw`**:
  - **EN**: `Licensed under a PostgreSQL-equivalent license (pgspider/parquet_s3_fdw, Toshiba and adjust). Depends on Apache Arrow/Parquet and AWS SDK for C++; see bundled THIRD-PARTY-NOTICES.md for third-party notices.`
  - **JA**: `PostgreSQL 互換ライセンス（pgspider/parquet_s3_fdw、Toshiba および adjust）で提供されます。Apache Arrow/Parquet および AWS SDK for C++ に依存しており、第三者ライセンス表記は同梱の THIRD-PARTY-NOTICES.md を参照してください。`
- **`pg_parquet`**:
  - **EN**: `Licensed under the PostgreSQL License (CrunchyData/pg_parquet). Built with Rust/pgrx with statically linked Arrow, Parquet, and object-store crates plus Windows compatibility patches; see bundled THIRD-PARTY-NOTICES.md for Rust crate licenses.`
  - **JA**: `PostgreSQL License（CrunchyData/pg_parquet）で提供されます。Rust/pgrx により Arrow・Parquet・object-store クレート群を静的リンクし Windows 向け互換パッチを適用しています。Rust 依存クレートのライセンスは同梱の THIRD-PARTY-NOTICES.md を参照してください。`
- **`pg_mooncake`（現行 `out-of-scope` 維持・将来昇格時参考）**:
  - **EN**: `Currently classified as out-of-scope in site/data/not-included.json because upstream v0.3 targets a Linux PG18 container workflow and native Windows binaries/ABI for Moonlink, pg_duckdb, and the DuckDB extension are unverified.`
  - **JA**: `現行の site/data/not-included.json では対象外（out-of-scope）として掲載しています（公式 v0.3 は Linux PG18 コンテナ経路であり、Moonlink・pg_duckdb・DuckDB 用拡張の標準 Windows 原本・ABI が未確認のため）。`

### 3-2. `not-included.json` 除外・件数同期の説明文（EN / JA）

- **EN**: `Among B3 extensions, parquet_fdw, parquet_s3_fdw, and pg_parquet are not listed in site/data/not-included.json (no non-included removal needed upon promotion). Only pg_mooncake is listed as out-of-scope and remains out-of-scope unless native Windows support and packaging policy change.`
- **JA**: `B3 4 件のうち、parquet_fdw・parquet_s3_fdw・pg_parquet は site/data/not-included.json に元々未掲載のため、正式収録時の非収録リスト除外は不要です。pg_mooncake のみ対象外（out-of-scope）として掲載中であり、標準 Windows 対応と方針変更がない限り現行区分を維持します。`

## 4. 適用先ファイルと差し替え手順（`pgextwin/catalog`）

1. **`pg_parquet`（最優先・PG 16–19 ローカル COPY プローブ PASS 済み）**:
   - `#1822`（PG 15）完了・オブジェクトストレージ検証または制限注記確定・正式署名後、`registry/current.json`・`site/data/package-meta.json`（`hasPatches: true`）・必要に応じ `site/data/package-limitations.json` へ反映し、`staging PR #1837` の `[要確認・真正値へ差し替え: ...]` を置換。
2. **`parquet_fdw`・`parquet_s3_fdw`**:
   - Windows MSVC ビルド・スモーク検証・依存 DLL 構成確定および正式署名後、`registry/current.json`・`site/data/package-meta.json` へ反映し、`staging PR #1837` の要確認箇所を置換（`not-included.json` 変更不要）。
3. **`pg_mooncake`**:
   - 現行 `out-of-scope` 維持のため `pgextwin/catalog` への新規収録変更は不要（将来方針変更時のみ `site/data/not-included.json` からの除外と 4 分類件数更新を実施）。
4. **Website 再生成と検証**:
   ```bash
   python3 tools/site/build_site.py
   python3 tools/site/build_site.py --check
   python3 -m unittest discover -s tools/site -p 'test_*.py' -v
   ```

## 5. 公開直前チェックリスト

- [ ] `pg_parquet`: `#1822`（PG 15）結果確認・PG 15–19 採用枠確定・オブジェクトストレージ制限注記要否判断・Rust クレート `THIRD-PARTY-NOTICES.md` 確認
- [ ] `parquet_fdw` / `parquet_s3_fdw`: Windows MSVC 候補ビルド＆スモーク PASS・Arrow/Parquet（および AWS SDK）依存 DLL と `THIRD-PARTY-NOTICES.md` 確認
- [ ] `pg_mooncake`: 現行 `out-of-scope` 維持であること（誤って正式収録対象へ混入しないこと）を確認
- [ ] 正式収録する拡張のみ、`registry/current.json`・`site/data/package-meta.json`・`site/data/package-limitations.json`・`staging PR #1837` 告知文の真正値を一致させ、`tools/site/build_site.py --check` を通過させる
- [ ] オーナー最終承認完了まで、正式収録・公開・署名・マージ・上流送信を行わないこと
