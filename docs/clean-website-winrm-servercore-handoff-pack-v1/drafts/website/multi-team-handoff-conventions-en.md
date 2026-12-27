# Multi-Team Staging Handoff Conventions (Platform / DBA / App Teams)

Last updated: {{LAST_UPDATED_DATE}}

In larger organizations, one team often manages external binary acquisition while another operates PostgreSQL servers and a third owns application releases. This guide establishes clear handoff conventions using `pgextwin`'s non-invasive staging model.

## Defining Clear Role Boundaries

- **Platform / Intake Team**: Runs `pgextwin list` and `pgextwin download` against the signed catalog feed (`pgextwin.catalog.feed/v1`), verifies the newly created `--output DIR` with `pgextwin verify DIR`, and publishes the read-only bundle.
- **DBA / Database Operations Team**: Receives the verified directory, re-runs `pgextwin verify DIR` on the target host or bastion before deployment, and applies extension files during the approved maintenance window.
- **Application / Feature Team**: Specifies required extension names, target PostgreSQL major (`15`–`19`), and architecture (`x64` or `x86`) in change requests rather than downloading binaries ad hoc on production hosts.

## Standard Handoff Artifact Checklist

When handing off a staged directory from Platform to DBA, include:

1. Exact `pgextwin --version` output recorded at acquisition time.
2. Exact command parameters used (`--origin`, `--pg`, `--arch`, and optional `--category` or package `NAME`).
3. The unmodified staging directory containing the downloaded files, completion receipt, and signed feed proof (`pgextwin.catalog.feed/v1`).
4. The saved JSON output from `pgextwin verify DIR --json`.

```powershell
pgextwin --version
pgextwin verify .\handoff-teamA-pg17-x64 --json > handoff-verify-teamA-pg17-x64.json
```

## Keeping Team Bundles Isolated

Because `--output DIR` requires a brand-new folder name (ASCII letters, digits, `-`, `_`; no Windows reserved device names), use a consistent team-scoped naming convention (for example `handoff-teamA-pg17-x64` and `handoff-shared-standalone-x64`). Keep `standalone` tools in separate directories from numeric `--pg MAJOR` selections so each team receives only what it requested.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
