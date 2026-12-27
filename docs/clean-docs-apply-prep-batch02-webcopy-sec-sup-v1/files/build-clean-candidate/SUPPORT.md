# Support — pgextwin build

> Bilingual pair: [日本語 (`SUPPORT_ja.md`)](SUPPORT_ja.md) | Docs Hub: `docs-hub-en.md` (public URL undetermined: `{{SITE_BASE_URL}}`)

## 1. Where to Get Help

- **Documentation Hub, FAQ & Troubleshooting**: `docs-hub-en.md`, `faq-en.md`, `troubleshooting-en.md` (public URL undetermined: `{{SITE_BASE_URL}}`)
- **Build & Windows x64 packaging issues**: `{{BUILD_ISSUES_URL}}` (undetermined until release publication)
- **Questions & community discussions**: `{{DISCUSSIONS_URL}}` (undetermined until release publication)
- **CLI & signed catalog feed (`pgextwin.catalog.feed/v1`) issues**: `{{CATALOG_ISSUES_URL}}` (undetermined until release publication)

## 2. What to Include in a Support Request

To help diagnose Windows packaging or extension loading issues quickly, include:

1. Windows version and architecture (`x64` or `x86`)
2. PostgreSQL major and minor version (`15`–`19`)
3. Extension name, package version, and package SHA-256
4. If staged via CLI: `pgextwin --version` (`{{CLI_RELEASE_TAG}}`) and `pgextwin verify DIR --json` output (run `pgextwin COMMAND --help` to confirm flags)
5. Exact error message or `CREATE EXTENSION` output

## 3. Scope Boundaries

- **Upstream extension behavior**: SQL feature questions or upstream logic bugs belong in the respective upstream extension repository.
- **Security vulnerabilities**: Do not open a public issue; follow [SECURITY.md](SECURITY.md).

## 4. Related Documentation

- **Security Policy**: [SECURITY.md](SECURITY.md)
- **Website Overview Copy**: `website-copy-en.md`
- **Repository README & Contributing**: [README.md](README.md), [CONTRIBUTING.md](CONTRIBUTING.md)
- **Documentation Hub**: `docs-hub-en.md`
