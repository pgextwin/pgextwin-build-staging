# 上流連絡準備（HEAD非依存・正本照合）73/79 → 74/79（+1: `powa-team/powa-archivist` REL_5_3_0）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `powa`（`powa-team/powa-archivist` `REL_5_3_0` / `5.3.0` / commit `1b30dc3a839eec10336f87f4251add7d80836f9b`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `73/79 → 74/79`、+1件／dot並行分17件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044`・`#1046`・`#1047`・`#1049`・`#1051`・`#1053`・`#1054` を合算した単純合算ベース `90 → 91`、オーナー側正本照合でレーン統合予定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1055`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く、直近 `#1053` `PERMISSION-40`・`#1054` `PERMISSION-04`・`#1055` `pg_failover_slots` 含む）および既存既準備行（`#610`〜`#845`）と重複なし（なお `#1030` は `powa-team/pg_qualstats` 対象であり、`powa-team/powa-archivist` は未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge統合接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `powa` |
| 上流リポジトリ | `https://github.com/powa-team/powa-archivist`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `5.3.0` / `REL_5_3_0`（最新リリース `REL_5_3_0` と一致、公開日 `2026-08-16T08:40:54Z`） |
| 固定コミット | `1b30dc3a839eec10336f87f4251add7d80836f9b`（コミット日 `2026-08-16T08:37:08Z`） |
| SQL `default_version` | `5.3.0`（`powa.control` にて確認、`requires = 'plpgsql, pg_stat_statements, btree_gist'`, `superuser = true`, `relocatable = false`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64、`shared_preload_libraries = 'pg_stat_statements,powa'`） |
| 配布形態 | `dll-sql`（`lib/powa.dll`, `share/extension/powa.control`, SQL 17ファイル, `LICENSE`, 任意 `UPSTREAM-README.md`, `PGEXTWIN-README.md`） |
| pgextwin側パッチ | `win32-pgdllexport.patch` |
| ライセンス | `PostgreSQL`（GitHub API上 `PostgreSQL`、上流 `LICENSE.md` 本文にて `Copyright (c) 2014-2017, DALIBO` / `Copyright (c) 2018-2025, The PoWA-team` 明記） |
| 公式連絡経路 | GitHub Issues: `https://github.com/powa-team/powa-archivist/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/powa/extension.json`
2. `https://github.com/powa-team/powa-archivist`
3. `https://github.com/powa-team/powa-archivist/releases/tag/REL_5_3_0`
4. `https://github.com/powa-team/powa-archivist/blob/REL_5_3_0/LICENSE.md`
5. `https://github.com/powa-team/powa-archivist/blob/REL_5_3_0/powa.control`
6. `https://github.com/powa-team/powa-archivist/issues`

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/powa-team/powa-archivist/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for powa-archivist REL_5_3_0 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `powa` (`powa-team/powa-archivist` `REL_5_3_0`, commit `1b30dc3a839eec10336f87f4251add7d80836f9b`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `powa-team/powa-archivist` `REL_5_3_0` (`1b30dc3a839eec10336f87f4251add7d80836f9b`, SQL `default_version = 5.3.0`, requires `shared_preload_libraries = 'pg_stat_statements,powa'`)
- **License & attribution**: Preserving upstream `LICENSE.md` (PostgreSQL License, Copyright (c) 2014-2017 DALIBO / 2018-2025 The PoWA-team) verbatim alongside a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds built from the official `powa-team/powa-archivist` source.
- **Minimal Windows compatibility patch applied in `pgextwin/build`**: `win32-pgdllexport.patch`

### Questions
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?
2. Would you be interested in reviewing `win32-pgdllexport.patch` as a separate upstream PR?

Thank you for maintaining `powa-archivist`!
```

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`powa-team/pg_qualstats`（#1030）との連絡方針調整**: 同一オーガニゼーション（`powa-team`）のため、別Issueで個別に送るか、関連案内を添えるかオーナー側で判断する。
3. **`win32-pgdllexport.patch` の別PR提案可否**: 本連絡とは別に Windows 互換パッチを上流PRとして提案するかどうかオーナー側で判断する。
4. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-73-to-74-powa-v1/test_powa_delta.py
```
