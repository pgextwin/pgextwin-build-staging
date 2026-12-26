# 上流連絡準備（HEAD非依存・正本照合）67/79 → 68/79（+1: `2ndQuadrant/pglogical` 2.4.8 / REL2_4_8）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pglogical`（`2ndQuadrant/pglogical` `REL2_4_8` / `2.4.8` / commit `9a0e182745885ad0152ea387988c95a483396a81`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `67/79 → 68/79`、+1件／dot並行分 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042` 含む合算 `77/79 → 78/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1042`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pglogical` |
| 上流リポジトリ | `https://github.com/2ndQuadrant/pglogical`（`archived: false`, `disabled: false`, `default_branch: REL2_x_STABLE`） |
| 固定バージョン / Ref | `2.4.8` / `REL2_4_8`（最新リリース `pglogical 2.4.8` と一致、公開日 `2026-07-28T18:10:14Z`） |
| 固定コミット | `9a0e182745885ad0152ea387988c95a483396a81` |
| SQL `default_version` | `2.4.8`（`extension.json` にて確認；`pglogical_origin` 1.0.0 も同梱） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / ClangCL・MSVC x64 CMake） |
| 配布形態 | `dll-sql` + CLI（`lib/pglogical.dll`, `lib/pglogical_output.dll`, `bin/pglogical_create_subscriber.exe`, `pglogical.control`, SQL 48ファイル, `pglogical_origin.control`, `pglogical_origin--1.0.0.sql`, `COPYRIGHT`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`） |
| pgextwin側パッチ | `win32-msvc-compat.patch` |
| ライセンス | `PostgreSQL License`（GitHub API上は `NOASSERTION` だが、上流 `COPYRIGHT` 本文で PostgreSQL License を明記） |
| 公式連絡経路 | GitHub Issues: `https://github.com/2ndQuadrant/pglogical/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pglogical/extension.json`
2. `https://github.com/2ndQuadrant/pglogical`
3. `https://github.com/2ndQuadrant/pglogical/releases/tag/REL2_4_8`
4. `https://github.com/2ndQuadrant/pglogical/blob/REL2_4_8/COPYRIGHT`
5. `https://github.com/2ndQuadrant/pglogical/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/2ndQuadrant/pglogical/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pglogical 2.4.8 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`ClangCL / MSVC x64`, `dll-sql`) binary packages of `pglogical` `2.4.8` (`REL2_4_8`, commit `9a0e182745885ad0152ea387988c95a483396a81`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `2ndQuadrant/pglogical` `REL2_4_8` (`9a0e182745885ad0152ea387988c95a483396a81`)
- **Contents**: `lib/pglogical.dll`, `lib/pglogical_output.dll`, `bin/pglogical_create_subscriber.exe`, `pglogical` / `pglogical_origin` control and SQL files
- **License & attribution**: Preserving upstream `COPYRIGHT` (PostgreSQL License) verbatim, upstream `README.md` (`UPSTREAM-README.md`), and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds (including `shared_preload_libraries`, `wal_level = logical`, and `output_plugin_libraries` notes).
- **Minimal Windows compatibility patch applied in `pgextwin/build`**: `win32-msvc-compat.patch`

### Questions
1. Do you have any naming, trademark/attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?
2. Would you be interested in reviewing `win32-msvc-compat.patch` as a separate upstream PR?

Thank you for maintaining `pglogical`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`win32-msvc-compat.patch` の別PR提案可否**: 本連絡とは別に Windows 互換パッチを上流PRとして提案するかどうかオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-67-to-68-pglogical-v1/test_pglogical_delta.py
```
