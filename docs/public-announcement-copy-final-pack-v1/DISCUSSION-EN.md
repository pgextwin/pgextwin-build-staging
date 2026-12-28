# Announcing pgextwin: Windows PostgreSQL 15–19 Extension Catalog & Non-Invasive Verification CLI

- **Cutover Date**: `{{CUTOVER_DATE}}`
- **Official Release**: `{{OFFICIAL_RELEASE_URL}}`
- **Catalog Website**: https://pgextwin.github.io/catalog
- **Repositories**: https://github.com/pgextwin/build | https://github.com/pgextwin/catalog

We are pleased to announce the initial public release of **pgextwin**, an unofficial open-source project providing Windows builds, a signed catalog feed, and a non-invasive verification CLI for PostgreSQL 15–19 extensions.

## What Is Included

- **63 extensions across 296 slots** targeting **PostgreSQL 15–19** on Windows, built and documented with upstream licenses and third-party notices in `pgextwin/build`.
- **Signed Catalog Feed (`pgextwin.catalog.feed/v1`)** published from `pgextwin/catalog` with cryptographic proof and per-file SHA-256 verification.
- **Non-Invasive Windows CLI (`pgextwin`)**:
  - `pgextwin list` — browse available extensions, origins, categories, and PostgreSQL major versions
  - `pgextwin download` — stage verified archives into a brand-new `--output DIR`
  - `pgextwin verify` — verify downloaded files offline against the signed feed and SHA-256 checksums
  - Designed to never modify PostgreSQL installations, Windows services, or the Windows Registry, and to avoid external config files or custom `PGEXTWIN_*` environment variables.
- **Transparent Non-Included List (29 items)**: 29 reviewed non-included extensions and tools are openly documented on the Catalog Website with factual status notes and official upstream links.

## Quick Start

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_run01
pgextwin verify C:\pgextwin-staging\pg17_x64_run01
```

## Documentation, Support & Security

- **Documentation Hub (EN / JA)**: https://pgextwin.github.io/catalog
- **Official Release & Binaries**: `{{OFFICIAL_RELEASE_URL}}`
- **Community Support**: Please use GitHub Discussions for questions, usage feedback, and requests.
- **Security Reporting**: Report vulnerabilities through GitHub Private Vulnerability Reporting (initial response within 7 days, best-effort; no personal email address is published).
- **Privacy & Terms**: Website privacy disclosures (including analytics) and Terms of Use are published in the Documentation Hub.

*pgextwin is an unofficial community project and is not affiliated with, sponsored by, or endorsed by the PostgreSQL Global Development Group or any upstream extension vendor.*
