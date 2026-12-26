# 上流連絡準備（HEAD非依存・正本照合）61/79 → 62/79（+1: `ossc-db/pg_store_plans` 1.10）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pg_store_plans`（`ossc-db/pg_store_plans` `1.10` / commit `e802804d4d2763ad3b32fc8fcf9f218c61cc475f`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `61/79 → 62/79`、+1件／dot並行分 `#1019`・`#1023`・`#1026`・`#1027`・`#1029` 含む合算 `66/79 → 67/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1030`（非上流連絡PR `#965`・`#1016`・`#1021` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pg_store_plans` |
| 上流リポジトリ | `https://github.com/ossc-db/pg_store_plans`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `1.10` / `1.10`（最新リリース `pg_store_plans 1.10 is available for PostgreSQL 18` と一致、公開日 `2026-03-24T06:56:43Z`） |
| 固定コミット | `e802804d4d2763ad3b32fc8fcf9f218c61cc475f` |
| SQL `default_version` | `1.10`（`pg_store_plans.control` にて確認、`relocatable = true`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18`（Windows x64 / MSVC x64；PG 19 は対象外） |
| 配布形態 | `dll-sql`（`lib/pg_store_plans.dll`, `share/extension/pg_store_plans.control`, `pg_store_plans--1.10.sql`, `LICENSE`, `UPSTREAM-README.md` (optional), `PGEXTWIN-README.md`） |
| pgextwin側パッチ | なし（上流ソース無改変ビルド） |
| ライセンス | `BSD-3-Clause` 相当（GitHub API上は `NOASSERTION` だが、上流 `LICENSE` 本文で 3-clause BSD 条件を明記・Copyright (c) 2009-2025, NTT, Inc.；NTT, Inc. およびコントリビュータ名の非承認宣伝禁止条項あり） |
| 公式連絡経路 | GitHub Issues: `https://github.com/ossc-db/pg_store_plans/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pg_store_plans/extension.json`
2. `https://github.com/ossc-db/pg_store_plans`
3. `https://github.com/ossc-db/pg_store_plans/releases/tag/1.10`
4. `https://github.com/ossc-db/pg_store_plans/blob/1.10/LICENSE`
5. `https://github.com/ossc-db/pg_store_plans/blob/1.10/pg_store_plans.control`
6. `https://github.com/ossc-db/pg_store_plans/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/ossc-db/pg_store_plans/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pg_store_plans 1.10 (PG 15-18) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `pg_store_plans` `1.10` (commit `e802804d4d2763ad3b32fc8fcf9f218c61cc475f`) for PostgreSQL 15, 16, 17, and 18 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `ossc-db/pg_store_plans` `1.10` (`e802804d4d2763ad3b32fc8fcf9f218c61cc475f`, built unmodified without source patches)
- **License & attribution**: Preserving upstream `LICENSE` (3-clause BSD, Copyright (c) 2009-2025, NTT, Inc.) verbatim, and including a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds without endorsement from NTT, Inc. or contributors.

### Question
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `pg_store_plans`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`ossc-db` 組織内の他拡張との連絡調整**: `ossc-db/pg_hint_plan`（`#979` 準備済み）と同一組織のため、実送信のタイミング・文面トーンの整合をオーナー側で確認する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-61-to-62-pg-store-plans-v1/test_pg_store_plans_delta.py
```
