# pgextwin ドキュメントハブ

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}` | 英語版: `docs-hub-en.md`

## 1. pgextwin ドキュメントへようこそ

`pgextwin` は、署名済みカタログ（`pgextwin.catalog.feed/v1`）から Windows 版 PostgreSQL 拡張機能パッケージおよびスタンドアロンツールを一覧表示・ダウンロード・オフライン検証するための非侵襲 CLI です。PostgreSQL 本体、Windows サービス、Windows レジストリ、外部設定ファイル、独自の `PGEXTWIN_*` 環境変数に依存せず、指定した新規 `--output DIR` にのみファイルを出力します。

本ドキュメントハブは、**必須公開ドキュメント 34 テーマ（EN/JA 計 68 文書）**の入口・総目次です。正式公開時の Web URL（`{{SITE_BASE_URL}}/<slug>`）は公開確定前のため未確定であり、以下の各行では実在する日本語ドラフトファイル名とステージング PR 番号を明記しています。

## 2. クイックコマンド確認（CLI 1.0）

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
pgextwin download --help
```

対応 `--origin`: `central` / `external` / `standalone` / `all`。対応 `--category`: `extensions` / `spatial` / `tools` / `drivers`。対応 PostgreSQL メジャーバージョン: `15`–`19`（または `all`。`standalone` ツールは数値の `--pg MAJOR` を指定しない場合にのみ含まれます）。

## 3. はじめに・導入と基本操作（テーマ 1–10）

| # | テーマ | 実在する JA ドラフトファイル | ステージング出典 |
| --- | --- | --- | --- |
| 1 | ドキュメントハブ（本ページ） | `docs-hub-ja.md` | 本パック |
| 2 | Web サイト紹介コピー | `website-copy-ja.md` | `#1312` |
| 3 | Getting Started（導入ガイド） | `getting-started-ja.md` | `#1327` |
| 4 | クイックスタート | `quickstart-ja.md` | `#1327` |
| 5 | インストールガイド | `install-ja.md` | `#1319` |
| 6 | ダウンロードガイド | `download-ja.md` | `#1326` |
| 7 | オフライン検証ガイド | `verify-ja.md` | `#1326` |
| 8 | アップグレード・アンインストールガイド | `upgrade-uninstall-ja.md` | `#1326` |
| 9 | よくある質問（FAQ） | `faq-ja.md` | `#1319` |
| 10 | トラブルシューティング | `troubleshooting-ja.md` | `#1319` |

## 4. 概念・リファレンス・実践レシピ（テーマ 11–20）

| # | テーマ | 実在する JA ドラフトファイル | ステージング出典 |
| --- | --- | --- | --- |
| 11 | CLI クイックリファレンス | `cli-quick-reference-ja.md` | `#1327` |
| 12 | CLI リファレンス | `cli-reference-ja.md` | `#1331` |
| 13 | カタログフィードリファレンス（`pgextwin.catalog.feed/v1`） | `reference-catalog-feed-ja.md` | `#1331` |
| 14 | JSON 出力・自動化リファレンス | `api-json-automation-ja.md` | `#1331` |
| 15 | 基本概念（Concepts） | `concepts-ja.md` | `#1328` |
| 16 | アーキテクチャ概要 | `architecture-overview-ja.md` | `#1328` |
| 17 | 用語集（Glossary） | `glossary-ja.md` | `#1328` |
| 18 | ユースケース | `use-cases-ja.md` | `#1329` |
| 19 | 実行例（Examples） | `examples-ja.md` | `#1329` |
| 20 | 実践レシピ（Recipes） | `recipes-ja.md` | `#1329` |

## 5. リリース・ライフサイクル・リポジトリ規約（テーマ 21–31）

| # | テーマ | 実在する JA ドラフトファイル | ステージング出典 |
| --- | --- | --- | --- |
| 21 | リポジトリ README（`build` / `catalog`） | `README_ja.md`（`README-header-ja.md`） | `#1312` |
| 22 | リリースノート | `release-notes-en-ja.md` | `#1312` |
| 23 | 変更履歴（Changelog） | `CHANGELOG_ja.md` | `#1324` |
| 24 | バージョニング方針 | `VERSIONING_ja.md` | `#1324` |
| 25 | 非推奨化（Deprecation）方針 | `DEPRECATION_ja.md` | `#1324` |
| 26 | コントリビューションガイド | `CONTRIBUTING_ja.md` | `#1317` |
| 27 | セキュリティポリシー | `SECURITY_ja.md` | `#1317` |
| 28 | サポートポリシー | `SUPPORT_ja.md` | `#1317` |
| 29 | 行動規範（Code of Conduct） | `CODE_OF_CONDUCT_ja.md` | `#1321` |
| 30 | Issue テンプレート（バグ報告／機能要望） | `bug_report_ja.md`、`feature_request_ja.md` | `#1321` |
| 31 | Pull Request テンプレート | `PULL_REQUEST_TEMPLATE_ja.md` | `#1321` |

## 6. 法務・プライバシー・アクセシビリティおよび拡張ガイド（テーマ 32–34）

| # | テーマ | 実在する JA ドラフトファイル | ステージング出典 |
| --- | --- | --- | --- |
| 32 | プライバシー方針 | `privacy-ja.md` | `#1322` |
| 33 | 利用規約 | `terms-ja.md` | `#1322` |
| 34 | アクセシビリティ方針 | `accessibility-ja.md` | `#1322` |

- **拡張運用ガイド群（付随パック `#1332`–`#1373`）**: 移行・CI/CD・エアギャップ搬送・Windows 権限・踏み台サーバー・クリーンルーム Sandbox・FIM ベースライン・BitLocker/NTFS/ReFS ストレージ・ウェビナー運営などの追加運用ガイドは付随パックとしてステージングされており、公開スラッグ確定後に `{{SITE_BASE_URL}}` 配下へ統合リンクされます。
- **オフラインヘルプ**: ローカル環境でオプションを確認したい場合は、いつでも `pgextwin COMMAND --help` を実行できます。
