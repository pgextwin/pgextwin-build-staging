# 変更点一覧（PR #1726 → 改訂版 v2）および事実の出典

## 1. 変更点一覧（旧 PR #1726 → 新 v2）

| # | 対象箇所 | 旧（PR #1726 / `7ef1fc99`） | 新（改訂版 v2） | 変更理由 |
|---|---|---|---|---|
| 1 | 照合基準コミット（全ファイル） | `catalog@b7a10cb3` / `build@f0a72d3e` | `catalog@fba249ce` / `build@93f49fe5` / `scoop-pgextwin@61864a47` | README 二分構成化および日本語サイト 70/70 翻訳・平易化マージ後の最新 `main` へ同期するため。 |
| 2 | 日本語サイト対応の明記（X JA/EN・Discussion/README JA/EN・承認サマリー） | 日本語サイトの存在のみ記載（70/70・非収録 29 件の日本語化は未記載） | **収録 63＋外部 7＝70/70 件**と**非収録 29 件**がすべて日本語表示であることを明記（`not-included.html` リンクも追加） | 公開済み日本語サイトの実態（70/70＋29 件日本語表示）を正確に伝えるため。 |
| 3 | README 二分構成の明記（X JA/EN Post 3/3・Discussion/README JA/EN・承認サマリー） | README の構成に言及なし | `pgextwin/catalog`・`pgextwin/build` 両 README が「利用者向け／拡張機能開発者・上流メンテナ向け」の二分構成で公開済みであることを明記 | 利用者と上流メンテナ双方の導線が整った最新状態を反映するため。 |
| 4 | 外部 PR 番号・URL の明記（X JA/EN・Discussion/README JA/EN・承認サマリー） | 「WinGet・awesome-postgres は提出済み・レビュー待ち」（PR 番号・URL なし） | WinGet（`microsoft/winget-pkgs` PR `#519647`）および awesome-postgres（`dhamaniasad/awesome-postgres` PR `#741`）と具体番号・公式 URL を明記し、「提出済み・マージ待ち（未マージ）」を堅持 | 事実検証可能性を高めつつ、「利用可能」「収録済み」と誤認される表現を排除するため。 |
| 5 | 日本語告知文の内部用語平易化（X JA・Discussion/README JA） | 「中央ビルド 63拡張」「既定ドライラン」「署名付きインストールグラント」など内部用語が残存 | 「収録 63 拡張」「既定では事前確認のみ（書き込みなし）」「署名済みの導入許可データ」など平易な日本語へ統一 | 公開サイト側の内部用語 194 箇所平易化（残存 0）と表現トーンを揃えるため。 |
| 6 | 英語告知文の用語整合（X EN・Discussion/README EN） | `63 central extensions` | `63 included extensions`（コマンド例 `--origin central` はそのまま維持） | 日本語側の平易化および現行 `catalog`/`build` 英語 README の `included extensions` 表記と一致させるため。 |

---

## 2. 事実の出典一覧（2026-12-28 ライブ実測・HTTP 200 確認済み）

| 項目 | 実測値・確認内容 | 出典（コミット SHA / URL / API 応答） |
|---|---|---|
| `pgextwin/catalog` 最新 `main` | `README.md`（`## For PostgreSQL users` / `## For extension developers and upstream maintainers`）、`README_ja.md`（`## 利用者向け` / `## 拡張機能開発者・上流メンテナ向け`） | `pgextwin/catalog@main` = `fba249ce098895d0bbf1f55bd9103e9ebd9e0cfa` / https://github.com/pgextwin/catalog（HTTP 200） |
| `pgextwin/build` 最新 `main` | `README.md`（`## For PostgreSQL users` / `## For extension developers and upstream maintainers`）、`README_ja.md`（`## PostgreSQL 利用者向け` / `## 拡張機能開発者・上流メンテナ向け`） | `pgextwin/build@main` = `93f49fe5102a19fe524049d520467feab73571eb` / https://github.com/pgextwin/build（HTTP 200） |
| 日本語カタログサイト（70/70＋29） | `central=63`（日本語 63/63）、`external=7`（日本語 7/7）、計 **70/70 件**日本語表示。内部用語「中央ビルド」残存 `False`。非収録 29 件ページも HTTP 200 | https://pgextwin.github.io/catalog/ja/（HTTP 200）、https://pgextwin.github.io/catalog/ja/not-included.html（HTTP 200） |
| 英語カタログサイト | 英語版トップページ公開済み | https://pgextwin.github.io/catalog/en/（HTTP 200） |
| CLI 1.0.0 リリース | `pgextwin.exe`（`10,091,520 bytes`、SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`）、`SHA256SUMS.txt` 等 | https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0（HTTP 200） |
| Scoop バケット（公開済み） | `pgextwin/scoop-pgextwin`（public） | `pgextwin/scoop-pgextwin@main` = `61864a47812408a57f9ec0aea6b90032f4b851f8` / https://github.com/pgextwin/scoop-pgextwin（HTTP 200） |
| WinGet 提出 PR（マージ待ち） | `state: "open"`, `merged: false`, title: `New package: pgextwin.pgextwin version 1.0.0` | https://github.com/microsoft/winget-pkgs/pull/519647（HTTP 200） |
| awesome-postgres 提出 PR（マージ待ち） | `state: "open"`, `merged: false`, title: `Add pgextwin to CLI` | https://github.com/dhamaniasad/awesome-postgres/pull/741（HTTP 200） |
| 公開ドキュメント（EN/JA） | Docs Hub / Quickstart / Install / CLI Reference 各 EN/JA | https://github.com/pgextwin/catalog/blob/main/site/ja/docs/index.md 他全 8 URL（すべて HTTP 200） |
