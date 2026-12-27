# 変更履歴（Changelog）— pgextwin

> 対訳: [English (`CHANGELOG.md`)](CHANGELOG.md) | ドキュメントハブ: `docs-hub-ja.md`（公開 URL 未確定: `{{SITE_BASE_URL}}`）

## 1. 記載形式および対象範囲

`pgextwin` リポジトリ（`pgextwin/build` および `pgextwin/catalog`）における主な変更を本変更履歴に記録します。記載形式は Keep a Changelog 1.1.0 規約および [バージョニング方針](docs/VERSIONING_ja.md) に準拠し、非推奨化告知は [非推奨・サポート終了方針](docs/DEPRECATION_ja.md) に従います。

## 2. [Unreleased]

### Added
- `pgextwin/build`（Windows 向け PostgreSQL 15〜19 拡張レシピ・アダプタ・スモークテスト・上流ライセンスおよび第三者通知）および `pgextwin/catalog`（`pgextwin.catalog.feed/v1` 向け署名付きカタログツール・検証済み CLI 1.0 契約・日英ドキュメント）の 2 リポジトリ構成。
- 審査済み非収録 29 件の確認状況と公式参照先の別掲ドキュメント（詳細は `website-copy-ja.md` を参照）。

## 3. [`{{RELEASE_TAG}}`] — `{{RELEASE_DATE}}`

### Added
- `pgextwin/build` および `pgextwin/catalog` リポジトリの初回公開リリース。
- 検証済み CLI 1.0 契約（`pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin --version`、`pgextwin COMMAND --help`）と署名付き `pgextwin.catalog.feed/v1` 証明・ローカル SHA-256 検証を備えた単体 Windows CLI `{{CLI_VERSION}}`。
- 日英バイリンガルカタログ Web サイト（`{{SITE_BASE_URL}}`、最終 URL および言語別スラッグは正式公開まで未確定）。

## 4. 関連文書

- **関連ライフサイクル文書**: [docs/VERSIONING_ja.md](docs/VERSIONING_ja.md) | [docs/DEPRECATION_ja.md](docs/DEPRECATION_ja.md)
- **リポジトリ・ポリシー文書**: [README_ja.md](README_ja.md) | [docs/releases/release-notes-ja.md](docs/releases/release-notes-ja.md) | [CONTRIBUTING_ja.md](CONTRIBUTING_ja.md) | [SECURITY_ja.md](SECURITY_ja.md) | [SUPPORT_ja.md](SUPPORT_ja.md) | `docs-hub-ja.md` | `website-copy-ja.md` | `terms.md`
