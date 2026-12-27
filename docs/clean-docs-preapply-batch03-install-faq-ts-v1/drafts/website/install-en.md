# Installation Guide — pgextwin (Windows)

> Bilingual pair: [日本語 (`install-ja.md`)](install-ja.md) | Docs Hub: `docs-hub-en.md` (web slug undetermined: `{{SITE_BASE_URL}}`)  
> Pre-application draft sourced from PR `#1319` (`e707f34676e870b7c93085ada1f987dd0205c68d`), grounded in `tools/registry-v1/README.md` (`74edabec2c13`). Phase B `0/2` maintained.

## 1. Prerequisites

- **OS**: Windows (`x64` for central PostgreSQL extension builds; CLI also supports `--arch x86|all` filtering)
- **PostgreSQL**: Installed PostgreSQL `15`, `16`, `17`, `18`, or `19`
- **CLI**: `pgextwin.exe` (`{{CLI_RELEASE_TAG}}`) obtained from `{{CLI_EXE_URL}}` and verified against SHA-256 `{{CLI_SHA256}}` (all undetermined until release). Confirm locally with `pgextwin --version`.

## 2. Step 1: Discover Matching Packages

List extensions for your PostgreSQL major version (for example, PostgreSQL `17`):

```powershell
pgextwin list --pg 17 --arch x64
```

You can filter by `--query TEXT`, `--origin central|external|standalone|all`, `--category extensions|spatial|tools|drivers`, or output JSON with `--json`. Run `pgextwin list --help` to confirm all supported flags.

## 3. Step 2: Download Verified Archives

Download a single PostgreSQL-bound extension into a **brand-new folder name** inside an existing parent directory (ASCII letters, digits, `-`, `_` only; avoid Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`):

```powershell
pgextwin download postgis --pg 17 --arch x64 --output .\pgextwin_pg17
```

Or download a bulk selection (bulk `--all` requires explicit `--origin` and `--arch`; `standalone` tools are included only when no numeric `--pg MAJOR` is selected):

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output .\pgextwin_central_pg17
```

`pgextwin` is strictly non-invasive: it never modifies your PostgreSQL installation, Windows services, the Windows Registry, external configuration files, or custom `PGEXTWIN_*` environment variables. It writes the completion receipt and signed `pgextwin.catalog.feed/v1` proof into `--output DIR` only when the entire selection succeeds.

## 4. Step 3: Verify the Staged Directory Offline

Verify all downloaded files, receipts, and signed feed proofs before copying anything into PostgreSQL:

```powershell
pgextwin verify .\pgextwin_pg17 --json
```

`pgextwin verify DIR` validates the entire directory with no architecture filter and requires no network connection.

## 5. Step 4: Deploy to PostgreSQL and Enable

1. Review the package's README, license files, and third-party notices inside the verified archive.
2. Copy the extension files (`lib\`, `share\extension\`, etc.) into your matching PostgreSQL installation directory (restart PostgreSQL if the extension requires `shared_preload_libraries`).
3. Connect with `psql` and run `CREATE EXTENSION <extension_name>;`.

## 6. Related Documentation

- **FAQ & Troubleshooting**: [faq-en.md](faq-en.md), [troubleshooting-en.md](troubleshooting-en.md)
- **Detailed CLI Guides**: `download-en.md`, `verify-en.md`, `upgrade-uninstall-en.md` (`#1326`), `quickstart-en.md` (`#1327`), `cli-reference-en.md` (`#1331`)
- **Repository & Support**: `README.md` (`#1375`), `website-copy-en.md`, `SUPPORT.md` (`#1378`), `docs-hub-en.md` (`#1374`)
