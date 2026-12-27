# Privacy Policy — pgextwin Catalog Website & CLI

> Bilingual pair: [日本語 (`site/ja/docs/privacy.md`)](../../ja/docs/privacy.md) | Docs Hub: `docs-hub-en.md` (`https://pgextwin.github.io/catalog`) | Effective Date: `{{EFFECTIVE_DATE}}` (unified with official Phase B cutover date)

## 1. Static Website & Minimal Data Collection

The pgextwin Catalog Website is designed as a static documentation and catalog site hosted on GitHub Pages. It does not offer user accounts, sign-in sessions, or interactive comment forms, and it does not request or store personal profile data.

## 2. Hosting Provider Access Logs

Because the static website is served through GitHub Pages, standard web server access logs (such as IP address, browser user agent, referrer, and requested path) are processed by GitHub under GitHub's own Privacy Statement. pgextwin maintainers do not operate a separate application server or store raw visitor IP logs.

## 3. Optional Web Analytics

pgextwin enables aggregate Google Analytics 4 (GA4) web analytics (`{{GA_ID}}`, issued and injected during the post-cutover SEO stage) solely to understand aggregate `page_view` documentation usage. pgextwin static pages do not intentionally transmit personally identifiable information.

## 4. `pgextwin` CLI Privacy & Non-Invasive Scope

Under the verified CLI 1.0 contract (`pgextwin.catalog.feed/v1`), the `pgextwin` CLI supports only `pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, and `pgextwin COMMAND --help`:

- **No telemetry**: The CLI does not send usage telemetry, crash reports, host inventories, or PostgreSQL database contents.
- **Public HTTPS retrieval only**: `list` and `download` retrieve public catalog feed metadata (`pgextwin.catalog.feed/v1`) and extension archives over HTTPS, and `verify` checks SHA-256 digests and signatures locally against the downloaded staging directory.
- **No local system mutation**: The CLI does not modify PostgreSQL server installations, database catalogs, Windows Registry entries, or external configuration files, and defines no custom `PGEXTWIN_*` environment variables.

## 5. External Links & Third-Party Policies

Links from the catalog or documentation to upstream extension repositories, third-party download mirrors, or external project sites are governed by each third party's own privacy policy. pgextwin does not control external websites or their data collection practices.

## 6. Privacy Inquiries & Related Documents

The project does not publish a personal email address. For general privacy inquiries, use GitHub Discussions. Do not submit security vulnerabilities or sensitive personal data in public issues or discussions; use GitHub Private Vulnerability Reporting per `SECURITY.md` (7-day best-effort initial response).

- **Companion policy documents**: [terms.md](terms.md) | [accessibility.md](accessibility.md)
- **Related documentation**: [faq.md](faq.md) | `docs-hub-en.md` | `README.md` | `website-copy-en.md` | `SECURITY.md` | `SUPPORT.md` | `CODE_OF_CONDUCT.md`
