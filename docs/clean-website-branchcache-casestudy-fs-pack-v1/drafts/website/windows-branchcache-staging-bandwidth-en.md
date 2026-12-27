# Windows Delivery Optimization & BranchCache Staging Bandwidth Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Scope

Organizations operating PostgreSQL on Windows across multiple branch offices often face narrow WAN links. This guide explains how `pgextwin` interacts with Windows bandwidth technologies—specifically Windows Delivery Optimization and Windows BranchCache—and how to avoid redundant internet downloads across remote sites.

## 2. Boundary Clarification: What pgextwin Does and Does Not Use

- **No native Delivery Optimization integration**: `pgextwin` is a standalone CLI executable that fetches catalog data and packages directly over standard HTTPS; it does not invoke Windows Update Delivery Optimization peer-to-peer services, install background daemons, or rely on custom `PGEXTWIN_*` environment variables.
- **No external bandwidth config files**: `pgextwin` reads no external configuration files and requires no Windows Registry changes.
- **BranchCache operates at the Windows OS transport layer**: Once you stage and verify a directory on a central hub server, Windows BranchCache (in Distributed Cache or Hosted Cache mode) can accelerate subsequent SMB or internal HTTP transfers of those verified files to branch offices transparently.

## 3. Central-Hub Staging Pattern for WAN-Constrained Sites

Instead of running `pgextwin download` independently on every branch server, stage once at headquarters into a brand-new `--output DIR` (ASCII letters, digits, `-`, `_`; no Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`) inside an existing parent directory:

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output D:\hub_stage\pg17_x64_20261227 --json
pgextwin verify D:\hub_stage\pg17_x64_20261227 --json
```

When using `pgextwin download --all`, always specify explicit `--origin` and `--arch` flags, and remember that `standalone` tools are included only when no numeric `--pg MAJOR` (`15`–`19`) is selected.

## 4. Publishing Verified Directories Over BranchCache-Enabled Shares

1. Confirm `pgextwin verify DIR --json` succeeds on the central hub before exposing `DIR` on a read-only BranchCache-enabled SMB share or internal HTTP mirror (`{{INTERNAL_SHARE_POLICY}}`).
2. Keep the entire staged directory—including the completion receipt and signed `pgextwin.catalog.feed/v1` proof—intact and read-only so BranchCache content hashes remain stable across branch clients.
3. Avoid modifying files in place; publish every new release cycle in a brand-new folder name so branch caches never serve stale partial snapshots.

## 5. Branch-Site Verification After Cached Retrieval

After a branch office server retrieves the staged folder over a BranchCache-enabled share or WAN link, run offline verification locally before any PostgreSQL deployment:

```powershell
pgextwin verify C:\branch_stage\pg17_x64_20261227 --json
```

Because `pgextwin verify DIR` validates the entire directory without an architecture filter and requires no internet access, branch servers confirm cryptographic integrity without consuming WAN bandwidth.

## 6. Bandwidth Planning Checklist

- Stage once at a central hub rather than repeating `pgextwin download` from each branch office.
- Narrow bulk downloads with `--origin`, `--pg`, `--arch`, and `--category` after previewing with `pgextwin list --json`.
- Require `pgextwin verify DIR --json` both at the central hub and at the branch destination.
- Use `pgextwin COMMAND --help` offline at branch sites to inspect supported CLI flags.
