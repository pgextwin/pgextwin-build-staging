# Changelog — pgextwin

- Language: English | [日本語](CHANGELOG_ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; release tag, release date, CLI version, and website URL are undetermined)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1324` (`docs/clean-2repo-changelog-versioning-deprecation-pack-v1/drafts/CHANGELOG_en.md`)

## 1. Format & Scope

All notable changes to the pgextwin repositories (currently staged in clean candidate repositories `pgextwin/build-clean-candidate` and `pgextwin/catalog-clean-candidate` prior to Phase B public cutover) are recorded in this changelog. Entries follow the Keep a Changelog 1.1.0 convention and the [Versioning Policy](VERSIONING_en.md); deprecation announcements follow the [Deprecation & End-of-Life Policy](DEPRECATION_en.md).

## 2. [Unreleased]

### Added
- Clean 2-repository structure for `pgextwin/build-clean-candidate` (Windows PostgreSQL 15–19 extension recipes, adapters, smoke tests, and upstream license/third-party notices) and `pgextwin/catalog-clean-candidate` (signed catalog tooling for `pgextwin.catalog.feed/v1`, verified CLI 1.0 contract, and bilingual documentation).
- Transparent documentation of 29 reviewed non-included items with factual status notes and official upstream references (see `website-copy-en.md`).

## 3. [`{{RELEASE_TAG}}`] — `{{RELEASE_DATE}}`

### Added
- Initial Phase B public release of the clean build and catalog repositories (pending Phase B cutover approval).
- Standalone Windows CLI `{{CLI_VERSION}}` implementing the verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`) with signed `pgextwin.catalog.feed/v1` proof and local SHA-256 verification.
- Bilingual English/Japanese Catalog Website at `{{SITE_BASE_URL}}` (final URL and locale slugs undetermined prior to Phase B).

## 4. Related Documents

- Bilingual pair: [変更履歴 (JA)](CHANGELOG_ja.md)
- Companion lifecycle documents: [Versioning Policy](VERSIONING_en.md) | [Deprecation & End-of-Life Policy](DEPRECATION_en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `README.md` | `RELEASE_NOTES_en.md` | `CONTRIBUTING.md` | `website-copy-en.md` | `SECURITY.md` | `SUPPORT.md` | `terms-en.md`
