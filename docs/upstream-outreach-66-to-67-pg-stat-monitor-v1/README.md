# 上流連絡準備（HEAD非依存・正本照合）66/79 → 67/79（+1: `percona/pg_stat_monitor` 2.4.1）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pg_stat_monitor`（`percona/pg_stat_monitor` `2.4.1` / commit `33eeadf2a4b7bfe9797fbd867d506a4c0cb176db`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `66/79 → 67/79`、+1件／dot並行分 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040` 含む合算 `75/79 → 76/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1040`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pg_stat_monitor` |
| 上流リポジトリ | `https://github.com/percona/pg_stat_monitor`（`archived: false`, `disabled: false`, `default_branch: main`） |
| 固定バージョン / Ref | `2.4.1` / `2.4.1`（最新リリース `2.4.1` と一致、公開日 `2026-11-20T10:13:48Z`） |
| 固定コミット | `33eeadf2a4b7bfe9797fbd867d506a4c0cb176db` |
| SQL `default_version` | `2.4`（`pg_stat_monitor.control` にて確認、`relocatable = true`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql`（`lib/pg_stat_monitor.dll`, `share/extension/pg_stat_monitor.control`, SQL 6ファイル, `LICENSE`, `UPSTREAM-README.md`；`shared_preload_libraries=pg_stat_monitor` が必要） |
| pgextwin側パッチ | なし（上流ソース無改変ビルド） |
| ライセンス | `PostgreSQL-style permissive License`（GitHub API上は `NOASSERTION` だが、上流 `LICENSE` 本文で PostgreSQL-style 条件を明記・Portions Copyright © 2018-2020, Percona LLC and/or its affiliates） |
| 公式連絡経路 | GitHub Issues: `https://github.com/percona/pg_stat_monitor/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pg_stat_monitor/extension.json`
2. `https://github.com/percona/pg_stat_monitor`
3. `https://github.com/percona/pg_stat_monitor/releases/tag/2.4.1`
4. `https://github.com/percona/pg_stat_monitor/blob/2.4.1/LICENSE`
5. `https://github.com/percona/pg_stat_monitor/blob/2.4.1/pg_stat_monitor.control`
6. `https://github.com/percona/pg_stat_monitor/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/percona/pg_stat_monitor/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pg_stat_monitor 2.4.1 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `pg_stat_monitor` `2.4.1` (commit `33eeadf2a4b7bfe9797fbd867d506a4c0cb176db`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `percona/pg_stat_monitor` `2.4.1` (`33eeadf2a4b7bfe9797fbd867d506a4c0cb176db`, SQL `default_version = 2.4`, built unmodified without source patches)
- **License & attribution**: Preserving upstream `LICENSE` (PostgreSQL-style permissive license, Percona LLC and/or its affiliates) verbatim, upstream `README.md` (`UPSTREAM-README.md`), and a clear notice in package metadata stating that these are unofficial `pgextwin` Windows builds (and noting `shared_preload_libraries=pg_stat_monitor`).

### Question
1. Do you have any naming, trademark/attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `pg_stat_monitor`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **Percona商標・非公式表記の確認**: Percona商標ガイドラインに沿った非公式表記文言について、実送信前のオーナー最終確認を行う。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-66-to-67-pg-stat-monitor-v1/test_pg_stat_monitor_delta.py
```
