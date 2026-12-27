# Website 文言 — 日本語（`site/ja/index.html`、Phase B 公開切替向け）

> 対訳: [English (`website-copy-en.md`)](website-copy-en.md) | ドキュメントハブ: `docs-hub-ja.md`（公開スラッグ未確定: `{{SITE_BASE_URL}}`）  
> **対象ファイル**: `pgextwin/catalog-clean-candidate@0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7` の `site/ja/index.html`（Phase B `0/2` 維持）。  
> **SEO 整合**: `#1307` の `site-apply/head-seo-snippet-ja.html` と組み合わせて適用します。Phase B 公開切替までは `noindex` を維持してください。

## 1. ヒーロー・導入文

- **見出し**: pgextwin — Windows 向け PostgreSQL 15〜19 拡張機能カタログ & 検証 CLI
- **リード文**: 署名済みカタログ（`pgextwin.catalog.feed/v1`）と非侵襲 CLI（`pgextwin list` / `pgextwin download` / `pgextwin verify` / `pgextwin --version` / `pgextwin COMMAND --help`）により、Windows 上で PostgreSQL `15` / `16` / `17` / `18` / `19` 向け拡張機能およびスタンドアロンツールを検索・取得・オフライン検証できます。

## 2. 主な特徴

- **透明な来歴と検証**: `central` 中央ビルド・`external` 外部配布物・`standalone` ツールを明確に区別し、完了レシート・署名済みフィード証跡・第三者ライセンス通知を備えています。
- **非侵襲ステージング**: PostgreSQL 本体・Windows サービス・Windows レジストリ・外部設定ファイル・独自の `PGEXTWIN_*` 環境変数を変更せず、指定した新規 `--output DIR` にのみ出力します。
- **非収録リストの別掲**: 審査の結果、収録対象外とした29件については事実に基づく確認状況と公式リンクを別枠で公開しています。
- **CLI リリース情報（公開時に確定値を記入）**: リリース `{{CLI_RELEASE_TAG}}`（`{{CLI_EXE_URL}}`、SHA-256 `{{CLI_SHA256}}` — 正式公開まで未確定）。

## 3. セクション接続ルール

導入ブロックの直下に、現行 `site/ja/index.html`（`f0cd3e6f4999`）の検証済み `## 非収録`（29件）本文を改変せずにそのまま維持してください。

## 4. 関連ドキュメント

- **ドキュメントハブ**: `docs-hub-ja.md`（`#1374`、公開スラッグ未確定: `{{SITE_BASE_URL}}`）
- **リポジトリ README・リリースノート**: `README_ja.md`、`release-notes-ja.md`（`#1375`）
- **貢献・セキュリティ・サポート**: `CONTRIBUTING_ja.md`（`#1375`）、`SECURITY_ja.md`、`SUPPORT_ja.md`
