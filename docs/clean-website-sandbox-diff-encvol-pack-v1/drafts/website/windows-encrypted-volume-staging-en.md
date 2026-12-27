# Windows BitLocker & EFS Encrypted Volume Staging Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Scope

Regulated Windows environments frequently mandate encryption at rest for staging servers, removable transfer drives, and administrator laptops. This guide explains how `pgextwin` behaves on BitLocker-encrypted volumes versus NTFS Encrypting File System (EFS) folders, and how to prevent handoff failures when moving verified staging directories across hosts or accounts.

## 2. BitLocker Volume Encryption vs. NTFS EFS

`pgextwin` writes standard files into the explicit `--output DIR` you pass and relies on no external configuration files, Windows Registry keys, or custom `PGEXTWIN_*` environment variables. However, the two Windows encryption mechanisms behave very differently during multi-user handoff:

- **BitLocker (volume-level encryption)**: Transparent to `pgextwin` once the volume is unlocked. Any authorized Windows account with NTFS read permission on the unlocked volume can run `pgextwin verify DIR --json` and read the staged packages, completion receipt, and signed `pgextwin.catalog.feed/v1` proof.
- **NTFS EFS (file/folder-level per-user encryption)**: Files written into an EFS-encrypted parent directory are encrypted under the staging user's personal EFS certificate. If a different service account or DBA attempts to run `pgextwin verify DIR` or copy those files on the same host, access fails unless that account's certificate was explicitly added.

For team staging and automated handoff, prefer **BitLocker** (volume-level encryption) over per-user **EFS** on shared staging roots.

## 3. Staging onto an Unlocked BitLocker Volume

Verify the target volume is unlocked and mounted before creating a brand-new `--output DIR` inside an existing parent directory (ASCII letters, digits, `-`, `_` only; avoid Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`):

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output E:\bitlocker_stage\pg17_x64_batch01 --json
pgextwin verify E:\bitlocker_stage\pg17_x64_batch01 --json
```

When staging bulk selections with `pgextwin download --all`, pass explicit `--origin` and `--arch` flags; remember that `standalone` items are included only when no numeric `--pg MAJOR` (`15`–`19`) is selected.

## 4. Detecting Accidental EFS Inheritance Before Handoff

If a workstation policy or user profile enables EFS on a staging root, staged files may inherit encryption silently. Before handing off a staging directory to another operator or server:

1. Check folder attributes (for example, via Windows `cipher /c` on the staging directory) to confirm whether EFS encryption is active.
2. If EFS was applied unintentionally, do not modify files in place inside a sealed staging directory; instead, re-stage into a brand-new `--output DIR` on a non-EFS, BitLocker-protected volume.

## 5. Removable BitLocker-To-Go Media Transfers

When transporting verified staging directories on BitLocker-To-Go encrypted USB drives for offline sites (`{{OFFLINE_TRANSFER_POLICY}}`):

1. Run `pgextwin verify DIR --json` on the source host before copying to the encrypted drive.
2. Copy the complete `DIR` (packages, completion receipt, and signed `pgextwin.catalog.feed/v1` proof) onto the unlocked BitLocker-To-Go drive.
3. After unlocking the drive on the destination host, run `pgextwin verify DIR --json` again (which validates the entire directory without an architecture filter) before any downstream PostgreSQL deployment.

## 6. Operational Checklist

- Prefer BitLocker volume encryption over per-user NTFS EFS for shared `pgextwin` staging roots.
- Confirm the encrypted volume is unlocked and has sufficient free space before running `pgextwin download`.
- Re-run `pgextwin verify DIR --json` after every cross-volume or removable-media transfer.
- Use `pgextwin COMMAND --help` whenever operators need to confirm CLI syntax offline.
