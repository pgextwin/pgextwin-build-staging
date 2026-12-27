# Troubleshooting — pgextwin (Windows x64)

[日本語](troubleshooting-ja.md)

> Draft for Phase B public cutover (`{{SITE}}en/troubleshooting/`). Grounded in `tools/registry-v1/README.md` (`74edabec2c13`).

## CLI Download & Verification Issues

### Output folder rejected by `pgextwin download`
- `--output DIR` must point to a **new folder name** inside an **existing parent directory**.
- Use only ASCII letters, digits, hyphens (`-`), and underscores (`_`), and avoid reserved Windows device names (such as `CON`, `NUL`, `PRN`, `AUX`, `COM1`, `LPT1`).

### Package not found or selector error (`--pg`, `--arch`, `--origin`)
- A single PostgreSQL-bound extension requires `--pg MAJOR` (15–19); a `standalone` package does not accept a numeric `--pg MAJOR`.
- Bulk downloads (`--all`) require an explicit `--arch x64|x86|all` and `--origin`.
- Run `pgextwin list --query <name> --json` to inspect exact package names, origins, and available architectures.

### `pgextwin verify DIR` fails
- Re-run `pgextwin download` into a fresh output directory; partial downloads do not write the final receipt or signed feed proof.
- Confirm that antivirus software or manual edits did not modify or quarantine files inside `DIR`.

## PostgreSQL Loading Issues

### `ERROR: could not load library ...` or missing DLL
- Confirm the downloaded package matches your exact PostgreSQL major version (15–19) and architecture (`x64`).
- Ensure all bundled dependency DLLs from the verified archive were copied alongside the extension DLL.
- Check whether the extension requires adding its library name to `shared_preload_libraries` in `postgresql.conf` followed by a PostgreSQL service restart.

## Still Stuck?

- **CLI / Catalog issues**: `{{CATALOG_ISSUES_URL}}`
- **Build / Packaging issues**: `{{BUILD_ISSUES_URL}}`
- **Community Q&A**: `{{DISCUSSIONS_URL}}`
- **Security vulnerabilities**: Never post in public issues; follow `SECURITY.md`.
