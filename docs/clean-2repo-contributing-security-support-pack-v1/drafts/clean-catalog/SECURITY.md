# Security Policy — pgextwin Catalog

[日本語](SECURITY_ja.md)

## Reporting a Vulnerability (Private Channel Only)

**Please do NOT report security vulnerabilities through public GitHub Issues or pull requests.**

To report a security issue privately, use one of the following channels once published:

- **GitHub Private Vulnerability Reporting**: `{{SECURITY_ADVISORY_URL}}`
- **Private Security Contact**: `{{SECURITY_CONTACT_EMAIL}}`

Please include the `pgextwin` CLI version (`{{CLI_VERSION}}`), command invoked, reproduction steps, and any affected catalog metadata or checksum verification details.

## Scope

- **In scope for `pgextwin/catalog`**: `pgextwin.exe` CLI (`list`, `download`, `verify`, `install`), signature and SHA-256 verification logic, catalog feed metadata, and catalog website assets.
- **Build & packaging issues**: Report issues affecting Windows x64 extension build workflows or packaging patches to `pgextwin/build`.
- **Upstream extension vulnerabilities**: Vulnerabilities originating in an upstream PostgreSQL extension should also be reported directly to the upstream project maintainers.

## Response Process

Maintainers aim to acknowledge private reports within `{{SECURITY_RESPONSE_SLA}}` and coordinate fixes and disclosure responsibly.
