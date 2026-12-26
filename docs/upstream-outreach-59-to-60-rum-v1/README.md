# 上流連絡準備（HEAD非依存・正本照合）59/79 → 60/79（+1: `postgrespro/rum` 1.3.15）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `rum`（`postgrespro/rum` `1.3.15` / commit `d66640112d88572d21dc93ff873cafe3b11c9521`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `59/79 → 60/79`、+1件／dot並行分 `#1019`・`#1023`・`#1026` 含む合算 `62/79 → 63/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1026`（非上流連絡PR `#965`・`#1016`・`#1021` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・workflow実行・上流への実送信・NOTICE束縛readyバッチ再開・検証器硬化・メタ集計・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `rum` |
| 上流リポジトリ | `https://github.com/postgrespro/rum`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `1.3.15` / `1.3.15`（最新リリース `Version 1.3.15` と一致、公開日 `2025-10-23T12:10:25Z`） |
| 固定コミット | `d66640112d88572d21dc93ff873cafe3b11c9521` |
| SQL `default_version` | `1.3`（`rum.control` にて確認） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql`（`lib/rum.dll`, `share/extension/rum.control`, `rum--1.3.sql` + upgrade SQL 3ファイル, `LICENSE`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`） |
| pgextwin側パッチ | `pg19-compat.patch` |
| ライセンス | `PostgreSQL License`（GitHub API上は `NOASSERTION` だが、上流 `LICENSE` 本文で PostgreSQL License と明記・Copyright (c) 2015-2025, Postgres Professional） |
| 公式連絡経路 | GitHub Issues: `https://github.com/postgrespro/rum/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/rum/extension.json`
2. `https://github.com/postgrespro/rum`
3. `https://github.com/postgrespro/rum/releases/tag/1.3.15`
4. `https://github.com/postgrespro/rum/blob/1.3.15/LICENSE`
5. `https://github.com/postgrespro/rum/blob/1.3.15/rum.control`
6. `https://github.com/postgrespro/rum/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/postgrespro/rum/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for rum 1.3.15 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `rum` `1.3.15` (commit `d66640112d88572d21dc93ff873cafe3b11c9521`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `postgrespro/rum` `1.3.15` (`d66640112d88572d21dc93ff873cafe3b11c9521`, SQL `default_version = 1.3`)
- **License & attribution**: Preserving upstream `LICENSE` (PostgreSQL License) verbatim, upstream `README.md` (`UPSTREAM-README.md`), and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds.
- **Minimal PostgreSQL 19 compatibility patch applied in `pgextwin/build`**: `pg19-compat.patch`

### Questions
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?
2. Would you be interested in reviewing `pg19-compat.patch` as a separate upstream PR?

Thank you for maintaining `rum`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`pg19-compat.patch` の上流提案方針**: `pg19-compat.patch` を本連絡とは別PRで上流へ提案するかどうかをオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-59-to-60-rum-v1/test_rum_delta.py
```
