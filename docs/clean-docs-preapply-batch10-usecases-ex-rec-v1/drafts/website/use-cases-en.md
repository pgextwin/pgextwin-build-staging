# Use Cases — pgextwin

- Language: English | [日本語](use-cases-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; CLI release version and final website URL/slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1329` (`docs/clean-website-use-cases-examples-recipes-pack-v1/drafts/website/use-cases-en.md`)

Common operational scenarios where teams use `pgextwin` (`{{CLI_RELEASE_VERSION}}`) and `pgextwin.catalog.feed/v1` to acquire and verify Windows PostgreSQL extension packages.

> **Operational Boundary:** Across all scenarios below, `pgextwin` (`list`, `download`, `verify`, `--version`, `COMMAND --help`) only downloads and verifies files into a local directory. It never installs, upgrades, or uninstalls software or alters PostgreSQL servers, Windows Registry, or databases.

## 1. Offline & Air-Gapped Server Staging

Database servers in restricted networks often have no direct internet access. Teams run `pgextwin download` and `pgextwin verify DIR` on a connected staging workstation, transfer the verified folder to the target Windows server, and re-run `pgextwin verify DIR` offline before manual deployment (`install-en.md`).

## 2. CI/CD Artifact Pre-Verification

Infrastructure pipelines use `pgextwin list --json`, `pgextwin download ... --json`, and `pgextwin verify DIR --json` to record machine-readable manifests and verification results before bundling verified binaries into internal server images or release artifacts.

## 3. Multi-Version PostgreSQL Fleet Preparation (PG 15–19)

Organizations operating multiple PostgreSQL major versions (`15`–`19`) stage separate verified output directories per major version and architecture (`x64` / `x86`) so administrators can prepare major-version migrations (`upgrade-uninstall-en.md`) without altering running instances.

## 4. Standalone Windows Tool Acquisition

When teams need standalone utilities (`--origin standalone`) that are not bound to a single PostgreSQL major version, they query and download them without specifying a numeric `--pg MAJOR` filter.

## 5. Related Documents

- Bilingual pair: [ユースケース (JA)](use-cases-ja.md)
- Companion practical guides: [CLI Examples](examples-en.md) | [Operational Recipes](recipes-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `getting-started-en.md` | `download-en.md` | `verify-en.md` | `install-en.md` | `upgrade-uninstall-en.md` | `architecture-overview-en.md`
