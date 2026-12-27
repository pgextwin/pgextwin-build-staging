# CLI 1.0 Full Reference

Complete command-line specification for `pgextwin` CLI 1.0 (`{{CLI_RELEASE_VERSION}}`). For a compact newcomer checklist, see Getting Started (`{{GETTING_STARTED_URL}}`).

> **Non-Invasive Guarantee:** No `pgextwin` command installs, upgrades, or uninstalls software or changes your PostgreSQL server or database.

## 1. `pgextwin list`

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
```

- Lists packages from the catalog matching the specified filters.
- `ORIGIN`: `central` | `external` | `standalone` | `all`
- `CATEGORY`: `extensions` | `spatial` | `tools` | `drivers`
- `--pg MAJOR|all`: Numeric major (`15`–`19`) or `all`. `standalone` tools are included only when no numeric major is selected.

## 2. `pgextwin download` (Single Package)

```powershell
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
```

- Downloads a single named package and rechecks original bytes.
- A single PostgreSQL-bound package requires a numeric `--pg MAJOR` (`15`–`19`).
- `--output DIR` must be a new ASCII folder name (letters, digits, `-`, `_`; no Windows reserved device names) inside an existing parent directory.
- Receipt and signed feed proof are saved into `DIR` only when the full selection succeeds.

## 3. `pgextwin download --all` (Bulk Download)

```powershell
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
```

- Downloads every package matching the filter.
- Explicit `--origin` and `--arch` (`x64` | `x86` | `all`) are required.

## 4. `pgextwin verify`

```powershell
pgextwin verify DIR [--json]
```

- Verifies the entire output directory `DIR` with **no architecture filter** against its saved receipt, signed feed proof, and original file bytes.

## 5. Help & Version

```powershell
pgextwin COMMAND --help
pgextwin --version
```

See also: Download Guide (`{{DOWNLOAD_GUIDE_URL}}`), Verify Guide (`{{VERIFY_GUIDE_URL}}`), and API Reference (`{{WEBSITE_API_EN_URL}}`).
