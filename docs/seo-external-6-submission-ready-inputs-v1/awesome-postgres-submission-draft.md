# awesome-postgres 提出ドラフト (`AWESOME_POSTGRES`)

本ドラフトは、**正式公開完了およびオーナー承認後**に `https://github.com/dhamaniasad/awesome-postgres` へそのまま提出できる最小・公開安全（public-safe）な入力です。

> **厳守事項**: 公開確認済みの `pgextwin/catalog` 事実のみを使用しています。私的マスタの転記、未確定の収録件数・未公開機能・誇大表現は含みません。本ファイルの作成時点で外部 PR 提出は行っていません。

## 1. 追加する 1 行エントリ（Markdown）

```markdown
- [pgextwin](https://pgextwin.github.io/catalog/) - Unofficial Windows x64 binaries, catalog metadata, and Windows CLI for PostgreSQL 15-19 extensions.
```

- **リンク先**: `https://pgextwin.github.io/catalog/`（公式公開カタログページ。リポジトリ本体は `https://github.com/pgextwin/catalog`）
- **根拠ソース**: `pgextwin/catalog` `main` の公開リポジトリ説明および `site/inputs.json` (`siteBaseUrl`)

## 2. Pull Request タイトル案

```text
Add pgextwin (Windows x64 PostgreSQL 15-19 extensions catalog & CLI)
```

## 3. Pull Request 本文案（そのままコピー可能）

```markdown
### Summary

Adds [pgextwin](https://pgextwin.github.io/catalog/) ([GitHub repository](https://github.com/pgextwin/catalog)), which provides unofficial Windows x64 binaries, catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL 15-19 extensions.

### Checklist

- [x] Entry follows the `awesome-postgres` Markdown format (`- [Name](URL) - Concise description.`)
- [x] Placed in alphabetical order within the appropriate section
- [x] Verified no duplicate entry already exists in `README.md`
- [x] Verified public URL (`https://pgextwin.github.io/catalog/`) is live and returns HTTP 200
```

## 4. 提出直前チェックリスト（オーナー承認後・実提出前）

1. `https://pgextwin.github.io/catalog/` が正式公開済みで HTTP 200 を返すことを確認する。
2. `https://github.com/dhamaniasad/awesome-postgres` の最新 `README.md` と `CONTRIBUTING.md` を確認し、最適なセクション見出し（例: `Extensions` / `Tools` 等）とアルファベット順の挿入位置を確定する。
3. 既存の `README.md` および Open PR に `pgextwin` の重複エントリが存在しないことを確認する。
4. オーナー承認を得た上でフォーク・ブランチ作成・PR 提出を行う。
