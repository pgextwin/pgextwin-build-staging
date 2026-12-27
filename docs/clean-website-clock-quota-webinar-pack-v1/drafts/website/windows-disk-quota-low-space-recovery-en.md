# Windows Disk Quota, Low-Space & Partial-Run Recovery Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Scope

Corporate Windows workstations and shared staging servers frequently enforce per-user NTFS disk quotas or run tight on volume free space. When a `pgextwin download` run—especially a bulk `pgextwin download --all` batch—hits a quota limit or exhausts disk space mid-transfer, operators need a predictable, safe recovery procedure. This guide explains how `pgextwin` behaves on low-space interruptions and how to recover cleanly.

## 2. Atomic Completion Boundary on Interrupted Runs

`pgextwin` is designed so partial or failed downloads cannot be mistaken for verified staging directories:

- **Receipt written only on full success**: `pgextwin` writes the completion receipt and signed `pgextwin.catalog.feed/v1` proof into `--output DIR` only after the entire requested selection completes successfully.
- **No partial resume in place**: Because `--output DIR` must always be a **brand-new folder name** inside an existing parent directory (ASCII letters, digits, `-`, `_`; no Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`), you cannot overwrite or resume into a failed directory.
- **Zero system side effects**: An interrupted run leaves no Windows Registry entries, no background services, no external config files, and no PostgreSQL changes behind.

## 3. Checking Free Space and NTFS Quotas Before Bulk Downloads

Before launching a download, check both volume free space and any user quota limits on the target drive, and preview the selection with `pgextwin list --json`:

```powershell
Get-PSDrive -Name D | Select-Object Name, Used, Free
fsutil quota query D:
pgextwin list --origin central --pg 17 --arch x64 --category extensions --json
```

When running `pgextwin download --all`, narrow scope explicitly with `--origin`, `--arch`, `--pg` (`15`–`19` or `all`), and `--category` (`extensions`, `spatial`, `tools`, `drivers`) rather than downloading unnecessary packages. Remember that `standalone` tools are included only when no numeric `--pg MAJOR` is selected.

## 4. Diagnosing an Incomplete Staging Directory

If a staging run aborts with a non-zero exit code due to low space or a quota error:

1. Run `pgextwin verify DIR --json` on the aborted folder if you need formal confirmation—it will fail because the completion receipt and signed feed proof are absent or files are incomplete.
2. Never deploy or promote files from an aborted directory into a PostgreSQL host.

## 5. Clean Recovery Steps

1. Delete the aborted staging directory completely to reclaim disk space and quota.
2. Free additional volume space or request a quota adjustment (`{{STORAGE_QUOTA_REQUEST_CHANNEL}}`).
3. Re-run `pgextwin download` into a **brand-new** `--output DIR` folder name, then confirm integrity with `pgextwin verify DIR --json`:

```powershell
pgextwin --version
pgextwin download postgis --origin central --pg 17 --arch x64 --output D:\stage\pg17_x64_retry02 --json
pgextwin verify D:\stage\pg17_x64_retry02 --json
```

`pgextwin verify DIR` validates the entire directory without an architecture filter.

## 6. Operational Checklist

- Verify drive free space and NTFS user quotas before bulk `--all` downloads.
- Treat any directory that fails `pgextwin verify DIR --json` as disposable and delete it completely.
- Always recover by staging into a brand-new `--output DIR` folder name.
- Use `pgextwin COMMAND --help` to confirm filtering flags that reduce download footprint.
