# SNS シェア・OGP ガイド（Social Sharing and Open Graph Guide）

このガイドでは、チャットツール、Issue トラッカー、SNS へ **pgextwin** の URL を共有した際に、英語・日本語の双方で正確なプレビューが表示されるよう Open Graph（`og:*`）およびソーシャルカードの標準文言を定めます。

## Open Graph（`og:*`）基本タグ

公開ページの `<head>` には、正式公開後に確定した値を設定します。

- **`og:type`**: トップページは `website`、各ドキュメントガイドは `article`
- **`og:site_name`**: `pgextwin`
- **`og:locale`**: 日本語ページでは `ja_JP`（`og:locale:alternate` = `en_US`）
- **`og:title`**: ページ `<title>` と整合した簡潔なタイトル（過度なキーワード羅列は避ける）
- **`og:description`**: `PostgreSQL 15〜19 向けの署名付き Windows 拡張バイナリおよびスタンドアロンツールを検索・取得・検証できる非侵襲 CLI「pgextwin」。`
- **`og:url`**: `{{CANONICAL_PAGE_URL}}`
- **`og:image`**: `{{OG_IMAGE_URL}}`（正式公開後に確定する絶対 HTTPS URL）
- **`og:image:alt`**: `pgextwin — Windows 向け署名付き PostgreSQL 拡張バイナリ配布と検証 CLI`

## ソーシャルカードタグの規則

- **`twitter:card`**: `{{OG_IMAGE_URL}}` を公開している場合は `summary_large_image`、画像未設定の場合は `summary` を指定します。
- **`twitter:title`** および **`twitter:description`**: プラットフォーム間で表示文言がぶれないよう、`og:title`・`og:description` と同一文言を使用します。
- 公式アカウントが確定・公開されていない限り、未確認のハンドル（`twitter:site` / `twitter:creator`）は記載しません。

## シェア文言の記述境界

- 検証済みの機能のみを記載します（`pgextwin list`、`pgextwin download`、`pgextwin verify`、署名付きカタログフィード検証、Windows 向け PostgreSQL `15`〜`19` バイナリ配布）。
- 根拠のない最上級表現、未確定の収録件数、自動インストールを行うかのような誇張表現は記載しません。

## 関連ガイド

- タイトル・メタディスクリプション・JSON-LD 方針: `{{SEO_METADATA_GUIDE_URL}}`
- `robots.txt` と `sitemap.xml` の運用: `{{DISCOVERABILITY_INDEXING_GUIDE_URL}}`
- アクセシビリティと代替テキスト基準: `{{ACCESSIBILITY_GUIDE_URL}}`
