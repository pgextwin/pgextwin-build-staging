# 上流連絡準備（HEAD非依存・正本照合）65/79 → 66/79（+1: `okbob/plpgsql_check` v2.12.1）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `plpgsql_check`（`okbob/plpgsql_check` `v2.12.1` / commit `12c9e748218eac6c04a5dd57b4a6974826fbbf6d`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `65/79 → 66/79`、+1件／dot並行分 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037` 含む合算 `73/79 → 74/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1038`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `plpgsql_check` |
| 上流リポジトリ | `https://github.com/okbob/plpgsql_check`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `2.12.1` / `v2.12.1`（コミット日時 `2026-12-08T13:28:46Z`；なお最新上流リリースは `v2.12.2`、公開日 `2026-12-26T05:46:45Z`） |
| 固定コミット | `12c9e748218eac6c04a5dd57b4a6974826fbbf6d` |
| SQL `default_version` | `2.12`（`plpgsql_check.control` にて確認、`relocatable = false`, `requires = 'plpgsql'`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql`（`lib/plpgsql_check.dll`, `share/extension/plpgsql_check.control`, `plpgsql_check--2.12.sql`, `LICENSE`, `UPSTREAM-README.md`） |
| pgextwin側パッチ | なし（上流ソース無改変ビルド） |
| ライセンス | 上流 `LICENSE` 本文は **MIT License**（Copyright (c) Pavel Stehule；GitHub API上は `NOASSERTION`）。※`pgextwin/build` `extension.json` の `packageInfo` 表記（`BSD 3-Clause`）との差分あり（未確認事項へ記載） |
| 公式連絡経路 | GitHub Issues: `https://github.com/okbob/plpgsql_check/issues`（`has_issues: true`）／補助公開経路: GitHub Discussions `https://github.com/okbob/plpgsql_check/discussions`（`has_discussions: true`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/plpgsql_check/extension.json`
2. `https://github.com/okbob/plpgsql_check`
3. `https://github.com/okbob/plpgsql_check/releases/tag/v2.12.1`
4. `https://github.com/okbob/plpgsql_check/releases/tag/v2.12.2`
5. `https://github.com/okbob/plpgsql_check/blob/v2.12.1/LICENSE`
6. `https://github.com/okbob/plpgsql_check/blob/v2.12.1/plpgsql_check.control`
7. `https://github.com/okbob/plpgsql_check/issues`
8. `https://github.com/okbob/plpgsql_check/discussions`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue または Discussion 想定・英語）

**Intended Channel**: `https://github.com/okbob/plpgsql_check/issues`（または `https://github.com/okbob/plpgsql_check/discussions`、ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for plpgsql_check v2.12.1 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `plpgsql_check` `v2.12.1` (commit `12c9e748218eac6c04a5dd57b4a6974826fbbf6d`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `okbob/plpgsql_check` `v2.12.1` (`12c9e748218eac6c04a5dd57b4a6974826fbbf6d`, built unmodified without source patches; also aware that `v2.12.2` was recently released)
- **License & attribution**: Preserving upstream `LICENSE` (MIT License) verbatim alongside upstream `README.md` (`UPSTREAM-README.md`), and including a clear notice in package metadata stating that these are unofficial `pgextwin` Windows builds.

### Question
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `plpgsql_check`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **最新リリース `v2.12.2` への追従要否**: 上流最新タグは `v2.12.2`（`2026-12-26` 公開）のため、実送信前に `v2.12.1` のまま連絡するか `v2.12.2` へ更新してから連絡するかオーナー側で判断する。
3. **`packageInfo` のライセンス表記差分**: 上流 `LICENSE` 本文は MIT License だが、`pgextwin/build` 側 `extension.json` の `packageInfo` に `BSD 3-Clause` 表記があるため、公開前・連絡前に整合確認する。
4. **投稿先チャネルの選択と実送信タイミング**: GitHub Issues / Discussions のどちらへ投稿するかを含め、実送信はオーナー承認後に実施する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-65-to-66-plpgsql-check-v1/test_plpgsql_check_delta.py
```
