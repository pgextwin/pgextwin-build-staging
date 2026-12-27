# 非推奨・サポート終了方針（Deprecation Policy）— pgextwin

- 言語: [English](DEPRECATION_en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。事前告知期間 `{{DEPRECATION_NOTICE_WINDOW}}` は未確定）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1324`（`docs/clean-2repo-changelog-versioning-deprecation-pack-v1/drafts/DEPRECATION_ja.md`）

## 1. PostgreSQL メジャーバージョンのライフサイクル

- pgextwin は `pgextwin.catalog.feed/v1` 契約のもと、対応中の PostgreSQL メジャーバージョン（`15` / `16` / `17` / `18` / `19`）向けに Windows 拡張パッケージをビルド・検証します。
- 上流 PostgreSQL Global Development Group のサポート終了（EOL）を迎えたメジャーバージョンについては、事前告知期間（`{{DEPRECATION_NOTICE_WINDOW}}`、Phase B 前は未確定）を経て新規ビルドの提供を終了します。

## 2. 上流拡張機能の廃止・ライセンス変更時の扱い

- 上流プロジェクトが廃止・アーカイブされた場合や、ライセンス／再配布条件の変更によりクリーンな Windows バイナリ配布の根拠を維持できなくなった場合は、収録対象から外し、事実に基づく理由と公式参照先をカタログ内の「非収録」一覧（`website-copy-ja.md` 参照）へ明記します。

## 3. CLI オプション・フィード形式の非推奨化

- 非推奨となる CLI オプション（検証済みコマンド面 `pgextwin list` / `pgextwin download` / `pgextwin verify` / `pgextwin --version` / `pgextwin COMMAND --help` の範囲）やカタログフィードスキーマ版（`pgextwin.catalog.feed/v1`）は、[バージョニング方針](VERSIONING_ja.md) に従い次期メジャー版で削除する前に少なくとも `{{DEPRECATION_NOTICE_WINDOW}}` 前に [変更履歴](CHANGELOG_ja.md) および `RELEASE_NOTES_ja.md` で告知します。

## 4. 公開済みアーカイブの保全と緊急取り下げ

- 公開済みの SHA-256 ダイジェストやリリース記録を無断で書き換えることはしません。
- 確認済みのセキュリティ脆弱性（`SECURITY_ja.md` に基づく対応）またはライセンス上の不備により緊急取り下げが必要な場合は、取り下げの事実と根拠を [変更履歴](CHANGELOG_ja.md) およびカタログメタデータに明示的に記録します。

## 5. 関連文書

- 対訳: [Deprecation & End-of-Life Policy (EN)](DEPRECATION_en.md)
- 関連ライフサイクル文書: [変更履歴](CHANGELOG_ja.md) | [バージョニング方針](VERSIONING_ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `README_ja.md` | `RELEASE_NOTES_ja.md` | `website-copy-ja.md` | `SECURITY_ja.md` | `SUPPORT_ja.md` | `terms-ja.md`
