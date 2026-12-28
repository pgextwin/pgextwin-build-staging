# pgextwin CLI `cli-v1.0.0` (Windows x64)

## English

`pgextwin` CLI `1.0.0` (`cli-v1.0.0`) is a standalone, non-invasive Windows x64 command-line tool (`pgextwin.exe`) for discovering, downloading, and offline-verifying PostgreSQL extension archives and tools published through the signed `pgextwin.catalog.feed/v1` catalog.

### Release Highlights & Coverage

- **Published Catalog Coverage**: Supports the published central Windows x64 release covering **63 extensions across 296 slots** for **PostgreSQL 15–19** (`pgextwin/build`), alongside external and standalone catalog entries.
- **Fixed Signed Catalog Feed**: Reads the published `pgextwin.catalog.feed/v1` feed directly at `https://pgextwin.github.io/catalog/feed/v1/current.json` without querying GitHub latest releases, external configuration files, or custom `PGEXTWIN_*` environment variables.
- **Verification Metadata** (Release Date: `{{RELEASE_DATE}}`):
  - **CLI Binary URL**: `https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe`
  - **CLI Binary SHA-256**: `{{CLI_SHA256}}`
  - **Signed Catalog Feed (`pgextwin.catalog.feed/v1`) SHA-256**: `{{SIGNED_CATALOG_SHA256}}`

### Commands (CLI 1.0 Contract)

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
pgextwin verify DIR [--json]
pgextwin COMMAND --help
pgextwin --version
```

- **Catalog filtering**: Filter by `--origin` (`central`, `external`, `standalone`, `all`), `--category` (`extensions`, `spatial`, `tools`, `drivers`), `--pg` (`15`, `16`, `17`, `18`, `19`, `all`), `--arch` (`x64`, `x86`, `all`), and `--query`. Single PostgreSQL-bound packages require a numeric `--pg MAJOR`; `standalone` tools are included only when no numeric major is selected.
- **Machine-readable output**: Pass `--json` for single-object UTF-8 JSON output on stdout (errors are emitted as a single JSON object on stderr).

### Non-Invasive Scope (`install` Deferred to CLI 1.1)

`pgextwin` CLI `1.0.0` intentionally provides **`list`, `download`, and `verify` only**; automated `install` workflows are separated into the **CLI 1.1** roadmap. No CLI `1.0.0` command installs, upgrades, or uninstalls software, or modifies PostgreSQL installations, `postgresql.conf`, Windows services, the Windows Registry, or databases.

- **Atomic staging**: `pgextwin download` writes and rechecks original bytes into a brand-new `--output DIR` (ASCII letters, digits, `-`, `_` only; no Windows reserved device names) inside an existing parent directory, emitting a completion receipt and signed feed proof only when the full selection succeeds.
- **Offline verification**: `pgextwin verify DIR [--json]` validates the entire directory offline against the saved feed proof, build-embedded trusted root, completion receipt, and original file SHA-256 bytes. Manual placement and SQL activation (`CREATE EXTENSION`) remain under administrator control.

### Getting Started

Download `pgextwin.exe`, verify `Get-FileHash .\pgextwin.exe -Algorithm SHA256` against `{{CLI_SHA256}}`, and confirm the binary responds:

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64
pgextwin download vector --origin central --pg 17 --arch x64 --output .\pgextwin_pg17
pgextwin verify .\pgextwin_pg17 --json
```

### Documentation, Support & Licensing

- **Catalog Website & Docs Hub**: <https://pgextwin.github.io/catalog>
- **CLI Reference**: [CLI 1.0 Full Reference](https://github.com/pgextwin/catalog/blob/main/site/en/docs/cli-reference.md) | [Verify Guide](https://github.com/pgextwin/catalog/blob/main/site/en/docs/verify.md) | [Install Guide (Manual Deployment)](https://github.com/pgextwin/catalog/blob/main/site/en/docs/install.md)
- **Policies**: [Versioning](https://github.com/pgextwin/catalog/blob/main/docs/VERSIONING.md) | [Deprecation](https://github.com/pgextwin/catalog/blob/main/docs/DEPRECATION.md) | [Security Policy](https://github.com/pgextwin/build/blob/main/SECURITY.md)
- **Central Extension Builds**: [`pgextwin/build`](https://github.com/pgextwin/build)
- **Support**: Use GitHub Discussions for general questions and GitHub Private Vulnerability Reporting for security issues (no personal email address is published).
- **License**: Original `pgextwin` CLI software and documentation are licensed under the [PostgreSQL License](https://github.com/pgextwin/catalog/blob/main/LICENSE). See [THIRD-PARTY-NOTICES.md](https://github.com/pgextwin/catalog/blob/main/THIRD-PARTY-NOTICES.md) for bundled dependency notices. Each distributed extension retains its own upstream license and notices.
