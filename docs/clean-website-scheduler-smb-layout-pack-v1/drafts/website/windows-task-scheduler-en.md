# Windows Task Scheduler & Periodic Integrity Sweeps

Last updated: {{LAST_UPDATED_DATE}}

Windows Server administrators can pair `pgextwin` with Windows Task Scheduler to run non-interactive catalog checks or periodic offline integrity sweeps against archived staging directories.

## Suitable Scheduled Workflows

Because `pgextwin` is non-invasive and requires no external configuration files or custom `PGEXTWIN_*` environment variables, two recurring tasks are especially safe to automate:

1. **Catalog change checks**: Run `pgextwin list` with `--json` to snapshot available packages for your target PostgreSQL major (`15`–`19`) and architecture (`x64` or `x86`).
2. **Offline integrity sweeps**: Run `pgextwin verify DIR --json` on archived staging directories to confirm no files were altered, truncated, or quarantined since initial staging.

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json > C:\ops\pgextwin-reports\catalog-pg17-x64.json
pgextwin verify C:\ops\pgextwin-archive\stage-pg17-x64 --json > C:\ops\pgextwin-reports\verify-pg17-x64.json
```

## Naming Rules for Scheduled Staging Runs

If you also schedule `pgextwin download --all` to create periodic mirror snapshots, remember that `--output DIR` must always be a **brand-new** folder name inside an existing parent directory:

- Include a UTC timestamp or run identifier using only ASCII letters, digits, `-`, and `_` (for example `stage-pg17-x64-20261227`).
- Never reuse a static output folder name across runs, and avoid Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`).
- Always pass explicit `--origin` and `--arch` when using `--all`.

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\ops\pgextwin-staging\stage-pg17-x64-run01
```

## Account Privileges & Non-Interactive Hygiene

- Run the scheduled task under a dedicated least-privilege Windows service account rather than `SYSTEM` or a domain administrator account.
- Grant write permissions only to the parent staging and report directories, and keep archived directories read-only for verification tasks.
- Capture both standard output and exit status in your wrapper script so failed `verify` or `download` runs alert your operations team promptly.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
