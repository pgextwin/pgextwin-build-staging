# Multi-Version PostgreSQL Management on Windows

This guide explains how to organize staging directories, CLI queries, and verification gates when managing multiple PostgreSQL major versions (`15`–`19`), architectures (`x64` / `x86`), and standalone tools on Windows.

## Strict Separation by Major Version and Architecture

PostgreSQL extension binaries are compiled for a specific PostgreSQL major version and CPU architecture and are not interchangeable across major versions:

- **Always separate staging folders**: Use distinct folder names that encode both major version and architecture inside an existing parent directory (for example, `.\pg16_x64_20261227` and `.\pg17_x64_20261227`).
- **Explicit `--pg MAJOR` for single extensions**: Single PostgreSQL-bound downloads (`pgextwin download NAME`) require a numeric `--pg MAJOR` (`15`–`19`).
- **Explicit `--origin` and `--arch` for bulk downloads**: `pgextwin download --all` requires both `--origin` (`central`, `external`, `standalone`, or `all`) and `--arch` (`x64`, `x86`, or `all`).

## Separating Standalone Tools from PostgreSQL-Bound Extensions

Under the CLI 1.0 contract, `standalone` tools are included **only** when no numeric PostgreSQL major version is selected. Keep standalone utilities in their own staging directory so they remain cleanly separated from major-version-specific extension bundles:

```powershell
pgextwin list --origin standalone --arch x64 --json
pgextwin download --all --origin standalone --pg all --arch x64 --output .\standalone_x64_stage --json
pgextwin verify .\standalone_x64_stage --json
```

## Side-by-Side Upgrade Staging Pattern

When preparing a side-by-side PostgreSQL major upgrade (for example, from PostgreSQL `16` to `17`):

1. Query both target matrices with `pgextwin list --pg 17 --arch x64 --json` to confirm every required extension is available for the new major version.
2. Stage and verify the new major version's bundle into a separate directory (`pgextwin verify .\pg17_x64_upgrade --json`) before your maintenance window.
3. Keep the existing PostgreSQL `16` staging archive untouched until post-upgrade validation completes in PostgreSQL.

## Related Guides

- Maintenance window planning: `{{MAINTENANCE_GUIDE_URL}}`
- PowerShell and shell automation: `{{POWERSHELL_SHELL_GUIDE_URL}}`
- Known limitations and platform constraints: `{{KNOWN_LIMITATIONS_GUIDE_URL}}`
- Configuration and selection rules: `{{CONFIGURATION_GUIDE_URL}}`
