# Quickstart Guide

Go from zero to a verified local package folder in four steps using the `pgextwin` CLI.

> **Reminder:** `pgextwin` only downloads and verifies files into your chosen folder. It never modifies PostgreSQL or your databases.

## Step 1: Confirm the CLI Binary

Place the `pgextwin` executable (`{{CLI_RELEASE_VERSION}}`, downloaded from `{{CLI_RELEASE_DOWNLOAD_URL}}`) in a folder on your `PATH` (or run it directly) and verify it responds:

```powershell
pgextwin --version
```

## Step 2: Find a Package for Your PostgreSQL Major Version

List available packages matching your PostgreSQL major version (for example, `17`) and architecture (`x64`):

```powershell
pgextwin list --pg 17 --arch x64
```

You can narrow results with `--query TEXT`, `--origin central|external|standalone|all`, or `--category extensions|spatial|tools|drivers`.

## Step 3: Download Into a New Output Folder

Download a single PostgreSQL-bound package by specifying its name, numeric `--pg MAJOR`, and a **new** `--output DIR` folder name inside an existing parent directory:

```powershell
pgextwin download NAME --pg 17 --arch x64 --output my_ext_pg17
```

- `my_ext_pg17` must not already exist and may use only ASCII letters/digits, hyphens (`-`), and underscores (`_`) (no Windows reserved device names).
- During download, `pgextwin` transfers and rechecks original bytes and writes the receipt and signed feed proof into `my_ext_pg17` once the full selection succeeds.

## Step 4: Verify the Downloaded Folder

Verify the entire output folder before deploying any files:

```powershell
pgextwin verify my_ext_pg17
```

Add `--json` to any of the commands above for machine-readable output in scripts or CI pipelines.

## Next Steps

- Deploy verified files manually: Install Guide (`{{INSTALL_GUIDE_URL}}`)
- Bulk downloads and advanced filters: Download Guide (`{{DOWNLOAD_GUIDE_URL}}`)
- Full command synopsis: CLI Quick Reference (`{{WEBSITE_CLI_QUICK_REF_EN_URL}}`)
