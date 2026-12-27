# Changelog — pgextwin

> Bilingual pair: [日本語 (`CHANGELOG_ja.md`)](CHANGELOG_ja.md) | Docs Hub: `docs-hub-en.md` (public URL undetermined: `{{SITE_BASE_URL}}`)

## 1. Format & Scope

All notable changes to the `pgextwin` repositories (`pgextwin/build` and `pgextwin/catalog`) are recorded in this changelog. Entries follow the Keep a Changelog 1.1.0 convention and the [Versioning Policy](docs/VERSIONING.md); deprecation announcements follow the [Deprecation & End-of-Life Policy](docs/DEPRECATION.md).

## 2. [Unreleased]

### Added
- Clean 2-repository structure for `pgextwin/build` (Windows PostgreSQL 15–19 extension recipes, adapters, smoke tests, and upstream license/third-party notices) and `pgextwin/catalog` (signed catalog tooling for `pgextwin.catalog.feed/v1`, verified CLI 1.0 contract, and bilingual documentation).
- Transparent documentation of 29 reviewed non-included items with factual status notes and official upstream references (see `website-copy-en.md`).

## 3. [`{{RELEASE_TAG}}`] — `{{RELEASE_DATE}}`

### Added
- Initial public release of the `pgextwin/build` and `pgextwin/catalog` repositories.
- Standalone Windows CLI `{{CLI_VERSION}}` implementing the verified CLI 1.0 contract (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`) with signed `pgextwin.catalog.feed/v1` proof and local SHA-256 verification.
- Bilingual English/Japanese Catalog Website at `{{SITE_BASE_URL}}` (final URL and locale slugs undetermined until release publication).

## 4. Related Documents

- **Companion lifecycle documents**: [docs/VERSIONING.md](docs/VERSIONING.md) | [docs/DEPRECATION.md](docs/DEPRECATION.md)
- **Repository & policy docs**: [README.md](README.md) | [docs/releases/release-notes-en.md](docs/releases/release-notes-en.md) | [CONTRIBUTING.md](CONTRIBUTING.md) | [SECURITY.md](SECURITY.md) | [SUPPORT.md](SUPPORT.md) | `docs-hub-en.md` | `website-copy-en.md` | `terms.md`
