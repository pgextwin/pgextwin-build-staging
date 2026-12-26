# 上流連絡準備（HEAD非依存・正本照合）76/79 → 77/79（+1: `neptunestation-com/pg_flight_recorder` `pgfr_record` v2.32.1）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pgfr_record`（`neptunestation-com/pg_flight_recorder` `v2.32.1` / commit `9510407846835cf38152fc5abc93485c006aeb9d`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `76/79 → 77/79`、+1件／dot並行分18件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044`・`#1046`・`#1047`・`#1049`・`#1051`・`#1053`・`#1054`・`#1057` を合算した単純合算ベース `94 → 95`、オーナー側正本照合でレーン統合予定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1059`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く、直近 `#1057` `PERMISSION-38`・`#1058` `system_stats`・`#1059` `timescaledb` 含む）および既存既準備行（`#610`〜`#845`）と重複なし（なお `#1014` は同一リポジトリ内の別拡張 `pgfr_analyze` 対象であり、`pgfr_record` は未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge `#1033` 接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pgfr_record` |
| 上流リポジトリ | `https://github.com/neptunestation-com/pg_flight_recorder`（`archived: false`, `disabled: false`, `default_branch: main`） |
| 固定バージョン / Ref | `2.32.1` / `v2.32.1`（最新リリース `v2.32.1` と一致、公開日 `2026-08-09T23:35:23Z`） |
| 固定コミット | `9510407846835cf38152fc5abc93485c006aeb9d`（コミット日 `2026-08-09T23:29:38Z`） |
| SQL `default_version` | `2.32.1`（`pgfr_record/install.sql` と `pgfr_record/sql/*.sql` から生成） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18`（Windows x64 / 実行時依存: `pg_cron`、`shared_preload_libraries = 'pg_cron'`） |
| 配布形態 | `sql-only`（ネイティブDLLなし：`share/extension/pgfr_record.control`, `share/extension/pgfr_record--2.32.1.sql`, `LICENSE`, `NOTICE`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`） |
| pgextwin側パッチ | なし（`extensions/pgfr_record/patches/` なし） |
| ライセンス | `Apache-2.0`（GitHub API上 `Apache-2.0`、上流 `LICENSE` および `NOTICE`〔`pg_flight_recorder / Copyright 2026 David A. Ventimiglia`〕を原文保持） |
| 公式連絡経路 | GitHub Issues: `https://github.com/neptunestation-com/pg_flight_recorder/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pgfr_record/extension.json`
2. `https://github.com/neptunestation-com/pg_flight_recorder`
3. `https://github.com/neptunestation-com/pg_flight_recorder/releases/tag/v2.32.1`
4. `https://github.com/neptunestation-com/pg_flight_recorder/blob/v2.32.1/LICENSE`
5. `https://github.com/neptunestation-com/pg_flight_recorder/blob/v2.32.1/NOTICE`
6. `https://github.com/neptunestation-com/pg_flight_recorder/issues`

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/neptunestation-com/pg_flight_recorder/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 SQL-only packages for pgfr_record v2.32.1 (PG 15-18) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`sql-only`, pure SQL/PLpgSQL) packages of `pgfr_record` (`neptunestation-com/pg_flight_recorder` `v2.32.1`, commit `9510407846835cf38152fc5abc93485c006aeb9d`) for PostgreSQL 15, 16, 17, and 18 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `neptunestation-com/pg_flight_recorder` `v2.32.1` (`9510407846835cf38152fc5abc93485c006aeb9d`, SQL `default_version = 2.32.1`, assembled from `pgfr_record/install.sql` and `pgfr_record/sql/*.sql`; requires `pg_cron` at runtime)
- **License & attribution**: Preserving upstream `LICENSE` (Apache-2.0) and `NOTICE` (`Copyright 2026 David A. Ventimiglia`) verbatim alongside `UPSTREAM-README.md` and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows packages built from the official `pg_flight_recorder` source.
- **Patches**: No upstream source patches are applied in `pgextwin/build`.

### Question
Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `pg_flight_recorder`!
```

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`pgfr_analyze`（#1014）との連絡統合判断**: 同一上流リポジトリ（`neptunestation-com/pg_flight_recorder`）のため、実送信時に `pgfr_record` と `pgfr_analyze` を1件のIssueへ統合して案内するか個別に送るかオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-76-to-77-pgfr-record-v1/test_pgfr_record_delta.py
```
