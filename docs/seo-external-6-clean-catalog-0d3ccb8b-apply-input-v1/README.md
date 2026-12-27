# SEO外部施策6件 直接入力パック（clean catalog `0d3ccb8b` 束縛）

- **対象リポジトリ**: `pgextwin/catalog-clean-candidate`（ID `1512723737`, private, `main` HEAD `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`）
- **現状の分子**: **SEO外部施策 0/6 維持**（本ドラフトPRは入力パック準備のみであり、外部提出・公開・clean適用は実施していません）
- **適用・Phase B公開・外部実行後の見込み**: Museが `site-apply/` を clean catalog へ適用し、Phase B公開切替・未確定ID（所有権確認トークン / 計測ID / CLI 1.0 SHA-256等）を差し込んで外部提出を実行した時点で **SEO外部施策 0/6 → 6/6** に到達する構成です。

## 既存PRとの重複回避（参照関係）

- **#1093**（`muse/seo6-cutover`, HEAD `f01e0a9bb603aee3a433fff3849df1dbf6087558`）: 6経路の10変数プレースホルダ定義（`docs/seo6-cutover/inputs.json`）を正本として参照し、再作成しません。
- **#1292**（`rehearsal/seo-external-6-live-preflight-readiness-v1`, HEAD `6f44459edcc1a0474254fa57486c5130f4a91944`）: 旧公開 `pgextwin/catalog`（`69cebbe3`）に対するライブ事前点検結果を参照し、再実施しません。
- **本PRの差分**: `catalog-clean-candidate@0d3ccb8b` の `site/` 実測（現状5ファイルのみ、`robots.txt` / `sitemap.xml` / canonical・OGP・JSON-LD 未配置）に対し、Museがそのまま適用できるサイト側ファイル群と、#1093整合の外部提出用ドラフトファイル群、および未確定IDを捏造しない差し込み箇所を実体化したパックです。

## 6経路の準備状態

| # | チャネル | 準備状態 | 未確定項目（捏造禁止・`null`） | 主な同梱ファイル |
|---|---|---|---|---|
| 1 | Google Search Console | サイト側入力準備済み（確認トークン・Phase B待ち） | `GOOGLE_SITE_VERIFICATION`, `GOOGLE_VERIFICATION_HTML_FILE`, `SITE` | `site-apply/robots.txt`, `site-apply/sitemap.xml`, `site-apply/head-seo-snippet-{en,ja}.html` |
| 2 | Bing Webmaster Tools | サイト側入力準備済み（GSCインポートまたはトークン・Phase B待ち） | `BING_MSVALIDATE_01`, `SITE` | `site-apply/head-seo-snippet-{en,ja}.html` |
| 3 | winget (`microsoft/winget-pkgs`) | 提出ドラフト3ファイル準備済み（CLI 1.0公開メタデータ待ち） | `VERSION`, `EXE`, `SHA256`, `CATALOG_URL`, `SITE`, `LICENSE` | `external-drafts/winget/pgextwin.pgextwin*.yaml` |
| 4 | Scoop (`ScoopInstaller/Main`) | 提出ドラフトJSON準備済み（CLI 1.0公開メタデータ待ち） | `VERSION`, `EXE`, `SHA256`, `CATALOG_URL`, `SITE`, `LICENSE` | `external-drafts/scoop/pgextwin.json` |
| 5 | awesome-postgres (`dhamaniasad/awesome-postgres`) | PR文案準備済み（Phase B公開URL待ち） | `CATALOG_URL` | `external-drafts/awesome-postgres/pr-draft.md` |
| 6 | Analytics (GA4) | 差し込みスロット準備済み（計測ID・Phase B待ち） | `GA_ID`, `SITE` | `site-apply/head-seo-snippet-{en,ja}.html` |

## 非公開プレビュー保護と非捏造ルール

- `site-apply/head-seo-snippet-{en,ja}.html` は非公開プレビュー期間中の誤インデックスを防ぐため `<meta name="robots" content="noindex">` を維持しています。Phase B公開切替時に `index,follow` へ切り替えてください。
- Search Console所有権確認トークン、Bing `msvalidate.01`、GA4計測ID（`G-...`）、CLI 1.0の `VERSION` / `EXE` / `SHA256` / `LICENSE` はすべて未確定のため一切捏造せず、プレースホルダと `null` 定義のままとしています。
- 新規ゲート・新分母の追加、正式収録・公開・署名・マージ・dispatch・外部提出・上流実送信は一切行いません。
