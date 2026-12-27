# Windows File Integrity Monitoring (FIM) & Baseline Change Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Scope

This guide explains how Windows administrators and security operations teams can pair File Integrity Monitoring (FIM) tools with `pgextwin` staging directories. Because `pgextwin` downloads and verifies PostgreSQL extension packages without modifying PostgreSQL installations, Windows services, or database catalogs, its filesystem footprint is predictable and well suited to baseline tracking.

## 2. Understanding the Staging Footprint

Every `pgextwin download` run requires `--output DIR` to point to a brand-new folder name (using ASCII letters, digits, hyphens, or underscores, and avoiding Windows reserved device names such as `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, and `LPT1`–`LPT9`) inside an existing parent directory.

- **Atomic completion boundary**: `pgextwin` writes the completion receipt and signed `pgextwin.catalog.feed/v1` proof into `DIR` only after the entire requested selection succeeds.
- **No hidden mutation**: `pgextwin` does not edit files outside `DIR`, does not rely on external configuration files, and does not read custom `PGEXTWIN_*` environment variables.
- **Clear separation of phases**: Staging files remain inert until your team explicitly copies or deploys them into a PostgreSQL target directory under your own change-control process.

## 3. Defining FIM Monitored Paths and Exclusions

To avoid alert fatigue while preserving tamper detection, distinguish between active staging runs and sealed staging snapshots:

1. **Parent staging root**: Monitor creation of new child folders under your designated staging root (for example, `C:\pgextwin-staging\`) and alert on unexpected modifications to existing completed child folders.
2. **Sealed baseline directories**: Once a download completes and `pgextwin verify DIR --json` succeeds, treat `DIR` as read-only and include it in your FIM integrity baseline.
3. **CLI binary path**: Monitor the directory where `pgextwin.exe` is placed so unauthorized replacement of the CLI executable triggers an immediate FIM alert.

## 4. Establishing and Refreshing a Baseline

Use a repeatable sequence whenever a new extension bundle is staged:

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_batch01 --json
pgextwin verify C:\pgextwin-staging\pg17_x64_batch01 --json
```

After `pgextwin verify` reports a valid staging directory, capture the FIM file baseline for `C:\pgextwin-staging\pg17_x64_batch01` and archive the JSON output from `pgextwin verify DIR --json` alongside your change ticket (`{{CHANGE_TICKET_SYSTEM}}`). Because `pgextwin verify DIR` validates the entire directory without an architecture filter, any post-staging alteration to package files, receipts, or feed proofs will be caught by both FIM and `pgextwin verify`.

## 5. Investigating FIM Drift and Re-Verifying

When your FIM agent flags an unexpected file creation, modification, or deletion inside a sealed staging folder:

1. Quarantine the affected staging folder and block downstream deployment.
2. Run `pgextwin verify DIR --json` against the flagged folder to check cryptographic and receipt integrity.
3. Compare the current directory listing against your archived verification JSON and FIM baseline record.
4. Never repair a drifted staging folder in place; stage into a brand-new `--output DIR` folder after identifying the root cause.

## 6. Operational Checklist

- Confirm `pgextwin --version` matches the approved CLI binary recorded in your FIM baseline.
- Keep each staging batch in a uniquely named brand-new `--output DIR` folder.
- Apply read-only NTFS permissions to sealed staging folders before registering them in FIM.
- Record `pgextwin verify DIR --json` output as part of every baseline update and periodic audit.
