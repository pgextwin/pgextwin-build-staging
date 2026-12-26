# 上流連絡準備（HEAD非依存・正本照合）63/79 → 64/79（+1: `cybertec-postgresql/pg_squeeze` 1.9.6 / REL1_9_6）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pg_squeeze`（`cybertec-postgresql/pg_squeeze` `REL1_9_6` / `1.9.6` / commit `778d170749988bdb00c1170d2dc5954540368e8b`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `63/79 → 64/79`、+1件／dot並行分 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032` 含む合算 `69/79 → 70/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1034`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge統合接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pg_squeeze` |
| 上流リポジトリ | `https://github.com/cybertec-postgresql/pg_squeeze`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `1.9.6` / `REL1_9_6`（コミット日時 `2026-11-19T08:40:32Z`） |
| 固定コミット | `778d170749988bdb00c1170d2dc5954540368e8b` |
| SQL `default_version` | `1.9`（`pg_squeeze.control` にて確認、`relocatable = false`, `schema = 'squeeze'`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql`（`lib/pg_squeeze.dll`, `share/extension/pg_squeeze.control`, SQL 8ファイル, `LICENSE`, `UPSTREAM-README.md`；`shared_preload_libraries=pg_squeeze` および `wal_level=logical` が必要） |
| pgextwin側パッチ | `pg_squeeze-win32.patch` |
| ライセンス | `PostgreSQL-style License`（GitHub API上は `NOASSERTION` だが、上流 `LICENSE` 本文で PostgreSQL-style 条件を明記・Copyright (c) 2016-2023, CYBERTEC PostgreSQL International GmbH） |
| 公式連絡経路 | GitHub Issues: `https://github.com/cybertec-postgresql/pg_squeeze/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pg_squeeze/extension.json`
2. `https://github.com/cybertec-postgresql/pg_squeeze`
3. `https://github.com/cybertec-postgresql/pg_squeeze/tree/REL1_9_6`
4. `https://github.com/cybertec-postgresql/pg_squeeze/blob/REL1_9_6/LICENSE`
5. `https://github.com/cybertec-postgresql/pg_squeeze/blob/REL1_9_6/pg_squeeze.control`
6. `https://github.com/cybertec-postgresql/pg_squeeze/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/cybertec-postgresql/pg_squeeze/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pg_squeeze 1.9.6 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `pg_squeeze` `1.9.6` (`REL1_9_6`, commit `778d170749988bdb00c1170d2dc5954540368e8b`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `cybertec-postgresql/pg_squeeze` `REL1_9_6` (`778d170749988bdb00c1170d2dc5954540368e8b`, SQL `default_version = 1.9`)
- **License & attribution**: Preserving upstream `LICENSE` (Copyright (c) 2016-2023, CYBERTEC PostgreSQL International GmbH) verbatim, upstream `README.md` (`UPSTREAM-README.md`), and a clear notice in package metadata stating that these are unofficial `pgextwin` Windows builds (and noting `shared_preload_libraries=pg_squeeze` and `wal_level=logical` requirements).
- **Minimal Windows compatibility patch applied in `pgextwin/build`**: `pg_squeeze-win32.patch`

### Questions
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?
2. Would you be interested in reviewing `pg_squeeze-win32.patch` as a separate upstream PR?

Thank you for maintaining `pg_squeeze`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`cybertec-postgresql` 組織内の他拡張との連絡調整**: `pg_permissions`（`#996`）および `pgfaceting`（`#1008`）と同一組織のため、実送信のタイミング・文面トーンおよび `pg_squeeze-win32.patch` の別PR提案可否をオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-63-to-64-pg-squeeze-v1/test_pg_squeeze_delta.py
```
