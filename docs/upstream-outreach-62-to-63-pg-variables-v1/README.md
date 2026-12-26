# 上流連絡準備（HEAD非依存・正本照合）62/79 → 63/79（+1: `postgrespro/pg_variables` v1.2.1）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pg_variables`（`postgrespro/pg_variables` `v1.2.1` / commit `1d1bfe26a5e2eec6dda761565e1307d679b1072b`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `62/79 → 63/79`、+1件／dot並行分 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032` 含む合算 `68/79 → 69/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1032`（非上流連絡PR `#965`・`#1016`・`#1021` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・検証器硬化・メタ集計・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pg_variables` |
| 上流リポジトリ | `https://github.com/postgrespro/pg_variables`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `1.2.1` / `v1.2.1`（最新リリース `Version 1.2.1` と一致、公開日 `2019-11-22T12:16:04Z`；`master` 最終push `2026-12-04T04:32:06Z`） |
| 固定コミット | `1d1bfe26a5e2eec6dda761565e1307d679b1072b` |
| SQL `default_version` | `1.2`（`pg_variables.control` にて確認、`relocatable = true`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18`（Windows x64 / MSVC x64；PG 19 は対象外） |
| 配布形態 | `dll-sql`（`lib/pg_variables.dll`, `share/extension/pg_variables.control`, `pg_variables--1.2.sql`, `LICENSE`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`） |
| pgextwin側パッチ | なし（上流ソース無改変ビルド） |
| ライセンス | `PostgreSQL License`（GitHub API上は `NOASSERTION` だが、上流 `LICENSE` 本文で PostgreSQL License と明記・Copyright (c) 2016-2018, Postgres Professional） |
| 公式連絡経路 | GitHub Issues: `https://github.com/postgrespro/pg_variables/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pg_variables/extension.json`
2. `https://github.com/postgrespro/pg_variables`
3. `https://github.com/postgrespro/pg_variables/releases/tag/v1.2.1`
4. `https://github.com/postgrespro/pg_variables/blob/v1.2.1/LICENSE`
5. `https://github.com/postgrespro/pg_variables/blob/v1.2.1/pg_variables.control`
6. `https://github.com/postgrespro/pg_variables/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/postgrespro/pg_variables/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pg_variables v1.2.1 (PG 15-18) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `pg_variables` `v1.2.1` (commit `1d1bfe26a5e2eec6dda761565e1307d679b1072b`) for PostgreSQL 15, 16, 17, and 18 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `postgrespro/pg_variables` `v1.2.1` (`1d1bfe26a5e2eec6dda761565e1307d679b1072b`, SQL `default_version = 1.2`, built unmodified without source patches)
- **License & attribution**: Preserving upstream `LICENSE` (PostgreSQL License, Copyright (c) 2016-2018, Postgres Professional) verbatim, upstream `README.md` (`UPSTREAM-README.md`), and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds.

### Question
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `pg_variables`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`postgrespro` 組織内の他拡張との連絡調整**: `postgrespro/pg_wait_sampling`（`#991`）および `postgrespro/rum`（`#1028`）と同一組織のため、実送信のタイミング・文面トーンの整合をオーナー側で確認する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-62-to-63-pg-variables-v1/test_pg_variables_delta.py
```
