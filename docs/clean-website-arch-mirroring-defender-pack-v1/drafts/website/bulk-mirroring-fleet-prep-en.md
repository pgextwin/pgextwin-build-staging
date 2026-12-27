# Bulk Mirroring & Fleet Distribution Preparation

Last updated: {{LAST_UPDATED_DATE}}

Teams operating multiple Windows PostgreSQL servers often prefer to download and verify extension binaries once on a staging host, then distribute the verified directory through internal software management tools. This guide describes how to prepare bulk staging directories with `pgextwin`.

## Designing Your Selection Scope

`pgextwin download --all` requires both `--origin` and `--arch` to be specified explicitly, and supports scoping by `--pg` and `--category`:

- `--origin`: `central`, `external`, `standalone`, or `all`
- `--pg`: numeric major (`15`–`19`) or `all`
- `--arch`: `x64`, `x86`, or `all`
- `--category`: `extensions`, `spatial`, `tools`, or `drivers`

Always run a dry-run preview with `pgextwin list` using the exact same filter flags first so you know which artifacts will be staged:

```powershell
pgextwin list --origin central --pg 17 --arch x64 --category extensions --json
```

## Staging a Bulk Mirror Directory

Pass a brand-new directory path to `--output DIR` inside an existing parent directory. Use only ASCII letters, digits, `-`, and `_` for the folder name, and avoid Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`):

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output .\mirror-pg17-x64-extensions
```

Every downloaded file is transferred and rechecked against its original bytes. The completion receipt and signed feed proof (`pgextwin.catalog.feed/v1`) are written into `DIR` only when the entire selection succeeds. If any item fails, treat the directory as incomplete and stage into a fresh directory after resolving the cause.

## Verifying Before Internal Distribution

Before copying or packaging the staging directory for fleet distribution, run `pgextwin verify DIR` on the staging host:

```powershell
pgextwin verify .\mirror-pg17-x64-extensions
pgextwin verify .\mirror-pg17-x64-extensions --json
```

`pgextwin verify DIR` checks the entire directory with no architecture filter and confirms that every file matches the recorded receipt and signed feed proof.

## Handing Off to Fleet Deployment Tools

`pgextwin` is strictly non-invasive: it never installs, upgrades, or uninstalls software, never edits PostgreSQL configuration or databases, and does not read external config files or custom `PGEXTWIN_*` environment variables.

To distribute across multiple hosts:

1. Archive or replicate the verified staging directory as a read-only release bundle (preserving the receipt and signed feed proof alongside the downloaded files).
2. Re-run `pgextwin verify DIR` on a target host (or inside your deployment pipeline) after file transfer to confirm zero transport corruption.
3. Apply your organization's standard PostgreSQL extension deployment procedure during your maintenance window.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
