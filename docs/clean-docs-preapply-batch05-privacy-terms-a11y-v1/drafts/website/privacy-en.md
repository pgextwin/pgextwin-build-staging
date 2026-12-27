# Privacy Policy — pgextwin Catalog Website & CLI

- Language: English | [日本語](privacy-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; final website URL and slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Effective Date: `{{EFFECTIVE_DATE}}` (undetermined prior to Phase B cutover)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1322` (`docs/clean-website-privacy-terms-accessibility-pack-v1/drafts/website/privacy-en.md`)

## 1. Static Website & Minimal Data Collection

The pgextwin Catalog Website is designed as a static documentation and catalog site hosted on GitHub Pages. It does not offer user accounts, sign-in sessions, or interactive comment forms, and it does not request or store personal profile data.

## 2. Hosting Provider Access Logs

Because the static website is served through GitHub Pages, standard web server access logs (such as IP address, browser user agent, referrer, and requested path) are processed by GitHub under GitHub's own Privacy Statement. pgextwin maintainers do not operate a separate application server or store raw visitor IP logs.

## 3. Optional Web Analytics (Post-Phase B Approval Only)

If aggregate web analytics (`{{GA_ID}}`, referenced in staging rehearsal `#1307`) is explicitly approved and enabled at or after Phase B publication, only aggregate `page_view` metrics may be collected to understand documentation usage. pgextwin static pages do not intentionally transmit personally identifiable information. Until Phase B cutover is approved, analytics remains disabled and `{{GA_ID}}` is undetermined.

## 4. `pgextwin` CLI Privacy & Non-Invasive Scope

Under the verified CLI 1.0 contract (`pgextwin.catalog.feed/v1`), the `pgextwin` CLI supports only `pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, and `pgextwin COMMAND --help`:

- **No telemetry**: The CLI does not send usage telemetry, crash reports, host inventories, or PostgreSQL database contents.
- **Public HTTPS retrieval only**: `list` and `download` retrieve public catalog feed metadata (`pgextwin.catalog.feed/v1`) and extension archives over HTTPS, and `verify` checks SHA-256 digests and signatures locally against the downloaded staging directory.
- **No local system mutation**: The CLI does not modify PostgreSQL server installations, database catalogs, Windows Registry entries, or external configuration files, and defines no custom `PGEXTWIN_*` environment variables.

## 5. External Links & Third-Party Policies

Links from the catalog or documentation to upstream extension repositories, third-party download mirrors, or external project sites are governed by each third party's own privacy policy. pgextwin does not control external websites or their data collection practices.

## 6. Privacy Inquiries & Related Documents

For privacy inquiries after public cutover, contact `{{PRIVACY_CONTACT_EMAIL}}` (undetermined prior to Phase B). Do not submit security vulnerabilities or sensitive personal data in public issues; follow the private reporting guidance in `SECURITY.md`.

- Bilingual pair: [プライバシーポリシー (JA)](privacy-ja.md)
- Companion policy documents: [Terms of Use](terms-en.md) | [Accessibility Statement](accessibility-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `README.md` | `website-copy-en.md` | `SECURITY.md` | `SUPPORT.md` | `faq-en.md` | `CODE_OF_CONDUCT.md`
