# Zero-Registry, No-Daemon Windows Footprint Guide

Last updated: {{LAST_UPDATED_DATE}}

Windows server administrators and desktop engineers often need to know exactly what system state a command-line tool modifies. This guide documents `pgextwin`'s minimal, self-contained footprint on Windows.

## What `pgextwin` Does Not Create or Modify

Under the `pgextwin` CLI 1.0 contract:

- **No Windows Registry keys**: `pgextwin` does not require installation entries or custom registry settings.
- **No Windows Services or background daemons**: `pgextwin` runs only when invoked and exits immediately upon completion.
- **No external config files or custom environment variables**: `pgextwin` does not depend on global `%APPDATA%` config files or custom `PGEXTWIN_*` environment variables.
- **No PostgreSQL or database mutations**: No command installs, upgrades, or uninstalls software or alters PostgreSQL installations or databases.

## What `pgextwin` Writes on Disk

When you run `pgextwin download`, files are written **only** inside the brand-new ASCII directory specified by `--output DIR` (including the downloaded artifacts, completion receipt, and signed catalog feed proof `pgextwin.catalog.feed/v1` written upon full selection success). Read-only commands (`pgextwin list`, `pgextwin verify DIR`, `pgextwin --version`, `pgextwin COMMAND --help`) do not modify staging directories.

```powershell
pgextwin --version
pgextwin verify C:\pgextwin-stage\pg17-x64-01 --json
```

## Complete Host Removal

Removing `pgextwin` from a Windows workstation or server requires no uninstaller: simply delete `pgextwin.exe`, remove its folder from `PATH` (if added), and delete any staging directories you no longer need.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
