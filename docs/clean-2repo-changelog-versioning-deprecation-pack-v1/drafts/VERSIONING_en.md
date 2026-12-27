# Versioning Policy — pgextwin

[日本語](VERSIONING_ja.md)

## 1. CLI Versioning (`pgextwin.exe`)
- The standalone Windows x64 CLI follows Semantic Versioning (`MAJOR.MINOR.PATCH`) and is tagged as `cli-v<MAJOR>.<MINOR>.<PATCH>` (starting with the `1.0` series at `{{CLI_VERSION}}`).
- **MAJOR**: Breaking changes to CLI flags, JSON output schema, or exit codes defined in `tools/registry-v1/README.md`.
- **MINOR**: Backward-compatible new commands, filters, or optional JSON fields.
- **PATCH**: Bug fixes, verification hardening, and documentation updates without breaking the CLI contract.

## 2. Extension Packages (`pgextwin/build`)
- Each extension package preserves the exact upstream version/tag and binds explicitly to a single PostgreSQL major version (`15`, `16`, `17`, `18`, or `19`) on Windows x64.
- Rebuild revisions for the same upstream version and PostgreSQL major are distinguished by package metadata, SHA-256 checksums, and release provenance rather than rewriting published archives in place.

## 3. Signed Catalog Feed Schema
- Catalog feed schema versions are incremented only when required fields or verification proofs change in a non-backward-compatible manner, ensuring existing CLI releases can detect incompatible feeds cleanly.
