# Website Copy — English (`site/en/index.html`, Phase B Public Cutover)

> Bilingual pair: [日本語 (`website-copy-ja.md`)](website-copy-ja.md) | Docs Hub: `docs-hub-en.md` (web slug undetermined: `{{SITE_BASE_URL}}`)  
> **Target file**: `site/en/index.html` in `pgextwin/catalog-clean-candidate@0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7` (Phase B `0/2` maintained).  
> **SEO alignment**: Pair with `docs/seo-external-6-clean-catalog-0d3ccb8b-apply-input-v1/site-apply/head-seo-snippet-en.html` (`#1307`); keep `noindex` until Phase B cutover completes.

## 1. Hero and Introduction

- **Headline**: pgextwin — Windows PostgreSQL 15–19 Extension Catalog & Verification CLI
- **Lead**: Discover, download, and verify PostgreSQL `15`, `16`, `17`, `18`, and `19` extensions and standalone tools on Windows using the signed `pgextwin.catalog.feed/v1` catalog and non-invasive CLI (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`).

## 2. Key Value Points

- **Transparent provenance**: Separates `central` builds, `external` packages, and `standalone` tools, with completion receipts, signed feed proofs, and third-party license notices.
- **Non-invasive staging**: Downloads into a brand-new `--output DIR` without modifying PostgreSQL installations, Windows services, the Windows Registry, external config files, or custom `PGEXTWIN_*` environment variables.
- **Separate non-included list**: 29 reviewed items not included in the catalog are documented separately with factual status and official upstream links.
- **CLI release metadata (populate at release time)**: Release `{{CLI_RELEASE_TAG}}` (`{{CLI_EXE_URL}}`, SHA-256 `{{CLI_SHA256}}` — undetermined until release).

## 3. Section Transition Rule

Preserve the verified `## Non-included` (29 items) body from `site/en/index.html` (`0c74bbb33480`) directly below the overview block without altering reviewed non-included entries.

## 4. Related Documentation

- **Documentation Hub**: `docs-hub-en.md` (`#1374`, web slug undetermined: `{{SITE_BASE_URL}}`)
- **Repository README & Release Notes**: `README.md`, `release-notes-en.md` (`#1375`)
- **Contributing, Security & Support**: `CONTRIBUTING.md` (`#1375`), `SECURITY.md`, `SUPPORT.md`
