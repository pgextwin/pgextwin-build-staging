# Recovery Guide

How to restore verified extension binaries on a rebuilt or recovered Windows PostgreSQL server using `pgextwin` (`{{CLI_RELEASE_VERSION}}`).

## 1. Verify Archived Binaries (or Re-Fetch Cleanly)

Before restoring any database backup that depends on extensions:

1. If you have an archived `pgextwin` folder matching your PostgreSQL major version (`15`–`19`) and architecture (`x64`/`x86`), verify it first:
   ```powershell
   pgextwin verify archived_pg17_x64
   ```
2. If the archive is missing or fails verification, **do not deploy from that folder**. Re-download into a brand-new ASCII `--output DIR` folder (letters, digits, `-`, `_`; no Windows reserved device names) and verify it:
   ```powershell
   pgextwin download NAME --pg 17 --arch x64 --output dr_pg17_x64
   pgextwin verify dr_pg17_x64
   ```

## 2. Deploy Verified Files Before Database Restore

1. Copy the verified DLL, `.control`, and `.sql` files manually into the rebuilt PostgreSQL installation directory (`lib` and `share\extension`) (see Deployment Guide: `{{DEPLOYMENT_GUIDE_URL}}`).
2. Restore `shared_preload_libraries` in `postgresql.conf` before starting the PostgreSQL Windows service.
3. Restore your physical (`pg_basebackup` / PITR) or logical (`pg_restore`) backup.
4. Confirm restored extension state with `SELECT extname, extversion FROM pg_extension ORDER BY extname;`.

Remember: `pgextwin` never installs or modifies PostgreSQL files or databases automatically.
