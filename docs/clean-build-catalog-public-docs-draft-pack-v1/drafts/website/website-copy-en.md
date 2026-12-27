# Website Copy Draft — English (`site/en/index.html`, Phase B Public Cutover)

- **Target file**: `site/en/index.html` in `pgextwin/catalog-clean-candidate@0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`
- **SEO alignment**: Pair with `docs/seo-external-6-clean-catalog-0d3ccb8b-apply-input-v1/site-apply/head-seo-snippet-en.html` (`#1307`); keep `noindex` until Phase B cutover completes.

## Hero & Introduction

**Headline**: pgextwin — Windows x64 PostgreSQL 15–19 Extension Catalog & CLI

**Lead**: Find, verify, and install PostgreSQL 15, 16, 17, 18, and 19 extensions on Windows x64 using a signed catalog and standalone CLI (`list`, `download`, `verify`, `install`).

## Key Points

- **Transparent provenance**: Distinguishes central builds from `pgextwin/build` and external original archives, with SHA-256 checksums and third-party license notices.
- **PostgreSQL 15–19 Windows x64**: Select packages matched to your exact PostgreSQL major version.
- **Separate non-included list**: 29 reviewed items that are not included in the catalog are listed separately with factual status and official upstream links.
- **CLI download**: Release `{{CLI_VERSION}}` (`{{CLI_EXE_URL}}`, SHA-256 `{{CLI_SHA256}}`).

## Section Transition

Preserve the verified `## Non-included` (29 items) body from `site/en/index.html` (`0c74bbb33480`) below the overview block.
