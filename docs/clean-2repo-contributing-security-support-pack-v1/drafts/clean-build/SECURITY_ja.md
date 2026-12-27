# セキュリティポリシー — pgextwin build

[English](SECURITY.md)

## 脆弱性の報告方法（非公開経路のみ）

**セキュリティ脆弱性を公開 GitHub Issue やプルリクエストで報告しないでください。**

脆弱性を発見した場合は、公開後に案内される以下の非公開経路からご連絡ください：

- **GitHub Private Vulnerability Reporting**: `{{SECURITY_ADVISORY_URL}}`
- **非公開セキュリティ連絡先**: `{{SECURITY_CONTACT_EMAIL}}`

報告時は、対象の拡張機能またはワークフローファイル、PostgreSQL メジャーバージョン（15〜19）、再現手順、関連する SHA-256 チェックサムや来歴情報をお知らせください。

## 対象範囲

- **`pgextwin/build` の対象**: Windows x64 向けビルドスクリプト、GitHub Actions ワークフロー、パッケージ化処理、Windows 互換パッチ、チェックサム／来歴生成処理。
- **カタログ・CLI の問題**: `pgextwin.exe`、署名付きカタログフィード、Web サイト資産に関する問題は `pgextwin/catalog` へご報告ください。
- **上流拡張機能本体の脆弱性**: 上流プロジェクト本体に起因する脆弱性は、各上流プロジェクトのメンテナーへも直接ご報告ください。

## 対応方針

メンテナーは `{{SECURITY_RESPONSE_SLA}}` を目安に受領確認を行い、修正と公開調整を進めます。
