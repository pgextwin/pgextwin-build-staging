# Classroom, Lab & Training Workshop Playbook

Last updated: {{LAST_UPDATED_DATE}}

When running a PostgreSQL workshop, university lab, or corporate DBA training session on Windows, having dozens of student machines download extension binaries simultaneously can saturate classroom Wi-Fi or trigger rate limits. This playbook shows how instructors can pre-stage and verify one shared bundle ahead of time.

## Pre-Staging a Workshop Bundle Before Class

On the instructor machine, inspect the exact set of extensions needed for the curriculum and stage them into a brand-new `--output DIR` (ASCII letters, digits, `-`, `_`; no Windows reserved device names):

```powershell
pgextwin list --origin central --pg 17 --arch x64 --category extensions
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output .\workshop-pg17-x64
```

Immediately validate the staged directory so you know the completion receipt and signed catalog feed proof (`pgextwin.catalog.feed/v1`) are present and intact:

```powershell
pgextwin verify .\workshop-pg17-x64
```

## Distributing to Lab Machines Without External Bandwidth

Copy the verified `.\workshop-pg17-x64` directory—along with the `pgextwin` CLI binary obtained from {{DOWNLOAD_PAGE_URL}}—onto your classroom file share, lab VM golden image, or USB distribution media. Keep all files inside the staged directory unmodified so verification succeeds on every student workstation.

## Hands-On Verification Exercise for Students

At the start of the lab, have each participant run `pgextwin verify` locally against their copied folder:

```powershell
pgextwin --version
pgextwin verify .\workshop-pg17-x64 --json
```

This introduces students to supply-chain verification on Windows without requiring outbound internet access during class. Because `pgextwin` never modifies PostgreSQL or installs software automatically, instructors retain full control over when and how students deploy extensions into their lab databases.

## Resetting Between Cohorts

Between classes or cohorts, simply remove the temporary lab directory or revert the lab VM snapshot. If you need updated extensions for a new semester, stage into a fresh `--output DIR` (such as `.\workshop-pg17-x64-term2`) and verify it before updating the golden image.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
