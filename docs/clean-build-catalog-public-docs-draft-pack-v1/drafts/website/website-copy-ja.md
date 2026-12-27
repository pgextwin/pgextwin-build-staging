# Website 文言下書き — 日本語（`site/ja/index.html`, Phase B 公開切替向け）

- **対象ファイル**: `pgextwin/catalog-clean-candidate@0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7` の `site/ja/index.html`
- **SEO整合**: `#1307` の `site-apply/head-seo-snippet-ja.html` と組み合わせて適用します。Phase B 公開切替までは `noindex` を維持してください。

## ヒーロー・導入文

**見出し**: pgextwin — Windows x64 向け PostgreSQL 15〜19 拡張機能カタログ & CLI

**リード文**: Windows x64 環境の PostgreSQL 15 / 16 / 17 / 18 / 19 向けに、署名付きカタログと単体 CLI（`list` / `download` / `verify` / `install`）で拡張機能を検索・検証・導入できます。

## 主な特徴

- **透明な来歴と検証**: `pgextwin/build` による中央ビルドと外部提供元のオリジナル配布物を明確に区別し、SHA-256 チェックサムと第三者ライセンス通知を添えています。
- **PostgreSQL 15〜19 Windows x64 対応**: ご利用の PostgreSQL メジャーバージョンに適合するパッケージを選択できます。
- **非収録リストの別掲**: 審査の結果、収録対象外とした29件については理由・確認状況・公式リンクを別枠で公開しています。
- **CLI ダウンロード**: リリース `{{CLI_VERSION}}`（`{{CLI_EXE_URL}}`, SHA-256 `{{CLI_SHA256}}`）。

## セクション接続

導入ブロックの下に、現行 `site/ja/index.html`（`f0cd3e6f4999`）の検証済み `## 非収録`（29件）本文をそのまま維持してください。
