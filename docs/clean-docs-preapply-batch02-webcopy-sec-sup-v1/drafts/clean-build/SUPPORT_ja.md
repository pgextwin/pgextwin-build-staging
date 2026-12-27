# サポート案内 — pgextwin build

> 対訳: [English (`SUPPORT.md`)](SUPPORT.md) | ドキュメントハブ: `docs-hub-ja.md`（公開スラッグ未確定: `{{SITE_BASE_URL}}`）  
> PR `#1317` を出典とする `pgextwin/build-clean-candidate` 向け適用前整備ドラフトです（Phase B `0/2` 維持）。

## 1. 問い合わせ先

- **ドキュメントハブ・FAQ・トラブルシューティング**: `docs-hub-ja.md`（`#1374`）、`faq-ja.md`、`troubleshooting-ja.md`（`#1319`、公開 URL 未確定: `{{SITE_BASE_URL}}`）
- **ビルド・Windows x64 パッケージ不具合**: `{{BUILD_ISSUES_URL}}`（Phase B 切替まで未確定）
- **質問・コミュニティディスカッション**: `{{DISCUSSIONS_URL}}`（Phase B 切替まで未確定）
- **CLI・署名済みカタログフィード（`pgextwin.catalog.feed/v1`）の問題**: `{{CATALOG_ISSUES_URL}}`（Phase B 切替まで未確定）

## 2. 問い合わせ時に添えていただきたい情報

Windows 向けパッケージや読み込みエラーの調査を円滑に進めるため、以下をご記載ください:

1. Windows のバージョンおよびアーキテクチャ（`x64` / `x86`）
2. PostgreSQL のメジャー・マイナーバージョン（`15`–`19`）
3. 拡張機能名・パッケージバージョン・パッケージの SHA-256
4. CLI 経由でステージングした場合: `pgextwin --version`（`{{CLI_RELEASE_TAG}}`）および `pgextwin verify DIR --json` の出力（オプション確認は `pgextwin COMMAND --help`）
5. 発生したエラーメッセージまたは `CREATE EXTENSION` の出力全文

## 3. 対応範囲の境界

- **上流拡張機能本体の仕様・不具合**: SQL 機能に関する質問や上流コード固有の不具合は、各上流プロジェクトのリポジトリへお問い合わせください。
- **セキュリティ脆弱性**: 公開 Issue には投稿せず、[SECURITY_ja.md](SECURITY_ja.md) に従ってください。

## 4. 関連ドキュメント

- **セキュリティポリシー**: [SECURITY_ja.md](SECURITY_ja.md)
- **Web サイト紹介コピー**: `website-copy-ja.md`
- **リポジトリ README・貢献ガイド**: `README_ja.md`、`CONTRIBUTING_ja.md`（`#1375`）
- **ドキュメントハブ**: `docs-hub-ja.md`（`#1374`）
