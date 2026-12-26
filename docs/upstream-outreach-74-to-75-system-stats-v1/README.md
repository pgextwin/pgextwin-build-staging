# 上流連絡準備（HEAD非依存・正本照合）74/79 → 75/79（+1: `EnterpriseDB/system_stats` v4.1）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `system_stats`（`EnterpriseDB/system_stats` `v4.1` / commit `30be419e34f88e55b70b47aadeed619828450710`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `74/79 → 75/79`、+1件／dot並行分18件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044`・`#1046`・`#1047`・`#1049`・`#1051`・`#1053`・`#1054`・`#1057` を合算した単純合算ベース `92 → 93`、オーナー側正本照合でレーン統合予定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1057`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く、直近 `#1055` `pg_failover_slots`・`#1056` `powa`・`#1057` `PERMISSION-38` 含む）および既存既準備行（`#610`〜`#845`）と重複なし（なお `#1055` は `EnterpriseDB/pg_failover_slots` 対象であり、`EnterpriseDB/system_stats` は未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge統合接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `system_stats` |
| 上流リポジトリ | `https://github.com/EnterpriseDB/system_stats`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `4.1` / `v4.1`（最新リリース `v4.1` と一致、公開日 `2026-05-06T10:42:06Z`） |
| 固定コミット | `30be419e34f88e55b70b47aadeed619828450710`（コミット日 `2026-05-06T10:41:02Z`） |
| SQL `default_version` | `4.0`（`system_stats.control` にて確認、`relocatable = true`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql`（`lib/system_stats.dll`, `share/extension/system_stats.control`, SQL 7ファイル, `LICENSE`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`） |
| pgextwin側パッチ | `fix-network-info-iprow-oob.patch` |
| ライセンス | PostgreSQL License（GitHub API上は `NOASSERTION`、上流 `LICENSE` 本文にて `Copyright (c) 2019 - 2020, EnterpriseDB Corporation` 明記） |
| 公式連絡経路 | GitHub Issues: `https://github.com/EnterpriseDB/system_stats/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/system_stats/extension.json`
2. `https://github.com/EnterpriseDB/system_stats`
3. `https://github.com/EnterpriseDB/system_stats/releases/tag/v4.1`
4. `https://github.com/EnterpriseDB/system_stats/blob/v4.1/LICENSE`
5. `https://github.com/EnterpriseDB/system_stats/blob/v4.1/system_stats.control`
6. `https://github.com/EnterpriseDB/system_stats/issues`

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/EnterpriseDB/system_stats/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for system_stats v4.1 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `system_stats` (`EnterpriseDB/system_stats` `v4.1`, commit `30be419e34f88e55b70b47aadeed619828450710`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `EnterpriseDB/system_stats` `v4.1` (`30be419e34f88e55b70b47aadeed619828450710`, SQL `default_version = 4.0`, `relocatable = true`)
- **License & attribution**: Preserving upstream `LICENSE` (PostgreSQL License, Copyright (c) 2019 - 2020, EnterpriseDB Corporation) verbatim alongside `UPSTREAM-README.md` and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds built from the official `EnterpriseDB/system_stats` source.
- **Minimal Windows fix patch applied in `pgextwin/build`**: `fix-network-info-iprow-oob.patch`

### Questions
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?
2. Would you be interested in reviewing `fix-network-info-iprow-oob.patch` as a separate upstream PR?

Thank you for maintaining `system_stats`!
```

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`EnterpriseDB/pg_failover_slots`（#1055）との連絡方針調整**: 同一オーガニゼーション（`EnterpriseDB`）のため、別Issueで個別に送るか、関連案内を添えるかオーナー側で判断する。
3. **`fix-network-info-iprow-oob.patch` の別PR提案可否**: 本連絡とは別に当該修正パッチを上流PRとして提案するかどうかオーナー側で判断する。
4. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-74-to-75-system-stats-v1/test_system_stats_delta.py
```
