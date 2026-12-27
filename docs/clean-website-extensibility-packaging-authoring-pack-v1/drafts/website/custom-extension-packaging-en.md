# Custom Extension Packaging Guide

This guide outlines the packaging expectations for Windows PostgreSQL extensions targeted at **pgextwin** and clarifies how custom or third-party packages are evaluated before catalog inclusion.

## Target Matrix and Artifact Layout

Windows PostgreSQL extension packages must align strictly with the target PostgreSQL major version and architecture:

- **PostgreSQL major versions**: Targeted numerically across `15`–`19`. Compiled extension DLLs are bound to a single PostgreSQL major version and cannot be shared across different major versions.
- **Architectures**: `x64` (and `x86` only where explicitly supported and verified).
- **Typical extension payload**: Extension control file (`.control`), SQL installation/upgrade scripts (`.sql`), compiled Windows DLL(s) when applicable, and verbatim license / third-party notice files. Exact archive schema details for external contributor submissions are **unconfirmed** prior to public release (see `{{CONTRIBUTING_GUIDE_URL}}` once published).

## Verification Gates for Catalog Inclusion

Before any extension version is listed in the signed `pgextwin` catalog (`pgextwin.catalog.feed/v1`), it must satisfy three core checks:

1. **Reproducible Windows build**: Builds cleanly against the target PostgreSQL major version headers and libraries without undocumented manual patches.
2. **Runtime smoke verification**: Loads and passes basic functional smoke checks on Windows for the exact target PostgreSQL major version.
3. **Clear license and notice provenance**: License terms and third-party notices must be verifiable and unambiguous. Packages with missing or conflicting license information are held (`HOLD`) or excluded rather than published.

## Distributing Private or Internal Extensions

`pgextwin` CLI 1.0 fetches from the official signed catalog feed and does not provide an unverified side-loading or custom-feed override flag (any private-feed feature is currently **unconfirmed**). Manage proprietary or internal extensions through your organization's own signed internal artifact repository alongside verified `pgextwin` staging bundles.

## Related Guides

- Extension authoring best practices for Windows: `{{EXTENSION_AUTHORING_GUIDE_URL}}`
- Licensing, attribution, and third-party notices: `{{LICENSING_GUIDE_URL}}`
- Catalog origins and categories: `{{CATALOG_ORIGINS_GUIDE_URL}}`
- Contributing to pgextwin: `{{CONTRIBUTING_GUIDE_URL}}`
