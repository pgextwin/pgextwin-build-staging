# Two-Person Integrity Review & Separation of Duties Workflow

Last updated: {{LAST_UPDATED_DATE}}

Regulated environments often require two-person ("four-eyes") approval so that the operator who downloads external binaries is not the sole person who approves them for production deployment. `pgextwin`'s offline `verify` command supports this workflow directly.

## Role 1: Acquisition Operator (Intake & Initial Verification)

The acquisition operator stages the requested extensions into a brand-new `--output DIR` (ASCII letters, digits, `-`, `_`; no Windows reserved device names) and records the exact acquisition context:

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json > intake-list-pg17-x64.json
pgextwin download --all --origin central --pg 17 --arch x64 --output .\intake-pg17-x64-01
pgextwin verify .\intake-pg17-x64-01 --json > intake-verify-pg17-x64.json
```

The acquisition operator then places `.\intake-pg17-x64-01` (unmodified, with its completion receipt and signed feed proof `pgextwin.catalog.feed/v1`) into a read-only review share.

## Role 2: Independent Reviewer (Offline Re-Verification)

On a separate read-only review workstation—using an independently verified copy of `pgextwin` from {{DOWNLOAD_PAGE_URL}}—the second reviewer confirms:

1. The CLI version matches the approved version (`pgextwin --version`).
2. The staged directory passes offline verification with zero modifications:

```powershell
pgextwin verify .\intake-pg17-x64-01 --json > review-verify-pg17-x64.json
```

3. The requested `--origin`, `--pg`, `--arch`, and `--category` scope matches the change request before approving release to production DBAs.

## Why Offline `verify` Strengthens Separation of Duties

`pgextwin verify DIR` checks the entire directory with no architecture filter and requires no outbound network access, no external configuration files, and no database connection. The reviewer independently confirms that every byte in the staged directory matches the signed catalog feed proof before deployment is authorized.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
