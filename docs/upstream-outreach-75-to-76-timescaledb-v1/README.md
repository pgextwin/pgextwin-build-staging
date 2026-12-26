# 上流連絡準備（HEAD非依存・正本照合）75/79 → 76/79（+1: `timescale/timescaledb` 2.32.2 Apache-2.0 edition）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `timescaledb`（`timescale/timescaledb` `2.32.2` / commit `7cd6caa4ba4916c2d22cade9c55fbef3035ee770`、`-DAPACHE_ONLY=1` Apache-2.0 版）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `75/79 → 76/79`、+1件／dot並行分18件 `#1019`・`#1023`・`#1026`・`#1027`・`#1029`・`#1032`・`#1035`・`#1037`・`#1040`・`#1042`・`#1044`・`#1046`・`#1047`・`#1049`・`#1051`・`#1053`・`#1054`・`#1057` を合算した単純合算ベース `93 → 94`、オーナー側正本照合でレーン統合予定）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1058`（非上流連絡PR `#965`・`#1016`・`#1021`・`#1033` 除く、直近 `#1056` `powa`・`#1057` `PERMISSION-38`・`#1058` `system_stats` 含む）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge統合接触・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `timescaledb`（Apache-2.0 edition） |
| 上流リポジトリ | `https://github.com/timescale/timescaledb`（`archived: false`, `disabled: false`, `default_branch: main`） |
| 固定バージョン / Ref | `2.32.2` / `2.32.2`（最新リリースは `2.32.3`〔公開日 `2026-12-10T18:56:25Z`〕のため差分あり） |
| 固定コミット | `7cd6caa4ba4916c2d22cade9c55fbef3035ee770`（コミット日 `2026-12-01T14:48:47Z`） |
| SQL `default_version` | `2.32.2` |
| 対象PostgreSQLメジャー | `16, 17, 18`（Windows x64 / MSVC x64、CMake `-DAPACHE_ONLY=1`、`shared_preload_libraries = 'timescaledb'`） |
| 配布形態 | `dll-sql`（`lib/timescaledb.dll`, `lib/timescaledb-2.32.2.dll`, `share/extension/timescaledb.control`, SQL 79ファイル, `LICENSE`, `NOTICE`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`。TSLコードおよび `timescaledb-tsl-*.dll` は一切非同梱） |
| pgextwin側パッチ | なし（`extensions/timescaledb/patches/` なし） |
| ライセンス | Apache-2.0（`-DAPACHE_ONLY=1` ビルド。GitHub API上は複合ライセンスのため `NOASSERTION`。上流 `LICENSE-APACHE` を `LICENSE` として、上流 `NOTICE`〔`TimescaleDB (TM) / Copyright (c) 2017-2026 Timescale, Inc.`〕を `NOTICE` として原文保持） |
| 公式連絡経路 | GitHub Issues: `https://github.com/timescale/timescaledb/issues`（`has_issues: true`, `has_discussions: false`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/timescaledb/extension.json`
2. `https://github.com/timescale/timescaledb`
3. `https://github.com/timescale/timescaledb/releases/tag/2.32.2`
4. `https://github.com/timescale/timescaledb/releases/tag/2.32.3`
5. `https://github.com/timescale/timescaledb/blob/2.32.2/LICENSE-APACHE`
6. `https://github.com/timescale/timescaledb/blob/2.32.2/NOTICE`
7. `https://github.com/timescale/timescaledb/issues`

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue 想定・英語）

**Intended Channel**: `https://github.com/timescale/timescaledb/issues`（ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 Apache-2.0-only packages for TimescaleDB 2.32.2 (PG 16-18) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of the Apache-2.0-only edition of `timescaledb` (`timescale/timescaledb` `2.32.2`, commit `7cd6caa4ba4916c2d22cade9c55fbef3035ee770`, built with CMake `-DAPACHE_ONLY=1`) for PostgreSQL 16, 17, and 18 as part of the `pgextwin` project, and wanted to share a heads-up and check if you have any trademark, naming, or attribution preferences before any public release.

### Packaging summary
- **Upstream source**: `timescale/timescaledb` `2.32.2` (`7cd6caa4ba4916c2d22cade9c55fbef3035ee770`, built strictly with `-DAPACHE_ONLY=1`; no Timescale License / TSL code or `timescaledb-tsl-*.dll` binaries are included)
- **License & attribution**: Preserving upstream `LICENSE-APACHE` (as `LICENSE`) and `NOTICE` verbatim alongside `UPSTREAM-README.md` and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Apache-2.0-only Windows builds built from the official `timescale/timescaledb` source.
- **Patches**: No upstream source patches are applied in `pgextwin/build`.

### Question
Do you have any trademark, naming, attribution, or disclaimer preferences for clearly marking these Apache-2.0-only Windows packages as unofficial third-party builds?

Thank you for maintaining `timescaledb`!
```

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **上流最新リリース `2.32.3` との差分扱い**: `pgextwin/build` 固定版は `2.32.2`（`2026-12-01`）だが上流最新は `2.32.3`（`2026-12-10`）。連絡前に `2.32.3` へ更新するか `2.32.2` のまま案内するかオーナー側で判断する。
3. **商標表記の確認**: `NOTICE` に `TimescaleDB (TM)` 記載があるため、非公式 Apache-2.0 版パッケージの名称・免責表記に関する上流の意向確認要否をオーナー側で最終確認する。
4. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、上流への実投稿はオーナー承認後に実施する。

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-75-to-76-timescaledb-v1/test_timescaledb_delta.py
```
