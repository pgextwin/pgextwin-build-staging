# Getting Started with pgextwin

- Language: English | [日本語](getting-started-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; CLI release version, download URL, and final website URL/slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1327` (`docs/clean-website-getting-started-quickstart-pack-v1/drafts/website/getting-started-en.md`)

`pgextwin` helps Windows PostgreSQL administrators discover, download, and verify extension binaries and related tools from a signed catalog feed (`pgextwin.catalog.feed/v1`).

> **Scope & Safety Boundary:** Under the verified CLI 1.0 contract (`list`, `download`, `verify`, `--version`, `COMMAND --help`), `pgextwin` is strictly a download and verification tool. No `pgextwin` command installs, upgrades, or uninstalls software, and no command modifies your PostgreSQL installation, configuration files, Windows Registry, or databases.

## 1. What You Need Before Starting

- **Operating System**: Windows (matching your PostgreSQL architecture: `x64` or `x86`)
- **PostgreSQL Major Version**: Supported majors `15` through `19` (for PostgreSQL-bound packages)
- **`pgextwin` CLI binary**: Release `{{CLI_RELEASE_VERSION}}` (download URL: `{{CLI_RELEASE_DOWNLOAD_URL}}` — undetermined prior to Phase B)

## 2. How pgextwin Organizes Packages

When browsing `pgextwin.catalog.feed/v1` with `pgextwin list`, packages are grouped by:

- **Origin (`--origin`)**: `central`, `external`, `standalone`, or `all`
- **Category (`--category`)**: `extensions`, `spatial`, `tools`, or `drivers`
- **PostgreSQL Major (`--pg`)**: Numeric major (`15`–`19`) or `all` (`standalone` tools appear only when no numeric `--pg MAJOR` filter is selected)
- **Architecture (`--arch`)**: `x64`, `x86`, or `all`

## 3. Recommended Workflow

1. **Follow the [Quickstart Guide](quickstart-en.md)** to run your first `list` → `download` → `verify` sequence.
2. **Keep the [CLI Quick Reference](cli-quick-reference-en.md)** handy for command syntax, `--output DIR` rules, and the first-run checklist.
3. **Use `download-en.md` and `verify-en.md`** for single-package and bulk (`--all`) options, receipt verification, and failure recovery.
4. **Deploy manually** using `install-en.md`, and consult `upgrade-uninstall-en.md` when updating or removing extensions later.

## 4. Related Documents

- Bilingual pair: [はじめに (JA)](getting-started-ja.md)
- Companion onboarding guides: [Quickstart Guide](quickstart-en.md) | [CLI Quick Reference](cli-quick-reference-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `README.md` | `download-en.md` | `verify-en.md` | `install-en.md` | `upgrade-uninstall-en.md` | `faq-en.md` | `troubleshooting-en.md`
