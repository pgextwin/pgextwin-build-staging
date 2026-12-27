# Getting Started with pgextwin

`pgextwin` helps Windows PostgreSQL administrators discover, download, and verify extension binaries and related tools from a signed catalog feed.

> **Scope & Safety Boundary:** `pgextwin` is strictly a download and verification tool. No `pgextwin` command installs, upgrades, or uninstalls software, and no command modifies your PostgreSQL installation, configuration files, or databases.

## What You Need Before Starting

- **Operating System**: Windows (matching your PostgreSQL architecture: `x64` or `x86`)
- **PostgreSQL Major Version**: Supported majors `15` through `19` (for PostgreSQL-bound packages)
- **`pgextwin` CLI binary**: Release `{{CLI_RELEASE_VERSION}}` (download from `{{CLI_RELEASE_DOWNLOAD_URL}}`)

## How pgextwin Organizes Packages

When browsing the catalog with `pgextwin list`, packages are grouped by:

- **Origin (`--origin`)**: `central`, `external`, `standalone`, or `all`
- **Category (`--category`)**: `extensions`, `spatial`, `tools`, or `drivers`
- **PostgreSQL Major (`--pg`)**: Numeric major (`15`–`19`) or `all` (note: `standalone` tools appear only when no numeric `--pg MAJOR` filter is selected)
- **Architecture (`--arch`)**: `x64`, `x86`, or `all`

## Recommended Workflow

1. **Follow the Quickstart** (`{{WEBSITE_QUICKSTART_EN_URL}}`) to run your first `list` → `download` → `verify` sequence.
2. **Use the Download Guide** (`{{DOWNLOAD_GUIDE_URL}}`) for single-package and bulk (`--all`) download options, `--output` folder naming rules, and JSON automation.
3. **Run Verification** (`{{VERIFY_GUIDE_URL}}`) with `pgextwin verify DIR` to recheck every file's original bytes against the saved receipt and signed feed proof.
4. **Deploy Manually** using the Install Guide (`{{INSTALL_GUIDE_URL}}`), and consult the Upgrade & Uninstall Guide (`{{UPGRADE_UNINSTALL_GUIDE_URL}}`) when updating or removing extensions later.

For common questions or error diagnostics, see the FAQ (`{{FAQ_URL}}`) and Troubleshooting Guide (`{{TROUBLESHOOTING_URL}}`).
