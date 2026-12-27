# Windows NTFS, ReFS & exFAT Staging Filesystem Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Scope

Windows staging hosts and removable transfer drives commonly use NTFS, ReFS (Resilient File System), exFAT, or legacy FAT32 volumes. This guide explains how filesystem capabilities affect `pgextwin` staging directories, access controls, and offline verification workflows.

## 2. Filesystem Comparison for pgextwin Staging

`pgextwin` writes standard files into a brand-new `--output DIR` inside an existing parent directory and requires no external configuration files, Windows Registry keys, or custom `PGEXTWIN_*` environment variables. Choosing the right underlying filesystem still matters for operational reliability:

| Filesystem | NTFS ACLs | Large File Support | Recommended Role |
| --- | --- | --- | --- |
| **NTFS** | Yes | Yes | Primary choice for local staging hosts, bastion servers, and team handoff shares |
| **ReFS** | Yes | Yes | Well suited for Windows Server archival staging pools with storage resiliency |
| **exFAT** | No | Yes | Acceptable for temporary removable USB transfers; pair with offline `pgextwin verify` |
| **FAT32** | No | 4 GiB limit | Avoid for bulk staging or large archives due to file-size limits and lack of ACLs |

## 3. Path and Naming Rules Across All Windows Filesystems

Regardless of whether the target volume is NTFS, ReFS, or exFAT, `pgextwin download` enforces the same portable folder naming discipline on `--output DIR`:

- Must be a **brand-new folder name** inside an existing parent directory.
- Use only ASCII letters, digits, hyphens (`-`), and underscores (`_`).
- Never use Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`).

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output D:\ntfs_stage\pg17_x64_batch01 --json
pgextwin verify D:\ntfs_stage\pg17_x64_batch01 --json
```

When staging bulk selections with `pgextwin download --all`, pass explicit `--origin` and `--arch` flags; remember that `standalone` tools are included only when no numeric `--pg MAJOR` (`15`–`19`) is selected.

## 4. Handling ACL Loss on exFAT Removable Drives

Because exFAT does not store NTFS Access Control Lists (ACLs), copying a verified staging folder onto an exFAT USB stick strips read-only NTFS permissions:

1. Always complete `pgextwin download` and initial `pgextwin verify DIR --json` on an NTFS or ReFS volume first.
2. Copy the complete `DIR` (downloaded packages, completion receipt, and signed `pgextwin.catalog.feed/v1` proof) onto the exFAT transfer drive.
3. On the destination Windows host, copy `DIR` onto an NTFS or ReFS volume, re-apply read-only NTFS ACLs, and run `pgextwin verify DIR --json` again before deployment.

## 5. Verifying Across Filesystem Copies

`pgextwin verify DIR --json` validates the entire directory with no architecture filter and checks cryptographic integrity against the completion receipt and signed `pgextwin.catalog.feed/v1` proof. Running `pgextwin verify` immediately after every copy across filesystems catches silent truncation, antivirus interference, or incomplete transfers.

## 6. Operational Checklist

- Prefer NTFS or ReFS for permanent and shared `pgextwin` staging roots.
- Avoid FAT32 for staging directories or bulk `--all` downloads.
- Re-run `pgextwin verify DIR --json` after every transfer involving exFAT removable media.
- Use `pgextwin COMMAND --help` whenever operators need to confirm CLI syntax offline.
