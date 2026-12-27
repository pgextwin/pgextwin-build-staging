# Backup Guide

How to back up extension artifacts and metadata alongside your PostgreSQL database backups on Windows when using `pgextwin` (`{{CLI_RELEASE_VERSION}}`).

> **Scope Reminder:** `pgextwin` does not run `pg_dump` or `pg_basebackup` and never touches PostgreSQL data directories. Always use standard PostgreSQL backup tooling for database contents.

## 1. Archive Verified Extension Folders Together With Backups

PostgreSQL database backups (`pg_dump`, `pg_basebackup`, WAL archives) preserve database objects and data, not extension DLLs installed under the PostgreSQL program directory. Alongside your database backups, archive:

1. **Extension inventory** from every database:
   ```sql
   SELECT extname, extversion FROM pg_extension ORDER BY extname;
   ```
2. **Configuration files**: `postgresql.conf` (including `shared_preload_libraries`) and `postgresql.auto.conf`.
3. **The verified `pgextwin` output folder (`--output DIR`)**: Keep the full directory produced by `pgextwin download`, including the **receipt** and **signed feed proof** written on a completed download.

## 2. Periodically Re-Verify Archived Folders Offline

Run `pgextwin verify DIR [--json]` periodically on archived extension folders to confirm that stored binaries have not degraded or been altered:

```powershell
pgextwin verify archived_pg17_x64 --json
```

`pgextwin verify DIR` checks the entire directory with no architecture filter and never modifies the archived files. See also: Recovery Guide (`{{WEBSITE_RECOVERY_EN_URL}}`) and Verify Guide (`{{VERIFY_GUIDE_URL}}`).
