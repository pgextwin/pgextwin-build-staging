# Download Guide

This guide explains how to find and download PostgreSQL extension packages and related tools for Windows using the `pgextwin` CLI.

> **Important:** `pgextwin` only downloads and verifies files. No command installs, upgrades, or uninstalls software or modifies your PostgreSQL installation or database.

## Prerequisites

- `pgextwin` CLI binary (release version: `{{CLI_RELEASE_VERSION}}`, download link: `{{CLI_RELEASE_DOWNLOAD_URL}}`)
- Check your installed CLI version at any time:

```powershell
pgextwin --version
```

## 1. Discover Available Packages

Before downloading, use `pgextwin list` to inspect available packages, supported PostgreSQL major versions, architectures, origins, and categories:

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
```

- `--origin ORIGIN`: `central`, `external`, `standalone`, or `all`
- `--category CATEGORY`: `extensions`, `spatial`, `tools`, or `drivers`
- `--pg MAJOR|all`: Supported PostgreSQL major versions (`15`–`19`) or `all`
- `--arch x64|x86|all`: Target architecture
- `--json`: Machine-readable JSON output for scripts and CI pipelines

Note that `standalone` tools are included only when no numeric `--pg MAJOR` filter is specified.

## 2. Download a Single Package

Use `pgextwin download NAME` to fetch a specific package:

```powershell
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
```

- A single PostgreSQL-bound package requires an explicit numeric `--pg MAJOR` (for example, `--pg 17`).
- Add `--json` when capturing structured download results in automation.

## 3. Bulk Download (`--all`)

To download all packages matching a filter in one run:

```powershell
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
```

- Bulk `--all` downloads require explicit `--origin` and `--arch` values (`x64`, `x86`, or `all`).

## 4. Output Folder (`--output DIR`) Rules

When specifying `--output DIR`:
- `DIR` must be a **new folder name** inside an existing parent directory.
- Allowed characters are ASCII letters and digits, hyphens (`-`), and underscores (`_`).
- Windows reserved device names (such as `CON`, `PRN`, `AUX`, `NUL`, `COM1`, `LPT1`) are not permitted.

## 5. Integrity During Download

Every download transfers and rechecks the original file bytes. The download receipt and signed feed proof are written into `DIR` **only when the entire requested selection succeeds**.

After downloading, proceed to the Verify Guide (`{{WEBSITE_VERIFY_EN_URL}}`) to validate your output folder before deploying files manually (see Install Guide: `{{INSTALL_GUIDE_URL}}`).
