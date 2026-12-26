# 上流連絡準備（HEAD非依存・正本照合）69/79 → 70/79（+1: `ChenHuajun/pg_roaringbitmap` v1.3.0）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `roaringbitmap`（`ChenHuajun/pg_roaringbitmap` `v1.3.0` / commit `9183dc7eb8a15c06541f10ec8a9039c94b282167`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `69/79 → 70/79`、+1件／dot並行分12件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044`・`#1046` を合算した単純合算ベース `81 → 82`、オーナー側正本照合でレーン統合予定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1046`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く、並行レーン `#1046` `PERMISSION-52` 含む）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge統合接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `roaringbitmap` |
| 上流リポジトリ | `https://github.com/ChenHuajun/pg_roaringbitmap`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `1.3.0` / `v1.3.0`（最新リリース `v1.3.0` と一致、公開日 `2026-10-01T09:21:36Z`） |
| 固定コミット | `9183dc7eb8a15c06541f10ec8a9039c94b282167` |
| SQL `default_version` | `1.3`（`roaringbitmap.control` にて確認、`relocatable = true`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql`（`lib/roaringbitmap.dll`, `share/extension/roaringbitmap.control`, SQL 10ファイル, `LICENSE`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`；同梱インツリー CRoaring 5.2.2 は Apache-2.0 / MIT デュアルライセンス） |
| pgextwin側パッチ | `win32-msvc-compat.patch` |
| ライセンス | `Apache-2.0`（GitHub API上 `Apache-2.0`、上流 `LICENSE` 本文にて Apache License 2.0 明記） |
| 公式連絡経路 | GitHub Issues: `https://github.com/ChenHuajun/pg_roaringbitmap/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/roaringbitmap/extension.json`
2. `https://github.com/ChenHuajun/pg_roaringbitmap`
3. `https://github.com/ChenHuajun/pg_roaringbitmap/releases/tag/v1.3.0`
4. `https://github.com/ChenHuajun/pg_roaringbitmap/blob/v1.3.0/LICENSE`
5. `https://github.com/ChenHuajun/pg_roaringbitmap/blob/v1.3.0/roaringbitmap.control`
6. `https://github.com/ChenHuajun/pg_roaringbitmap/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/ChenHuajun/pg_roaringbitmap/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pg_roaringbitmap v1.3.0 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `roaringbitmap` (`ChenHuajun/pg_roaringbitmap` `v1.3.0`, commit `9183dc7eb8a15c06541f10ec8a9039c94b282167`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `ChenHuajun/pg_roaringbitmap` `v1.3.0` (`9183dc7eb8a15c06541f10ec8a9039c94b282167`, SQL `default_version = 1.3`, with vendored in-tree CRoaring 5.2.2)
- **License & attribution**: Preserving upstream `LICENSE` (Apache-2.0) verbatim alongside `UPSTREAM-README.md` and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds.
- **Minimal Windows compatibility patch applied in `pgextwin/build`**: `win32-msvc-compat.patch`

### Questions
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?
2. Would you be interested in reviewing `win32-msvc-compat.patch` as a separate upstream PR?

Thank you for maintaining `pg_roaringbitmap`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`win32-msvc-compat.patch` の別PR提案可否**: 本連絡とは別に Windows 互換パッチを上流PRとして提案するかどうかオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-69-to-70-roaringbitmap-v1/test_roaringbitmap_delta.py
```
