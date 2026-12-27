# Privacy Policy — pgextwin Catalog Website

[日本語](privacy-ja.md)

> Draft for Phase B public cutover (`{{SITE}}en/privacy/`). Effective Date: `{{EFFECTIVE_DATE}}`.

## 1. Static Site & Minimal Data Collection
The pgextwin Catalog Website is a static documentation and catalog site hosted on GitHub Pages. It does not offer user accounts, logins, or comment forms, and does not request or store personal profile information.

## 2. Hosting Logs
Because the site is served via GitHub Pages, standard server access logs (such as IP address, browser user agent, and requested URL) are handled by GitHub under the GitHub Privacy Statement.

## 3. Web Analytics (Optional / Post-Phase B Approval)
If production analytics (`{{GA_ID}}`, configured per `#1307`) is enabled after Phase B publication, aggregate `page_view` metrics may be collected solely to understand documentation usage. No personally identifiable information is intentionally sent by pgextwin scripts.

## 4. CLI Privacy
The `pgextwin` CLI (`list`, `download`, `verify`) retrieves public catalog metadata and extension archives from configured HTTPS endpoints and performs local SHA-256 and signature verification. It does not transmit telemetry or database contents.

## 5. External Links & Contact
Links to upstream extension repositories and external download providers are governed by those third parties' privacy policies. For privacy inquiries, contact `{{PRIVACY_CONTACT_EMAIL}}`.
