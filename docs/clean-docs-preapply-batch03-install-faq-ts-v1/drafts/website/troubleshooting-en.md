# Troubleshooting — pgextwin (Windows)

> Bilingual pair: [日本語 (`troubleshooting-ja.md`)](troubleshooting-ja.md) | Docs Hub: `docs-hub-en.md` (web slug undetermined: `{{SITE_BASE_URL}}`)  
> Pre-application draft sourced from PR `#1319` (`e707f34676e870b7c93085ada1f987dd0205c68d`), grounded in `tools/registry-v1/README.md` (`74edabec2c13`). Phase B `0/2` maintained.

## 1. CLI Download and Verification Issues

### Output folder rejected by `pgextwin download`
- `--output DIR` must point to a **brand-new folder name** inside an **existing parent directory**.
- Use only ASCII letters, digits, hyphens (`-`), and underscores (`_`), and avoid Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`).

### Package not found or selector error (`--pg`, `--arch`, `--origin`)
- A single PostgreSQL-bound extension requires a numeric `--pg MAJOR` (`15`–`19`); `standalone` tools are included only when no numeric `--pg MAJOR` is selected.
- Bulk downloads (`pgextwin download --all`) require explicit `--origin` (`central|external|standalone|all`) and `--arch` (`x64|x86|all`).
- Run `pgextwin list --query <name> --json` or `pgextwin COMMAND --help` to confirm exact package names, origins, and flags.

### `pgextwin verify DIR` fails
- Re-run `pgextwin download` into a **brand-new** output directory; aborted or partial downloads do not write the completion receipt or signed `pgextwin.catalog.feed/v1` proof.
- Confirm that antivirus software or manual edits did not quarantine or modify files inside `DIR` (see Windows Defender guidance in `#1356`, exit codes/diagnostics in `#1347`).
- Remember `pgextwin verify DIR` checks the entire directory with no architecture filter.

## 2. PostgreSQL Loading Issues

### `ERROR: could not load library ...` or missing DLL
- Confirm the downloaded package matches your exact PostgreSQL major version (`15`–`19`) and architecture (`x64`).
- Confirm all bundled dependency DLLs from the verified archive were copied alongside the extension DLL.
- Check whether the extension requires adding its library name to `shared_preload_libraries` in `postgresql.conf` followed by a PostgreSQL service restart.

## 3. Escalation and Support Channels

Before opening an issue, collect `pgextwin --version` and `pgextwin verify DIR --json` output as described in `SUPPORT.md` (`#1378`):

- **CLI / Catalog issues**: `{{CATALOG_ISSUES_URL}}` (undetermined until Phase B cutover)
- **Build / Packaging issues**: `{{BUILD_ISSUES_URL}}` (undetermined until Phase B cutover)
- **Community Q&A**: `{{DISCUSSIONS_URL}}` (undetermined until Phase B cutover)
- **Security vulnerabilities**: Never post in public issues; follow `SECURITY.md` (`#1378`).

## 4. Related Documentation

- **Installation & FAQ**: [install-en.md](install-en.md), [faq-en.md](faq-en.md)
- **Repository, Security & Support**: `README.md` (`#1375`), `SECURITY.md`, `SUPPORT.md` (`#1378`)
- **Documentation Hub**: `docs-hub-en.md` (`#1374`, web slug undetermined: `{{SITE_BASE_URL}}`)
