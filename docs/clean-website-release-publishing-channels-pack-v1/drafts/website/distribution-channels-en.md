# Distribution Channels Guide

Overview of official `pgextwin` distribution origins, package categories, and verification practices (`{{CLI_RELEASE_VERSION}}`).

## 1. Catalog Origins (`--origin`)

`pgextwin` organizes package distribution into three concrete origins (plus `all`):
- **`central`**: Packages distributed directly through the central `pgextwin` distribution channel.
- **`external`**: Packages tracked in the catalog that reference external upstream distribution sources.
- **`standalone`**: Standalone Windows tools not bound to a single PostgreSQL major version (returned only when no numeric `--pg MAJOR` filter is specified).

## 2. Package Categories (`--category`)

Packages across channels are categorized as `extensions`, `spatial`, `tools`, or `drivers`. Query available entries at any time with:

```powershell
pgextwin list [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
```

## 3. Official Discovery & Verification

- Use only official public surfaces (`{{WEBSITE_BASE_URL}}`, `{{CATALOG_REPO_URL}}`) and always validate downloaded folders with `pgextwin verify DIR` before deploying to Windows PostgreSQL servers—whether downloaded directly or transferred internally for air-gapped environments. See also: Release Checklist (`{{WEBSITE_RELEASE_CHECKLIST_EN_URL}}`).
