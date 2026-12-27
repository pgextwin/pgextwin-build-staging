# ロードマップ（Roadmap）

`pgextwin`（`{{CLI_RELEASE_VERSION}}`）の今後の方向性です。具体的なリリース日やマイルストーン日程は検証完了後にのみ公表します（次回マイルストーン時期: `{{ROADMAP_NEXT_MILESTONE_DATE}}`）。

## 1. 確立済みの基盤

- **対応 PostgreSQL メジャーバージョン**: PostgreSQL メジャー `15`〜`19`（`x64` / `x86`）向けの Windows パッケージ提供。
- **非侵襲 CLI 1.0**: `pgextwin list`・`pgextwin download`・`pgextwin verify DIR`・`pgextwin COMMAND --help`・`pgextwin --version`（および `--json` 出力）による、PostgreSQL 本体・データベースを変更しない取得・検証コマンド体系。
- **署名付きフィード・受領記録の整合性**: 全対象の取得成功時にのみ `--output DIR` へ保存される受領記録（receipt）と署名付きフィード証明、および `pgextwin verify DIR` によるオフライン検証。

## 2. 継続的な重点領域

- **PostgreSQL メジャーリリース追従**: 対応する PostgreSQL メジャー系統とアーキテクチャごとのクリーンな Windows ビルド維持。
- **カタログ拡充**: `central` / `external` / `standalone` の各配布元および `extensions` / `spatial` / `tools` / `drivers` カテゴリの検証済みパッケージ拡充。
- **日英ドキュメントの 1:1 維持**: Website ガイドおよびリポジトリ文書の英語・日本語同時整備。

完了済みの変更や版管理ルールは、Changelog（`{{CHANGELOG_URL}}`）、Release Notes（`{{RELEASE_NOTES_URL}}`）、および Versioning & Deprecation Policy（`{{VERSIONING_POLICY_URL}}`）を参照してください。
