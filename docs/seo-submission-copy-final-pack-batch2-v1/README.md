# SEO 提出文面 最終版パック（第2弾：Google Search Console・Bing Webmaster Tools・Google Analytics GA4 3/6件）

**ステータス: SEO 提出文面 最終版パック第2弾作成のみ（SEO 提出文面 ready `3/6 → 6/6`・実 SEO 外部施策 `0/6`・実 G1 `0/1`・実 Phase B `0/2` 維持）**
※第1弾（`#1663`：`SEO-4` winget・`SEO-5` Scoop・`SEO-6` awesome-postgres 3/6件）に続き、残り3件（`SEO-1` Google Search Console・`SEO-2` Bing Webmaster Tools・`SEO-3` Google Analytics GA4）の最終提出・登録入力文面（英語提出文＋日本語確認ガイド）を整備しました。外部サイトへの実提出・実登録、正式収録・公開・実署名・マージ・リポ操作・上流送信・課金は一切行っていません。

## 1. 既存PR・既存文書との重複確認と最終化差分

| 既存PR | 既存内容 | 本パックでの扱い（非重複・最終化差分） |
|---|---|---|
| `#1663`（batch 1） | `SEO-4` winget・`SEO-5` Scoop・`SEO-6` awesome-postgres の最終提出文面（`0/6 → 3/6`） | 完了済み3件として重複作成せず、本パックで残り3件（`SEO-1`〜`SEO-3`）を補完して `3/6 → 6/6` へ到達 |
| `#1627` / `#1645` | SEO外部施策6件のオーナー承認提示パック＆前提7工程鎖整合 | 承認順序（`SEO-1` → `SEO-2` → `SEO-3` → `SEO-4` → `SEO-5` → `SEO-6`）と前提鎖を正本参照 |
| `#1419` | SEO外部施策6件の実行ランブック（公式手順・ロールバック） | 手順本体は再作成せず、管理画面へそのまま入力・配置できる最終文面（検証ファイル・metaタグ・`BingSiteAuth.xml`・GA4プロパティ設定値・`gtag.js`・プライバシー開示文・反映PR文面）を新規整備 |
| `#1307` / `#1614` | 旧カタログ `0d3ccb8b` 向けサイト適用ドラフト／残8文書Wave B直接入力（GA4 ID差し替え接続） | `#1614` の Wave B 直接入力（66/68→68/68文書・82/84→84/84配置）と接続する前提で、`{{GA_MEASUREMENT_ID}}` 等の真正値プレースホルダを統一保持 |

## 2. 収録ファイル一覧（対象3件／累計 6/6件）

1. **`SEO-1-GOOGLE-SEARCH-CONSOLE-SUBMISSION-FINAL.md`**：URL プレフィックス登録値・HTML検証ファイル／`<meta>` タグ・サイトマップ送信値・検証ファイル追加PR文面（英語）＋日本語確認ガイド
2. **`SEO-2-BING-WEBMASTER-TOOLS-SUBMISSION-FINAL.md`**：GSC インポート（主経路）入力確認・`BingSiteAuth.xml`／`<meta>`（代替経路）・サイトマップ送信値・代替ファイル追加PR文面（英語）＋日本語確認ガイド
3. **`SEO-3-GOOGLE-ANALYTICS-GA4-SUBMISSION-FINAL.md`**：GA4 プロパティ＆Webデータストリーム登録入力値・`gtag.js` スニペット・EN/JA プライバシー/計測開示文面・GA4反映PR文面（英語）＋日本語確認ガイド
4. **`seo-submission-copy-final-batch2-manifest.json`**：batch 1（`#1663`）＋ batch 2 の累計 `6/6` メタデータ・プレースホルダ一覧・分子記録
5. **`test_seo_submission_copy_final_pack_batch2.py`**：XML/HTML/プレースホルダ非捏造・非重複・分子整合を検証する unittest

## 3. 実登録・配置前に差し替える真正値プレースホルダ（捏造禁止）

- `{{SITE_BASE_URL}}`: Phase B 切替後の正式公開サイト URL（末尾 `/` あり、匿名 HTTP 200 確認済み）
- `{{SITEMAP_URL}}`: 正式公開サイトマップ URL（`{{SITE_BASE_URL}}sitemap.xml`）
- `{{CUTOVER_DATE_UTC}}` / `{{CUTOVER_DATE_JST}}`: Phase B 正式切替完了日時
- `{{GSC_VERIFY_TOKEN}}`: オーナー Google アカウントの Search Console で発行された所有権確認トークン
- `{{BING_VERIFY_TOKEN}}`: 代替経路使用時に Bing Webmaster Tools で発行された確認トークン
- `{{GA_MEASUREMENT_ID}}`: オーナー Google アカウントの GA4 Web データストリームで発行された測定 ID（`G-XXXXXXXXXX` 形式）
- `{{PRIVACY_POLICY_URL}}`: 正式公開サイト上のプライバシー／解析開示ページ URL
