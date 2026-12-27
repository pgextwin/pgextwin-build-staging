# セキュリティポリシー — pgextwin カタログ

[English](SECURITY.md)

## 脆弱性の報告方法（非公開経路のみ）

**セキュリティ脆弱性を公開 GitHub Issue やプルリクエストで報告しないでください。**

脆弱性を発見した場合は、公開後に案内される以下の非公開経路からご連絡ください：

- **GitHub Private Vulnerability Reporting**: `{{SECURITY_ADVISORY_URL}}`
- **非公開セキュリティ連絡先**: `{{SECURITY_CONTACT_EMAIL}}`

報告時は、`pgextwin` CLI のバージョン（`{{CLI_VERSION}}`）、実行コマンド、再現手順、影響を受けるカタログメタデータや署名・チェックサム検証の詳細をお知らせください。

## 対象範囲

- **`pgextwin/catalog` の対象**: `pgextwin.exe` CLI（`list` / `download` / `verify` / `install`）、署名・SHA-256 検証処理、カタログフィードメタデータ、およびカタログ Web サイト資産。
- **ビルド・パッケージ化の問題**: Windows x64 拡張機能のビルドワークフローやパッチに関する問題は `pgextwin/build` へご報告ください。
- **上流拡張機能本体の脆弱性**: 上流プロジェクト本体に起因する脆弱性は、各上流プロジェクトのメンテナーへも直接ご報告ください。

## 対応方針

メンテナーは `{{SECURITY_RESPONSE_SLA}}` を目安に受領確認を行い、修正と公開調整を進めます。
