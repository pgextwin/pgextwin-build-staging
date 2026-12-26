# 上流連絡準備（HEAD非依存・正本照合）77/79 → 78/79（+1: `postgis/h3-pg`〔旧 `zachasme/h3-pg`〕4.2.3）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `h3`（`extension.json` 固定: `zachasme/h3-pg` `4.2.3` / commit `04227cb62a7338eb2a655fff875b125de2f043f4`、公式移行先: `postgis/h3-pg`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `77/79 → 78/79`、+1件／dot並行分18件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044`・`#1046`・`#1047`・`#1049`・`#1051`・`#1053`・`#1054`・`#1057` を合算した単純合算ベース `95 → 96`、オーナー側正本照合でレーン統合予定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1060`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く、直近 `#1058` `system_stats`・`#1059` `timescaledb`・`#1060` `pgfr_record` 含む）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・リポジトリ操作・NOTICE束縛readyバッチ再開・bridge `#1033` 接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `h3`（`h3` のみ同梱、`h3_postgis` は PostGIS 依存のため除外） |
| 固定元リポジトリ（旧） | `https://github.com/zachasme/h3-pg`（`archived: true`, `has_issues: false`；README 冒頭にて `postgis/h3-pg` への公式移行を明記） |
| 公式移行先リポジトリ | `https://github.com/postgis/h3-pg`（`archived: false`, `disabled: false`, `default_branch: main`, `has_issues: true`, `has_discussions: true`） |
| 固定バージョン / Ref | `4.2.3` / `04227cb62a7338eb2a655fff875b125de2f043f4`（移行先 `postgis/h3-pg` の最新リリースは `v4.5.0`〔公開日 `2026-06-08T01:56:09Z`〕のため差分あり） |
| 固定コミット | `04227cb62a7338eb2a655fff875b125de2f043f4`（コミット日 `2025-12-30T08:36:08Z`） |
| SQL `default_version` | `unreleased`（`h3--unreleased.sql` および更新SQL 39ファイル） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64 CMake、Uber H3 core `v4.2.0` を静的リンク） |
| 配布形態 | `dll-sql`（`lib/h3.dll`, `share/extension/h3.control`, `h3--unreleased.sql`, 更新SQL 39ファイル, `LICENSE`, `NOTICE-h3-core`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`） |
| pgextwin側パッチ | なし（`extensions/h3/patches/` なし） |
| ライセンス | `Apache-2.0`（`zachasme/h3-pg`・`postgis/h3-pg` とも GitHub API 上 `Apache-2.0`、`LICENSE` および Uber H3 core `v4.2.0` 向け `NOTICE-h3-core` を保持） |
| 公式連絡経路 | GitHub Issues: `https://github.com/postgis/h3-pg/issues`（`has_issues: true`, `has_discussions: true`；旧 `zachasme/h3-pg` はアーカイブ済みで Issues 無効） |
| 既存 `pgextwin` 言及スレッド | `0` 件（`postgis/h3-pg` 公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/h3/extension.json`
2. `https://github.com/zachasme/h3-pg`
3. `https://github.com/postgis/h3-pg`
4. `https://github.com/postgis/h3-pg/releases/tag/v4.5.0`
5. `https://github.com/postgis/h3-pg/blob/main/LICENSE`
6. `https://github.com/postgis/h3-pg/issues`

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/postgis/h3-pg/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for h3-pg (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `h3` (currently pinned in `pgextwin/build` to commit `04227cb62a7338eb2a655fff875b125de2f043f4` / `4.2.3` from the pre-move `zachasme/h3-pg` archive, with Uber H3 core `v4.2.0` statically linked via CMake FetchContent) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a heads-up on the active `postgis/h3-pg` repository and check if you have any preferences before any public release.

### Packaging summary
- **Scope**: `h3` extension only (`h3_postgis` is excluded due to PostGIS dependency).
- **License & attribution**: Preserving upstream `LICENSE` (Apache-2.0) and `NOTICE-h3-core` (Uber H3 core `v4.2.0`) alongside `UPSTREAM-README.md` and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds.
- **Patches**: No upstream source patches are applied in `pgextwin/build`.
- **Upcoming tracking**: We noted the repository move to `postgis/h3-pg` and the newer `v4.5.0` release, and plan to align `pgextwin/build` tracking with `postgis/h3-pg`.

### Question
Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?

Thank you for maintaining `h3-pg`!
```

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **上流リポジトリ移行・版更新の先行要否**: `extension.json` はアーカイブ済みの `zachasme/h3-pg`（`4.2.3` / `04227cb62a7338eb2a655fff875b125de2f043f4` / SQL `unreleased`）を固定しているが、公式移行先 `postgis/h3-pg` では `v4.5.0`（`2026-06-08`）が公開済み。実送信前に `postgis/h3-pg` `v4.5.0` へ更新するか、現状固定の旨を添えて送るかオーナー側で判断する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-77-to-78-h3-v1/test_h3_delta.py
```
