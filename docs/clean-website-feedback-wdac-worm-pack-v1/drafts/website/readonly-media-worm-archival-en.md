# Read-Only Media (ISO / WORM) Archival & Offline Verification Guide

Last updated: {{LAST_UPDATED_DATE}}

When archiving verified PostgreSQL extension bundles for long-term reproducibility or regulated change records, teams frequently store them on read-only media such as ISO images, WORM (Write-Once-Read-Many) storage, or write-protected removable media. This guide describes how to archive and verify `pgextwin` bundles cleanly.

## Mastering an Immutable Archive From a Verified Staging Folder

1. Stage and verify locally on NTFS using a brand-new ASCII `--output DIR` (no Windows reserved device names):

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\pgextwin-stage\archive-pg17-x64-01
pgextwin verify C:\pgextwin-stage\archive-pg17-x64-01 --json
```

2. Master the entire `archive-pg17-x64-01` directory—including every downloaded file, the completion receipt, and the signed catalog feed proof (`pgextwin.catalog.feed/v1`)—into your ISO image or WORM bucket without adding, removing, or renaming any files.
3. Archive the matching `pgextwin.exe` release binary (from {{DOWNLOAD_PAGE_URL}}) and its `pgextwin --version` record alongside the bundle so future verification does not depend on external downloads.

## Verifying Directly Against a Read-Only Mount

`pgextwin verify DIR` performs read-only validation of the entire directory with no architecture filter and no network access. Once your ISO is mounted (for example on `E:\`) or your read-only archive is attached, run:

```powershell
pgextwin verify E:\archive-pg17-x64-01 --json
```

Because `pgextwin verify` does not write into `DIR`, verification succeeds cleanly on read-only media and confirms zero bit-rot or media corruption before files are copied onto a target host.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
