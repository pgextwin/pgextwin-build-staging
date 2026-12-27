# Settings Reference

This reference summarizes every supported option, allowed value, and validation constraint in the **pgextwin** CLI 1.0 contract.

## Command and Option Matrix

| Option / Parameter | Applicable Commands | Allowed Values / Rules |
| --- | --- | --- |
| `--query TEXT` | `list` | Optional text filter matching catalog entries |
| `--origin ORIGIN` | `list`, `download` | `central`, `external`, `standalone`, `all` (required explicitly for `download --all`) |
| `--pg MAJOR` | `list`, `download` | Numeric `15`–`19` (required for single PG-bound `download NAME`); `all` allowed for `list` and `download --all` |
| `--arch ARCH` | `list`, `download` | `x64`, `x86`, `all` (required explicitly for `download --all`; single `download NAME` takes `x64` or `x86`) |
| `--category CATEGORY` | `list`, `download --all` | `extensions`, `spatial`, `tools`, `drivers` |
| `--all` | `download` | Bulk download mode; requires explicit `--origin` and `--arch` |
| `--output DIR` | `download` | New folder name (ASCII letters/digits, `-`, `_`; no Windows reserved device names) inside an existing parent directory |
| `DIR` | `verify` | Target staging directory; verifies the entire directory with no architecture filter |
| `--json` | `list`, `download`, `verify` | Emits machine-readable JSON output for automation and audit logs |
| `--help` / `--version` | `COMMAND --help`, `--version` | Displays command usage or prints the CLI version |

## Key Validation Rules

- **Single vs. standalone selection**: A numeric `--pg MAJOR` (`15`–`19`) is required when downloading a single PostgreSQL-bound extension (`pgextwin download NAME`). Standalone tools are included only when no numeric major version is selected.
- **Directory safety**: `--output DIR` must not point to an already existing folder and must avoid Windows reserved device names.
- **Atomic proof generation**: Every download transfers and rechecks original bytes. The receipt and signed feed proof are saved into `DIR` only when the entire selection succeeds.
- **Whole-directory verification**: `pgextwin verify DIR` validates every artifact recorded in `DIR` without architecture filtering.

## Out-of-Scope Settings

The following settings are intentionally outside `pgextwin` and remain managed by Windows or PostgreSQL administrators:

- PostgreSQL server parameters (`postgresql.conf`, `pg_hba.conf`, `shared_preload_libraries`)
- Windows service startup modes and account permissions
- Automated extension installation, upgrade, or removal (not part of the non-invasive CLI 1.0 contract)

## Related Guides

- Configuration overview: `{{CONFIGURATION_GUIDE_URL}}`
- Environment variables and OS context: `{{ENVIRONMENT_VARIABLES_GUIDE_URL}}`
- Full CLI and API reference: `{{CLI_REFERENCE_GUIDE_URL}}`
- Verification and download workflows: `{{DOWNLOAD_VERIFY_GUIDE_URL}}`
