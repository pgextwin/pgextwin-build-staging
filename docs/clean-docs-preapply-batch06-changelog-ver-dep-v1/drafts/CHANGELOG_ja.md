# 変更履歴（Changelog）— pgextwin

- 言語: [English](CHANGELOG_en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。リリースタグ・リリース日・CLI 版数・公開 URL は未確定）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1324`（`docs/clean-2repo-changelog-versioning-deprecation-pack-v1/drafts/CHANGELOG_ja.md`）

## 1. 記載形式および対象範囲

pgextwin リポジトリ（Phase B 公開切替前はクリーン候補リポジトリ `pgextwin/build-clean-candidate` および `pgextwin/catalog-clean-candidate` で整備中）における主な変更を本変更履歴に記録します。記載形式は Keep a Changelog 1.1.0 規約および [バージョニング方針](VERSIONING_ja.md) に準拠し、非推奨化告知は [非推奨・サポート終了方針](DEPRECATION_ja.md) に従います。

## 2. [Unreleased]

### Added
- `pgextwin/build-clean-candidate`（Windows 向け PostgreSQL 15〜19 拡張レシピ・アダプタ・スモークテスト・上流ライセンスおよび第三者通知）および `pgextwin/catalog-clean-candidate`（`pgextwin.catalog.feed/v1` 向け署名付きカタログツール・検証済み CLI 1.0 契約・日英ドキュメント）のクリーン 2 リポジトリ構成。
- 審査済み非収録 29 件の確認状況と公式参照先の別掲ドキュメント（詳細は `website-copy-ja.md` を参照）。

## 3. [`{{RELEASE_TAG}}`] — `{{RELEASE_DATE}}`

### Added
- クリーン構成のビルドおよびカタログリポジトリの Phase B 初回公開リリース（Phase B 公開切替承認待ち）。
- 検証済み CLI 1.0 契約（`pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin --version`、`pgextwin COMMAND --help`）と署名付き `pgextwin.catalog.feed/v1` 証明・ローカル SHA-256 検証を備えた単体 Windows CLI `{{CLI_VERSION}}`。
- 日英バイリンガルカタログ Web サイト（`{{SITE_BASE_URL}}`、最終 URL および言語別スラッグは Phase B 前に未確定）。

## 4. 関連文書

- 対訳: [Changelog (EN)](CHANGELOG_en.md)
- 関連ライフサイクル文書: [バージョニング方針](VERSIONING_ja.md) | [非推奨・サポート終了方針](DEPRECATION_ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `README_ja.md` | `RELEASE_NOTES_ja.md` | `CONTRIBUTING_ja.md` | `website-copy-ja.md` | `SECURITY_ja.md` | `SUPPORT_ja.md` | `terms-ja.md`
