# Terms of Use — pgextwin

- Language: English | [日本語](terms-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; final website URL and slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Effective Date: `{{EFFECTIVE_DATE}}` (undetermined prior to Phase B cutover)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1322` (`docs/clean-website-privacy-terms-accessibility-pack-v1/drafts/website/terms-en.md`)

## 1. Unofficial Community Project & Scope

pgextwin (currently staged in clean candidate repositories `pgextwin/build-clean-candidate` and `pgextwin/catalog-clean-candidate` prior to Phase B public cutover) is an unofficial open-source project providing Windows builds, a signed catalog feed (`pgextwin.catalog.feed/v1`), and a verification CLI for PostgreSQL 15–19 extensions across origins (`central`, `external`, `standalone`) and categories (`extensions`, `spatial`, `tools`, `drivers`). It is not affiliated with, sponsored by, or endorsed by the PostgreSQL Global Development Group or any upstream extension vendor.

## 2. Licensing & Third-Party Rights

- Original pgextwin tooling, build definitions, and documentation are licensed under the **PostgreSQL License**.
- Third-party extensions, bundled libraries, and upstream-derived patches remain subject to their respective upstream licenses and third-party notices bundled inside each package.
- Users are solely responsible for reviewing and complying with all applicable third-party licenses and attribution requirements before deployment.

## 3. Verification Responsibility, Non-Invasive CLI & No Warranty

All archives, scripts, CLI binaries, and catalog entries are provided **"AS IS"** without warranty of any kind, express or implied.

- The verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`) downloads and verifies files into a staging directory only and does not automatically modify PostgreSQL installations or databases.
- Before copying any verified files into a PostgreSQL server, users must run `pgextwin verify DIR` (optionally with `--json`) and validate compatibility and licensing in a non-production environment.

## 4. Non-Included Items & External Links

The catalog documents 29 reviewed non-included items with factual status notes and official upstream references for informational clarity only (see `website-copy-en.md`). pgextwin does not control, host, or guarantee the availability, security, or accuracy of external sites or third-party binaries.

## 5. Changes to These Terms & Related Documents

These Terms of Use may be updated prior to or after Phase B public cutover; the effective date (`{{EFFECTIVE_DATE}}`) will be finalized upon publication.

- Bilingual pair: [利用規約 (JA)](terms-ja.md)
- Companion policy documents: [Privacy Policy](privacy-en.md) | [Accessibility Statement](accessibility-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `README.md` | `CONTRIBUTING.md` | `website-copy-en.md` | `SECURITY.md` | `SUPPORT.md` | `install-en.md` | `CODE_OF_CONDUCT.md`
