# 上流連絡準備（HEAD非依存・正本照合）70/79 → 71/79（+1: `pgaudit/set_user` REL4_3_0）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `set_user`（`pgaudit/set_user` `REL4_3_0` / `4.3.0` / commit `45fc481de6874c2afc5199d7efbd2e32c66d702e`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `70/79 → 71/79`、+1件／dot並行分13件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044`・`#1046`・`#1047` を合算した単純合算ベース `83 → 84`、オーナー側正本照合でレーン統合予定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1048`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く、並行レーン `#1046` `PERMISSION-52`・`#1047` `PERMISSION-21` および直前 `#1048` `roaringbitmap` 含む）および既存既準備行（`#610`〜`#845`）と重複なし（なお `#975` は `pgaudit/pgaudit` 対象であり、`pgaudit/set_user` は未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge統合接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `set_user` |
| 上流リポジトリ | `https://github.com/pgaudit/set_user`（`archived: false`, `disabled: false`, `default_branch: main`） |
| 固定バージョン / Ref | `4.3.0` / `REL4_3_0`（最新リリース `REL4_3_0` と一致、公開日 `2026-11-03T09:58:31Z`） |
| 固定コミット | `45fc481de6874c2afc5199d7efbd2e32c66d702e`（コミット日 `2026-11-03T09:41:30Z`） |
| SQL `default_version` | `4.3.0`（`set_user.control` にて確認、`relocatable = false`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC） |
| 配布形態 | `dll-sql`（`lib/set_user.dll`, `share/extension/set_user.control`, `include/set_user.h`, SQLファイル群, `LICENSE`, `UPSTREAM-README.md`, 任意 `UPSTREAM-CHANGELOG.md`） |
| pgextwin側パッチ | なし（`extensions/set_user/patches/` なし） |
| ライセンス | PostgreSQL License（GitHub API上は `NOASSERTION`、上流 `LICENSE` 本文にて "released under the PostgreSQL license. Copyright 2015-2025 Crunchy Data Solutions, Inc." 明記） |
| 公式連絡経路 | GitHub Issues: `https://github.com/pgaudit/set_user/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/set_user/extension.json`
2. `https://github.com/pgaudit/set_user`
3. `https://github.com/pgaudit/set_user/releases/tag/REL4_3_0`
4. `https://github.com/pgaudit/set_user/blob/REL4_3_0/LICENSE`
5. `https://github.com/pgaudit/set_user/blob/REL4_3_0/set_user.control`
6. `https://github.com/pgaudit/set_user/issues`

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/pgaudit/set_user/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for set_user REL4_3_0 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC`, `dll-sql`) binary packages of `set_user` (`pgaudit/set_user` `REL4_3_0`, commit `45fc481de6874c2afc5199d7efbd2e32c66d702e`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `pgaudit/set_user` `REL4_3_0` (`45fc481de6874c2afc5199d7efbd2e32c66d702e`, SQL `default_version = 4.3.0`, `relocatable = false`)
- **Packaged artifacts**: `lib/set_user.dll`, `share/extension/set_user.control`, `include/set_user.h` (for extensions registering `set_user` post-execution hooks), version/update SQL scripts, `LICENSE`, and `UPSTREAM-README.md` (with optional `UPSTREAM-CHANGELOG.md`).
- **License & attribution**: Preserving upstream `LICENSE` (PostgreSQL License, Copyright 2015-2025 Crunchy Data Solutions, Inc.) verbatim alongside a clear notice stating that these are unofficial `pgextwin` Windows builds built from the official `set_user` source.
- **Patches**: No upstream source patches are applied in `pgextwin/build`.

### Question
Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `set_user`!
```

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`pgaudit/pgaudit`（#975）との連絡方針調整**: 同一オーガニゼーション（`pgaudit`）のため、別Issueで個別に送るか、関連案内を添えるかオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-70-to-71-set-user-v1/test_set_user_delta.py
```
