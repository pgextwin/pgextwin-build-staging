# セキュリティポリシー — pgextwin build

> 対訳: [English (`SECURITY.md`)](SECURITY.md) | ドキュメントハブ: `docs-hub-ja.md`（公開スラッグ未確定: `{{SITE_BASE_URL}}`）  
> PR `#1317` を出典とする `pgextwin/build-clean-candidate` 向け適用前整備ドラフトです（Phase B `0/2` 維持）。

## 1. 脆弱性の報告方法（非公開経路のみ）

**セキュリティ脆弱性を公開 GitHub Issue やプルリクエストで報告しないでください。**

脆弱性を発見した場合は、正式公開後に案内される以下の非公開経路からご連絡ください（Phase B 切替まで未確定）:

- **GitHub Private Vulnerability Reporting**: `{{SECURITY_ADVISORY_URL}}`
- **非公開セキュリティ連絡先**: `{{SECURITY_CONTACT_EMAIL}}`

報告時は、対象の拡張機能またはワークフローファイル、PostgreSQL メジャーバージョン（`15`–`19`）、再現手順、関連する SHA-256 チェックサム、`pgextwin --version`、`pgextwin verify DIR --json` の検証結果を添えてください。

## 2. 対象範囲

- **`pgextwin/build` の対象**: Windows `x64` 向けビルドスクリプト、GitHub Actions ワークフロー、パッケージ化処理、Windows 互換パッチ、チェックサムおよび来歴生成処理。
- **カタログ・CLI の問題**: `pgextwin.exe`、署名済み `pgextwin.catalog.feed/v1` フィード、Web サイト資産に関する問題は `pgextwin/catalog` へご報告ください。
- **上流拡張機能本体の脆弱性**: 上流プロジェクト本体に起因する脆弱性は、各上流プロジェクトのメンテナーへも直接ご報告ください。

## 3. 対応方針

メンテナーは `{{SECURITY_RESPONSE_SLA}}`（公開確定まで未確定）を目安に受領確認を行い、修正と公開調整を進めます。

## 4. 関連ドキュメント

- **サポート案内**: [SUPPORT_ja.md](SUPPORT_ja.md)
- **Web サイト紹介コピー**: `website-copy-ja.md`
- **リポジトリ README・貢献ガイド**: `README_ja.md`、`CONTRIBUTING_ja.md`（`#1375`）
- **ドキュメントハブ**: `docs-hub-ja.md`（`#1374`、公開スラッグ未確定: `{{SITE_BASE_URL}}`）
