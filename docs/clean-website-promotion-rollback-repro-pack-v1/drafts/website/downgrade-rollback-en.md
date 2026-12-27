# Downgrade & Rollback Procedures

Last updated: {{LAST_UPDATED_DATE}}

This guide explains how to prepare for and execute a clean rollback when reverting PostgreSQL extension binaries on Windows, respecting the non-invasive boundaries of `pgextwin`.

## Scope Boundary: What `pgextwin` Does and Does Not Change

`pgextwin` is strictly a catalog lookup, download, and verification CLI:

- It **does not** install, upgrade, downgrade, or uninstall binaries on your system.
- It **does not** modify PostgreSQL configuration files, service state, or database schemas (`ALTER EXTENSION ...`).
- It **does not** delete or overwrite existing directories (`--output DIR` always requires a brand-new folder name).

Because of this boundary, a safe rollback relies on keeping your previously verified staging directory and pairing artifact restoration with your database backup and extension-management procedures.

## Preparing a Rollback Baseline Before Every Change

Before replacing any extension binaries on a Windows host:

1. Preserve the previously verified `pgextwin` staging directory (complete with its completion receipt and signed feed proof) in a read-only archive location.
2. Take a verified PostgreSQL backup and record the installed extension versions in your target databases before beginning the maintenance window.
3. Stage the candidate replacement in a **new** `--output DIR` and validate it with `pgextwin verify DIR`:

```powershell
pgextwin verify .\stage-previous-known-good
pgextwin verify .\stage-new-candidate
```

## Executing an Artifact Rollback

If an issue is discovered after deploying a newly staged bundle:

1. Stop or drain the affected PostgreSQL service according to your organization's maintenance runbook.
2. Re-verify the archived known-good staging directory before restoring any files:

```powershell
pgextwin verify .\stage-previous-known-good --json
```

3. Restore the known-good extension binaries from `.\stage-previous-known-good` using your deployment procedure.
4. Reconcile database-side extension state (and restore from your pre-change PostgreSQL backup if any schema-level upgrade script ran) before reopening application traffic.

## Rolling Back the `pgextwin` CLI Binary Itself

Because `pgextwin` requires no external config files or custom `PGEXTWIN_*` environment variables, rolling back the CLI executable consists of replacing the binary with your previously archived release executable from {{DOWNLOAD_PAGE_URL}} and confirming its version:

```powershell
pgextwin --version
```

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Release notes: {{RELEASE_NOTES_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
