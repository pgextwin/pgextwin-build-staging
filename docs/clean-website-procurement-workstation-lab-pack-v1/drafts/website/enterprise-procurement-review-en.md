# Enterprise Procurement & Security Review Guide

Last updated: {{LAST_UPDATED_DATE}}

This guide summarizes factual architectural properties of `pgextwin` to help IT procurement, InfoSec reviewers, and enterprise architecture teams complete internal software intake reviews quickly.

## Execution Scope & Non-Invasive Design

`pgextwin` is a standalone Windows command-line utility limited to catalog inspection, verified downloading, and offline directory verification:

- **Supported commands**: `pgextwin list`, `pgextwin download`, `pgextwin verify`, `pgextwin COMMAND --help`, and `pgextwin --version`.
- **No system or database mutation**: `pgextwin` never installs, upgrades, or uninstalls software, never starts or stops Windows services, and never connects to or modifies PostgreSQL databases.
- **No external config or custom environment variables**: `pgextwin` requires no external configuration files and does not read custom `PGEXTWIN_*` environment variables or third-party plugins.

## Integrity & Signed Feed Verification Model

Every download performed by `pgextwin download` transfers and rechecks original file bytes before writing a completion receipt and a signed catalog feed proof (`pgextwin.catalog.feed/v1`) into `--output DIR`. These proof files are written only when the entire requested selection succeeds.

Reviewers can verify any staged directory offline—without network access—using:

```powershell
pgextwin verify .\staged-bundle-dir --json
```

`pgextwin verify DIR` checks the entire directory with no architecture filter.

## Directory Safety Constraints

`pgextwin download` enforces strict output-directory rules to prevent accidental overwrites:

- `--output DIR` must be a brand-new folder name inside an existing parent directory.
- Folder names are restricted to ASCII letters, digits, `-`, and `_`.
- Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`) are rejected.

## Licensing, Governance & Security Contact

- Official project website: {{PUBLIC_WEBSITE_URL}}
- Official download portal: {{DOWNLOAD_PAGE_URL}}
- Licensing & third-party notices: {{LICENSE_PAGE_URL}}
- Security disclosure contact: {{SECURITY_CONTACT_EMAIL}}
- General support channel: {{SUPPORT_CHANNEL_URL}}

Note: Do not assume commercial SLAs or third-party compliance certifications unless explicitly published on {{PUBLIC_WEBSITE_URL}}.
