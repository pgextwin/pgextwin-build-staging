# Catalog Origins and Categories Guide

This guide explains the **origin** and **category** classifications used by the **pgextwin** signed catalog and CLI filters (`--origin` and `--category`).

## Understanding Catalog Origins (`--origin`)

Every entry in the signed catalog belongs to one of three origins, plus the `all` wildcard filter:

- **`central`**: Packages built and distributed directly through the central `pgextwin` build pipeline for Windows.
- **`external`**: Verified entries referencing external upstream distributions recorded in the signed catalog.
- **`standalone`**: Standalone Windows utilities that are not bound to a specific PostgreSQL major version. Under the CLI 1.0 contract, `standalone` tools are included **only** when no numeric `--pg MAJOR` is selected.
- **`all`**: Matches all origins when used with `pgextwin list` or bulk `pgextwin download --all` (where `--origin` and `--arch` must be specified explicitly).

## Understanding Catalog Categories (`--category`)

Use `--category` with `pgextwin list` or `pgextwin download --all` to narrow results by functional area:

- **`extensions`**: Core and community PostgreSQL server extensions (for example, indexing, full-text, data types, and administration extensions).
- **`spatial`**: Geospatial and GIS-related packages.
- **`tools`**: Standalone or companion command-line utilities for Windows PostgreSQL workflows.
- **`drivers`**: Client drivers and connectivity components where listed in the signed catalog.

## Choosing Filters Safely

```powershell
# Inspect central extensions for PostgreSQL 17 (x64)
pgextwin list --origin central --pg 17 --arch x64 --category extensions --json

# Inspect standalone tools (omit numeric --pg MAJOR)
pgextwin list --origin standalone --arch x64 --category tools --json
```

- Every download across all origins transfers and rechecks original bytes and writes a receipt and signed feed proof into `--output DIR` only when the entire selection succeeds.

## Related Guides

- Signed feed, receipts, and proof format: `{{SIGNED_FEED_PROOFS_GUIDE_URL}}`
- Settings and CLI flag reference: `{{SETTINGS_REFERENCE_GUIDE_URL}}`
- Proxy and firewall allowlist planning by origin: `{{PROXY_NETWORKING_GUIDE_URL}}`
- Licensing and third-party notices: `{{LICENSING_GUIDE_URL}}`
