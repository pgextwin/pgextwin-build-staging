# 公開プロセスガイド（Publishing）

`pgextwin` が 2 リポジトリ構成のもとでビルド、カタログ更新、および署名付きフィード公開を連携させる手順の概要です（`{{CLI_RELEASE_VERSION}}`）。

## 1. 2 リポジトリ間の公開フロー

1. **ビルドリポジトリ（`{{BUILD_REPO_URL}}`）**: 対応する PostgreSQL メジャーバージョン（`15`〜`19`）およびアーキテクチャ（`x64`/`x86`）ごとに Windows バイナリを生成・検証します。
2. **カタログ・Website リポジトリ（`{{CATALOG_REPO_URL}}` / `{{WEBSITE_BASE_URL}}`）**: 更新済みカタログメタデータ、署名付きフィード証明、および日英同期ドキュメントを公開します。

## 2. 版管理と非侵襲な配布原則

- 公開されるすべての更新は Versioning & Deprecation Policy（`{{VERSIONING_POLICY_URL}}`）に従います。
- 新しいカタログ項目や CLI を公開しても、利用者サーバーへ自動インストールや自動アップグレードが配信されることはありません。管理者が明示的に `pgextwin download` と `pgextwin verify DIR` を実行してから手動配置します。

## 3. 公開後の確認

公開直後にメンテナが公開済み署名付きフィードに対して `pgextwin list`・`pgextwin download`・`pgextwin verify DIR --json` の一連動作を確認します。関連: 配布チャネルガイド（`{{WEBSITE_DISTRIBUTION_CHANNELS_JA_URL}}`）。
