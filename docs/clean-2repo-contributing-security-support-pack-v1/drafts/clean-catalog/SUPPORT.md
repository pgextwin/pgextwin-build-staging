# Support — pgextwin Catalog

[日本語](SUPPORT_ja.md)

## Where to Get Help

- **Catalog Website & Guides**: `{{SITE}}en/`
- **CLI & Catalog Issues**: `{{CATALOG_ISSUES_URL}}`
- **Questions & Community Discussions**: `{{DISCUSSIONS_URL}}`
- **Extension Build & Packaging Issues**: See `pgextwin/build` (`{{BUILD_ISSUES_URL}}`)

## What to Include in a Support Request

To help diagnose CLI or catalog issues quickly, please include:

1. Windows version and architecture (Windows x64)
2. PostgreSQL major and minor version (15–19)
3. `pgextwin` CLI version (`{{CLI_VERSION}}`) and exact command (`list` / `download` / `verify` / `install`)
4. Exit code and full stdout/stderr output (see `tools/registry-v1/README.md`)
5. Target extension name and whether SHA-256 / signature verification succeeded

## Scope Boundaries

- **Non-included extensions**: Check the catalog's `Non-included` list (29 reviewed items) before opening an inclusion request.
- **Upstream extension behavior**: SQL behavior questions or upstream bugs belong in the upstream extension repository.
- **Security vulnerabilities**: Do NOT open a public issue; follow [SECURITY.md](SECURITY.md).
