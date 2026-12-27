# Support Lifecycle and End-of-Life Guide

This guide explains how **pgextwin** aligns Windows binary availability with PostgreSQL major-version lifecycles and how administrators should plan for End-of-Life (EOL) transitions.

## PostgreSQL Major-Version Scope

Under the current CLI 1.0 contract, `pgextwin` targets numeric PostgreSQL major versions **`15`–`19`** on Windows (`x64` and `x86` where listed in the signed catalog):

- **Strict major-version binding**: Extension binaries compiled for one PostgreSQL major version cannot be loaded into another major version.
- **Per-slot verification**: Availability depends on passing Windows build, smoke, and license checks for each extension and PostgreSQL major version. Slots that do not meet verification criteria remain unlisted or marked `HOLD`.
- **Exact EOL cutoff dates**: Specific per-release retirement dates for `pgextwin` catalog tracks are unconfirmed prior to public release (to be confirmed in `{{DEPRECATION_POLICY_URL}}` and `{{RELEASE_NOTES_URL}}`).

## CLI and Signed Feed Lifecycle

- **CLI 1.0 command stability**: Core commands (`pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, `pgextwin --version`) follow the versioning and deprecation rules documented in `{{VERSIONING_POLICY_URL}}` and `{{DEPRECATION_POLICY_URL}}`.
- **Feed format**: The signed catalog feed uses `pgextwin.catalog.feed/v1`. Any future format transition will be announced in `{{CHANGELOG_URL}}` prior to retirement.

## Planning Ahead of End-of-Life

1. Audit active extensions on each Windows host against the next target PostgreSQL major version using `pgextwin list --pg <NEXT_MAJOR> --arch <ARCH> --json`.
2. Stage and verify the target major-version bundle into a separate staging directory (`pgextwin verify <DIR> --json`) well ahead of your maintenance window.
3. Archive verified bundles and receipts for legacy environments before retiring older PostgreSQL hosts.

## Related Guides

- Versioning policy: `{{VERSIONING_POLICY_URL}}`
- Deprecation policy: `{{DEPRECATION_POLICY_URL}}`
- Multi-version PostgreSQL management on Windows: `{{MULTI_VERSION_PG_GUIDE_URL}}`
- Maintenance window checklist: `{{MAINTENANCE_GUIDE_URL}}`
