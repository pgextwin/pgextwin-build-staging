# 利用規約（Terms of Use）— pgextwin

- 言語: [English](terms-en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。最終公開 URL およびスラッグは未確定、仮表記 `{{SITE_BASE_URL}}`）
- 発効日: `{{EFFECTIVE_DATE}}`（Phase B 公開切替前は未確定）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1322`（`docs/clean-website-privacy-terms-accessibility-pack-v1/drafts/website/terms-ja.md`）

## 1. 非公式コミュニティプロジェクトおよび対象範囲

pgextwin（Phase B 公開切替前はクリーン候補リポジトリ `pgextwin/build-clean-candidate` および `pgextwin/catalog-clean-candidate` で整備中）は、PostgreSQL 15〜19 拡張機能向けの Windows ビルド、署名付きカタログフィード（`pgextwin.catalog.feed/v1`）、および検証 CLI を提供する非公式オープンソースプロジェクトです（対象 origin: `central` / `external` / `standalone`、対象 category: `extensions` / `spatial` / `tools` / `drivers`）。PostgreSQL Global Development Group や各上流拡張開発元による公式提供・支援・推奨ではありません。

## 2. ライセンスおよび第三者の権利

- pgextwin 独自のツール、ビルド定義、およびドキュメントには **PostgreSQL License** を適用します。
- 各拡張機能、同梱ライブラリ、上流由来パッチには、各パッケージに同梱された上流ライセンスおよび第三者通知の条件がそのまま適用されます。
- 利用者は導入前に、該当するすべての第三者ライセンスおよび帰属表示要件を確認・遵守する責任を負います。

## 3. 検証責任・非侵襲 CLI および無保証

すべてのアーカイブ、スクリプト、CLI バイナリ、およびカタログ情報は明示・黙示を問わずいかなる保証もなく**現状有姿（AS IS）**で提供されます。

- 検証済み CLI 1.0 契約（`pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin --version`、`pgextwin COMMAND --help`）はステージングディレクトリへの取得と検証のみを行い、PostgreSQL 本体やデータベースを自動改変しません。
- 検証済みファイルを PostgreSQL サーバーへ配置する前に、利用者は `pgextwin verify DIR`（必要に応じて `--json`）を実行し、非本番環境で互換性とライセンスを確認してください。

## 4. 非収録項目と外部リンク

カタログ内の「非収録」一覧（審査済み 29 件）は情報提供を目的として確認状況と公式参照先を掲載するものです（詳細は `website-copy-ja.md` を参照）。pgextwin は外部サイトや第三者バイナリの可用性、安全性、正確性を管理・保証しません。

## 5. 本規約の変更および関連文書

本利用規約は Phase B 公開切替の前後で改定されることがあります。発効日（`{{EFFECTIVE_DATE}}`）は公開時に確定します。

- 対訳: [Terms of Use (EN)](terms-en.md)
- 関連ポリシー文書: [プライバシーポリシー](privacy-ja.md) | [アクセシビリティ声明](accessibility-ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `README_ja.md` | `CONTRIBUTING_ja.md` | `website-copy-ja.md` | `SECURITY_ja.md` | `SUPPORT_ja.md` | `install-ja.md` | `CODE_OF_CONDUCT_ja.md`
