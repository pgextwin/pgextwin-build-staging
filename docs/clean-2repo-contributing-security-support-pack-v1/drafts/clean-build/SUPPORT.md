# Support — pgextwin build

[日本語](SUPPORT_ja.md)

## Where to Get Help

- **Catalog & installation documentation**: `{{SITE}}en/`
- **Build & Windows x64 packaging issues**: `{{BUILD_ISSUES_URL}}`
- **Questions & community discussions**: `{{DISCUSSIONS_URL}}`
- **CLI & catalog feed issues**: See `pgextwin/catalog` (`{{CATALOG_ISSUES_URL}}`)

## What to Include in a Support Request

To help diagnose Windows x64 packaging or extension loading issues quickly, please include:

1. Windows version and architecture (Windows x64)
2. PostgreSQL major and minor version (15–19)
3. Extension name, version, and package SHA-256
4. `pgextwin` CLI version (`{{CLI_VERSION}}`) if installed via CLI
5. Exact error message or `CREATE EXTENSION` output

## Scope Boundaries

- **Upstream extension behavior**: SQL feature questions or upstream logic bugs belong in the respective upstream extension repository.
- **Security vulnerabilities**: Do NOT open a public issue; follow [SECURITY.md](SECURITY.md).
