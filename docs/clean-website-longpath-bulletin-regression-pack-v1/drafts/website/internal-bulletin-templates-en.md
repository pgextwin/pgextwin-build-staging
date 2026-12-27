# Internal IT Bulletin & Change-Window Announcement Templates

Last updated: {{LAST_UPDATED_DATE}}

When operations or DBA teams prepare a verified `pgextwin` extension bundle for a scheduled maintenance window, clear internal communication helps application owners and security reviewers verify what is changing. Below are reusable templates grounded in `pgextwin`'s non-invasive staging workflow.

## Pre-Change Staging Readiness Bulletin

Use this template after `pgextwin download` and `pgextwin verify DIR` pass on your intake host:

```text
Subject: [Change Notice] Verified PostgreSQL Extension Staging Bundle Ready (<ENV> / PG <MAJOR> <ARCH>)

- Change Ticket: <TICKET_ID>
- Planned Maintenance Window: <DATE_TIME_TZ>
- Target PostgreSQL Major / Architecture: PG <15-19> / <x64|x86>
- pgextwin CLI Version: <output of `pgextwin --version`>
- Selection Scope: --origin <central|external|standalone|all> --pg <MAJOR|all> --arch <x64|x86|all>
- Verified Staging Directory: <STAGING_FOLDER_NAME>
- Offline Verification Result: PASS (`pgextwin verify <DIR> --json` archived in ticket)
- Boundary Note: `pgextwin` stages and verifies files only; actual PostgreSQL placement and extension activation occur during the approved maintenance window per DBA runbook.
```

## Post-Verification Handoff Note for DBAs

Attach the saved JSON outputs from `pgextwin list --json` and `pgextwin verify DIR --json` so the executing DBA can re-verify the directory on the target host immediately before deployment:

```powershell
pgextwin verify <STAGING_DIR> --json
```

## Keeping Bulletins Accurate

Never include unverified checksums, unconfirmed release dates, or unsupported CLI flags in internal notices. Always copy the exact output of `pgextwin --version` and `pgextwin verify DIR --json` from the actual staging run.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
