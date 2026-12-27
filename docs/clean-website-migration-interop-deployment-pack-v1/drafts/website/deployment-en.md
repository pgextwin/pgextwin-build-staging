# Deployment Guide

Operational practices for deploying verified `pgextwin` packages (`{{CLI_RELEASE_VERSION}}`) onto staging and production Windows PostgreSQL servers.

> **Reminder:** `pgextwin` stops at a verified local folder. File placement, service restarts, and SQL activation are always executed under administrator change control.

## 1. Separate Staging Acquisition From Production Hosts

1. Acquire packages on a build/staging workstation into a brand-new ASCII `--output DIR` folder (ASCII letters/digits, `-`, `_`; no Windows reserved device names):
   ```powershell
   pgextwin download --all --origin central --pg 17 --arch x64 --output deploy_pg17_x64
   pgextwin verify deploy_pg17_x64 --json
   ```
2. Remember that `pgextwin` writes the receipt and signed feed proof into `DIR` **only when the full selection succeeds**. Treat a passing `pgextwin verify DIR` run as a mandatory gate before transferring artifacts.

## 2. Controlled Deployment on Target Windows Servers

1. Back up target databases and preserve the previous verified extension folder for rollback.
2. Re-run `pgextwin verify deploy_pg17_x64` on the target server after transfer.
3. Schedule a maintenance window if replacing loaded DLLs: stop the PostgreSQL Windows service, copy verified DLL, `.control`, and `.sql` files into the PostgreSQL installation directory (`lib` and `share\extension`), update `shared_preload_libraries` only when required by the extension, and start the service.
4. Enable or update extensions explicitly with `CREATE EXTENSION` or `ALTER EXTENSION ... UPDATE;`.

See also: Install Guide (`{{INSTALL_GUIDE_URL}}`) and Verify Guide (`{{VERIFY_GUIDE_URL}}`).
