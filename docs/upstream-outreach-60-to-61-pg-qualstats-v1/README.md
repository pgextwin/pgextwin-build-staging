# 上流連絡準備（HEAD非依存・正本照合）60/79 → 61/79（+1: `powa-team/pg_qualstats` 2.1.4）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pg_qualstats`（`powa-team/pg_qualstats` `2.1.4` / commit `ef98c7ec061301301c1cd92a0806cf8606bae3aa`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `60/79 → 61/79`、+1件／dot並行分 `#1019`・`#1023`・`#1026`・`#1027` 含む合算 `64/79 → 65/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1028`（非上流連絡PR `#965`・`#1016`・`#1021` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pg_qualstats` |
| 上流リポジトリ | `https://github.com/powa-team/pg_qualstats`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `2.1.4` / `2.1.4`（最新リリース `Version 2.1.4` と一致、公開日 `2026-06-20T00:01:54Z`） |
| 固定コミット | `ef98c7ec061301301c1cd92a0806cf8606bae3aa` |
| SQL `default_version` | `2.1.4`（`pg_qualstats.control` にて確認、`relocatable = false`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql`（`lib/pg_qualstats.dll`, `share/extension/pg_qualstats.control`, SQL 11ファイル, `LICENSE`, `UPSTREAM-README.md`；`shared_preload_libraries` 経由で利用） |
| pgextwin側パッチ | なし（上流ソース無改変ビルド） |
| ライセンス | `PostgreSQL License`（GitHub API上は `NOASSERTION` だが、上流 `LICENSE` 本文で PostgreSQL-style License と明記・Copyright (c) 2014-2017 Ronan Dunklau / Copyright (c) 2018-2025 The Powa-Team） |
| 公式連絡経路 | GitHub Issues: `https://github.com/powa-team/pg_qualstats/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pg_qualstats/extension.json`
2. `https://github.com/powa-team/pg_qualstats`
3. `https://github.com/powa-team/pg_qualstats/releases/tag/2.1.4`
4. `https://github.com/powa-team/pg_qualstats/blob/2.1.4/LICENSE`
5. `https://github.com/powa-team/pg_qualstats/blob/2.1.4/pg_qualstats.control`
6. `https://github.com/powa-team/pg_qualstats/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/powa-team/pg_qualstats/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pg_qualstats 2.1.4 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `pg_qualstats` `2.1.4` (commit `ef98c7ec061301301c1cd92a0806cf8606bae3aa`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `powa-team/pg_qualstats` `2.1.4` (`ef98c7ec061301301c1cd92a0806cf8606bae3aa`, built unmodified without source patches)
- **License & attribution**: Preserving upstream `LICENSE` (PostgreSQL-style license) verbatim, upstream `doc/README.md` (`UPSTREAM-README.md`), and a clear notice in package metadata stating that these are unofficial `pgextwin` Windows builds (and noting `shared_preload_libraries` usage).

### Question
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `pg_qualstats`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`powa-team` 関連拡張との連絡集約方針**: 同組織（`powa-team`）の他拡張（`powa` 等）と個別連絡するかまとめて案内するかはオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-60-to-61-pg-qualstats-v1/test_pg_qualstats_delta.py
```
