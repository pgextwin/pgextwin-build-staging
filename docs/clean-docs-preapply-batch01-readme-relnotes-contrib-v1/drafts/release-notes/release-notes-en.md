# pgextwin Phase B Release Notes (`{{RELEASE_TAG}}` — `{{RELEASE_DATE}}`)

> Bilingual pair: [日本語 (`release-notes-ja.md`)](release-notes-ja.md) | Docs Hub: `docs-hub-en.md` (web slug undetermined: `{{SITE_BASE_URL}}`)  
> **Status**: PRE-APPLICATION DRAFT ONLY — Do not publish until G1 owner confirmation, Phase B 2-repo cutover (`0/2`, `#1308` / `#1309`), and formal signing/publication complete. Replaces the combined `#1312` draft (`release-notes-en-ja.md`); legacy frozen `095ebfc6` notes (`#1123`) are superseded.

## 1. Release Highlights

- **Clean repositories prepared**: `pgextwin/build-clean-candidate` (ID `1512723678`, snapshot `8ce2b5d943996cf4008f69a4dd7144426b5ef084`) and `pgextwin/catalog-clean-candidate` (ID `1512723737`, snapshot `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`) targeting PostgreSQL `15`, `16`, `17`, `18`, and `19`.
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

- **Repository README**: `README.md`
- **Contributing Guide**: `CONTRIBUTING.md`
- **Changelog, Versioning & Deprecation**: `CHANGELOG_en.md`, `VERSIONING_en.md`, `DEPRECATION_en.md` (`#1324`)
- **Offline Verification Guide**: `verify-en.md` (`#1326`)
- **Documentation Hub**: `docs-hub-en.md` (`#1374`, web slug undetermined: `{{SITE_BASE_URL}}`)

## 5. Licensing and Third-Party Notices

Original `pgextwin` tooling and documentation are licensed under the PostgreSQL License (`LICENSE`). Packaged extensions, bundled libraries, and upstream patches retain their respective licenses and notices (`THIRD-PARTY-NOTICES.md`; canonical attribution policy in `#1340`).
