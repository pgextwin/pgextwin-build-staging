# Internal Help Desk & Level-1 Support Triage Guide

Last updated: {{LAST_UPDATED_DATE}}

When an internal IT help desk receives a support ticket mentioning `pgextwin`, a fast four-point triage check separates CLI usage mistakes from network, antivirus, or downstream PostgreSQL issues.

## Four Read-Only Checks to Request First

Ask the requester to share the output of these non-invasive checks (with any private hostnames redacted):

1. **CLI version**: `pgextwin --version`
2. **Exact command line**: Which subcommand (`list`, `download`, or `verify`) and flags (`--origin`, `--pg`, `--arch`, `--category`, `--output`) were used.
3. **Output directory compliance**: Confirm `--output DIR` is a brand-new folder inside an existing parent directory, uses ASCII letters, digits, `-`, and `_` only, and is not a Windows reserved device name (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`).
4. **Offline verification check** (if a folder was already staged):

```powershell
pgextwin verify <STAGING_DIR> --json
```

## Routing Tickets to the Right Team

- **Folder-naming or missing-flag errors** (for example omitting `--origin` or `--arch` on `download --all`, or omitting numeric `--pg MAJOR` on a PostgreSQL-bound `download NAME`): Resolve directly at Level-1 using `pgextwin COMMAND --help`.
- **Network / proxy / antivirus quarantine issues**: Route to IT Networking or Endpoint Security; remind them not to add broad drive exclusions and to re-verify with `pgextwin verify DIR` once resolved.
- **PostgreSQL startup or `CREATE EXTENSION` errors**: Route to the DBA team; note that `pgextwin` never modifies PostgreSQL installations or databases.

## Escalating Outside Your Organization

If a reproducible issue persists with an official binary from {{DOWNLOAD_PAGE_URL}}, escalate via {{SUPPORT_CHANNEL_URL}} with the four read-only check outputs attached.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
