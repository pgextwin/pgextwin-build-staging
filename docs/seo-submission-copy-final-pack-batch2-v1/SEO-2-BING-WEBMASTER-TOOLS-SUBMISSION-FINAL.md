# SEO-2: Bing Webmaster Tools Final Submission & Verification Pack

- **Execution Order**: `2 / 6` (execute immediately after `SEO-1` Google Search Console ownership is Verified)
- **Owner Account**: Owner Microsoft Account (with Google Search Console read-only import authorization for Primary Path)
- **Execution Gate**: Submit ONLY after `SEO-1` is Verified for `{{SITE_BASE_URL}}` and `{{SITEMAP_URL}}` returns anonymous HTTP 200 (`#1627` / `#1645` / `#1419`).

---

## 1. Bing Webmaster Tools Registration & Import Inputs (English)

| Console Field | Final Input Value (Substitute Verified Post-Cutover Values) |
|---|---|
| Primary Path | `Import your sites from GSC` (recommended shortest official path) |
| Selected Property During GSC Import | Select **ONLY** `{{SITE_BASE_URL}}` (do not import unrelated properties) |
| Fallback Path (If GSC Import Unavailable) | Manual add `{{SITE_BASE_URL}}` -> `BingSiteAuth.xml` or `<meta name="msvalidate.01">` (never DNS CNAME on `github.io`) |
| Sitemaps -> Submit sitemap | `{{SITEMAP_URL}}` (auto-imported via GSC or submitted manually) |
| URL Inspection Target | `{{SITE_BASE_URL}}` |

---

## 2. Fallback Verification Snippets (Use ONLY If GSC Import Is Unavailable, English)

### 2.1 `BingSiteAuth.xml` (Site Root)

```xml
<?xml version="1.0"?>
<users>
	<user>{{BING_VERIFY_TOKEN}}</user>
</users>
```

### 2.2 `<head>` Meta Verification Tag

```html
<meta name="msvalidate.01" content="{{BING_VERIFY_TOKEN}}" />
```

---

## 3. Repository PR Copy for Fallback Verification Deployment (English)

### PR Title

```text
chore(seo): add Bing Webmaster Tools ownership verification for {{SITE_BASE_URL}}
```

### PR Body

```markdown
## Summary
- Adds the owner-issued Bing Webmaster Tools fallback verification file/tag for `{{SITE_BASE_URL}}` (used only if Google Search Console import is unavailable; cutover date `{{CUTOVER_DATE_UTC}}`).
- Enables `{{SITEMAP_URL}}` ingestion and URL Inspection on Bing Webmaster Tools.

## Pre-Merge Verification Checklist
- [ ] Confirmed `SEO-1` (Google Search Console) completed first; fallback used only if GSC import could not be completed.
- [ ] Confirmed `{{SITE_BASE_URL}}` and `{{SITEMAP_URL}}` return anonymous HTTP 200.
- [ ] Rollback plan confirmed: delete site in Bing Webmaster Tools and remove `BingSiteAuth.xml` / `<meta name="msvalidate.01">` (`#1419`).
```

---

## 4. 日本語オーナー確認ガイド（提出・登録前チェック）

1. **`SEO-1`（Google Search Console）の所有権確認完了直後**に Bing Webmaster Tools へサインインし、主経路の **「Google Search Console からインポート」** を選択するのが最短かつファイル追加不要です。
2. インポート対象選択画面では、**`{{SITE_BASE_URL}}` のみ** を選択してください（無関係なサイトを取り込まないこと）。
3. GSC インポートが利用できない場合のみ、代替経路として発行された `{{BING_VERIFY_TOKEN}}` を `BingSiteAuth.xml` または `<meta name="msvalidate.01">` に差し込んで配置し、`{{SITEMAP_URL}}` の受理を確認してください。
