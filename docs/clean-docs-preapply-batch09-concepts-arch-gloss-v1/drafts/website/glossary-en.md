# Glossary — pgextwin

- Language: English | [日本語](glossary-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; CLI release version and final website URL/slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1328` (`docs/clean-website-concepts-architecture-glossary-pack-v1/drafts/website/glossary-en.md`)

Definitions of core terms used across the `pgextwin` documentation, `pgextwin.catalog.feed/v1`, and CLI 1.0 (`{{CLI_RELEASE_VERSION}}`).

## 1. Core Terms

- **Catalog**: The structured package index (`pgextwin.catalog.feed/v1`) queried by `pgextwin list` and `pgextwin download`.
- **Category (`--category`)**: Functional grouping of packages in the catalog: `extensions`, `spatial`, `tools`, or `drivers`.
- **CLI (`pgextwin`)**: The local Windows command-line client providing `list`, `download`, `verify`, `COMMAND --help`, and `--version`.
- **Non-Invasive Boundary**: The design guarantee that no `pgextwin` command installs, upgrades, or uninstalls software or modifies PostgreSQL files, Windows Registry, external config files, or databases.
- **Origin (`--origin`)**: Package distribution channel classification: `central`, `external`, `standalone`, or `all`.
- **Output Folder (`--output DIR`)**: A brand-new destination folder created inside an existing parent directory using only ASCII letters/digits, hyphens (`-`), and underscores (`_`), excluding Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`).
- **PostgreSQL Major Version (`--pg MAJOR`)**: Supported PostgreSQL major release line (`15`–`19`) required when downloading a single PostgreSQL-bound package.
- **Receipt**: The completion record written into `DIR` alongside the signed feed proof only when the entire `pgextwin download` selection succeeds.
- **Signed Feed Proof**: The cryptographic feed proof (`pgextwin.catalog.feed/v1`) saved into `DIR` on a completed download and rechecked by `pgextwin verify DIR`.
- **Slot**: A specific build/distribution unit defined by package name, PostgreSQL major version (`15`–`19`), and target architecture (`x64` or `x86`).
- **Standalone Tool**: A utility package not tied to a numeric PostgreSQL major version; included only when no numeric `--pg MAJOR` filter is specified.
- **Verification (`pgextwin verify DIR`)**: Read-only validation of an entire downloaded output folder (with no architecture filter) against its receipt, signed feed proof, and original file bytes.

## 2. Related Documents

- Bilingual pair: [用語集 (JA)](glossary-ja.md)
- Companion conceptual guides: [Core Concepts](concepts-en.md) | [Architecture Overview](architecture-overview-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `getting-started-en.md` | `cli-quick-reference-en.md` | `faq-en.md` | `VERSIONING_en.md`
