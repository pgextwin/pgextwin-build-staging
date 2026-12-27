# Windows Server Core (Headless Console) Operations Guide

Last updated: {{LAST_UPDATED_DATE}}

Windows Server Core provides a minimal, GUI-free server footprint without File Explorer or a desktop web browser. Because `pgextwin` is a pure command-line utility with no GUI dependencies, it fits directly into Server Core console workflows.

## Bringing the CLI Binary onto Server Core

Obtain `pgextwin` from {{DOWNLOAD_PAGE_URL}} on an administrative workstation, verify the binary integrity according to your release policy, and copy it onto your Server Core host (for example into `C:\tools\pgextwin\`). Confirm execution from the console:

```powershell
C:\tools\pgextwin\pgextwin.exe --version
C:\tools\pgextwin\pgextwin.exe list --help
```

## Console-Only Discovery, Staging & Verification

All catalog discovery, downloading, and offline verification tasks run directly inside PowerShell or Command Prompt on Server Core:

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json > C:\staging\catalog-pg17-x64.json
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\staging\pg17-x64-core01
pgextwin verify C:\staging\pg17-x64-core01 --json > C:\staging\verify-pg17-x64-core01.json
```

Redirecting `--json` output to local files lets administrators inspect results cleanly with console tools or pull the JSON reports back to a management workstation for review.

## Key Constraints on Server Core Hosts

- **Fresh output folders**: `--output DIR` must be a new folder name (ASCII letters, digits, `-`, `_`; no Windows reserved device names) inside an existing parent directory.
- **Standalone tools separation**: `standalone` tools are included only when no numeric `--pg MAJOR` (`15`–`19`) is selected.
- **No automatic installation**: `pgextwin` never installs, upgrades, or uninstalls software and never alters PostgreSQL configuration or databases.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
