# 上流連絡準備（HEAD非依存・正本照合）58/79 → 59/79（+1: `pramsey/pgsql-http` v1.7.2）

- **状態**: ドラフト準備済み（**未送信** / `DRAFT_NOT_SENT`）
- **対象拡張**: `http`（`pramsey/pgsql-http` `v1.7.2` / commit `ee52345b5929f63a3871685f85974f34b5fa8508`）
- **位置づけ**: HEAD非依存・公開一次資料ベースの上流連絡準備直接入力パック（正本照合ベース `58/79 → 59/79`、+1件／dot並行分 `#1019`・`#1023` 含む合算 `60/79 → 61/79`）
- **重複確認**: `pgextwin/pgextwin-build-staging` の既存openドラフトPR `#960`〜`#1024`（非上流連絡PR `#965`・`#1016`・`#1021` 除く）および既存既準備行（`#610`〜`#845`）と重複なし（未着手1件）
- **非実施事項**: 正式収録・公開・署名・マージ・workflow実行・上流への実送信・NOTICE束縛readyバッチ再開・私的マスタ転記・個人メールアドレス掲載はいずれも行わない。

---

## 1. 公開一次資料・基本事実

| 項目 | 確認値（公開一次資料） |
| --- | --- |
| 拡張名 | `http` |
| 上流リポジトリ | `https://github.com/pramsey/pgsql-http`（`archived: false`, `disabled: false`, `default_branch: master`） |
| 固定バージョン / Ref | `1.7.2` / `v1.7.2`（最新リリース `Version 1.7.2` と一致、公開日 `2026-07-09T17:17:03Z`） |
| 固定コミット | `ee52345b5929f63a3871685f85974f34b5fa8508` |
| SQL `default_version` | `1.7`（`http.control` にて確認） |
| 対象PostgreSQLメジャー | `15, 16, 17, 18, 19`（Windows x64 / MSVC x64） |
| 配布形態 | `dll-sql`（`lib/http.dll`, `share/extension/http.control`, SQL 8ファイル, `LICENSE`, `LICENSE-curl`, `UPSTREAM-README.md`, `PGEXTWIN-README.md`） |
| 同梱静的ランタイム | `curl/curl 8.24.0`（static MSVC x64 with Windows Schannel TLS、SHA-256検証済み） |
| pgextwin側パッチ | `win32-msvc-compat.patch` |
| ライセンス | `MIT`（`pramsey/pgsql-http` `LICENSE.md`：Copyright (C) 2025 Paul Ramsey／静的リンクしたlibcurlのライセンスは `LICENSE-curl` として同梱） |
| 公式連絡経路 | GitHub Issues: `https://github.com/pramsey/pgsql-http/issues`（`has_issues: true`）／補助公開経路: GitHub Discussions `https://github.com/pramsey/pgsql-http/discussions`（`has_discussions: true`） |
| 既存 `pgextwin` 言及スレッド | `0` 件（公開Issues検索で確認） |
| 私的マスタ上の厳密行ID | **未確認**（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`：私的マスタ非参照・転記禁止のためオーナー側で照合） |

### 出典URL（一次資料）
1. `https://github.com/pgextwin/build/blob/main/extensions/http/extension.json`
2. `https://github.com/pramsey/pgsql-http`
3. `https://github.com/pramsey/pgsql-http/releases/tag/v1.7.2`
4. `https://github.com/pramsey/pgsql-http/blob/v1.7.2/LICENSE.md`
5. `https://github.com/pramsey/pgsql-http/blob/v1.7.2/http.control`
6. `https://github.com/pramsey/pgsql-http/issues`
7. `https://github.com/pramsey/pgsql-http/discussions`

---

## 2. 上流連絡文ドラフト（未送信 / GitHub Issue または Discussion 想定・英語）

**Intended Channel**: `https://github.com/pramsey/pgsql-http/issues`（または `https://github.com/pramsey/pgsql-http/discussions`、ドラフトのみ・未送信）  
**Draft Title**:
`Notice & check: unofficial Windows x64 packages for pgsql-http v1.7.2 (PG 15-19) via pgextwin`

**Draft Body**:
```markdown
Hi maintainers,

I am preparing unofficial Windows x64 (`MSVC x64`, `dll-sql`) binary packages of `http` (`pramsey/pgsql-http` `v1.7.2`, commit `ee52345b5929f63a3871685f85974f34b5fa8508`) for PostgreSQL 15, 16, 17, 18, and 19 as part of the `pgextwin` project, and wanted to share a quick heads-up and check if you have any preferences before any public release.

### Packaging summary
- **Upstream source**: `pramsey/pgsql-http` `v1.7.2` (`ee52345b5929f63a3871685f85974f34b5fa8508`, SQL `default_version = 1.7`)
- **Static libcurl dependency**: `curl/curl` `8.24.0` built statically with MSVC x64 and Windows Schannel TLS (SHA-256 verified)
- **License & attribution**: Preserving upstream `LICENSE.md` (MIT) verbatim as `LICENSE` alongside `LICENSE-curl` for libcurl, upstream `README.md` (`UPSTREAM-README.md`), and a clear notice in `PGEXTWIN-README.md` / package metadata stating that these are unofficial `pgextwin` Windows builds.
- **Minimal Windows patch applied in `pgextwin/build`**: `win32-msvc-compat.patch`

### Questions
1. Do you have any naming, attribution, or disclaimer preferences for clearly marking these Windows packages as unofficial third-party builds?
2. Would you be interested in reviewing `win32-msvc-compat.patch` as a separate upstream PR?

Thank you for maintaining `pgsql-http`!
```

---

## 3. 未確認事項（オーナー確認待ち）

1. **私的マスタ上の厳密行ID**: 79件マスタ内の該当行IDは未確認（`UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`）。
2. **投稿先チャネルの選択**: `pramsey/pgsql-http` は GitHub Issues と GitHub Discussions の両方が有効なため、実送信時の投稿先をオーナー側で選択する。
3. **実送信の可否とタイミング**: 本パックはドラフト準備のみであり、`win32-msvc-compat.patch` の別PR提案有無を含めオーナー承認後に判断する。

---

## 4. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-58-to-59-pgsql-http-v1/test_pgsql_http_delta.py
```
