# Glossary

Definitions of core terms used across the `pgextwin` documentation and CLI 1.0 (`{{CLI_RELEASE_VERSION}}`).

- **Catalog**: The structured package index queried by `pgextwin list` and `pgextwin download`.
- **Category (`--category`)**: Functional grouping of packages in the catalog: `extensions`, `spatial`, `tools`, or `drivers`.
- **CLI (`pgextwin`)**: The local Windows command-line client providing `list`, `download`, `verify`, `COMMAND --help`, and `--version`.
- **Non-Invasive Boundary**: The design guarantee that no `pgextwin` command installs, upgrades, or uninstalls software or modifies PostgreSQL files or databases.
- **Origin (`--origin`)**: Package distribution channel classification: `central`, `external`, `standalone`, or `all`.
- **Output Folder (`--output DIR`)**: A brand-new destination folder created inside an existing parent directory using only ASCII letters/digits, hyphens (`-`), and underscores (`_`), excluding Windows reserved device names.
- **PostgreSQL Major Version (`--pg MAJOR`)**: Supported PostgreSQL major release line (`15`–`19`) required when downloading a single PostgreSQL-bound package.
- **Receipt**: The completion record written into `DIR` alongside the signed feed proof only when the entire `pgextwin download` selection succeeds.
- **Signed Feed Proof**: The cryptographic feed proof saved into `DIR` on a completed download and rechecked by `pgextwin verify DIR` (`{{SIGNED_FEED_SPEC_URL}}`).
- **Slot**: A specific build/distribution unit defined by package name, PostgreSQL major version, and target architecture (`x64` or `x86`).
- **Standalone Tool**: A utility package not tied to a numeric PostgreSQL major version; included only when no numeric `--pg MAJOR` filter is specified.
- **Verification (`pgextwin verify DIR`)**: Read-only validation of an entire downloaded output folder (with no architecture filter) against its receipt, signed feed proof, and original file bytes.

See also: Core Concepts (`{{WEBSITE_CONCEPTS_EN_URL}}`), Architecture Overview (`{{WEBSITE_ARCHITECTURE_EN_URL}}`), and Getting Started (`{{GETTING_STARTED_URL}}`).
