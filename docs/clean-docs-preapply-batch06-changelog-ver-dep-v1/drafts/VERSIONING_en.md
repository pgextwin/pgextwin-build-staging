# Versioning Policy — pgextwin

- Language: English | [日本語](VERSIONING_ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; initial CLI version tag `{{CLI_VERSION}}` undetermined)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1324` (`docs/clean-2repo-changelog-versioning-deprecation-pack-v1/drafts/VERSIONING_en.md`)

## 1. CLI Versioning (`pgextwin.exe`)

- The standalone Windows CLI follows Semantic Versioning (`MAJOR.MINOR.PATCH`) and is tagged as `cli-v<MAJOR>.<MINOR>.<PATCH>` (initial public tag `{{CLI_VERSION}}`, undetermined prior to Phase B cutover).
- **MAJOR**: Breaking changes to CLI subcommands (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin --version`, `pgextwin COMMAND --help`), flags, `--json` output schema, or exit codes defined in `tools/registry-v1/README.md`.
- **MINOR**: Backward-compatible additions such as new filters, options, or optional `--json` fields that preserve existing CLI 1.0 behavior.
- **PATCH**: Bug fixes, verification hardening, and documentation updates without altering the CLI contract.

## 2. Extension Packages (`pgextwin/build-clean-candidate`)

- Each extension package preserves the exact upstream version/tag and binds explicitly to a single PostgreSQL major version (`15`, `16`, `17`, `18`, or `19`) and target architecture (`x64` or `x86` per CLI 1.0 contract, with current build focus on Windows x64).
- Rebuild revisions for the same upstream version and PostgreSQL major are distinguished through package metadata, SHA-256 digests, and release provenance rather than mutating previously published archives in place.

## 3. Signed Catalog Feed Schema (`pgextwin.catalog.feed/v1`)

- The current verified catalog feed format is `pgextwin.catalog.feed/v1` covering origins (`central`, `external`, `standalone`) and categories (`extensions`, `spatial`, `tools`, `drivers`).
- Feed schema versions are incremented only when required fields or signature verification proofs change in a non-backward-compatible manner, allowing existing CLI versions to detect incompatible feeds cleanly.

## 4. Related Documents

- Bilingual pair: [バージョニング方針 (JA)](VERSIONING_ja.md)
- Companion lifecycle documents: [Changelog](CHANGELOG_en.md) | [Deprecation & End-of-Life Policy](DEPRECATION_en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `README.md` | `RELEASE_NOTES_en.md` | `CONTRIBUTING.md` | `SECURITY.md` | `SUPPORT.md` | `terms-en.md`
