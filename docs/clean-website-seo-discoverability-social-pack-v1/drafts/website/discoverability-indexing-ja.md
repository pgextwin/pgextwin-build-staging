# 検索発見性・インデックス管理ガイド（Discoverability and Indexing Guide）

このガイドでは、検索エンジンが検証済みの公開ドキュメントとカタログページのみを正確にインデックスできるよう、**pgextwin** における `robots.txt`、`sitemap.xml`、および日英 URL の発見性管理方針を説明します。

## `robots.txt` の運用方針

公式サイトの公開ドメインが確定した後に、最小限かつ明示的な `robots.txt` を配置します。

```text
User-agent: *
Allow: /
Sitemap: {{SITEMAP_XML_URL}}
```

- `robots.txt` は正式公開後にのみ `{{WEBSITE_BASE_URL}}` のルートへ配置します。
- ステージング環境や非公開リポジトリの URL は一切記載しません。

## `sitemap.xml` の掲載範囲と保守

`sitemap.xml` には安定した公開 canonical URL のみを掲載します。

- 日英トップページ（`{{WEBSITE_EN_BASE_URL}}`、`{{WEBSITE_JA_BASE_URL}}`）
- 公開済み EN / JA ドキュメントディレクトリ配下の各ガイド（`{{WEBSITE_EN_DOCS_DIR}}`、`{{WEBSITE_JA_DOCS_DIR}}`）
- 公開リリースノート、変更履歴、ライセンス・第三者通知、カタログ概要ページ
- 一時プレビュー、未適用ドラフトパック、内部検証用ファイルは掲載対象外とします。
- `<lastmod>` は公開時の確定ビルドまたはコミット日時のみを記載し、架空の日付や未来日付は設定しません。

## 日英ナビゲーションと内部リンク設計

- 言語切替 UI と `hreflang` の対称性を保つため、英語版と日本語版のドキュメントツリーで 1:1 のスラッグ構成を維持します。
- 関連性の高いガイド（Download/Verify、CLI Reference、Licensing、Operations Runbook など）を、内容が明確に伝わるアンカーテキストで相互リンクします。

## 外部チャネル登録施策との分離

サイト内の `robots.txt`・`sitemap.xml`・HTML メタデータは自然検索インデックス向けの基盤整備です。検索コンソール登録や外部パッケージマネージャ掲載などの外部施策は公開後の別工程として管理され、本ドキュメントパックからは実行しません。

## 関連ガイド

- メタデータ文言と JSON-LD 方針: `{{SEO_METADATA_GUIDE_URL}}`
- SNS シェアと OGP カード設計: `{{SOCIAL_SHARING_GUIDE_URL}}`
- 国際化・日英対称性の運用ルール: `{{I18N_GUIDE_URL}}`
