# SEO 外部施策 6チャネル 公開面実測チェックリスト（2026-12-27）

| # | チャネル | 実測状態 | 実測根拠 | 外部提出 | 残オーナーゲート |
|---|---|---|---|---|---|
| 1 | Google Search Console | Verified | `robots.txt` (200) -> `sitemap.xml` (200, 158 URL, EN 79 / JA 79, hreflang欠落 0) | 0 | HTML確認ファイル設置・sitemap提出 |
| 2 | Bing Webmaster Tools | Verified | `pgextwin.github.io/` と `website/` が `noindex,follow` + `canonical -> /catalog/` | 0 | GSCインポート実行 |
| 3 | WinGet (`microsoft/winget-pkgs`) | Verified (版数確認待ち) | `cli-v0.8.2` (`releaseId=488710635`, `snapshotSha256=a8997829...`) 実測確認 | 0 | `v0.8.2` / `1.0` 提出版確定・外部PR |
| 4 | Scoop (`ScoopInstaller/Main`) | Verified (基準確認待ち) | `cli-v0.8.2` ピン・ハッシュ実測確認 | 0 | 普及基準確認・外部PR |
| 5 | `awesome-postgres` | Verified | `/catalog/en/`・`/catalog/en/cli.html` HTTP 200・canonical正常 | 0 | 掲載基準確認・外部PR |
| 6 | Analytics (GA4 同意ゲート) | Verified (同意前通信ゼロ) | 公開4ページで `gtag`/`googletagmanager` 読込 0 件 | 0 | 本番 `G-...` 発行・同意ゲート導入 |
