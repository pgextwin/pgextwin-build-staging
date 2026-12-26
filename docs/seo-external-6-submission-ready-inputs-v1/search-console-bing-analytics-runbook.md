# Search Console / Bing Webmaster / Analytics 導入・検証手順書

本書は `pgextwin/catalog` の実サイト構造に整合させた、**正式公開直後にそのまま実行できる** 3 施策（Google Search Console / Bing Webmaster Tools / Analytics）の設定入力・配置手順・客観的完了条件です。

> **重要**: 本書は準備済み入力であり、オーナー承認と正式公開完了前のアカウント操作・タグ埋め込み・サイトマップ送信は行いません。トークン／ID は一切捏造せず、取得後の確定値を `<...>` に差し込んで適用します。

## 0. 実測確認済みの `pgextwin/catalog` サイト構造

- **公開ベース URL (`site/inputs.json` `siteBaseUrl`)**: `https://pgextwin.github.io/catalog/`
- **ページ生成器**: `scripts/build_pages.py`（`render_sitemap_xml` により `sitemap.xml` を生成）
- **生成ページ構成**: `en/`, `ja/`, `en/cli.html`, `ja/cli.html`, `en/guide.html`, `ja/guide.html`, `en/extensions/<name>/`, `en/packages/<name>/`, `sitemap.xml`
- **HTML テンプレート (`site/templates/` 全 7 ファイル)**:
  - コンテンツ系 6 ファイル: `home.html`, `cli.html`, `extension.html`, `guide.html`, `hub.html`, `package.html`（いずれも `<head>` に `<link rel="canonical">`, `hreflang` (`en`/`ja`/`x-default`), Open Graph タグを持つ）
  - リダイレクト系 1 ファイル: `redirect.html`
- **静的アセットディレクトリ**: `site/assets/`

---

## 1. Google Search Console (`SEARCH_CONSOLE`)

### 1.1 プロパティ種別と対象 URL
- **プロパティ種別**: **URL プレフィックス**（GitHub Pages プロジェクトサイト `pgextwin.github.io/catalog/` は `github.io` 側の DNS TXT 編集ができないため、ドメインプロパティではなく URL プレフィックスを使用）
- **登録 URL**: `https://pgextwin.github.io/catalog/`

### 1.2 所有権確認の配置方法（2 案、A 推奨）

- **方式 A（推奨・HTML 確認ファイル）**:
  1. Search Console から発行された確認ファイル（例: `<GOOGLE_VERIFICATION_FILENAME>` = `googleXXXXXXXXXXXXXXXX.html`）を取得する。
  2. `pgextwin/catalog` のビルド出力ルート（公開時に `https://pgextwin.github.io/catalog/<GOOGLE_VERIFICATION_FILENAME>` で HTTP 200 を返す位置）に配置されるよう、`site/assets/` または `scripts/build_pages.py` のルートコピー対象に追加する。
  3. 公開デプロイ後、以下で配置を確認する:
     ```bash
     curl -fsSI "https://pgextwin.github.io/catalog/<GOOGLE_VERIFICATION_FILENAME>"
     ```
- **方式 B（代替・HTML メタタグ）**:
  - `site/templates/redirect.html` および `site/templates/home.html` の `<head>` 内に以下を追加する:
    ```html
    <meta name="google-site-verification" content="<GOOGLE_VERIFICATION_TOKEN>" />
    ```

### 1.3 サイトマップ送信と事前チェック
1. 送信前に `sitemap.xml` の実応答と整合性を確認する:
   ```bash
   curl -fsSL "https://pgextwin.github.io/catalog/sitemap.xml" | head -n 40
   ```
   - HTTP 200 であること
   - `<loc>` がすべて `https://pgextwin.github.io/catalog/...` で始まり、各ページの `<link rel="canonical">` と一致すること
   - `robots.txt` を配置している場合、`Sitemap: https://pgextwin.github.io/catalog/sitemap.xml` を含み `/en/`・`/ja/` をブロックしていないこと
2. Search Console の「サイトマップ」画面で `sitemap.xml`（フル URL: `https://pgextwin.github.io/catalog/sitemap.xml`）を送信する。

### 1.4 客観的完了条件（Search Console）
- [ ] `https://pgextwin.github.io/catalog/` の所有権ステータスが **確認済み（Verified）** であること
- [ ] 送信済みサイトマップ `https://pgextwin.github.io/catalog/sitemap.xml` のステータスが **成功（Success）** かつ検出 URL 数が `> 0` であること
- [ ] URL 検査の「公開 URL をテスト」で `/en/`、`/ja/`、`/en/cli.html` が HTTP 200 かつインデックス登録可能と判定されること

