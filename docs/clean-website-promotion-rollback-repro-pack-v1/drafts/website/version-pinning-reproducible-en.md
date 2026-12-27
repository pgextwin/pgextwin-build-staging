# Version Pinning & Reproducible Staging

Last updated: {{LAST_UPDATED_DATE}}

Reproducible operations require knowing exactly which extension artifacts were staged and being able to verify the same bytes later. This guide explains how reproducibility works under the `pgextwin` CLI 1.0 contract.

## Current CLI 1.0 Selection Capabilities

In `pgextwin` CLI 1.0, catalog selection is scoped by explicit filters rather than an individual package-version pin flag:

- `pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]`
- `pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]`
- `pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]`

Because `download` resolves entries from the signed catalog feed (`pgextwin.catalog.feed/v1`) rather than accepting a per-package version flag, running the same `download` command on two different days may fetch updated entries if the catalog feed has been refreshed.

## Achieving Reproducibility Through Verified Snapshots

To pin an exact set of binaries for repeatable builds or regulated deployments, pin the **verified staging directory snapshot** rather than re-running `pgextwin download` at deploy time:

1. Record the exact CLI version:

```powershell
pgextwin --version
```

2. Capture the catalog selection metadata in JSON format before downloading:

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json > catalog-snapshot-pg17-x64.json
```

3. Stage into a brand-new, uniquely named `--output DIR` (ASCII letters, digits, `-`, `_`; no Windows reserved device names):

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output .\pinned-pg17-x64-snapshot
```

4. Verify and archive the entire directory—including the completion receipt and signed feed proof—in your versioned artifact store:

```powershell
pgextwin verify .\pinned-pg17-x64-snapshot --json
```

## Re-Validating a Pinned Snapshot on Any Host

Whenever you unpack the pinned snapshot on a build agent, test VM, or target server, run `pgextwin verify DIR` to confirm the files match the original completion receipt and signed feed proof (`pgextwin.catalog.feed/v1`) without contacting the network:

```powershell
pgextwin verify .\pinned-pg17-x64-snapshot
```

## Avoiding Unintended Drift

- Pin both the `pgextwin` CLI executable version and the archived staging directory together in your release record.
- Never reuse or overwrite an existing `--output DIR`; always create a fresh directory for each new catalog intake.
- Keep `standalone` tools separated from numeric `--pg MAJOR` (`15`–`19`) snapshots, since `standalone` entries are included only when no numeric major version is selected.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Release notes: {{RELEASE_NOTES_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
