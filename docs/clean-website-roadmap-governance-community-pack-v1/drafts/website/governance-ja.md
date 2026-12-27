# ガバナンス（Governance）

`pgextwin` の公開ビルド（`{{BUILD_REPO_URL}}`）およびカタログ（`{{CATALOG_REPO_URL}}`）の両リポジトリにおける意思決定、保守体制、および設計原則の管理方針です。

## 1. 保守体制と意思決定プロセス

- **メンテナ体制**: プロジェクトの方向性、リリース検証、およびカタログ整合性はメンテナが監督します（メンテナ一覧: `{{GOVERNANCE_MAINTAINER_LIST_URL}}`）。
- **透明なレビュー**: 機能提案・不具合報告・ドキュメント改善は公開 Pull Request および Issue を通じて議論・レビューされます（コントリビューションガイド: `{{CONTRIBUTING_URL}}`）。

## 2. 保護される設計原則

`pgextwin` に対する変更提案は、以下の基本原則に照らして審査されます。
1. **非侵襲なクライアント境界**: `pgextwin` CLI（`list`・`download`・`verify`）はインストール・アップグレード・アンインストールを行わず、PostgreSQL サーバーやデータベースを変更しないこと。
2. **検証可能な配布**: ダウンロード時に元バイト列を再検証し、全対象の成功時にのみ受領記録と署名付きフィード証明を出力すること。
3. **明確なライフサイクル方針**: 破壊的変更および非推奨化は公開済みの Versioning & Deprecation Policy（`{{VERSIONING_POLICY_URL}}`）に従うこと。

## 3. セキュリティ・行動規範の運用

- 脆弱性報告は Security Policy（`{{SECURITY_URL}}`）に従い非公開窓口で対応します。
- コミュニティ上の行動基準は Code of Conduct（`{{CODE_OF_CONDUCT_URL}}`）に従います。
- ガバナンスに関する問い合わせ先: `{{GOVERNANCE_CONTACT_URL}}`。
