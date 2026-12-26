# 上流連絡準備（HEAD非依存・正本照合）57/79 → 58/79（+1: `alitrack/duckdb_fdw` v2.0.2）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `duckdb_fdw`（`alitrack/duckdb_fdw` `v2.0.2` / commit `4c444d19f80eace50bc09fa3ec766e8ca2cf667d`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `57/79 → 58/79`、+1件／dot並行分 `#1019` 含む合算 `58/79 → 59/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1022`（非上流連絡PR `#965`・`#1016`・`#1021` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・workflow実行・上流への実送信・NOTICE束縛readyバッチ再開・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `duckdb_fdw` |
| 上流リポジトリ | `https://github.com/alitrack/duckdb_fdw`（`archived: false`, `disabled: false`, `default_branch: main`） |
| 固定バージョン / Ref | `2.0.2` / `v2.0.2`（最新リリース `v2.0.2` と一致、公開日 `2026-10-23T10:19:44Z`） |
| 固定コミット | `4c444d19f80eace50bc09fa3ec766e8ca2cf667d` |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql`（`lib/duckdb_fdw.dll`, `lib/duckdb.dll`, `share/extension/duckdb_fdw.control`, SQL 11ファイル, `LICENSE`, `LICENSE-duckdb`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`） |
| 同梱ランタイム | `duckdb/duckdb v2.0.1`（`duckdb-shared-libs-windows-amd64.tar.gz`、SHA-256検証済み） |
| pgextwin側パッチ | `pg19-compat.patch`, `win32-delayload-duckdb.patch`, `win32-pgdllexport.patch` |
| ライセンス | `MIT`（`alitrack/duckdb_fdw` `LICENSE`：Copyright (c) 2021 Steven Lee／同梱DuckDBランタイムは `LICENSE-duckdb` として同梱） |
| 公式連絡経路 | GitHub Issues: `https://github.com/alitrack/duckdb_fdw/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/duckdb_fdw/extension.json`
2. `https://github.com/alitrack/duckdb_fdw`
3. `https://github.com/alitrack/duckdb_fdw/releases/tag/v2.0.2`
4. `https://github.com/alitrack/duckdb_fdw/blob/v2.0.2/LICENSE`
5. `https://github.com/alitrack/duckdb_fdw/blob/v2.0.2/CONTRIBUTING.md`
6. `https://github.com/alitrack/duckdb_fdw/blob/v2.0.2/duckdb_fdw.control`
7. `https://github.com/alitrack/duckdb_fdw/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/alitrack/duckdb_fdw/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for duckdb_fdw v2.0.2 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `duckdb_fdw` `v2.0.2` (commit `4c444d19f80eace50bc09fa3ec766e8ca2cf667d`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `alitrack/duckdb_fdw` `v2.0.2` (`4c444d19f80eace50bc09fa3ec766e8ca2cf667d`)
- **Bundled DuckDB runtime**: `duckdb/duckdb` `v2.0.1` (`duckdb-shared-libs-windows-amd64.tar.gz`, SHA-256 verified)
- **License & attribution**: Preserving upstream `LICENSE` (MIT) verbatim alongside `LICENSE-duckdb` for the DuckDB runtime, upstream `README.md` (`UPSTREAM-README.md`), and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds.
- **Minimal Windows / PG19 compatibility patches applied in `pgextwin/build`**:
  - `pg19-compat.patch`
  - `win32-delayload-duckdb.patch`
  - `win32-pgdllexport.patch`

### Questions
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?
2. Would you be interested in reviewing any of the minimal Windows MSVC / PostgreSQL 19 compatibility patches (`pg19-compat.patch`, `win32-delayload-duckdb.patch`, `win32-pgdllexport.patch`) as separate upstream PRs?

Thank you for maintaining `duckdb_fdw`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **パッチ上流還元の切り出し方針**: `pg19-compat.patch`・`win32-delayload-duckdb.patch`・`win32-pgdllexport.patch` を本連絡とは別PRで上流へ提案するか、連絡時に言及する範囲をオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-57-to-58-duckdb-fdw-v1/test_duckdb_fdw_delta.py
```
