# 上流連絡準備（HEAD非依存・正本照合）68/79 → 69/79（+1: `pgq/pgq` v3.5.3）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `pgq`（`pgq/pgq` `v3.5.3` / commit `77055f8267b86f0443e4257425d52bf1c3595a5c`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `68/79 → 69/79`、+1件／dot並行分11件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044` を合算した総PR数ベース `79 → 80`、オーナー側正本照合で最終確定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1044`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `pgq` |
| 上流リポジトリ | `https://github.com/pgq/pgq`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `3.5.3` / `v3.5.3`（最新リリース `pgq v3.5.3` と一致、公開日 `2026-12-14T14:17:27Z`） |
| 固定コミット | `77055f8267b86f0443e4257425d52bf1c3595a5c` |
| SQL `default_version` | `3.5.3`（`pgq.control` にて確認、`relocatable = false`, `superuser = true`, `schema = 'pg_catalog'`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql`（`lib/pgq_lowlevel.dll`, `lib/pgq_triggers.dll`, `share/extension/pgq.control`, SQL 12ファイル, `LICENSE`, `UPSTREAM-README.rst`, `PGEXTWIN-README.md`；外部 `pgqd` デーモンは非同梱） |
| pgextwin側パッチ | `win32-msvc-compat.patch` |
| ライセンス | `ISC`（GitHub API上 `ISC`、上流 `LICENSE` 本文にて ISC License 明記・Copyright (c) 2007 Marko Kreen, Skype Technologies OÜ） |
| 公式連絡経路 | GitHub Issues: `https://github.com/pgq/pgq/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/pgq/extension.json`
2. `https://github.com/pgq/pgq`
3. `https://github.com/pgq/pgq/releases/tag/v3.5.3`
4. `https://github.com/pgq/pgq/blob/v3.5.3/LICENSE`
5. `https://github.com/pgq/pgq/blob/v3.5.3/pgq.control`
6. `https://github.com/pgq/pgq/issues`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/pgq/pgq/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pgq v3.5.3 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `pgq` `v3.5.3` (commit `77055f8267b86f0443e4257425d52bf1c3595a5c`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `pgq/pgq` `v3.5.3` (`77055f8267b86f0443e4257425d52bf1c3595a5c`)
- **Contents**: `lib/pgq_lowlevel.dll`, `lib/pgq_triggers.dll`, `pgq.control`, and 12 SQL files (explicitly noting that the external `pgqd` ticker daemon is not bundled and maintenance/ticker functions should be scheduled externally)
- **License & attribution**: Preserving upstream `LICENSE` (ISC) verbatim alongside `UPSTREAM-README.rst` and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds.
- **Minimal Windows compatibility patch applied in `pgextwin/build`**: `win32-msvc-compat.patch`

### Questions
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?
2. Would you be interested in reviewing `win32-msvc-compat.patch` as a separate upstream PR?

Thank you for maintaining `pgq`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`win32-msvc-compat.patch` の別PR提案可否**: 本連絡とは別に Windows 互換パッチを上流PRとして提案するかどうかオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-68-to-69-pgq-v1/test_pgq_delta.py
```
