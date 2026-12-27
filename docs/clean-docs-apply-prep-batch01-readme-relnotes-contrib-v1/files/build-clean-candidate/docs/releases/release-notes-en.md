# pgextwin Release Notes (`{{RELEASE_TAG}}` — `{{RELEASE_DATE}}`)

> Bilingual pair: [日本語 (`release-notes-ja.md`)](release-notes-ja.md) | Docs Hub: `docs-hub-en.md` (public URL undetermined: `{{SITE_BASE_URL}}`)

## 1. Release Highlights

- **PostgreSQL Windows x64 builds**: Reproducible Windows `x64` extension builds and smoke tests targeting PostgreSQL `15`, `16`, `17`, `18`, and `19`.
- **CLI `{{CLI_RELEASE_TAG}}` (CLI 1.0 contract)**: Standalone non-invasive Windows CLI supporting `pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, and `pgextwin COMMAND --help` against the signed `pgextwin.catalog.feed/v1` catalog.
- **Published package coverage (populate at release time)**: `{{PUBLISHED_COMBINATION_COUNT}}` verified extension/PostgreSQL combinations published in this release (undetermined until formal release cut).

## 2. Verification Metadata (Populate at Release Time Only)

- **Catalog Website**: `{{SITE_BASE_URL}}` (undetermined)
- **CLI Binary URL**: `{{CLI_EXE_URL}}` (undetermined)
- **CLI Binary SHA-256**: `{{CLI_SHA256}}` (undetermined)
- **Signed Catalog Feed (`pgextwin.catalog.feed/v1`) SHA-256**: `{{SIGNED_CATALOG_SHA256}}` (undetermined)

## 3. Quick Verification Command

After downloading `pgextwin` and staging packages into a brand-new `--output DIR` (ASCII letters, digits, `-`, `_`; no Windows reserved device names), confirm directory integrity offline:

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_release --json
pgextwin verify C:\pgextwin-staging\pg17_x64_release --json
```

## 4. Related Documentation

- **Repository README**: [README.md](../../README.md)
- **Contributing Guide**: [CONTRIBUTING.md](../../CONTRIBUTING.md)
- **Changelog, Versioning & Deprecation**: `CHANGELOG_en.md`, `VERSIONING_en.md`, `DEPRECATION_en.md`
- **Offline Verification Guide**: `verify-en.md`
- **Documentation Hub**: `docs-hub-en.md` (public URL undetermined: `{{SITE_BASE_URL}}`)

## 5. Licensing and Third-Party Notices

Original `pgextwin` tooling and documentation are licensed under the PostgreSQL License ([LICENSE](../../LICENSE)). Packaged extensions, bundled libraries, and upstream patches retain their respective licenses and notices ([THIRD-PARTY-NOTICES.md](../../THIRD-PARTY-NOTICES.md)).
