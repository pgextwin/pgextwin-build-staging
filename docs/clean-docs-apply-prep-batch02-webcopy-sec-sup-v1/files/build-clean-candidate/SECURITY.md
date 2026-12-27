# Security Policy — pgextwin build

> Bilingual pair: [日本語 (`SECURITY_ja.md`)](SECURITY_ja.md) | Docs Hub: `docs-hub-en.md` (public URL undetermined: `{{SITE_BASE_URL}}`)

## 1. Reporting a Vulnerability (Private Channel Only)

**Please do not report security vulnerabilities through public GitHub Issues or pull requests.**

Submit vulnerability reports privately through one of the following designated channels (undetermined until release publication):

- **GitHub Private Vulnerability Reporting**: `{{SECURITY_ADVISORY_URL}}`
- **Private Security Contact**: `{{SECURITY_CONTACT_EMAIL}}`

Include the affected extension or workflow file, PostgreSQL major version (`15`–`19`), reproduction steps, and any relevant SHA-256 checksums, `pgextwin --version`, or `pgextwin verify DIR --json` verification evidence.

## 2. Scope

- **In scope for `pgextwin/build`**: Windows `x64` build scripts, GitHub Actions build workflows, packaging logic, Windows compatibility patches, and checksum/provenance generation.
- **Catalog & CLI issues**: Report issues affecting `pgextwin.exe`, the signed `pgextwin.catalog.feed/v1` feed, or website assets to `pgextwin/catalog`.
- **Upstream extension vulnerabilities**: Vulnerabilities originating in an upstream PostgreSQL extension should also be reported directly to the upstream project maintainers.

## 3. Response Process

Maintainers aim to acknowledge private reports within `{{SECURITY_RESPONSE_SLA}}` (undetermined until publication) and coordinate fixes and disclosure responsibly.

## 4. Related Documentation

- **Support Guide**: [SUPPORT.md](SUPPORT.md)
- **Website Overview Copy**: `website-copy-en.md`
- **Repository README & Contributing**: [README.md](README.md), [CONTRIBUTING.md](CONTRIBUTING.md)
- **Documentation Hub**: `docs-hub-en.md` (public URL undetermined: `{{SITE_BASE_URL}}`)
