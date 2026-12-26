# 上流連絡準備（HEAD非依存・正本照合）72/79 → 73/79（+1: `EnterpriseDB/pg_failover_slots` v1.2.1）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pg_failover_slots`（`EnterpriseDB/pg_failover_slots` `v1.2.1` / commit `27b1ef236ddd8488be6707196517fb4f9aa90140`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `72/79 → 73/79`、+1件／dot並行分16件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044`・`#1046`・`#1047`・`#1049`・`#1051`・`#1053` を合算した単純合算ベース `88 → 89`、オーナー側正本照合でレーン統合予定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1053`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く、直近 `#1052` `pg_show_plans`・`#1053` `PERMISSION-40` 含む）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge統合接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pg_failover_slots` |
| 上流リポジトリ | `https://github.com/EnterpriseDB/pg_failover_slots`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `1.2.1` / `v1.2.1`（最新タグ `v1.2.1` と一致） |
| 固定コミット | `27b1ef236ddd8488be6707196517fb4f9aa90140`（コミット日 `2026-04-01T11:49:01Z`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18`（Windows x64 / MSVC x64、`shared_preload_libraries=pg_failover_slots`） |
| 配布形態 | `dll-only`（共有プリロードライブラリのみ・`CREATE EXTENSION` / SQLファイルなし：`lib/pg_failover_slots.dll`, `LICENSE`, `UPSTREAM-README.md`） |
| pgextwin側パッチ | なし（`extensions/pg_failover_slots/patches/` なし） |
| ライセンス | PostgreSQL License（GitHub API上は `NOASSERTION`、上流 `LICENSE` 本文にて "Copyright (c) 2023, EnterpriseDB Corporation." 明記） |
| 公式連絡経路 | GitHub Issues: `https://github.com/EnterpriseDB/pg_failover_slots/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pg_failover_slots/extension.json`
2. `https://github.com/EnterpriseDB/pg_failover_slots`
3. `https://github.com/EnterpriseDB/pg_failover_slots/tree/v1.2.1`
4. `https://github.com/EnterpriseDB/pg_failover_slots/blob/v1.2.1/LICENSE`
5. `https://github.com/EnterpriseDB/pg_failover_slots/issues`

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/EnterpriseDB/pg_failover_slots/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pg_failover_slots v1.2.1 (PG 15-18) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-only`) binary packages of `pg_failover_slots` (`EnterpriseDB/pg_failover_slots` `v1.2.1`, commit `27b1ef236ddd8488be6707196517fb4f9aa90140`) for PostgreSQL 15, 16, 17, and 18 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `EnterpriseDB/pg_failover_slots` `v1.2.1` (`27b1ef236ddd8488be6707196517fb4f9aa90140`, shared-preload library only; requires `shared_preload_libraries=pg_failover_slots`, no `CREATE EXTENSION` or SQL files)
- **Packaged artifacts**: `lib/pg_failover_slots.dll`, `LICENSE`, and `UPSTREAM-README.md`.
- **License & attribution**: Preserving upstream `LICENSE` (PostgreSQL License, Copyright (c) 2023, EnterpriseDB Corporation.) verbatim alongside a clear notice stating that these are unofficial `pgextwin` Windows builds built from the official `pg_failover_slots` source.
- **Patches**: No upstream source patches are applied in `pgextwin/build`.

### Question
Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `pg_failover_slots`!
```

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **PostgreSQL 19 対応予定の確認**: 現在の `extension.json` は PG15–18 のみ対象。今後 PG19 対応を追加する場合の上流タグ追随方針はオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-72-to-73-pg-failover-slots-v1/test_pg_failover_slots_delta.py
```
