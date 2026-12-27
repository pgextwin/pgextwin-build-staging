# Catalog Search and Filtering Recipes

This guide provides practical `pgextwin list` query patterns for exploring the signed Windows PostgreSQL catalog and building accurate package inventories before downloading.

## Combining `--query`, `--origin`, `--pg`, `--arch`, and `--category`

`pgextwin list` supports the following optional filters under the CLI 1.0 contract:

```powershell
# Search by keyword for PostgreSQL 17 (x64)
pgextwin list --query <TEXT> --pg 17 --arch x64 --json

# List only central-origin spatial packages for PostgreSQL 17 (x64)
pgextwin list --origin central --pg 17 --arch x64 --category spatial --json

# List standalone tools (omit numeric --pg MAJOR)
pgextwin list --origin standalone --arch x64 --category tools --json

# Inspect all origins and categories across all supported majors (15-19)
pgextwin list --origin all --pg all --arch all --json
```

## Key Filtering Rules to Keep in Mind

- **Numeric `--pg MAJOR` (`15`–`19`)**: Filters PostgreSQL-bound packages to the exact target major version.
- **Standalone tool behavior**: Under the CLI 1.0 contract, `standalone` tools are included **only** when no numeric PostgreSQL major version is selected.
- **Categories**: Allowed `--category` values are `extensions`, `spatial`, `tools`, and `drivers`.
- **Origins**: Allowed `--origin` values are `central`, `external`, `standalone`, and `all`.

## Building Pre-Download Inventory Snapshots

In PowerShell, capture `--json` output and check `$LASTEXITCODE` before automating downstream `pgextwin download` calls:

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json > inventory_pg17_x64.json
if ($LASTEXITCODE -ne 0) { throw "Catalog query failed" }
```

## Related Guides

- Catalog origins and categories overview: `{{CATALOG_ORIGINS_GUIDE_URL}}`
- Settings and CLI flag reference: `{{SETTINGS_REFERENCE_GUIDE_URL}}`
- PowerShell and shell integration: `{{POWERSHELL_SHELL_GUIDE_URL}}`
- Staging directory hygiene and naming rules: `{{STAGING_HYGIENE_GUIDE_URL}}`
