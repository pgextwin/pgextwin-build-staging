# SEO メタデータ・構造化データガイド（SEO Metadata and Structured Data Guide）

このガイドでは、**pgextwin** 公式サイトの英語版（`en`）・日本語版（`ja`）各ページにおける公開面メタ文言、canonical ルール、および構造化データ（JSON-LD）の標準方針を定めます。

## 公開ページタイトルおよびメタディスクリプション

ページタイトルとメタディスクリプションは事実に即して簡潔に記述し、非侵襲な CLI 1.0 契約に反する表現（自動インストールやデータベース変更を行うかのような記載）を避けてください。

- **トップページタイトル（`ja`）**: `pgextwin — Windows 向け署名付き PostgreSQL 拡張バイナリ配布`
- **トップページ メタディスクリプション（`ja`）**: `PostgreSQL 15〜19 向けの署名付き Windows 拡張バイナリおよびスタンドアロンツールを、非侵襲 CLI（list / download / verify）で検索・取得・検証できます。`
- **ドキュメントページ タイトル規則（`ja`）**: `<ページタイトル> | pgextwin ドキュメント`
- **カタログ・リファレンス説明規則（`ja`）**: 対象ページの正確な範囲（`list`・`download`・`verify`、origin 区分 `central` / `external` / `standalone`、対象 PostgreSQL メジャー `15`〜`19` など）を明記します。

## Canonical および日英 `hreflang` ルール

- すべての公開 HTML ページに、正式公開後に確定した自己参照 `<link rel="canonical" href="{{CANONICAL_PAGE_URL}}" />` を出力します。
- 英語ページと日本語ページを相互に `hreflang="en"`・`hreflang="ja"` で紐づけ、`hreflang="x-default"` は `{{WEBSITE_EN_BASE_URL}}` を指すようにします。
- ステージングやドラフト用ホスト名はインデックス対象にせず、canonical は確定済みの公開ベース URL（`{{WEBSITE_BASE_URL}}`）のみを参照します。

## 構造化データ（JSON-LD）の記載方針

正式公開後に確定したリリースメタデータのみを用いて、標準的な `SoftwareApplication` / `WebSite` の JSON-LD を構成します。

- **`name`**: `pgextwin`
- **`operatingSystem`**: `Windows`
- **`applicationCategory`**: `DeveloperApplication`
- **`url`**: `{{WEBSITE_BASE_URL}}`
- **`softwareVersion`**: `{{CLI_RELEASE_VERSION}}`（公開後に確定値を設定、未確定時は捏造しない）
- **`license`**: `{{LICENSE_PAGE_URL}}`
- **`description`**: `PostgreSQL 15〜19 向けの署名付き Windows 拡張バイナリおよびスタンドアロンツールを検索・ダウンロード・検証する非侵襲 CLI と署名付きカタログ。`

## 公開前検証チェックリスト

- レンダリング済み HTML の `<head>` 内および JSON-LD ブロックに未置換の `{{...}}` が残っていないことを確認します。
- JSON-LD 構文を検証し、記載された機能が CLI 1.0 契約（`list`、`download`、`verify`、`COMMAND --help`、`--version`）と完全に一致していることを確認します。
- 共通 `<head>` スニペットの適用方針は `{{DISCOVERABILITY_INDEXING_GUIDE_URL}}` および `{{SOCIAL_SHARING_GUIDE_URL}}` と整合させてください。
