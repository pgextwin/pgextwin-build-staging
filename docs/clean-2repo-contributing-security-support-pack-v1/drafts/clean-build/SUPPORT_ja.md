# サポート案内 — pgextwin build

[English](SUPPORT.md)

## 問い合わせ先

- **カタログ・導入ドキュメント**: `{{SITE}}ja/`
- **ビルド・Windows x64 パッケージ不具合**: `{{BUILD_ISSUES_URL}}`
- **質問・ディスカッション**: `{{DISCUSSIONS_URL}}`
- **CLI・カタログフィードの問題**: `pgextwin/catalog`（`{{CATALOG_ISSUES_URL}}`）をご利用ください。

## 問い合わせ時に添えていただきたい情報

Windows x64 向けパッケージや読み込みエラーの調査を円滑に進めるため、以下をご記載ください：

1. Windows のバージョンおよびアーキテクチャ（Windows x64）
2. PostgreSQL のメジャー・マイナーバージョン（15〜19）
3. 拡張機能名・バージョン・パッケージの SHA-256
4. CLI 経由で導入した場合は `pgextwin` CLI バージョン（`{{CLI_VERSION}}`）
5. 発生したエラーメッセージまたは `CREATE EXTENSION` の出力全文

## 対応範囲の境界

- **上流拡張機能本体の仕様・不具合**: SQL 機能に関する質問や上流コード固有の不具合は、各上流プロジェクトのリポジトリへお問い合わせください。
- **セキュリティ脆弱性**: 公開 Issue には投稿せず、[SECURITY_ja.md](SECURITY_ja.md) に従ってください。
