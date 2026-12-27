# Developer Workstation & Local Sandbox Setup Guide

Last updated: {{LAST_UPDATED_DATE}}

This guide walks Windows developers through organizing a clean local workspace for staging and verifying PostgreSQL extensions during day-to-day development and testing.

## Organizing a Per-Project Staging Workspace

Keep a dedicated parent folder on your workstation (for example `C:\dev\pgextwin-staging`) so each test run writes into a fresh, clearly named `--output DIR`:

- Use ASCII letters, digits, `-`, and `_` in the folder name (for example `pg17-x64-postgis`).
- Avoid Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`).
- Never point `--output DIR` directly at an existing PostgreSQL installation directory; `pgextwin` expects a brand-new folder and never installs files into PostgreSQL automatically.

## Discovering Extensions for Your Local PostgreSQL Version

Confirm your local `pgextwin` version and search the catalog for the numeric PostgreSQL major version (`15`–`19`) and architecture (`x64` or `x86`) running on your workstation:

```powershell
pgextwin --version
pgextwin list --query pgvector --pg 17 --arch x64
```

To inspect `standalone` utilities that are not bound to a specific PostgreSQL major version, query without a numeric `--pg` value:

```powershell
pgextwin list --origin standalone --arch x64
```

## Staging & Verifying a Single Extension

Download the specific extension you need into a fresh folder under your staging workspace, then verify it immediately:

```powershell
pgextwin download pgvector --pg 17 --arch x64 --output .\pg17-x64-pgvector
pgextwin verify .\pg17-x64-pgvector
```

Because `pgextwin download` writes the completion receipt and signed feed proof (`pgextwin.catalog.feed/v1`) only when the entire selection succeeds, a passing `pgextwin verify` confirms your local files are intact before you copy them into your local PostgreSQL sandbox.

## Cleaning Up Scratch Staging Folders

Because `pgextwin` stores no global configuration files or hidden database state, resetting your local sandbox staging area is as simple as deleting old staging folders when you no longer need them and staging into a new `--output DIR` for your next test.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
