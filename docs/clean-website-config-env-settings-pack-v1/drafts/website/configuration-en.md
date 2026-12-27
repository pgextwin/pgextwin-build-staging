# Configuration Guide

This guide explains how **pgextwin** is configured in Windows environments, why it favors explicit command-line flags over hidden configuration files, and where its configuration boundary ends relative to PostgreSQL.

## Explicit-Flag Design and Non-Invasive Boundary

`pgextwin` is designed to be stateless and reproducible across workstations, servers, and CI runners:

- Supported commands are `pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, and `pgextwin --version`.
- `pgextwin` does not require a persistent configuration file, registry key, or background service to run.
- `pgextwin` never modifies `postgresql.conf`, `pg_hba.conf`, Windows services, or database catalogs. Any PostgreSQL-side configuration (such as `shared_preload_libraries` or extension-specific GUCs) remains entirely under the administrator's control.

## Configuring Selection and Output Scope

Every invocation explicitly declares what to query, download, or verify:

- **Catalog origin (`--origin`)**: Choose `central`, `external`, `standalone`, or `all`.
- **PostgreSQL major version (`--pg`)**: Specify a numeric major version (`15`–`19`) for PostgreSQL-bound packages, or `all` where supported by `list` and bulk `download --all`. Standalone tools are included only when no numeric major version is selected.
- **Target architecture (`--arch`)**: Specify `x64`, `x86`, or `all` (required explicitly for `download --all`).
- **Category (`--category`)**: Filter by `extensions`, `spatial`, `tools`, or `drivers`.
- **Output directory (`--output DIR`)**: Must be a new folder name made of ASCII letters, digits, hyphens (`-`), or underscores (`_`) inside an existing parent directory, avoiding Windows reserved device names.

## Reproducible Automation Patterns

When automating `pgextwin` in PowerShell scripts or CI pipelines:

1. Store target parameters (such as PostgreSQL major version, architecture, origin, and staging parent path) in your own script or pipeline variables.
2. Pass those values explicitly to `pgextwin list --json`, `pgextwin download ... --output <DIR> --json`, and `pgextwin verify <DIR> --json`.
3. Archive the JSON output alongside the receipt and signed feed proof written into `<DIR>` on full success.

## Related Guides

- Runtime and OS environment details: `{{ENVIRONMENT_VARIABLES_GUIDE_URL}}`
- Complete flag and value matrix: `{{SETTINGS_REFERENCE_GUIDE_URL}}`
- CLI command reference: `{{CLI_REFERENCE_GUIDE_URL}}`
- Day-to-day operational procedures: `{{OPERATIONS_RUNBOOK_URL}}`
