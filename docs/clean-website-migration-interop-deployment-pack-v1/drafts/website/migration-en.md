# Migration Guide

This guide covers planning and staging PostgreSQL extension binaries when migrating across PostgreSQL major versions (`15`–`19`) or moving existing manual Windows deployments onto `pgextwin`-verified packages (`{{CLI_RELEASE_VERSION}}`).

> **Non-Invasive Boundary:** `pgextwin` never runs `pg_upgrade`, never edits `postgresql.conf`, and never alters databases. It downloads and verifies target-version files so your migration remains deterministic and auditable.

## 1. Inventory Current Extensions

Before upgrading or migrating a PostgreSQL cluster, record all installed extensions and versions in every database:

```sql
SELECT extname, extversion FROM pg_extension ORDER BY extname;
```

Also note any extensions configured in `shared_preload_libraries`.

## 2. Check Target-Major Availability

Query the `pgextwin` catalog for your target PostgreSQL major version (`15`–`19`) and architecture (`x64` or `x86`):

```powershell
pgextwin list --pg TARGET_MAJOR --arch x64
```

## 3. Stage & Verify Target Binaries Before Migration

Download each required package (or a bulk selection) into a **new** ASCII `--output DIR` folder and verify the entire directory before touching the target PostgreSQL installation:

```powershell
pgextwin download NAME --pg TARGET_MAJOR --arch x64 --output migrate_pgTARGET
pgextwin verify migrate_pgTARGET
```

## 4. Execute Migration & Post-Migration SQL Checks

1. Deploy the verified target-major DLL, `.control`, and `.sql` files into the new PostgreSQL major installation directory (see Deployment Guide: `{{WEBSITE_DEPLOYMENT_EN_URL}}`).
2. Run your chosen PostgreSQL migration workflow (`pg_upgrade` or logical `pg_dump` / `pg_restore`).
3. Run `ALTER EXTENSION <name> UPDATE;` in migrated databases where a newer extension script version is available (see Upgrade & Uninstall Guide: `{{UPGRADE_UNINSTALL_GUIDE_URL}}`).
