# Upgrade & Uninstall Guide — pgextwin

- Language: English | [日本語](upgrade-uninstall-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; final website URL/slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1326` (`docs/clean-website-download-verify-upgrade-pack-v1/drafts/website/upgrade-uninstall-en.md`)

> **Important:** Under the verified CLI 1.0 contract (`pgextwin.catalog.feed/v1`), `pgextwin` CLI commands (`list`, `download`, `verify`, `--version`, `COMMAND --help`) never install, upgrade, or uninstall software and never modify your PostgreSQL server or databases. All deployment, SQL migration, and file removal steps below are performed manually by the administrator.

## 1. Upgrading an Extension (Same PostgreSQL Major Version)

1. **Back up your databases** and record currently installed extension versions:
   ```sql
   SELECT extname, extversion FROM pg_extension ORDER BY extname;
   ```
2. **Download and verify** the updated package into a brand-new output folder (see [Download Guide](download-en.md) and [Verify Guide](verify-en.md)):
   ```powershell
   pgextwin download NAME --pg MAJOR --arch x64 --output NEW_DIR
   pgextwin verify NEW_DIR
   ```
3. **Stop PostgreSQL if DLL files are locked**, replace the extension's DLL, `.control`, and `.sql` files in your PostgreSQL installation directory with the verified files from `NEW_DIR`, and restart the PostgreSQL service.
4. **Apply the SQL upgrade** in each database where the extension is installed:
   ```sql
   ALTER EXTENSION <extension_name> UPDATE;
   ```
   (Use `ALTER EXTENSION <extension_name> UPDATE TO '<target_version>';` when an explicit target version is required by the extension.)
5. **Confirm the upgraded version** with `SELECT extname, extversion FROM pg_extension;`.

## 2. Upgrading Across PostgreSQL Major Versions (PG 15–19)

Extension binaries are built per PostgreSQL major version (`15`–`19`; see `VERSIONING_en.md` and `DEPRECATION_en.md`). When migrating to a newer PostgreSQL major version:
- Download packages matching the **target** `--pg MAJOR` and verify the folder with `pgextwin verify DIR`.
- Deploy the verified target-version binaries into the new PostgreSQL major version directory before running `pg_upgrade` or restoring a logical backup (`pg_dump` / `pg_restore`).

## 3. Uninstalling an Extension

1. **Drop the extension** in every database where it is installed:
   ```sql
   DROP EXTENSION <extension_name>;
   ```
   Inspect dependent database objects carefully before considering `CASCADE`.
2. **Clean up `postgresql.conf` if needed**: If the extension was listed in `shared_preload_libraries`, remove its entry and restart the PostgreSQL service so the DLL is no longer loaded.
3. **Remove deployed files**: Manually delete the extension's DLL, `.control`, and `.sql` files from your PostgreSQL installation directory (`lib` and `share\extension`), along with any local staging folders you no longer need.

## 4. Related Documents

- Bilingual pair: [アップグレード・アンインストールガイド (JA)](upgrade-uninstall-ja.md)
- Companion workflow guides: [Download Guide](download-en.md) | [Verify Guide](verify-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `install-en.md` | `faq-en.md` | `troubleshooting-en.md` | `VERSIONING_en.md` | `DEPRECATION_en.md` | `terms-en.md`
