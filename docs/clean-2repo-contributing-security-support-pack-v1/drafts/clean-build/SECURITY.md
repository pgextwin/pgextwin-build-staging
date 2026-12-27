# Security Policy — pgextwin build

[日本語](SECURITY_ja.md)

## Reporting a Vulnerability (Private Channel Only)

**Please do NOT report security vulnerabilities through public GitHub Issues or pull requests.**

To report a security issue privately, use one of the following channels once published:

- **GitHub Private Vulnerability Reporting**: `{{SECURITY_ADVISORY_URL}}`
- **Private Security Contact**: `{{SECURITY_CONTACT_EMAIL}}`

Please include the affected extension or workflow file, PostgreSQL major version (15–19), reproduction steps, and any relevant SHA-256 checksums or provenance details.

## Scope

- **In scope for `pgextwin/build`**: Windows x64 build scripts, GitHub Actions build workflows, packaging logic, Windows compatibility patches, and checksum/provenance generation.
- **Catalog & CLI issues**: Report issues affecting `pgextwin.exe`, the signed catalog feed, or website assets to `pgextwin/catalog`.
- **Upstream extension vulnerabilities**: Vulnerabilities originating in an upstream PostgreSQL extension should also be reported directly to the upstream project maintainers.

## Response Process

Maintainers aim to acknowledge private reports within `{{SECURITY_RESPONSE_SLA}}` and coordinate fixes and disclosure responsibly.
