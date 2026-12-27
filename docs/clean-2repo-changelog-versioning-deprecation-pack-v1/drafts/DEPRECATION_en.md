# Deprecation & End-of-Life Policy — pgextwin

[日本語](DEPRECATION_ja.md)

## 1. PostgreSQL Major Version Lifecycle
- pgextwin builds and verifies Windows x64 extension packages for supported PostgreSQL major versions (`15`, `16`, `17`, `18`, `19`).
- When a PostgreSQL major version reaches upstream PostgreSQL Global Development Group End-of-Life (EOL), new builds for that major version will be deprecated and stopped after a notice period (`{{DEPRECATION_NOTICE_WINDOW}}`).

## 2. Upstream Extension Discontinuation or License Changes
- If an upstream extension is discontinued, archived, or changes its license/redistribution terms such that Windows binary distribution can no longer be verified cleanly, it is removed from active inclusion and documented transparently in the catalog's **Non-included** list with factual reasons and official upstream links.

## 3. CLI Flag & Feed Deprecation
- Deprecated CLI flags or feed formats are announced in `CHANGELOG` and release notes at least `{{DEPRECATION_NOTICE_WINDOW}}` before removal in a future major release.

## 4. Published Archive Retention
- Previously published SHA-256 checksums and release records are not silently altered. Any emergency withdrawal due to a verified security or licensing issue is recorded explicitly in the changelog and catalog metadata.
