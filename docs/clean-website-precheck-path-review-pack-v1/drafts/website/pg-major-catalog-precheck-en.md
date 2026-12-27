# PostgreSQL Major Transition Catalog Pre-Check (`15`–`19`)

Last updated: {{LAST_UPDATED_DATE}}

Before scheduling a PostgreSQL major version transition on Windows, confirm that every required extension is available in the signed catalog (`pgextwin.catalog.feed/v1`) for your target major version (`15`–`19`) and architecture (`x64` or `x86`).

## Capturing Current vs. Target Major Catalog Snapshots

Use `pgextwin list` with `--json` to export catalog availability for both your current and target PostgreSQL major versions:

```powershell
pgextwin list --origin all --pg 16 --arch x64 --json > catalog-pg16-x64.json
pgextwin list --origin all --pg 17 --arch x64 --json > catalog-pg17-x64.json
```

Compare the two JSON snapshots against the list of extensions currently enabled in your databases. If you also rely on `standalone` utilities, inspect them separately without a numeric `--pg MAJOR` filter:

```powershell
pgextwin list --origin standalone --arch x64 --json > catalog-standalone-x64.json
```

## Pre-Staging Target-Major Binaries Before Downtime

Once you confirm every required extension is present for the target major, stage the target binaries into a brand-new `--output DIR` (ASCII letters, digits, `-`, `_`; no Windows reserved device names) well ahead of your maintenance window:

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output .\prestage-pg17-x64
pgextwin verify .\prestage-pg17-x64 --json
```

## Separating Verification From Database Upgrade Execution

`pgextwin` never runs `pg_upgrade`, never installs or upgrades software, and never touches live PostgreSQL instances. Re-verify `.\prestage-pg17-x64` with `pgextwin verify` right before your maintenance window, then follow your standard PostgreSQL backup and major upgrade procedure.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
