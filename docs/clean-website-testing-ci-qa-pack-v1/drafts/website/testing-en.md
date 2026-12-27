# Testing Guide

How to test PostgreSQL extensions acquired with `pgextwin` CLI 1.0 (`{{CLI_RELEASE_VERSION}}`) in an isolated Windows staging environment before promoting to production.

> **Scope Reminder:** `pgextwin` downloads and verifies package files only; it never runs SQL tests or modifies PostgreSQL instances automatically.

## 1. Stage and Verify in Isolation

Download the exact PostgreSQL major version (`15`–`19`) and architecture (`x64`/`x86`) into a brand-new ASCII `--output DIR` folder, then verify the entire folder:

```powershell
pgextwin download NAME --pg 17 --arch x64 --output test_pg17_x64
pgextwin verify test_pg17_x64 --json
```

Confirm that `pgextwin verify` exits zero before copying any file into a test PostgreSQL instance.

## 2. Run Functional and Lifecycle Smoke Tests

1. Deploy the verified DLL, `.control`, and `.sql` files manually into a dedicated non-production Windows PostgreSQL installation (see Install Guide: `{{INSTALL_GUIDE_URL}}`).
2. Create a disposable test database and verify activation:
   ```sql
   CREATE EXTENSION <extension_name>;
   SELECT extname, extversion FROM pg_extension WHERE extname = '<extension_name>';
   ```
3. Run representative application queries and verify clean removal (`DROP EXTENSION <extension_name>;`) before approving the package for production deployment (see CI Guide: `{{WEBSITE_CI_EN_URL}}`).
