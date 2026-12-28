# SEO-1: Google Search Console Final Submission & Verification Pack

- **Execution Order**: `1 / 6` (prerequisite for `SEO-2` Bing Webmaster Tools GSC import)
- **Owner Account**: Owner Google Account
- **Execution Gate**: Submit ONLY after Phase B clean cutover (`{{CUTOVER_DATE_UTC}}` / `{{CUTOVER_DATE_JST}}`), anonymous HTTP 200 confirmed for `{{SITE_BASE_URL}}`, `{{SITE_BASE_URL}}robots.txt`, and `{{SITEMAP_URL}}`, and `noindex` removed (`#1627` / `#1645` / `#1419`).

---

## 1. Search Console Property & Sitemap Submission Inputs (English)

| Console Field | Final Input Value (Substitute Verified Post-Cutover Values) |
|---|---|
| Property Type | `URL prefix` |
| Property URL | `{{SITE_BASE_URL}}` |
| Verification Method (Primary) | `HTML file` (`google{{GSC_VERIFY_TOKEN}}.html` at site root; no cross-domain redirect) |
| Verification Method (Alternative) | `HTML tag` (`<meta name="google-site-verification" ...>` in homepage `<head>`) |
| Sitemaps -> Add a new sitemap | `{{SITEMAP_URL}}` |
| URL Inspection -> Live Test Targets | `{{SITE_BASE_URL}}en/` and `{{SITE_BASE_URL}}ja/` |

---

## 2. Verification File / Tag Snippets (English)

### 2.1 Primary: HTML Verification File (`google{{GSC_VERIFY_TOKEN}}.html`)

```text
google-site-verification: google{{GSC_VERIFY_TOKEN}}.html
```

### 2.2 Alternative: `<head>` Meta Verification Tag

```html
<meta name="google-site-verification" content="{{GSC_VERIFY_TOKEN}}" />
```

---

## 3. Repository PR Copy for Verification File Deployment (English)

### PR Title

```text
chore(seo): add Google Search Console ownership verification for {{SITE_BASE_URL}}
```

### PR Body

```markdown
## Summary
- Adds the owner-issued Google Search Console ownership verification artifact for `{{SITE_BASE_URL}}` following the Phase B public cutover (`{{CUTOVER_DATE_UTC}}`).
- Enables `{{SITEMAP_URL}}` submission and live URL inspection for the EN/JA catalog pages.

## Pre-Merge Verification Checklist
- [ ] `{{SITE_BASE_URL}}`, `{{SITE_BASE_URL}}robots.txt`, and `{{SITEMAP_URL}}` return anonymous HTTP 200 without `noindex`.
- [ ] Verification path has no cross-domain redirect.
- [ ] Rollback plan confirmed: removing the verification file/tag and property revokes verification cleanly (`#1419`).
```

---

## 4. 日本語オーナー確認ガイド（提出・登録前チェック）

1. Phase B 切替後に `{{SITE_BASE_URL}}`・`robots.txt`・`sitemap.xml` が未ログイン HTTP 200 かつ `noindex` 除去済みであることを確認したうえで、オーナーの Google アカウントから Search Console で **URL プレフィックス**（`{{SITE_BASE_URL}}`）を追加してください。
2. 発行された `{{GSC_VERIFY_TOKEN}}` をそのまま検証ファイル（または `<meta>` タグ）へ差し込んでデプロイし、匿名 HTTP 200 を確認してから「確認（Verify）」を押下してください。
3. 所有権確認が「確認済み（Verified）」になったら `Sitemaps` から `{{SITEMAP_URL}}` を送信し、そのまま次工程 **`SEO-2`（Bing Webmaster Tools の GSC インポート）** へ進んでください。
