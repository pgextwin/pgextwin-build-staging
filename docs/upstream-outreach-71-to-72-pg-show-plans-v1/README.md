# 上流連絡準備（HEAD非依存・正本照合）71/79 → 72/79（+1: `cybertec-postgresql/pg_show_plans` v2.1.8）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pg_show_plans`（`cybertec-postgresql/pg_show_plans` `v2.1.8` / commit `92ecb21f8f2307a4bc7db8f01623599e75930fc2`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `71/79 → 72/79`、+1件／dot並行分15件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044`・`#1046`・`#1047`・`#1049`・`#1051` を合算した単純合算ベース `86 → 87`、オーナー側正本照合でレーン統合予定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1051`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く、直近 `#1049` `PERMISSION-01`・`#1050` `set_user`・`#1051` `PERMISSION-02` 含む）および既存既準備行（`#610`〜`#845`）と重複なし（なお `#1036` は `cybertec-postgresql/pg_squeeze` 対象であり、`cybertec-postgresql/pg_show_plans` は未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge統合接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pg_show_plans` |
| 上流リポジトリ | `https://github.com/cybertec-postgresql/pg_show_plans`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `2.1.8` / `v2.1.8`（最新リリース `v2.1.8` と一致、公開日 `2026-06-03T13:08:14Z`） |
| 固定コミット | `92ecb21f8f2307a4bc7db8f01623599e75930fc2`（コミット日 `2026-06-03T12:30:52Z`） |
| SQL `default_version` | `2.1`（`pg_show_plans.control` にて確認、`relocatable = true`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64、`shared_preload_libraries=pg_show_plans`） |
| 配布形態 | `dll-sql`（`lib/pg_show_plans.dll`, `share/extension/pg_show_plans.control`, SQL 4ファイル, `LICENSE`, 任意 `UPSTREAM-README.md`） |
| pgextwin側パッチ | なし（`extensions/pg_show_plans/patches/` なし） |
| ライセンス | The PostgreSQL License（GitHub API上は `NOASSERTION`、上流 `LICENSE` 本文にて "The PostgreSQL License / Copyright (c) 2019-2024, CYBERTEC PostgreSQL International GmbH" 明記） |
| 公式連絡経路 | GitHub Issues: `https://github.com/cybertec-postgresql/pg_show_plans/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pg_show_plans/extension.json`
2. `https://github.com/cybertec-postgresql/pg_show_plans`
3. `https://github.com/cybertec-postgresql/pg_show_plans/releases/tag/v2.1.8`
4. `https://github.com/cybertec-postgresql/pg_show_plans/blob/v2.1.8/LICENSE`
5. `https://github.com/cybertec-postgresql/pg_show_plans/blob/v2.1.8/pg_show_plans.control`
6. `https://github.com/cybertec-postgresql/pg_show_plans/issues`

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/cybertec-postgresql/pg_show_plans/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pg_show_plans v2.1.8 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `pg_show_plans` (`cybertec-postgresql/pg_show_plans` `v2.1.8`, commit `92ecb21f8f2307a4bc7db8f01623599e75930fc2`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `cybertec-postgresql/pg_show_plans` `v2.1.8` (`92ecb21f8f2307a4bc7db8f01623599e75930fc2`, SQL `default_version = 2.1`, `relocatable = true`, requires `shared_preload_libraries=pg_show_plans`)
- **Packaged artifacts**: `lib/pg_show_plans.dll`, `share/extension/pg_show_plans.control`, `pg_show_plans--*.sql` (4 files), `LICENSE`, and optional `UPSTREAM-README.md`.
- **License & attribution**: Preserving upstream `LICENSE` (The PostgreSQL License, Copyright (c) 2019-2024, CYBERTEC PostgreSQL International GmbH) verbatim alongside a clear notice stating that these are unofficial `pgextwin` Windows builds built from the official `pg_show_plans` source.
- **Patches**: No upstream source patches are applied in `pgextwin/build`.

### Question
Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `pg_show_plans`!
```

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`cybertec-postgresql/pg_squeeze`（#1036）との連絡方針調整**: 同一オーガニゼーション（`cybertec-postgresql`）のため、別Issueで個別に送るか、関連案内を添えるかオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-71-to-72-pg-show-plans-v1/test_pg_show_plans_delta.py
```
