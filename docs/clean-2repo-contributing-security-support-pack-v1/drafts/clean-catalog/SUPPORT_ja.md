# サポート案内 — pgextwin カタログ

[English](SUPPORT.md)

## 問い合わせ先

- **カタログ Web サイト・導入ガイド**: `{{SITE}}ja/`
- **CLI・カタログ不具合の報告**: `{{CATALOG_ISSUES_URL}}`
- **質問・ディスカッション**: `{{DISCUSSIONS_URL}}`
- **拡張ビルド・パッケージ不具合**: `pgextwin/build`（`{{BUILD_ISSUES_URL}}`）をご利用ください。

## 問い合わせ時に添えていただきたい情報

CLI やカタログに関する問題の調査を円滑に進めるため、以下をご記載ください：

1. Windows のバージョンおよびアーキテクチャ（Windows x64）
2. PostgreSQL のメジャー・マイナーバージョン（15〜19）
3. `pgextwin` CLI バージョン（`{{CLI_VERSION}}`）と実行コマンド（`list` / `download` / `verify` / `install`）
4. 終了コードおよび標準出力・標準エラー出力の全文（仕様は `tools/registry-v1/README.md` を参照）
5. 対象の拡張機能名および SHA-256・署名検証の結果

## 対応範囲の境界

- **非収録の拡張機能**: 収録要望を起票する前に、カタログ内の「非収録」一覧（審査済み29件）をご確認ください。
- **上流拡張機能本体の仕様・不具合**: SQL の挙動や上流コード固有の不具合は、各上流プロジェクトのリポジトリへお問い合わせください。
- **セキュリティ脆弱性**: 公開 Issue には投稿せず、[SECURITY_ja.md](SECURITY_ja.md) に従ってください。
