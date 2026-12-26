# 上流連絡準備（HEAD非依存・正本照合）64/79 → 65/79（+1: `reorg/pg_repack` 1.5.3 / commit `ceda9693`）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pg_repack`（`reorg/pg_repack` `1.5.3` / commit `ceda969343edc6884cb7e12af157b1e72eace3d5`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `64/79 → 65/79`、+1件／dot並行分 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037` 含む合算 `72/79 → 73/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1037`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pg_repack` |
| 上流リポジトリ | `https://github.com/reorg/pg_repack`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `1.5.3` / `ceda969343edc6884cb7e12af157b1e72eace3d5`（最新タグは `ver_1.5.3` (`6902ab31...`)；固定コミットは 2026-05-01 の `master` コミット「Merge pull request #483 from Melkij/support_for_postgresql_19」） |
| 固定コミット | `ceda969343edc6884cb7e12af157b1e72eace3d5` |
| SQLバージョン | `1.5.3`（`extension.json` にて確認） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql` + CLI（`bin/pg_repack.exe`, `lib/pg_repack.dll`, `share/extension/pg_repack.control`, `pg_repack--*.sql`, `COPYRIGHT`, `POSTGRESQL-COPYRIGHT`, `UPSTREAM-README.rst`） |
| pgextwin側パッチ | なし（上流ソース無改変ビルド；`pg_repack.exe` は同一検証PostgreSQLマイナー版のフロントエンド補助コードを静的リンク） |
| ライセンス | `BSD-3-Clause`（GitHub API上 `BSD-3-Clause`、上流 `COPYRIGHT` にて3条項BSD明記・NIPPON TELEGRAPH AND TELEPHONE CORPORATION / Itagaki Takahiro / The Reorg Development Team；静的リンクPostgreSQLコード分は `POSTGRESQL-COPYRIGHT` 同梱） |
| 公式連絡経路 | GitHub Issues: `https://github.com/reorg/pg_repack/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pg_repack/extension.json`
2. `https://github.com/reorg/pg_repack`
3. `https://github.com/reorg/pg_repack/commit/ceda969343edc6884cb7e12af157b1e72eace3d5`
4. `https://github.com/reorg/pg_repack/tree/ver_1.5.3`
5. `https://github.com/reorg/pg_repack/blob/ceda969343edc6884cb7e12af157b1e72eace3d5/COPYRIGHT`
6. `https://github.com/reorg/pg_repack/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/reorg/pg_repack/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pg_repack 1.5.3 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`) binary packages of `pg_repack` `1.5.3` (pinned at upstream commit `ceda969343edc6884cb7e12af157b1e72eace3d5`, which includes PostgreSQL 19 support from PR #483 on top of `ver_1.5.3`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `reorg/pg_repack` commit `ceda969343edc6884cb7e12af157b1e72eace3d5` (built unmodified without source patches)
- **Contents**: Both `lib/pg_repack.dll` (plus control/SQL files) and `bin/pg_repack.exe` (statically linking PostgreSQL frontend support code from the matching PostgreSQL minor version)
- **License & attribution**: Preserving upstream `COPYRIGHT` (BSD-3-Clause) verbatim alongside `POSTGRESQL-COPYRIGHT` (PostgreSQL License) and `UPSTREAM-README.rst`, with a clear notice stating that these are unofficial `pgextwin` Windows builds without endorsement from the authors or contributors.

### Question
1. Do you have any naming, attribution, version-labeling (for the post-`ver_1.5.3` PG 19 commit), or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `pg_repack`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **post-`ver_1.5.3` コミット固定の表記確認**: タグ `ver_1.5.3` 以降の `master` コミット（PG 19対応 PR #483 マージ済み `ceda9693...`）を `1.5.3` として扱う点について、上流へ事前確認する文面粒度をオーナー側で最終判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-64-to-65-pg-repack-v1/test_pg_repack_delta.py
```
