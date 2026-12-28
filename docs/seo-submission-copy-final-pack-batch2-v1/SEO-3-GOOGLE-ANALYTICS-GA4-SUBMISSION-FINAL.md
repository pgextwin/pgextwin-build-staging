# SEO-3: Google Analytics (GA4) Final Setup, Tag & Disclosure Pack

- **Execution Order**: `3 / 6` (after `SEO-1` & `SEO-2`; unlocks Wave B remaining 2 docs / 2 placements `66/68 -> 68/68` via `#1614`)
- **Owner Account**: Owner Google Account (`https://analytics.google.com`)
- **Execution Gate**: Submit/deploy ONLY after explicit owner approval to enable GA4, live publication at `{{SITE_BASE_URL}}` (`{{CUTOVER_DATE_UTC}}` / `{{CUTOVER_DATE_JST}}`), and privacy/analytics disclosure published at `{{PRIVACY_POLICY_URL}}` (`#1414` / `#1416` / `#1614` / `#1419`).

---

## 1. GA4 Account, Property & Web Data Stream Setup Inputs (English)

| GA4 Console Field | Final Input Value (Substitute Verified Owner Values) |
|---|---|
| Account / Property Name | `pgextwin Catalog` |
| Reporting Time Zone / Currency | Owner-selected operational timezone & currency |
| Data Stream Platform | `Web` |
| Website URL | `{{SITE_BASE_URL}}` |
| Stream Name | `pgextwin Catalog Public Site` |
| Generated Measurement ID | `{{GA_MEASUREMENT_ID}}` (format `G-XXXXXXXXXX`, issued by GA4 console; never fabricate) |

---

## 2. Final Google Tag (`gtag.js`) `<head>` Snippet (English)

```html
<!-- Google tag (gtag.js) - deploy ONLY after owner GA4 approval & live {{GA_MEASUREMENT_ID}} issuance -->
<script async src="https://www.googletagmanager.com/gtag/js?id={{GA_MEASUREMENT_ID}}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', '{{GA_MEASUREMENT_ID}}');
</script>
```

---

## 3. Privacy & Analytics Disclosure Copy (EN / JA, Aligned with `#1414` / `#1416`)

### English Disclosure Notice (for `{{PRIVACY_POLICY_URL}}`)

```markdown
### Website Analytics

This public catalog site (`{{SITE_BASE_URL}}`) uses Google Analytics 4 (Measurement ID: `{{GA_MEASUREMENT_ID}}`) to understand aggregate documentation usage and improve extension coverage. Analytics collection applies only to the public web catalog and does not collect CLI execution telemetry or local PostgreSQL environment details. You can opt out using standard browser privacy controls or the Google Analytics Opt-out Browser Add-on.
```

### 日本語開示文面（`{{PRIVACY_POLICY_URL}}` 日本語版向け）

```markdown
### アクセス解析について

本公開カタログサイト（`{{SITE_BASE_URL}}`）では、ドキュメントの利用傾向を把握し拡張機能の案内を改善する目的で Google Analytics 4（測定ID: `{{GA_MEASUREMENT_ID}}`）を使用しています。計測対象は公開Webカタログの閲覧状況のみであり、CLI の実行テレメトリや利用者のローカル PostgreSQL 環境情報は収集しません。計測を望まない場合は、ブラウザのプライバシー設定または Google アナリティクス オプトアウト アドオンで無効化できます。
```

---

## 4. Repository PR Copy for GA4 Tag & Wave B Docs Deployment (English)

### PR Title

```text
chore(analytics): enable GA4 measurement {{GA_MEASUREMENT_ID}} on {{SITE_BASE_URL}}
```

### PR Body

```markdown
## Summary
- Applies the owner-issued GA4 Measurement ID `{{GA_MEASUREMENT_ID}}` to the approved EN/JA `<head>` Google tag snippet and Wave B disclosure documents (`#1614`, completing `66/68 -> 68/68` documents / `82/84 -> 84/84` placements).
- Cutover reference: `{{CUTOVER_DATE_UTC}}` (`{{SITE_BASE_URL}}`).

## Verification & Rollback Checklist
- [ ] Zero residual `{{GA_MEASUREMENT_ID}}` placeholder strings remain in live EN/JA pages.
- [ ] Clean browser session (no ad-blocker) shows successful GA4 collect requests and Realtime `page_view` activity.
- [ ] Rollback plan confirmed: revert this commit to stop all client requests to `googletagmanager.com` / `google-analytics.com` and delete the GA4 stream if decommissioning (`#1419`).
```

---

## 5. 日本語オーナー確認ガイド（提出・登録前チェック）

1. GA4 の有効化は任意かつプライバシー開示を伴うため、オーナー承認と `{{PRIVACY_POLICY_URL}}` の開示文面確認を先に完了してください。
2. `https://analytics.google.com` で Web データストリームを作成して発行された `{{GA_MEASUREMENT_ID}}`（`G-XXXXXXXXXX`）のみを差し込み、`#1614`（Wave B 残2文書・2配置）と併せて適用してください。
3. 反映後は広告ブロッカー無効のブラウザで `{{SITE_BASE_URL}}` を開き、DevTools ネットワークタブと GA4 リアルタイムレポートで `page_view` 計測とコンソールエラー 0 件を確認してください。
