# 上流連絡準備（HEAD非依存・正本照合）78/79 → 79/79（+1: `RhodiumToad/ip4r` 2.4.3）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `ip4r`（`RhodiumToad/ip4r` `2.4.3` / commit `261341b1a4119226d22c2758f38bf63ac9e3a446`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `78/79 → 79/79`、+1件／dot並行分18件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044`・`#1046`・`#1047`・`#1049`・`#1051`・`#1053`・`#1054`・`#1057` を合算した単純合算ベース `96 → 97`、オーナー側正本照合でレーン統合予定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1062`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033`・`#1062` 除く、直近 `#1059` `timescaledb`・`#1060` `pgfr_record`・`#1061` `h3` 含む）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge `#1033` 接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `ip4r` |
| 上流リポジトリ | `https://github.com/RhodiumToad/ip4r`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `2.4.3` / `2.4.3`（最新リリース `2.4.3` と一致、公開日 `2026-06-03T11:08:00Z`） |
| 固定コミット | `261341b1a4119226d22c2758f38bf63ac9e3a446`（コミット日 `2026-06-03T10:49:38Z`） |
| SQL `default_version` | `2.4`（`ip4r.control` にて確認、`relocatable = 'true'`） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64、`pgextwin/catalog` 上は `research-only` / `distributionAllowed: false` 候補） |
| 配布形態 | `dll-sql`（`lib/ip4r.dll`, `share/extension/ip4r.control`, SQLファイル群, `LICENSE`, `README.ip4r`） |
| ライセンス | `PostgreSQL`（GitHub API上 `PostgreSQL`、上流 `LICENSE` 本文にて `PostgreSQL License / Copyright (c) 2004-2019, Andrew Gierth / Copyright (c) 2003, Steve Atkins / Copyright (c) 2000-2003, PostgreSQL Global Development Group` 明記） |
| 公式連絡経路 | GitHub Issues: `https://github.com/RhodiumToad/ip4r/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/catalog/blob/main/identities/ip4r.json`
2. `https://github.com/RhodiumToad/ip4r`
3. `https://github.com/RhodiumToad/ip4r/releases/tag/2.4.3`
4. `https://github.com/RhodiumToad/ip4r/blob/2.4.3/LICENSE`
5. `https://github.com/RhodiumToad/ip4r/blob/2.4.3/ip4r.control`
6. `https://github.com/RhodiumToad/ip4r/issues`

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/RhodiumToad/ip4r/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for ip4r 2.4.3 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am evaluating and preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `ip4r` (`RhodiumToad/ip4r` `2.4.3`, commit `261341b1a4119226d22c2758f38bf63ac9e3a446`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `RhodiumToad/ip4r` `2.4.3` (`261341b1a4119226d22c2758f38bf63ac9e3a446`, SQL `default_version = 2.4`, `relocatable = true`)
- **License & attribution**: Preserving upstream `LICENSE` (PostgreSQL License, Copyright (c) 2004-2019 Andrew Gierth, Copyright (c) 2003 Steve Atkins, Copyright (c) 2000-2003 PostgreSQL Global Development Group) verbatim alongside `README.ip4r` and a clear notice stating that these are unofficial `pgextwin` Windows builds built from the official `ip4r` source.

### Question
Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `ip4r`!
```

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **`pgextwin/catalog` 上の `research-only` ステータス**: `identities/ip4r.json` では現在 `distributionAllowed: false`（`research-only`）のため、実送信および配布対象昇格のタイミングはオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-78-to-79-ip4r-v1/test_ip4r_delta.py
```
