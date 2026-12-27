# Windows PostgreSQL Installation Layout Mapping

Last updated: {{LAST_UPDATED_DATE}}

Windows environments host PostgreSQL in several different directory layouts—from standard Windows installer paths to portable ZIP extractions and side-by-side multi-major installations. This guide explains how `pgextwin`'s staging model maps cleanly onto any of these layouts without touching your PostgreSQL directories automatically.

## Why `pgextwin` Never Writes Directly Into PostgreSQL Folders

`pgextwin` is intentionally non-invasive:

- No command installs, upgrades, or uninstalls files into `Program Files\PostgreSQL\<MAJOR>` or any custom PostgreSQL root.
- `--output DIR` always requires a brand-new folder name (ASCII letters, digits, `-`, `_`; no Windows reserved device names) inside an existing parent directory.
- Every download writes a completion receipt and signed catalog feed proof (`pgextwin.catalog.feed/v1`) into `DIR` only when the entire selection succeeds.

Because `pgextwin` separates **verified acquisition** from **host installation**, you can use the exact same CLI workflow regardless of how PostgreSQL was installed on Windows.

## Matching Staging Selections to Your Target Layout

Before staging artifacts for a given PostgreSQL installation, confirm three properties of your target instance:

1. **PostgreSQL major version** (`15`–`19`) → pass to `--pg MAJOR` for PostgreSQL-bound extensions.
2. **Server binary architecture** (`x64` or `x86`) → pass to `--arch`.
3. **Standalone tools** → stage separately without a numeric `--pg MAJOR`, because `standalone` entries are included only when no numeric major version is selected.

```powershell
pgextwin list --origin central --pg 17 --arch x64
pgextwin download --all --origin central --pg 17 --arch x64 --output .\stage-pg17-x64
pgextwin verify .\stage-pg17-x64
```

## Mapping Verified Directories Across Side-by-Side Installations

If a single Windows host runs multiple PostgreSQL majors (for example PostgreSQL 16 and PostgreSQL 17 side by side) or mixes installer-based and portable ZIP layouts:

- Keep one dedicated staging directory per `(pg_major, arch)` combination so binaries for different majors are never mixed.
- Re-run `pgextwin verify DIR` before copying files into each target PostgreSQL root directory (`lib`, `share\extension`, `bin`, etc., according to your PostgreSQL distribution's layout).
- Keep `standalone` tools in their own neutral tools directory rather than inside a single PostgreSQL major's installation folder.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
