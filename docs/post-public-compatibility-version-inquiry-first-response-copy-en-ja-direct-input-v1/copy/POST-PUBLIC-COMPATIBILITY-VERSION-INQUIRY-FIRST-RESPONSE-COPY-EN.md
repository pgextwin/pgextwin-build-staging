# Post-Public Compatibility / Supported-Version Inquiry First-Response Copy (English)

> **Release Status**: Pre-cutover direct-input draft only. All unconfirmed live values remain `null` tokens with resolution conditions until Phase B cutover and official launch (`{{RELEASE_DATE}}`).  
> **Policy Anchors**: Personal email addresses are never published (zero `mailto:` contacts). Compatibility and supported-version questions are consolidated in GitHub Discussions (`{{DISCUSSIONS_URL}}`), catalog matrix corrections or reproducible ABI defects in public Issues (`{{PUBLIC_CATALOG_ISSUES_URL}}` / `{{PUBLIC_BUILD_ISSUES_URL}}`), and security concerns in GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).  
> **Non-Embedded Ledger Token**: `{{GA_ID}}` (tracked strictly in the W5 SEO analytics ledger; never embedded in compatibility/version inquiry copy).

---

### CV-01: Compatibility & Supported-Version Channel Routing & Environment Prompt

Thank you for asking about pgextwin compatibility and supported versions.

We do **not** publish or accept support requests via personal email addresses. To confirm compatibility accurately in GitHub Discussions (`{{DISCUSSIONS_URL}}`) — or report a catalog matrix discrepancy in `{{PUBLIC_CATALOG_ISSUES_URL}}` — please share:

- **PostgreSQL Distribution & Version**: Output of `SELECT version();` and how PostgreSQL was installed on Windows
- **Windows Environment**: Windows version and CPU architecture (x64 / ARM64)
- **Target Extension & CLI**: Extension name on `{{PUBLIC_CATALOG_SITE_URL}}` and CLI release (`{{CLI_RELEASE_TAG}}`)
- **Reference Guide**: `{{PUBLIC_COMPATIBILITY_GUIDE_URL}}` / `{{PUBLIC_DOCS_URL}}`

If your inquiry involves a security vulnerability, please report it privately via **GitHub Private Vulnerability Reporting** (`{{SECURITY_ADVISORY_URL}}`, initial response within 7 days best effort).

---

### CV-02: Supported PostgreSQL Major Versions & Minor-Release ABI Compatibility Copy

Thank you for checking PostgreSQL version compatibility.

- **Major Version Boundary**: Windows extension binaries distributed by pgextwin are compiled for a specific PostgreSQL **major** version. A binary built for one major version cannot be loaded into a different major version.
- **Minor Patch Releases**: Within the same PostgreSQL major version, extension binaries are generally ABI-compatible across standard PostgreSQL minor updates, subject to upstream extension requirements.

Please check the live per-extension compatibility matrix on `{{PUBLIC_CATALOG_SITE_URL}}` and our compatibility policy at `{{PUBLIC_COMPATIBILITY_GUIDE_URL}}`.

---

### CV-03: Windows OS, x64 Architecture, ARM64 & 32-bit Support Boundary Copy

Thank you for checking operating system and architecture support.

pgextwin packages are built and verified for **64-bit Windows (`x64` / `x86_64`)** PostgreSQL installations:
- **32-bit Windows (`x86`)**: Not supported.
- **Windows on ARM64**: Native ARM64 extension builds are outside the current x64 scope; behavior under x64 emulation is not officially supported unless explicitly documented in `{{PUBLIC_COMPATIBILITY_GUIDE_URL}}`.
- **Custom / MinGW Builds**: Binaries are built for standard MSVC-compiled Windows x64 PostgreSQL builds; custom toolchains or non-standard server builds may have ABI differences (`{{PUBLIC_DOCS_URL}}`).

---

### CV-04: PostgreSQL Distribution Variants (EDB Installer, Portable Zip, Containers & WSL) Copy

Thank you for asking about PostgreSQL deployment variants on Windows.

- **Native Windows x64 Distributions (EDB Installer / Official Windows Zip)**: Primary supported targets for pgextwin Windows `.dll` extension packages and the CLI (`{{CLI_RELEASE_TAG}}`).
- **WSL2 / Linux Containers (Docker)**: PostgreSQL running inside WSL2 or Linux containers executes Linux ELF binaries (`.so`), not Windows `.dll` binaries. For those environments, use Linux packages (such as PGDG apt/rpm repositories) rather than pgextwin Windows binaries.

See `{{PUBLIC_COMPATIBILITY_GUIDE_URL}}` and `{{PUBLIC_DOCS_URL}}` for layout and path details.

---

### CV-05: New PostgreSQL Major Release & EOL PostgreSQL Version Support Policy Copy

Thank you for asking about upcoming PostgreSQL major versions and end-of-life (EOL) support.

- **New PostgreSQL Major Versions**: Support for newly released PostgreSQL major versions is added once upstream extensions support the new major version and Windows x64 builds pass verification (`{{PUBLIC_CATALOG_SITE_URL}}`).
- **EOL & Deprecation Policy**: Starting from launch baseline `{{RELEASE_DATE}}`, pgextwin aligns supported targets with the official PostgreSQL lifecycle and aims to provide a standard 90-day advance notice before retiring deprecated targets (with an exception for urgent security issues). See `{{PUBLIC_COMPATIBILITY_GUIDE_URL}}` for full policy details.

---

### CV-06: Extension-Specific Compatibility, Co-Installed Extensions & Unsupported Version Request Copy

Thank you for checking compatibility for a specific extension or version combination.

- **Per-Extension Matrix**: Some upstream extensions support only a subset of PostgreSQL major versions; check the individual extension entry on `{{PUBLIC_CATALOG_SITE_URL}}` or filter with `{{CLI_RELEASE_TAG}}`.
- **Version / Platform Requests**: To request support for an additional PostgreSQL major version or ask about combining multiple extensions, please start a thread in GitHub Discussions (`{{DISCUSSIONS_URL}}`).
- **Listed-Version Defects**: If an extension listed as supported on `{{PUBLIC_CATALOG_SITE_URL}}` fails to load on that exact Windows x64 PostgreSQL major version, please open a bug report at `{{PUBLIC_BUILD_ISSUES_URL}}` (or `{{PUBLIC_CATALOG_ISSUES_URL}}` for catalog matrix typos).
