# Privacy Policy — pgextwin Catalog Website & CLI

> Bilingual pair: [日本語 (`site/ja/docs/privacy.md`)](../../ja/docs/privacy.md) | Docs Hub: [Documentation Hub](index.md) (`https://pgextwin.github.io/catalog`) | Effective Date: `{{EFFECTIVE_DATE}}`

## 1. Static Website & Minimal Data Collection

The pgextwin Catalog Website (`https://pgextwin.github.io/catalog`) is a static documentation and catalog site hosted on GitHub Pages. It does not offer user accounts, sign-in sessions, or interactive comment forms, and it does not request or store personal profile data.

## 2. Hosting Provider Access Logs

Because the static website is served through GitHub Pages, standard web server access logs (such as IP address, browser user agent, referrer, and requested path) are processed by GitHub under GitHub's own Privacy Statement. pgextwin maintainers do not operate a separate application server or store raw visitor IP logs.

## 3. Website Analytics (Google Analytics 4)

The Catalog Website uses **Google Analytics 4 (GA4)** (Measurement ID: `{{GA_ID}}`) solely to collect aggregate usage metrics (such as `page_view` counts) to understand documentation usage and improve site navigation.

- pgextwin static pages do not intentionally transmit personally identifiable information (PII).
- Visitors can restrict or disable analytics tracking through browser privacy controls, content blockers, or the Google Analytics Opt-out Browser Add-on.

## 4. `pgextwin` CLI Privacy & Non-Invasive Scope

Under the verified CLI 1.0 contract (`pgextwin.catalog.feed/v1`), the `pgextwin` CLI supports only `pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, and `pgextwin COMMAND --help`:

- **No telemetry**: The CLI does not send usage telemetry, crash reports, host inventories, or PostgreSQL database contents.
- **Public HTTPS retrieval only**: `list` and `download` retrieve public catalog feed metadata (`pgextwin.catalog.feed/v1`) and extension archives over HTTPS, and `verify` checks SHA-256 digests and signatures locally against the user-specified staging directory (`--output DIR`).
- **No local system mutation**: The CLI does not modify PostgreSQL installations, Windows services, or the Windows Registry, and does not rely on external configuration files or custom `PGEXTWIN_*` environment variables.

## 5. External Links & Third-Party Policies

Links from the catalog or documentation to upstream extension repositories, third-party download mirrors, or external project sites are governed by each third party's own privacy policy. pgextwin does not control external websites or their data collection practices.

## 6. Contact Channels & Related Documents

No personal email address is published. For general or privacy-related questions, please use **GitHub Discussions** (`pgextwin/catalog` or `pgextwin/build`). Do not submit security vulnerabilities or sensitive personal data in public issues or discussions; report security issues via **GitHub Private Vulnerability Reporting** as documented in `SECURITY.md` in `pgextwin/build` (initial response within 7 days, best-effort).

- **Companion policy documents**: [Terms of Use](terms.md) | [Accessibility Statement](accessibility.md) | [Deprecation Policy](../../../docs/DEPRECATION.md) | [Code of Conduct](../../../CODE_OF_CONDUCT.md)
- **Related documentation**: [Documentation Hub](index.md) | [FAQ](faq.md) | [Install Guide](install.md) | [Versioning Policy](../../../docs/VERSIONING.md)
