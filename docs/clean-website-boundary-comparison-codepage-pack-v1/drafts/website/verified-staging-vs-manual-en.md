# Why `pgextwin`: Verified Staging vs. Manual Binary Downloads

Last updated: {{LAST_UPDATED_DATE}}

Many Windows PostgreSQL teams start by downloading extension ZIP archives manually from individual websites or release pages. This guide contrasts manual ad-hoc downloads with `pgextwin`'s signed-catalog staging workflow.

## Discovery & Consistency Across PostgreSQL Majors

- **Manual downloads**: Operators search separate upstream pages to confirm whether a build exists for PostgreSQL `15`–`19` and `x64` vs `x86`, and track URLs manually.
- **`pgextwin` workflow**: `pgextwin list` queries a unified signed catalog feed (`pgextwin.catalog.feed/v1`) with deterministic filters (`--query`, `--origin`, `--pg`, `--arch`, `--category`) and optional `--json` output.

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json
```

## Integrity Verification & Atomic Receipts

- **Manual downloads**: Checksum formats vary across projects, some archives omit published digests, and partial downloads can silently remain in a shared folder.
- **`pgextwin` workflow**: `pgextwin download` transfers and rechecks original bytes and writes the completion receipt and signed catalog feed proof into a brand-new `--output DIR` only when the entire selection succeeds. Later—even offline—any host can validate the entire folder with:

```powershell
pgextwin verify .\stage-pg17-x64
```

## Safe Separation From Live PostgreSQL Servers

Both manual ZIP staging and `pgextwin` avoid mutating PostgreSQL automatically, but `pgextwin` enforces safety guardrails by design:

- No command installs, upgrades, or uninstalls software or touches PostgreSQL databases.
- `--output DIR` rejects existing directories and Windows reserved device names, preventing accidental overwrites.
- No external configuration files or custom `PGEXTWIN_*` environment variables are needed, keeping every run self-contained and reproducible.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
