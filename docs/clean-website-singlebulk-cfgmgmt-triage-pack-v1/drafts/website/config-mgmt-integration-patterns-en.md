# Idempotent Configuration Management Integration (Ansible / DSC / Chef / Puppet)

Last updated: {{LAST_UPDATED_DATE}}

Configuration management tools converge Windows hosts repeatedly on a schedule. Because `pgextwin download` always requires a brand-new `--output DIR`, invoking `download` unconditionally on every convergence run will fail on the second pass. This guide explains how to keep convergence idempotent.

## The Idempotent Guard Pattern

Pair each target catalog snapshot with a distinct versioned ASCII directory name (for example `C:\pgextwin-bundles\pg17-x64-rel01`), and gate execution on `pgextwin verify DIR`:

1. **Test / Check step**: Check whether `C:\pgextwin-bundles\pg17-x64-rel01` already exists and whether `pgextwin verify C:\pgextwin-bundles\pg17-x64-rel01 --json` exits cleanly.
2. **Converge step (only if absent)**: Copy the pre-verified immutable bundle from your internal artifact store (recommended for fleet uniformity), or run `pgextwin download` into the new directory if the host is an intake node.
3. **Post-check step**: Always run `pgextwin verify C:\pgextwin-bundles\pg17-x64-rel01` after staging or copying to confirm the completion receipt and signed feed proof (`pgextwin.catalog.feed/v1`) are intact.

```powershell
if (Test-Path C:\pgextwin-bundles\pg17-x64-rel01) {
    pgextwin verify C:\pgextwin-bundles\pg17-x64-rel01 --json
} else {
    pgextwin download --all --origin central --pg 17 --arch x64 --output C:\pgextwin-bundles\pg17-x64-rel01 --json
    pgextwin verify C:\pgextwin-bundles\pg17-x64-rel01 --json
}
```

## Avoiding Drift Across Convergence Runs

- Never delete and re-download into the same folder on every run; advance the directory identifier (for example `pg17-x64-rel02`) only when intentionally promoting a new approved bundle.
- Keep `pgextwin` strictly focused on staging and verification; manage PostgreSQL service restarts and `CREATE EXTENSION` changes in separate maintenance-window playbooks.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