---

## 2. Bing Webmaster Tools (`BING_WEBMASTER`)

### 2.1 プロパティ登録と所有権確認
- **登録 URL**: `https://pgextwin.github.io/catalog/`
- **確認方式（2 案、プロジェクトサブパス制約に注意）**:
  - **注意**: `BingSiteAuth.xml` はドメインルート（`https://pgextwin.github.io/BingSiteAuth.xml`）への配置を要求するため、`/catalog/` リポジトリ単体では配置できない。
  - **方式 A（推奨・HTML メタタグ）**: Bing Webmaster Tools で発行されたトークンを `site/templates/redirect.html` および `site/templates/home.html` の `<head>` 内に追加する:
    ```html
    <meta name="msvalidate.01" content="<BING_VERIFICATION_TOKEN>" />
    ```
  - **方式 B（代替・Google Search Console インポート）**: 1.4 完了後に Bing Webmaster Tools の「Google Search Console からインポート」を使用して `https://pgextwin.github.io/catalog/` を取り込む。

### 2.2 サイトマップ送信
- Bing Webmaster Tools の「サイトマップ」から `https://pgextwin.github.io/catalog/sitemap.xml` を送信する。

### 2.3 客観的完了条件（Bing Webmaster）
- [ ] `https://pgextwin.github.io/catalog/` の所有権が **確認済み（Verified）** であること
- [ ] `https://pgextwin.github.io/catalog/sitemap.xml` がエラー 0 件で受理されること
- [ ] URL 検査のライブチェックで `https://pgextwin.github.io/catalog/en/` が HTTP 200 で取得可能であること

---

## 3. Analytics (`ANALYTICS`)

### 3.1 計測方針とプロバイダ選定（オーナー決定事項）
- 静的ドキュメント／カタログサイトに適した軽量・低侵害な構成を基本とし、オーナーが以下から選定した `<ANALYTICS_PROVIDER>` と `<ANALYTICS_SITE_ID_OR_MEASUREMENT_ID>` を入力する:
  - 候補 1: **Cloudflare Web Analytics**（Cookie レス、beacon スクリプト 1 行）
  - 候補 2: **Plausible / GoatCounter**（Cookie レス、軽量 JS 1 行）
  - 候補 3: **Google Analytics 4 (GA4)**（`G-XXXXXXXXXX`。採用する場合は Cookie 利用に関する案内をサイト内に明記）

### 3.2 `pgextwin/catalog` への配置設計
- **設定入力 (`site/inputs.json`)**: 本番ビルド時のみ有効化する明示設定を追加する（未設定・空文字・ローカル／staging ビルド時は一切出力しない）:
  ```json
  "analytics": {
    "enabled": false,
    "provider": "<ANALYTICS_PROVIDER>",
    "measurementId": "<ANALYTICS_SITE_ID_OR_MEASUREMENT_ID>",
    "productionSiteBaseUrl": "https://pgextwin.github.io/catalog/"
  }
  ```
- **埋め込み対象テンプレート（6 ファイルのみ）**:
  - 対象: `home.html`, `cli.html`, `extension.html`, `guide.html`, `hub.html`, `package.html` の `<head>` 末尾（`scripts/build_pages.py` から単一変数 `{{ analytics_head_html }}` を差し込む）
  - **除外**: `redirect.html`（リダイレクト時の二重計測と遷移遅延を防止）
- **実装ガードレール**:
  - スクリプトは必ず `defer` または `async` を付与し、描画ブロックを避ける
  - PII（個人識別情報・クエリ文字列の機微パラメータ）を送信しない
  - `siteBaseUrl` が `https://pgextwin.github.io/catalog/` と一致しない環境（ローカル確認・staging）では `{{ analytics_head_html }}` を空文字列にする

### 3.3 客観的完了条件（Analytics）
- [ ] 本番生成 HTML（`/en/`, `/ja/`, `/en/cli.html`, `/en/guide.html`）の `<head>` に計測スニペットが **ちょうど 1 回** 出力され、`redirect.html` には出力されないこと
- [ ] ローカル／staging ビルド HTML に計測スニペットが **0 件** であること
- [ ] 本番ページ読み込み時に計測スクリプトが HTTP 200 で取得でき、ブラウザ Console / CSP エラーが 0 件であること
- [ ] 管理画面のリアルタイム計測で `/en/` と `/ja/` のページビューが記録されること
